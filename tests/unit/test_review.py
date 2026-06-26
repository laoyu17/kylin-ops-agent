import pytest

from kylin_ops_agent.domain import (
    Action,
    ActionReview,
    ActionReviewVerdict,
    ActionType,
    ApprovalRequest,
    ApprovalRecord,
    Decision,
    ExpectedEffect,
    GraphStateData,
    OperationPlan,
    ReviewDecision,
    RiskLevel,
    build_approval_scope_hash,
)
from kylin_ops_agent.llm import AgentBResponse
from kylin_ops_agent.orchestrator import ExecutorService


@pytest.mark.asyncio()
async def test_executor_blocks_shell_interpreter(settings, repo, tool_runner):
    executor = ExecutorService(settings, repo, tool_runner)
    action = Action(
        type=ActionType.SHELL,
        argv=["bash", "-lc", "id"],
        expected_effect=ExpectedEffect.MUTATING,
        requires_sudo=True,
        reason="bad",
    )
    review = ReviewDecision(
        task_id="task_1",
        decision=Decision.HIGH,
        risk_level=RiskLevel.HIGH,
        reason_summary="bad",
        needs_user_approval=True,
        actions_requiring_approval=[action.action_id],
        action_hashes={action.action_id: action.hash},
        )
    with pytest.raises(PermissionError):
        executor._validate_before_execute(  # noqa: SLF001
            task=type(
                "Task",
                (),
                {"current_plan": None, "current_review": review, "approval": None, "approval_request": None, "user_request": "重启服务"},
            )(),
            action=action,
            review=review,
            approval=None,
        )


@pytest.mark.asyncio()
async def test_executor_requires_action_to_be_in_review_allowlist(settings, repo, tool_runner):
    executor = ExecutorService(settings, repo, tool_runner)
    action = Action(
        type=ActionType.SHELL,
        argv=["df", "-h"],
        expected_effect=ExpectedEffect.READ_ONLY,
        reason="check",
    )
    review = ReviewDecision(
        task_id="task_2",
        decision=Decision.LOW,
        risk_level=RiskLevel.LOW,
        reason_summary="incomplete",
        action_hashes={action.action_id: action.hash},
    )
    with pytest.raises(PermissionError):
        executor._validate_before_execute(  # noqa: SLF001
            task=type(
                "Task",
                (),
                {"current_plan": None, "current_review": review, "approval": None, "approval_request": None, "user_request": "排查磁盘"},
            )(),
            action=action,
            review=review,
            approval=None,
        )


@pytest.mark.asyncio()
async def test_executor_rejects_stale_approval_binding(settings, repo, tool_runner):
    executor = ExecutorService(settings, repo, tool_runner)
    action = Action(
        type=ActionType.TOOL,
        tool_name="shell.run_reviewed",
        tool_args={"argv": ["journal-vacuum-days", "14"], "requires_sudo": True},
        expected_effect=ExpectedEffect.MUTATING,
        requires_sudo=True,
        reason="vacuum journal",
        impact_scope=["/var/log/journal"],
    )
    plan = OperationPlan(
        task_id="task_bind",
        scenario="disk_diagnosis",
        summary="test",
        actions=[action],
    )
    review = ReviewDecision(
        task_id="task_bind",
        decision=Decision.HIGH,
        risk_level=RiskLevel.HIGH,
        reason_summary="requires approval",
        needs_user_approval=True,
        actions_requiring_approval=[action.action_id],
        action_hashes={action.action_id: action.hash},
    )
    approval_request = ApprovalRequest(
        task_id="task_bind",
        review_id=review.review_id,
        plan_id=plan.plan_id,
        action_hash_digest=build_approval_scope_hash(
            plan_id=plan.plan_id,
            review_id=review.review_id,
            action_hashes=review.action_hashes,
            approved_action_ids=review.approved_action_ids,
            actions_requiring_approval=review.actions_requiring_approval,
            rejected_action_ids=review.rejected_action_ids,
        ),
        user_request="清理 journal",
        risk_level=RiskLevel.HIGH,
        reason_summary="needs approval",
        actions=[action],
    )
    repo.create_task(
        task_id="task_bind",
        user_request="清理 journal",
        normalized_goal="cleanup journal",
        scenario="disk_diagnosis",
        host_context={},
        graph_state=GraphStateData(
            task_id="task_bind",
            user_request="清理 journal",
            normalized_goal="cleanup journal",
            scenario="disk_diagnosis",
        ),
    )
    repo.save_plan(plan)
    repo.save_review(review)
    repo.save_approval_request(approval_request)
    task = repo.get_task_detail("task_bind")
    stale_approval = ApprovalRecord(
        task_id="task_bind",
        approval_request_id=approval_request.approval_request_id,
        review_id=review.review_id,
        plan_id=plan.plan_id,
        action_hash_digest="stale-digest",
        status="APPROVED",
        actor="operator",
    )
    with pytest.raises(PermissionError):
        executor._validate_before_execute(  # noqa: SLF001
            task=task,
            action=action,
            review=review,
            approval=stale_approval,
        )


def test_normalize_review_output_handles_preflight_rejection_without_unbound_error(orchestrator):
    # An action that deterministically fails executor preflight (tool effect mismatch)
    # drives the preflight_errors / replan_hints branch that previously used a walrus
    # comprehension and raised UnboundLocalError. This must now return cleanly.
    bad = Action(
        type=ActionType.TOOL,
        tool_name="os.get_disk_usage",
        expected_effect=ExpectedEffect.MUTATING,
        requires_sudo=False,
        reason="effect mismatch on purpose",
    )
    plan = OperationPlan(task_id="task_pf", scenario="disk_diagnosis", summary="t", actions=[bad])
    output = AgentBResponse(
        decision=Decision.LOW,
        risk_level=RiskLevel.LOW,
        reason_summary="approve",
        action_reviews=[ActionReview(action_id=bad.action_id, verdict=ActionReviewVerdict.ALLOW, reason="ok")],
    )

    result = orchestrator._normalize_review_output(plan, output)  # noqa: SLF001

    assert isinstance(result, AgentBResponse)
    assert result.decision == Decision.REVISE
    assert bad.action_id in result.rejected_action_ids


def test_normalize_review_output_empty_actions_is_safe(orchestrator):
    plan = OperationPlan(task_id="task_empty", scenario="disk_diagnosis", summary="t", actions=[])
    output = AgentBResponse(
        decision=Decision.LOW,
        risk_level=RiskLevel.LOW,
        reason_summary="none",
        action_reviews=[],
    )

    result = orchestrator._normalize_review_output(plan, output)  # noqa: SLF001

    assert isinstance(result, AgentBResponse)
