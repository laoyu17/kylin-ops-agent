from __future__ import annotations

from pathlib import Path
from types import MethodType

import pytest

from kylin_ops_agent.domain import Action, ActionType, ExpectedEffect
from kylin_ops_agent.tools import ToolResult


@pytest.mark.asyncio()
async def test_tool_runner_rejects_effect_mismatch(tool_runner):
    action = Action(
        type=ActionType.TOOL,
        tool_name="service.status",
        tool_args={"name": "sshd"},
        expected_effect=ExpectedEffect.MUTATING,
        requires_sudo=True,
        reason="bad contract",
    )
    with pytest.raises(PermissionError):
        await tool_runner.execute_action(action)


@pytest.mark.asyncio()
async def test_tool_runner_rejects_shell_run_reviewed_without_sudo(tool_runner):
    action = Action(
        type=ActionType.TOOL,
        tool_name="shell.run_reviewed",
        tool_args={"argv": ["journal-vacuum-days", "14"], "requires_sudo": False},
        expected_effect=ExpectedEffect.MUTATING,
        requires_sudo=True,
        reason="bad contract",
    )
    with pytest.raises(PermissionError):
        await tool_runner.execute_action(action)


@pytest.mark.asyncio()
async def test_service_status_treats_failed_unit_as_readonly_evidence(tool_runner):
    async def fake_run_shell(self, argv, cwd, timeout_sec, requires_sudo, *, expected_effect, tool_name=None):
        assert argv == ["systemctl-status", "kylin-agent-demo-flap.service"]
        assert requires_sudo is True
        assert tool_name == "service.status"
        return ToolResult(
            command=["sudo", "-n", self.settings.sudo_wrapper_path, *argv],
            cwd=cwd,
            stdout="Active: failed (Result: exit-code)\n",
            stderr="",
            exit_code=3,
            run_as="root",
            tool_name=tool_name,
            summary="systemctl-status exited with 3",
            structured_output_json={"argv": argv, "exit_code": 3},
            evidence_tags=["shell"],
        )

    tool_runner.run_shell = MethodType(fake_run_shell, tool_runner)

    result = await tool_runner.execute_tool("service.status", {"name": "kylin-agent-demo-flap.service"})

    assert result.exit_code == 0
    assert result.structured_output_json is not None
    assert result.structured_output_json["systemctl_exit_code"] == 3
    assert "Active: failed" in result.structured_output_json["status_excerpt"]


def test_service_restart_contract_is_mutating_and_not_readonly(tool_runner):
    spec = tool_runner.get_tool_spec("service.restart")

    assert spec.effect == ExpectedEffect.MUTATING
    assert spec.privileged is True
    assert spec.args_model.model_json_schema()["properties"]["service"]["type"] == "string"
    assert "service.restart" not in {contract["name"] for contract in tool_runner.list_readonly_tool_contracts()}


def test_preflight_action_allows_service_restart_with_sudo(tool_runner):
    action = Action(
        type=ActionType.TOOL,
        tool_name="service.restart",
        tool_args={"service": "kylin-agent-demo-flap.service"},
        expected_effect=ExpectedEffect.MUTATING,
        requires_sudo=True,
        reason="restart demo service after approval",
    )

    error = tool_runner.preflight_action(action)

    assert error is None


@pytest.mark.asyncio()
async def test_service_restart_uses_wrapper_mutating_lane(tool_runner):
    async def fake_run_shell(self, argv, cwd, timeout_sec, requires_sudo, *, expected_effect, tool_name=None):
        assert argv == ["systemctl-restart", "kylin-agent-demo-flap.service"]
        assert cwd == "/"
        assert timeout_sec == 30
        assert requires_sudo is True
        assert expected_effect == ExpectedEffect.MUTATING
        assert tool_name == "service.restart"
        return ToolResult(
            command=["sudo", "-n", self.settings.sudo_wrapper_path, *argv],
            cwd=cwd,
            stdout="",
            stderr="",
            exit_code=0,
            run_as="root",
            tool_name=tool_name,
            summary="systemctl-restart exited with 0",
            structured_output_json={"argv": argv, "exit_code": 0},
            evidence_tags=["shell"],
        )

    tool_runner.run_shell = MethodType(fake_run_shell, tool_runner)

    result = await tool_runner.execute_tool("service.restart", {"service": "kylin-agent-demo-flap.service"})

    assert result.exit_code == 0
    assert result.structured_output_json is not None
    assert result.structured_output_json["service"] == "kylin-agent-demo-flap.service"
    assert result.file_change_summary == "Restarted service kylin-agent-demo-flap.service."


