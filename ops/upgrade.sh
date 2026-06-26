#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VERSION="${1:-$(date +%Y%m%d%H%M%S)}"

exec "${ROOT_DIR}/ops/install.sh" "${VERSION}"
