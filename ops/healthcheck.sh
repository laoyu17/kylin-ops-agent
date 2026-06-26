#!/usr/bin/env bash
set -euo pipefail

systemctl is-active --quiet kylin-ops-agent-api.service
systemctl is-active --quiet kylin-ops-agent-worker.service
test -x /usr/local/bin/kylin-agent-sudo-wrapper
test -f /etc/sudoers.d/kylin-agent
test -f /etc/kylin-ops-agent/config.toml
test -f /etc/kylin-ops-agent/env
test -f /etc/kylin-ops-agent/sudo-wrapper-allowlist.toml
set -a
# shellcheck disable=SC1091
. /etc/kylin-ops-agent/env
set +a
test -n "${KYLIN_AGENT_API_AUTH_TOKEN:-}"
test -n "${KYLIN_AGENT_DEEPSEEK_API_KEY:-}"
curl -fsS "http://127.0.0.1:8000/api/healthz"
curl -fsS -H "Authorization: Bearer ${KYLIN_AGENT_API_AUTH_TOKEN}" "http://127.0.0.1:8000/api/tools" >/dev/null
echo
echo "healthcheck ok"
