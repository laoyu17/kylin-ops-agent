# MCP LoongArch Handshake Evidence

## Scope

- Host: `win000k10091`
- Architecture: `loongarch64`
- Deployment: `/opt/kylin-ops-agent/current -> /opt/kylin-ops-agent/releases/20260622140000`
- MCP entrypoint: `/opt/kylin-ops-agent/venv/bin/kylin-ops-agent-mcp`
- Client: Python MCP SDK from the deployed virtualenv, version `1.12.4`
- Runtime user: `kylin-agent`, launched through `runuser --preserve-environment`

## Protocol Evidence

The remote MCP stdio client completed:

1. `initialize`
2. `list_tools`
3. `call_tool("kylin.get_arch", {})`

Key results are captured in `mcp-handshake.json`.

## Validation Result

- `initialize` returned protocol version `2025-06-18`.
- `serverInfo.name` is `kylin-ops-agent`.
- `serverInfo.version` is the application version `0.1.0`.
- `list_tools` returned 19 tools.
- Mutating or approval-only tools were not exposed through MCP:
  - `file.delete`: absent
  - `file.backup`: absent
  - `shell.run_reviewed`: absent
- `call_tool("kylin.get_arch")` returned `loongarch64` with `exit_code: 0`.

## Boundary

This evidence proves the deployed LoongArch host can speak MCP over stdio with a real MCP client and exposes only the read-only tool set. Mutating actions remain outside MCP and must continue through Agent B review, user approval, and the deterministic executor lane.
