#!/usr/bin/env bash
set -euo pipefail

TARGET_DIR="${TARGET_DIR:-/var/tmp/kylin-agent-sim/config-drift}"
rm -rf -- "${TARGET_DIR}"
echo "Scenario cleaned: ${TARGET_DIR}"

