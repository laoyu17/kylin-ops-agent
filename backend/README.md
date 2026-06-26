# Kylin Ops Agent Backend

Run locally:

```bash
python3 -m venv --copies /tmp/kylin-ops-agent-venv
/tmp/kylin-ops-agent-venv/bin/pip install --upgrade pip
/tmp/kylin-ops-agent-venv/bin/pip install -e './backend[dev]'
export KYLIN_AGENT_API_AUTH_TOKEN='set-a-real-token'
export KYLIN_AGENT_DEEPSEEK_API_KEY='set-a-real-key'
export KYLIN_AGENT_SUDO_WRAPPER_PATH="$PWD/../ops/bin/kylin-agent-sudo-wrapper"
export KYLIN_AGENT_SUDO_WRAPPER_ALLOWLIST_PATH="$PWD/../ops/sudo-wrapper-allowlist.toml"
/tmp/kylin-ops-agent-venv/bin/python -m uvicorn kylin_ops_agent.main:create_app --factory --host 127.0.0.1 --port 8000
```

Run the readonly MCP server over stdio:

```bash
/tmp/kylin-ops-agent-venv/bin/kylin-ops-agent-mcp
```

The backend no longer provides fixture or in-process demo lanes. Startup fails fast if the API token, DeepSeek key, sudo wrapper, allowlist, or RAG source documents are missing.

MCP scope in this repository is intentionally readonly. Mutating actions remain behind Agent B review, user approval, and the deterministic executor lane.

On LoongArch, prefer prebuilding a wheelhouse with `ops/build-wheelhouse-loongarch.sh` and installing from `wheelhouse/loongarch64-py311/` instead of relying on live source builds during deployment.