@pytest.mark.asyncio()
async def test_recent_journal_treats_permission_denied_as_unavailable_evidence(tool_runner):
    async def fake_run_shell(self, argv, cwd, timeout_sec, requires_sudo, *, expected_effect, tool_name=None):
        assert argv == ["journalctl", "-n", "80", "--no-pager"]
        assert requires_sudo is False
        assert tool_name == "os.get_recent_journal"
        return ToolResult(
            command=argv,
            cwd=cwd,
            stdout="",
            stderr="No journal files were opened due to insufficient permissions.\n",
            exit_code=1,
            run_as="kylin-agent",
            tool_name=tool_name,
            summary="journalctl exited with 1",
            structured_output_json={"argv": argv, "exit_code": 1},
            evidence_tags=["shell"],
        )

    tool_runner.run_shell = MethodType(fake_run_shell, tool_runner)

    result = await tool_runner.execute_tool("os.get_recent_journal", {"lines": 80})

    assert result.exit_code == 0
    assert result.structured_output_json is not None
    assert result.structured_output_json["journal_note"] == "recent journal unavailable: insufficient permissions"
    assert "unavailable" in result.summary


@pytest.mark.asyncio()
async def test_file_delete_removes_directory_under_allowed_root(tool_runner, tmp_path: Path):
    target = tmp_path / "logs"
    target.mkdir()
    (target / "app.log").write_text("junk log\n", encoding="utf-8")

    async def fake_run_shell(self, argv, cwd, timeout_sec, requires_sudo, *, expected_effect, tool_name=None):
        assert argv == ["file-delete", str(target)]
        assert requires_sudo is True
        assert tool_name == "file.delete"
        for child in target.iterdir():
            child.unlink()
        target.rmdir()
        return ToolResult(
            command=["sudo", "-n", self.settings.sudo_wrapper_path, *argv],
            cwd=cwd,
            stdout=f"path={target}\ndeleted_type=directory\n",
            stderr="",
            exit_code=0,
            run_as="root",
            tool_name=tool_name,
            summary="file-delete exited with 0",
            structured_output_json={"argv": argv, "exit_code": 0},
            evidence_tags=["shell"],
        )

    tool_runner.run_shell = MethodType(fake_run_shell, tool_runner)

    result = await tool_runner.execute_tool("file.delete", {"path": str(target)})

    assert result.exit_code == 0
    assert "Deleted directory" in result.summary
    assert not target.exists()


@pytest.mark.asyncio()
async def test_file_stat_reads_metadata_without_sudo(tool_runner, tmp_path: Path):
    target = tmp_path / "sample.log"
    target.write_text("line-1\nline-2\n", encoding="utf-8")

    result = await tool_runner.execute_tool("file.stat", {"path": str(target)})

    assert result.exit_code == 0
    assert result.structured_output_json is not None
    assert result.structured_output_json["path"] == str(target)
    assert result.structured_output_json["size_bytes"] == target.stat().st_size
    assert result.command == ["file.stat", str(target)]


def test_preflight_action_allows_file_stat_without_sudo(tool_runner, tmp_path: Path):
    target = tmp_path / "sample.log"
    target.write_text("line-1\n", encoding="utf-8")
    action = Action(
        type=ActionType.TOOL,
        tool_name="file.stat",
        tool_args={"path": str(target)},
        expected_effect=ExpectedEffect.READ_ONLY,
        requires_sudo=False,
        reason="inspect file metadata",
    )

    error = tool_runner.preflight_action(action)

    assert error is None


