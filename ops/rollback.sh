#!/usr/bin/env bash
set -euo pipefail

APP_ROOT="/opt/kylin-ops-agent"
CURRENT_LINK="${APP_ROOT}/current"

if [[ "${EUID}" -ne 0 ]]; then
  echo "rollback.sh must run as root" >&2
  exit 1
fi

TARGET_VERSION="${1:-}"
if [[ -z "${TARGET_VERSION}" ]]; then
  TARGET_VERSION="$(ls -1 "${APP_ROOT}/releases" | sort | tail -n 2 | head -n 1)"
fi

if [[ -z "${TARGET_VERSION}" || ! -d "${APP_ROOT}/releases/${TARGET_VERSION}" ]]; then
  echo "Target release not found: ${TARGET_VERSION}" >&2
  exit 1
fi

ln -sfn "${APP_ROOT}/releases/${TARGET_VERSION}" "${CURRENT_LINK}"
install -m 0644 "${CURRENT_LINK}/ops/systemd/kylin-ops-agent-api.service" /etc/systemd/system/kylin-ops-agent-api.service
install -m 0644 "${CURRENT_LINK}/ops/systemd/kylin-ops-agent-worker.service" /etc/systemd/system/kylin-ops-agent-worker.service
systemctl daemon-reload
systemctl restart kylin-ops-agent-api.service kylin-ops-agent-worker.service
echo "Rolled back to ${TARGET_VERSION}"
