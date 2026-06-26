#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VERSION="${1:-$(date +%Y%m%d%H%M%S)}"
APP_USER="${APP_USER:-kylin-agent}"
APP_GROUP="${APP_GROUP:-${APP_USER}}"
APP_ROOT="/opt/kylin-ops-agent"
RELEASE_DIR="${APP_ROOT}/releases/${VERSION}"
CURRENT_LINK="${APP_ROOT}/current"
VENV_DIR="${APP_ROOT}/venv"
CONFIG_DIR="/etc/kylin-ops-agent"
DATA_DIR="/var/lib/kylin-ops-agent"
LOG_DIR="/var/log/kylin-ops-agent"
SYSTEMD_DIR="/etc/systemd/system"
SUDOERS_DIR="/etc/sudoers.d"
WRAPPER_PATH="/usr/local/bin/kylin-agent-sudo-wrapper"
API_SERVICE="kylin-ops-agent-api.service"
WORKER_SERVICE="kylin-ops-agent-worker.service"

detect_python_tag() {
  python3 - <<'PY'
import sys
print(f"py{sys.version_info.major}{sys.version_info.minor}")
PY
}

ARCH="$(uname -m)"
PYTHON_TAG="$(detect_python_tag)"
WHEELHOUSE_DIR="${ROOT_DIR}/wheelhouse/${ARCH}-${PYTHON_TAG}"
RELEASE_WHEELHOUSE_DIR="${RELEASE_DIR}/wheelhouse/${ARCH}-${PYTHON_TAG}"

require_root() {
  if [[ "${EUID}" -ne 0 ]]; then
    echo "install.sh must run as root" >&2
    exit 1
  fi
}

ensure_user() {
  if ! id -u "${APP_USER}" >/dev/null 2>&1; then
    useradd --system --create-home --shell /usr/sbin/nologin "${APP_USER}"
  fi
}

install_release() {
  mkdir -p "${APP_ROOT}/releases" "${CONFIG_DIR}" "${DATA_DIR}" "${LOG_DIR}" "${RELEASE_DIR}"
  rsync -a --delete \
    --exclude ".git" \
    --exclude ".venv" \
    --exclude "node_modules" \
    --exclude "dist" \
    "${ROOT_DIR}/backend" \
    "${ROOT_DIR}/frontend" \
    "${ROOT_DIR}/ops" \
    "${ROOT_DIR}/README.md" \
    "${ROOT_DIR}/比赛要求.md" \
    "${ROOT_DIR}/设计方案.md.txt" \
    "${ROOT_DIR}/DeepSeekAPI使用.md" \
    "${ROOT_DIR}/麒麟官方文档" \
    "${RELEASE_DIR}/"
  if [[ -d "${ROOT_DIR}/wheelhouse" ]]; then
    rsync -a --delete "${ROOT_DIR}/wheelhouse/" "${RELEASE_DIR}/wheelhouse/"
  fi
  if [[ -d "${ROOT_DIR}/frontend/dist" ]]; then
    mkdir -p "${RELEASE_DIR}/frontend/dist"
    rsync -a --delete "${ROOT_DIR}/frontend/dist/" "${RELEASE_DIR}/frontend/dist/"
  fi
  chown -R root:root "${RELEASE_DIR}"
}

install_backend_from_wheelhouse() {
  local wheelhouse_dir="$1"
  local app_wheel

  app_wheel="$(find "${wheelhouse_dir}" -maxdepth 1 -type f -name 'kylin_ops_agent_backend-*.whl' | sort | tail -n 1)"
  if [[ -z "${app_wheel}" ]]; then
    echo "wheelhouse is missing kylin_ops_agent_backend wheel: ${wheelhouse_dir}" >&2
    exit 1
  fi

  "${VENV_DIR}/bin/pip" install --upgrade pip
  "${VENV_DIR}/bin/pip" install --no-index --find-links "${wheelhouse_dir}" "${app_wheel}"
}