@pytest.mark.asyncio()
async def test_file_read_rejects_path_outside_allowed_roots(tool_runner):
    outside_path = Path(__file__).resolve()

    with pytest.raises(PermissionError):
        await tool_runner.execute_tool("file.read", {"path": str(outside_path)})


@pytest.mark.asyncio()
async def test_shell_run_readonly_allows_head(tool_runner, tmp_path: Path):
    sample = tmp_path / "sample.log"
    sample.write_text("line-1\nline-2\n", encoding="utf-8")

    result = await tool_runner.run_shell(
        ["head", "-n", "1", str(sample)],
        "/",
        30,
        False,
        expected_effect=ExpectedEffect.READ_ONLY,
        tool_name="shell.run_readonly",
    )

    assert result.exit_code == 0
    assert result.stdout.strip() == "line-1"


@pytest.mark.asyncio()
async def test_shell_run_readonly_allows_absolute_head_path(tool_runner, tmp_path: Path):
    sample = tmp_path / "sample.log"
    sample.write_text("line-1\nline-2\n", encoding="utf-8")

    result = await tool_runner.run_shell(
        ["/usr/bin/head", "-n", "1", str(sample)],
        "/",
        30,
        False,
        expected_effect=ExpectedEffect.READ_ONLY,
        tool_name="shell.run_readonly",
    )

    assert result.exit_code == 0
    assert result.stdout.strip() == "line-1"


def test_preflight_action_rejects_shell_interpreter_wrapped_tool(tool_runner):
    action = Action(
        type=ActionType.TOOL,
        tool_name="shell.run_readonly",
        tool_args={"argv": ["sh", "-c", "head -n 20 /tmp/sample.log"]},
        expected_effect=ExpectedEffect.READ_ONLY,
        reason="bad composite shell",
    )

    error = tool_runner.preflight_action(action)

    assert error == "blocked shell binary: sh"


def test_preflight_action_allows_lsof_directory_scan(tool_runner, tmp_path: Path):
    logs_dir = tmp_path / "logs"
    logs_dir.mkdir()
    action = Action(
        type=ActionType.TOOL,
        tool_name="shell.run_readonly",
        tool_args={"argv": ["lsof", "+D", str(logs_dir)]},
        expected_effect=ExpectedEffect.READ_ONLY,
        reason="check whether log files are still open before cleanup",
    )

    error = tool_runner.preflight_action(action)

    assert error is None


def test_preflight_action_rejects_missing_file_read_path(tool_runner, tmp_path: Path):
    action = Action(
        type=ActionType.TOOL,
        tool_name="file.read",
        tool_args={"path": str(tmp_path / "missing.log")},
        expected_effect=ExpectedEffect.READ_ONLY,
        reason="read a file that does not exist",
    )

    error = tool_runner.preflight_action(action)

    assert error == f"path not found: {tmp_path / 'missing.log'}"


@pytest.mark.asyncio()
async def test_file_read_truncates_large_file_without_loading_full_content(tool_runner, tmp_path: Path):
    target = tmp_path / "huge.log"
    target.write_text("A" * 5000 + "TAIL", encoding="utf-8")

    result = await tool_runner.execute_tool("file.read", {"path": str(target)})

    assert result.exit_code == 0
    assert result.structured_output_json is not None
    assert result.structured_output_json["path"] == str(target)
    assert result.structured_output_json["truncated"] is True
    assert result.structured_output_json["bytes_read"] == tool_runner.settings.artifact_size_limit
    assert len(result.stdout) == tool_runner.settings.artifact_size_limit
    assert "TAIL" not in result.stdout


