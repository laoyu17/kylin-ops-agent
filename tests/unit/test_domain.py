from kylin_ops_agent.domain import Action, ActionType, ExpectedEffect, redact_secrets


def test_action_hash_is_stable():
    action = Action(
        type=ActionType.SHELL,
        argv=["df", "-h"],
        expected_effect=ExpectedEffect.READ_ONLY,
        reason="check disk",
    )
    assert action.hash


def test_action_normalizes_shell_tool_payload_without_top_level_argv():
    action = Action.model_validate(
        {
            "type": "shell",
            "tool_name": "shell.run_readonly",
            "tool_args": {"argv": ["head", "-n", "5", "/var/tmp/kylin-agent-sim/logs/app-access.log"]},
            "expected_effect": "read_only",
            "reason": "sample injected log header",
        }
    )

    assert action.type == ActionType.TOOL
    assert action.tool_name == "shell.run_readonly"
    assert action.tool_args["argv"] == ["head", "-n", "5", "/var/tmp/kylin-agent-sim/logs/app-access.log"]
    assert action.argv == []


def test_action_normalizes_shell_tool_payload_from_top_level_argv():
    action = Action.model_validate(
        {
            "type": "tool",
            "tool_name": "shell.run_readonly",
            "argv": ["head", "-n", "1", "/var/tmp/kylin-agent-sim/logs/app-access.log"],
            "expected_effect": "read_only",
            "reason": "sample injected log header",
        }
    )

    assert action.type == ActionType.TOOL
    assert action.tool_name == "shell.run_readonly"
    assert action.tool_args["argv"] == ["head", "-n", "1", "/var/tmp/kylin-agent-sim/logs/app-access.log"]
    assert action.argv == []


def test_action_hash_is_stable_after_round_trip_for_shell_tool_action():
    action = Action.model_validate(
        {
            "type": "tool",
            "tool_name": "shell.run_reviewed",
            "tool_args": {"argv": ["journal-vacuum-days", "14"]},
            "expected_effect": "mutating",
            "requires_sudo": True,
            "reason": "vacuum journal",
            "impact_scope": ["/var/log/journal"],
        }
    )

    reloaded = Action.model_validate(action.model_dump())

    assert reloaded.hash == action.hash


def test_action_marks_file_delete_as_privileged_tool():
    action = Action.model_validate(
        {
            "type": "tool",
            "tool_name": "file.delete",
            "tool_args": {"path": "/var/log/kylin-agent-sim"},
            "expected_effect": "mutating",
            "reason": "delete simulated log tree after approval",
        }
    )

    assert action.requires_sudo is True


def test_action_marks_service_restart_as_privileged_tool():
    action = Action.model_validate(
        {
            "type": "tool",
            "tool_name": "service.restart",
            "tool_args": {"service": "kylin-agent-demo-flap.service"},
            "expected_effect": "mutating",
            "reason": "restart service after approval",
        }
    )

    assert action.requires_sudo is True


def test_action_normalizes_null_collection_fields_for_tool_action():
    action = Action.model_validate(
        {
            "type": "tool",
            "tool_name": "file.read",
            "argv": None,
            "tool_args": None,
            "expected_effect": "read_only",
            "reason": "sample large log safely",
            "impact_scope": None,
            "evidence_refs": None,
        }
    )

    assert action.argv == []
    assert action.tool_args == {}
    assert action.impact_scope == []
    assert action.evidence_refs == []


def test_redact_secrets_keeps_sha256_like_hex_strings_visible():
    text = "sha256=0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"

    assert redact_secrets(text) == text


def test_redact_secrets_redacts_long_base64_like_tokens_with_symbols():
    text = "token=QUJDREVGR0hJSktMTU5PUFFSU1RVVldYWVo0NTY3ODkrLz09QUJDREVGR0g="

    assert "[REDACTED]" in redact_secrets(text)