install_venv() {
  rm -rf "${VENV_DIR}"
  python3 -m venv --copies "${VENV_DIR}"
  if [[ -d "${RELEASE_WHEELHOUSE_DIR}" ]]; then
    echo "Installing from wheelhouse: ${RELEASE_WHEELHOUSE_DIR}"
    install_backend_from_wheelhouse "${RELEASE_WHEELHOUSE_DIR}"
  elif [[ "${ARCH}" == "loongarch64" ]]; then
    echo "LoongArch install requires a prebuilt wheelhouse at ${RELEASE_WHEELHOUSE_DIR}" >&2
    echo "Build it first with ops/build-wheelhouse-loongarch.sh and ship it with the release." >&2
    exit 1
  else
    "${VENV_DIR}/bin/pip" install --upgrade pip
    "${VENV_DIR}/bin/pip" install "${RELEASE_DIR}/backend"
  fi
  chown -R root:root "${VENV_DIR}"
}

stop_services() {
  systemctl stop "${API_SERVICE}" "${WORKER_SERVICE}" 2>/dev/null || true
}

load_env_file() {
  set -a
  # shellcheck disable=SC1090
  . "${CONFIG_DIR}/env"
  set +a
}

validate_runtime_env_file() {
  load_env_file

  local missing=()
  if [[ -z "${KYLIN_AGENT_API_AUTH_TOKEN:-}" || "${KYLIN_AGENT_API_AUTH_TOKEN}" == "change-me" || "${KYLIN_AGENT_API_AUTH_TOKEN}" == "dev-token-change-me" ]]; then
    missing+=("KYLIN_AGENT_API_AUTH_TOKEN")
  fi
  if [[ -z "${KYLIN_AGENT_DEEPSEEK_API_KEY:-}" || "${KYLIN_AGENT_DEEPSEEK_API_KEY}" == "change-me" || "${KYLIN_AGENT_DEEPSEEK_API_KEY}" == "dev-token-change-me" ]]; then
    missing+=("KYLIN_AGENT_DEEPSEEK_API_KEY")
  fi

  if (( ${#missing[@]} > 0 )); then
    echo "Refusing to start services until /etc/kylin-ops-agent/env contains real values for: ${missing[*]}" >&2
    exit 1
  fi
}

install_runtime_files() {
  if [[ ! -f "${CONFIG_DIR}/config.toml" ]]; then
    install -m 0644 "${ROOT_DIR}/ops/config.example.toml" "${CONFIG_DIR}/config.toml"
  fi
  if [[ ! -f "${CONFIG_DIR}/env" ]]; then
    cat > "${CONFIG_DIR}/env" <<'EOF'
# Fill the required values before starting services.
KYLIN_AGENT_DATABASE_URL=sqlite:////var/lib/kylin-ops-agent/app.db
KYLIN_AGENT_API_AUTH_TOKEN=
KYLIN_AGENT_DEEPSEEK_API_KEY=
EOF
    chmod 0600 "${CONFIG_DIR}/env"
  fi
  install -m 0644 "${ROOT_DIR}/ops/sudo-wrapper-allowlist.toml" "${CONFIG_DIR}/sudo-wrapper-allowlist.toml"
  install -m 0755 "${ROOT_DIR}/ops/bin/kylin-agent-sudo-wrapper" "${WRAPPER_PATH}"
  chown root:root "${WRAPPER_PATH}"
  chmod 0755 "${WRAPPER_PATH}"
  install -m 0440 "${ROOT_DIR}/ops/sudoers.kylin-agent" "${SUDOERS_DIR}/kylin-agent"
}

install_systemd() {
  install -m 0644 "${ROOT_DIR}/ops/systemd/kylin-ops-agent-api.service" "${SYSTEMD_DIR}/kylin-ops-agent-api.service"
  install -m 0644 "${ROOT_DIR}/ops/systemd/kylin-ops-agent-worker.service" "${SYSTEMD_DIR}/kylin-ops-agent-worker.service"
  ln -sfn "${RELEASE_DIR}" "${CURRENT_LINK}"
  chown -R root:root "${APP_ROOT}" "${CONFIG_DIR}"
  chown -R "${APP_USER}:${APP_GROUP}" "${DATA_DIR}" "${LOG_DIR}"
  chown root:root "${SUDOERS_DIR}/kylin-agent"
  systemctl daemon-reload
  systemctl enable "${API_SERVICE}" "${WORKER_SERVICE}"
  systemctl restart "${API_SERVICE}" "${WORKER_SERVICE}"
}

require_root
ensure_user
install_release
stop_services
install_venv
install_runtime_files
validate_runtime_env_file
install_systemd
echo "Installed version ${VERSION} to ${RELEASE_DIR}"
