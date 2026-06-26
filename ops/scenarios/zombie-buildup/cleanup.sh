#!/usr/bin/env bash
set -euo pipefail

TARGET_DIR="${TARGET_DIR:-/var/tmp/kylin-agent-sim/zombie-buildup}"
PIDS_FILE="${TARGET_DIR}/parent_pids.txt"

if [[ -f "${PIDS_FILE}" ]]; then
  while IFS= read -r pid; do
    [[ -n "${pid}" ]] || continue
    kill "${pid}" 2>/dev/null || true
  done < "${PIDS_FILE}"
fi

rm -rf -- "${TARGET_DIR}"
echo "Scenario cleaned: ${TARGET_DIR}"

