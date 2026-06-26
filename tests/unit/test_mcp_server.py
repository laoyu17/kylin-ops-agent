from __future__ import annotations

from kylin_ops_agent.mcp_server import _application_version, build_mcp_server


def test_mcp_server_reports_application_version(settings, repo, tool_runner):
    server = build_mcp_server(settings=settings, repository=repo, tool_runner=tool_runner)

    assert server._mcp_server.version == _application_version()  # noqa: SLF001
