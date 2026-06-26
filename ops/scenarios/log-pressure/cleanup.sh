#!/usr/bin/env bash
set -euo pipefail

TARGET_DIR="${TARGET_DIR:-/var/tmp/kylin-agent-sim/logs}"
TARGET_PARENT="$(dirname "${TARGET_DIR}")"

if [[ "${TARGET_DIR}" != /var/tmp/kylin-agent-sim/logs && "${TARGET_DIR}" != /var/log/kylin-agent-sim ]]; then
  echo "Refusing to clean unexpected TARGET_DIR: ${TARGET_DIR}" >&2
  echo "Set TARGET_DIR to /var/tmp/kylin-agent-sim/logs or /var/log/kylin-agent-sim." >&2
  exit 2
fi

rm -rf -- "${TARGET_DIR}"
rm -f -- "${TARGET_PARENT}/scenario-manifest.json"
echo "Scenario cleaned: ${TARGET_DIR}"

