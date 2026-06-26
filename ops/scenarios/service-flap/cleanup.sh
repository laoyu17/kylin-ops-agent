#!/usr/bin/env bash
set -euo pipefail

TARGET_DIR="${TARGET_DIR:-/var/tmp/kylin-agent-sim/service-flap}"
SERVICE_NAME="${SERVICE_NAME:-kylin-agent-demo-flap.service}"
UNIT_PATH="/etc/systemd/system/${SERVICE_NAME}"

if [[ "${EUID}" -ne 0 ]]; then
  echo "cleanup.sh must run as root" >&2
  exit 1
fi

systemctl disable --now "${SERVICE_NAME}" >/dev/null 2>&1 || true
systemctl reset-failed "${SERVICE_NAME}" >/dev/null 2>&1 || true
rm -f "${UNIT_PATH}"
systemctl daemon-reload
rm -rf -- "${TARGET_DIR}"
echo "Scenario cleaned: ${TARGET_DIR}"
