#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
if [[ "$(uname -m)" != "loongarch64" ]]; then
  echo "This script must run on a loongarch64 host." >&2
  exit 1
fi

PYTHON_BIN="${PYTHON_BIN:-python3}"
PYTHON_TAG="$("${PYTHON_BIN}" - <<'PY'
import sys
print(f"py{sys.version_info.major}{sys.version_info.minor}")
PY
)"
OUTPUT_DIR="${OUTPUT_DIR:-${ROOT_DIR}/wheelhouse/loongarch64-${PYTHON_TAG}}"
BUILD_VENV="${BUILD_VENV:-/tmp/kylin-wheelhouse-venv}"
LOG_DIR="${LOG_DIR:-/var/tmp/kylin-ws2}"
LOG_FILE="${LOG_FILE:-${LOG_DIR}/wheelhouse-build-$(date +%Y%m%d%H%M%S).log}"
RUSTUP_INIT_URL="${RUSTUP_INIT_URL:-https://static.rust-lang.org/rustup/dist/loongarch64-unknown-linux-gnu/rustup-init}"
RUSTUP_INIT_BIN="${RUSTUP_INIT_BIN:-${LOG_DIR}/rustup-init-loongarch64}"
RUSTUP_PROFILE="${RUSTUP_PROFILE:-minimal}"

ensure_execution_user() {
  if [[ "${EUID}" -eq 0 ]]; then
    if [[ -n "${SUDO_USER:-}" && "${SUDO_USER}" != "root" ]]; then
      echo "Re-executing as ${SUDO_USER} to avoid root cargo shadowing."
      exec sudo -u "${SUDO_USER}" -H env \
        PYTHON_BIN="${PYTHON_BIN}" \
        OUTPUT_DIR="${OUTPUT_DIR}" \
        BUILD_VENV="${BUILD_VENV}" \
        LOG_DIR="${LOG_DIR}" \
        LOG_FILE="${LOG_FILE}" \
        bash "$0"
    fi
    echo "Run this script as a normal user with sudo access; do not invoke it from a root shell." >&2
    exit 1
  fi
}

reset_output_dir() {
  if [[ -e "${OUTPUT_DIR}" ]]; then
    rm -rf "${OUTPUT_DIR}" 2>/dev/null || sudo rm -rf "${OUTPUT_DIR}"
  fi
  mkdir -p "${OUTPUT_DIR}" 2>/dev/null || sudo install -d -m 0775 -o "$(id -un)" -g "$(id -gn)" "${OUTPUT_DIR}"
  if [[ ! -w "${OUTPUT_DIR}" ]]; then
    sudo chown -R "$(id -un):$(id -gn)" "${OUTPUT_DIR}"
  fi
}

ensure_writable_log_dir() {
  mkdir -p "${LOG_DIR}" 2>/dev/null || sudo install -d -m 0775 -o "$(id -un)" -g "$(id -gn)" "${LOG_DIR}"
  if [[ ! -w "${LOG_DIR}" ]]; then
    sudo chown "$(id -un):$(id -gn)" "${LOG_DIR}"
    chmod 0775 "${LOG_DIR}"
  fi
}

reset_build_venv() {
  if [[ -e "${BUILD_VENV}" ]]; then
    rm -rf "${BUILD_VENV}" 2>/dev/null || sudo rm -rf "${BUILD_VENV}"
  fi
}

detect_pkg_manager() {
  for cmd in dnf yum apt-get; do
    if command -v "${cmd}" >/dev/null 2>&1; then
      echo "${cmd}"
      return
    fi
  done
  return 1
}

install_system_packages() {
  local manager
  manager="$(detect_pkg_manager)"
  case "${manager}" in
    dnf|yum)
      sudo "${manager}" -y install gcc gcc-c++ make python3-devel openssl-devel libffi-devel pkgconf-pkg-config curl
      ;;
    apt-get)
      sudo apt-get update
      sudo apt-get -y install build-essential python3-dev libssl-dev libffi-dev pkg-config curl
      ;;
    *)
      echo "Unsupported package manager for wheelhouse bootstrap." >&2
      exit 1
      ;;
  esac
}

require_modern_cargo() {
  local cargo_path cargo_real expected_real cargo_version major minor
  cargo_path="$(command -v cargo || true)"
  if [[ -z "${cargo_path}" ]]; then
    echo "cargo is not available after rustup bootstrap." >&2
    exit 1
  fi
  cargo_real="$(realpath "${cargo_path}")"
  expected_real="$(realpath "${HOME}/.cargo/bin/cargo")"
  if [[ "${cargo_real}" != "${expected_real}" ]]; then
    echo "cargo must resolve to ${HOME}/.cargo/bin/cargo, got ${cargo_path}" >&2
    exit 1
  fi

  cargo_version="$(cargo --version | awk '{print $2}')"
  IFS=. read -r major minor _ <<<"${cargo_version}"
  if (( major < 1 || (major == 1 && minor < 85) )); then
    echo "cargo ${cargo_version} is too old; Rust 1.85+ is required for edition2024 builds." >&2
    exit 1
  fi
  export CARGO="${HOME}/.cargo/bin/cargo"
  export RUSTUP_TOOLCHAIN=stable
}