@pytest.mark.asyncio()
async def test_find_large_files_returns_top_n(tool_runner, tmp_path: Path):
    base = tmp_path / "logs"
    base.mkdir()
    (base / "small.log").write_text("x" * 10, encoding="utf-8")
    (base / "medium.log").write_text("x" * 100, encoding="utf-8")
    (base / "large.log").write_text("x" * 1000, encoding="utf-8")

    result = await tool_runner.execute_tool("os.find_large_files", {"path": str(base), "limit": 2})

    assert result.exit_code == 0
    assert result.structured_output_json is not None
    rows = result.structured_output_json
    assert len(rows) == 2
    assert rows[0]["path"].endswith("large.log")
    assert rows[1]["path"].endswith("medium.log")


@pytest.mark.asyncio()
async def test_get_disk_usage_degrades_when_journalctl_needs_permissions(tool_runner):
    async def fake_run_shell(self, argv, cwd, timeout_sec, requires_sudo, *, expected_effect, tool_name=None):
        if argv[:2] == ["df", "-h"]:
            return ToolResult(
                command=argv,
                cwd=cwd,
                stdout="Filesystem  Size  Used Avail Use% Mounted on\n/dev/root  10G  2G  8G  20% /\n",
                stderr="",
                exit_code=0,
                summary="df ok",
            )
        return ToolResult(
            command=argv,
            cwd=cwd,
            stdout="",
            stderr=(
                "Hint: You are currently not seeing messages from other users and the system.\n"
                "No journal files were opened due to insufficient permissions."
            ),
            exit_code=1,
            summary="journalctl denied",
        )

    tool_runner.run_shell = MethodType(fake_run_shell, tool_runner)

    result = await tool_runner.execute_tool("os.get_disk_usage", {})

    assert result.exit_code == 0
    assert "journal disk usage unavailable" in result.summary
    assert "Filesystem" in result.stdout
    assert result.structured_output_json is not None
    assert result.structured_output_json["journal_note"] == "journal disk usage unavailable: insufficient permissions"
    assert "insufficient permissions" in result.stdout


@pytest.mark.asyncio()
async def test_disk_usage_routes_journal_through_sudo_wrapper(tool_runner):
    calls = []

    async def fake_run_shell(self, argv, cwd, timeout_sec, requires_sudo, *, expected_effect, tool_name=None):
        calls.append((tuple(argv), requires_sudo))
        if argv[0] == "journal-disk-usage":
            assert argv == ["journal-disk-usage"]
            assert requires_sudo is True
            assert expected_effect == ExpectedEffect.READ_ONLY
            assert tool_name == "os.get_disk_usage"
            return ToolResult(
                command=["sudo", "-n", self.settings.sudo_wrapper_path, *argv],
                cwd=cwd,
                stdout="Archived and active journals take up 112.0M in the file system.\n",
                stderr="",
                exit_code=0,
                run_as="root",
                tool_name=tool_name,
                summary="journal-disk-usage exited with 0",
                structured_output_json={"argv": argv, "exit_code": 0},
                evidence_tags=["shell"],
            )
        assert argv == ["df", "-h"]
        assert requires_sudo is False
        return ToolResult(
            command=argv,
            cwd=cwd,
            stdout="Filesystem Size Used Avail Use% Mounted on\n/dev/root 40G 12G 26G 32% /\n",
            stderr="",
            exit_code=0,
            run_as="kylin-agent",
            tool_name=tool_name,
            summary="df exited with 0",
            structured_output_json={"argv": argv, "exit_code": 0},
            evidence_tags=["shell"],
        )

    tool_runner.run_shell = MethodType(fake_run_shell, tool_runner)

    result = await tool_runner.execute_tool("os.get_disk_usage", {})

    # journal disk usage is obtained through the privileged, audited wrapper lane
    assert (("journal-disk-usage",), True) in calls
    assert result.exit_code == 0
    assert result.structured_output_json is not None
    assert result.structured_output_json["journal_note"] is None
    assert "112.0M" in result.structured_output_json["journal_disk_usage"]
    assert "unavailable" not in result.summary