ensure_rustup_installer() {
  if [[ -f "${RUSTUP_INIT_BIN}" ]]; then
    chmod +x "${RUSTUP_INIT_BIN}"
    if [[ -x "${RUSTUP_INIT_BIN}" ]]; then
      return
    fi
  fi

  local tmp_dir tmp_bin
  tmp_dir="$(mktemp -d)"
  tmp_bin="${tmp_dir}/rustup-init"
  curl --fail --location --output "${tmp_bin}" "${RUSTUP_INIT_URL}"
  install -m 0755 "${tmp_bin}" "${RUSTUP_INIT_BIN}"
  rm -rf "${tmp_dir}"
}

ensure_rust_toolchain() {
  if ! command -v rustup >/dev/null 2>&1; then
    ensure_rustup_installer
    RUSTUP_INIT_SKIP_PATH_CHECK=yes "${RUSTUP_INIT_BIN}" -y --profile "${RUSTUP_PROFILE}"
  fi
  if [[ -f "${HOME}/.cargo/env" ]]; then
    # shellcheck disable=SC1091
    source "${HOME}/.cargo/env"
  fi
  export PATH="${HOME}/.cargo/bin:${PATH}"
  if command -v rustup >/dev/null 2>&1; then
    rustup set profile "${RUSTUP_PROFILE}"
    rustup toolchain install stable --profile "${RUSTUP_PROFILE}"
    rustup default stable
  fi
  require_modern_cargo
  cargo --version
  rustc --version
}

prepare_python_env() {
  "${PYTHON_BIN}" -m venv --copies "${BUILD_VENV}"
  "${BUILD_VENV}/bin/pip" install --upgrade pip wheel setuptools
}

build_wheels() {
  "${BUILD_VENV}/bin/pip" wheel --wheel-dir "${OUTPUT_DIR}" "${ROOT_DIR}/backend"
}

report_key_wheels() {
  local name
  for name in pydantic_core orjson jiter kylin_ops_agent_backend; do
    if find "${OUTPUT_DIR}" -maxdepth 1 -type f -name "${name}-*.whl" | grep -q .; then
      echo "=== WHEEL OK: ${name} ==="
    fi
  done
}

write_manifest() {
  "${PYTHON_BIN}" - <<'PY' > "${OUTPUT_DIR}/manifest.json"
from __future__ import annotations

import json
import os
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

output_dir = Path(os.environ["OUTPUT_DIR"])
manifest = {
    "created_at": datetime.now(timezone.utc).isoformat(),
    "arch": platform.machine(),
    "python": sys.version.split()[0],
    "wheel_count": len(list(output_dir.glob("*.whl"))),
    "wheels": sorted(path.name for path in output_dir.glob("*.whl")),
}
print(json.dumps(manifest, ensure_ascii=False, indent=2))
PY
}

print_context() {
  echo "HOSTNAME=$(hostname)"
  echo "PWD=$(pwd)"
  echo "USER=$(id -un)"
  echo "PYTHON_BIN=${PYTHON_BIN}"
  echo "PYTHON_VERSION=$("${PYTHON_BIN}" --version 2>&1)"
  echo "CARGO_PATH=$(command -v cargo || true)"
  echo "RUSTC_PATH=$(command -v rustc || true)"
}

ensure_execution_user

reset_output_dir
reset_build_venv
ensure_writable_log_dir

{
  echo "== wheelhouse bootstrap start =="
  echo "OUTPUT_DIR=${OUTPUT_DIR}"
  echo "BUILD_VENV=${BUILD_VENV}"
  echo "LOG_FILE=${LOG_FILE}"
  echo "RUSTUP_INIT_BIN=${RUSTUP_INIT_BIN}"
  echo "RUSTUP_PROFILE=${RUSTUP_PROFILE}"
  print_context
  install_system_packages
  ensure_rust_toolchain
  print_context
  prepare_python_env
  build_wheels
  report_key_wheels
  export OUTPUT_DIR
  write_manifest
  echo "== wheelhouse bootstrap done =="
} 2>&1 | tee "${LOG_FILE}"

echo "Wheelhouse ready: ${OUTPUT_DIR}"
echo "Build log: ${LOG_FILE}"
