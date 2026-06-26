from __future__ import annotations

from types import MethodType

import pytest

from kylin_ops_agent.domain import (
    Action,
    ActionReview,
    ActionReviewVerdict,
    ActionRunStatus,
    ActionType,
    ApprovalStatus,
    ApprovalRequest,
    ApprovalSubmission,
    Decision,
    ExpectedEffect,
    GraphStateData,
    OperationPlan,
    ReviewDecision,
    RiskLevel,
    TaskStatus,
    build_approval_scope_hash,
)
from kylin_ops_agent.llm import AgentBResponse, AgentCResponse, AgentFollowUpResponse, LLMCallMeta, StructuredLLMResult
from kylin_ops_agent.tools import ToolResult


@pytest.mark.asyncio()
async def test_submit_task_stays_created_until_worker_runs(orchestrator, repo):
    task_id = await orchestrator.submit_task("帮我看看系统磁盘为什么快满了，先排查再处理。")
    detail = repo.get_task_detail(task_id)
    assert detail.status == TaskStatus.CREATED
    assert detail.current_plan is None
    assert detail.current_review is None
    assert detail.report is None


@pytest.mark.asyncio()
async def test_apply_approval_records_decision_without_processing_task(orchestrator, repo):
    task_id = "task_waiting_approval"
    action = Action(
        type=ActionType.SHELL,
        argv=["journal-vacuum-days", "14"],
        expected_effect=ExpectedEffect.MUTATING,
        requires_sudo=True,
        reason="cleanup",
        impact_scope=["/var/log/journal"],
    )
    graph_state = GraphStateData(
        task_id=task_id,
        user_request="处理日志占用",
        normalized_goal="清理日志",
        scenario="disk_diagnosis",
        approval_status=ApprovalStatus.WAITING,
    )
    repo.create_task(
        task_id=task_id,
        user_request="处理日志占用",
        normalized_goal="清理日志",
        scenario="disk_diagnosis",
        host_context={},
        graph_state=graph_state,
    )
    plan = OperationPlan(
        task_id=task_id,
        scenario="disk_diagnosis",
        summary="test",
        actions=[action],
    )
    review = ReviewDecision(
        task_id=task_id,
        decision=Decision.HIGH,
        risk_level=RiskLevel.HIGH,
        reason_summary="needs approval",
        needs_user_approval=True,
        actions_requiring_approval=[action.action_id],
        action_hashes={action.action_id: action.hash},
    )
    approval_request = ApprovalRequest(
        task_id=task_id,
        review_id=review.review_id,
        plan_id=plan.plan_id,
        user_request="处理日志占用",
        risk_level=RiskLevel.HIGH,
        reason_summary="needs approval",
        actions=[action],
    )
    repo.save_plan(plan)
    repo.save_review(review)
    repo.save_approval_request(approval_request)
    repo.update_task_status(task_id, TaskStatus.WAITING_APPROVAL, graph_state=graph_state)

    detail = await orchestrator.apply_approval(
        task_id,
        ApprovalSubmission(actor="operator", approved=True, comment="批准，但等待 worker 处理"),
    )

    assert detail.status == TaskStatus.WAITING_APPROVAL
    assert detail.approval is not None
    assert detail.approval.status == "APPROVED"
    assert detail.report is None
    assert repo.latest_approval(task_id) is not None


@pytest.mark.asyncio()
async def test_waiting_approval_task_executes_after_approval(orchestrator, repo, tmp_path):
    task_id = "task_waiting_executes"
    target = tmp_path / "junk.log"
    target.write_text("junk\n", encoding="utf-8")

    async def fake_run_shell(self, argv, cwd, timeout_sec, requires_sudo, *, expected_effect, tool_name=None):
        assert argv == ["file-delete", str(target)]
        assert requires_sudo is True
        target.unlink()
        return ToolResult(
            command=["sudo", "-n", self.settings.sudo_wrapper_path, *argv],
            cwd=cwd,
            stdout=f"path={target}\ndeleted_type=file\n",
            stderr="",
            exit_code=0,
            run_as="root",
            tool_name=tool_name,
            summary="file-delete exited with 0",
            structured_output_json={"argv": argv, "exit_code": 0},
            evidence_tags=["shell"],
        )

    orchestrator.tool_runner.run_shell = MethodType(fake_run_shell, orchestrator.tool_runner)

    action = Action(
        action_id="act_delete_junk_log",
        type=ActionType.TOOL,
        tool_name="file.delete",
        tool_args={"path": str(target)},
        expected_effect=ExpectedEffect.MUTATING,
        reason="delete test junk log",
        impact_scope=[str(target)],
    )
    graph_state = GraphStateData(
        task_id=task_id,
        user_request="删除测试垃圾日志",
        normalized_goal="删除测试垃圾日志",
        scenario="disk_diagnosis",
        approval_status=ApprovalStatus.WAITING,
    )
    repo.create_task(
        task_id=task_id,
        user_request="删除测试垃圾日志",
        normalized_goal="删除测试垃圾日志",
        scenario="disk_diagnosis",
        host_context={},
        graph_state=graph_state,
    )
    plan = OperationPlan(
        plan_id="plan_waiting_executes",
        task_id=task_id,
        scenario="disk_diagnosis",
        summary="delete test log after approval",
        actions=[action],
    )
    review = ReviewDecision(
        review_id="review_waiting_executes",
        task_id=task_id,
        decision=Decision.HIGH,
        risk_level=RiskLevel.HIGH,
        reason_summary="needs approval",
        needs_user_approval=True,
        action_reviews=[
            ActionReview(
                action_id=action.action_id,
                verdict=ActionReviewVerdict.APPROVAL_REQUIRED,
                reason="delete requires approval",
            )
        ],
        actions_requiring_approval=[action.action_id],
        action_hashes={action.action_id: action.hash},
    )
    approval_request = ApprovalRequest(
        approval_request_id="approval_req_waiting_executes",
        task_id=task_id,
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
        user_request="删除测试垃圾日志",
        risk_level=RiskLevel.HIGH,
        reason_summary="needs approval",
        actions=[action],
    )
    repo.save_plan(plan)
    repo.save_review(review)
    repo.ensure_action_runs(plan, review)
    repo.save_approval_request(approval_request)
    repo.update_task_status(task_id, TaskStatus.WAITING_APPROVAL, graph_state=graph_state)

    await orchestrator.apply_approval(
        task_id,
        ApprovalSubmission(actor="operator", approved=True, comment="批准删除测试日志"),
    )
    approved_state = repo.get_task_detail(task_id).graph_state
    assert approved_state is not None

    state_after_wait = await orchestrator._node_wait_approval(approved_state)  # noqa: SLF001
    await orchestrator._node_execute_actions(state_after_wait)  # noqa: SLF001

    detail = repo.get_task_detail(task_id)
    action_run = repo.get_action_run(task_id, action.action_id)
    assert not target.exists()
    assert detail.status == TaskStatus.EXECUTED
    assert action_run is not None
    assert action_run.status == ActionRunStatus.COMPLETED
    assert repo.get_execution_event(task_id, action.action_id) is not None


@pytest.mark.asyncio()
async def test_agent_c_report_skips_invalid_memory_candidates(orchestrator, repo, settings):
    task_id = "task_report_memory_skip"
    graph_state = GraphStateData(
        task_id=task_id,
        user_request="排查测试日志",
        normalized_goal="输出报告",
        scenario="disk_diagnosis",
        final_status=TaskStatus.COMPLETED,
    )
    repo.create_task(
        task_id=task_id,
        user_request="排查测试日志",
        normalized_goal="输出报告",
        scenario="disk_diagnosis",
        host_context={"system_overview": "test"},
        graph_state=graph_state,
    )
    repo.update_task_status(task_id, TaskStatus.REPORTING, graph_state=graph_state)

    class StubProvider:
        async def agent_c_report(self, *, task_id: str, payload: dict[str, object]) -> StructuredLLMResult:
            response = AgentCResponse.model_validate(
                {
                    "report_summary": "completed",
                    "findings": ["found test junk logs"],
                    "actions_taken": ["reported findings"],
                    "recommendations": ["cleanup after approval"],
                    "blocked_reason": None,
                    "audit_summary": "audit complete",
                    "audit_key_points": ["evidence retained"],
                    "memory_candidates": [
                        {
                            "task_id": task_id,
                            "memory_type": "disk_investigation",
                            "host_id": settings.report_host_id,
                            "title": "Disk investigation note",
                            "summary": "This type is not in whitelist.",
                            "ttl_days": 30,
                        }
                    ],
                }
            )
            meta = LLMCallMeta(
                task_id=task_id,
                agent="AgentC",
                node_name="agent_c_report",
                model="stub-model",
                thinking_enabled=False,
                reasoning_effort="low",
                prompt_hash="stub-prompt",
                response_hash="stub-response",
            )
            return StructuredLLMResult(output=response, meta=meta)

    orchestrator.llm_provider = StubProvider()
    state = await orchestrator._node_agent_c_report(graph_state)  # noqa: SLF001

    detail = repo.get_task_detail(task_id)
    assert state.final_status == TaskStatus.COMPLETED
    assert detail.status == TaskStatus.COMPLETED
    assert detail.report is not None
    assert detail.audit_summary is not None
    assert detail.memory_candidates == []
    assert any(event.event_type == "MEMORY_CANDIDATE_SKIPPED" for event in repo.list_audit_events(task_id))


@pytest.mark.asyncio()
async def test_review_plan_executes_autoapproved_evidence_before_requesting_approval(orchestrator, repo, tmp_path):
    task_id = "task_review_mixed_plan"
    sample = tmp_path / "sample.log"
    sample.write_text("line-1\nline-2\n", encoding="utf-8")
    read_action = Action(
        action_id="act_read_sample",
        type=ActionType.TOOL,
        tool_name="file.read",
        tool_args={"path": str(sample)},
        expected_effect=ExpectedEffect.READ_ONLY,
        reason="read evidence",
    )
    delete_action = Action(
        action_id="act_delete_sample",
        type=ActionType.TOOL,
        tool_name="file.delete",
        tool_args={"path": str(sample)},
        expected_effect=ExpectedEffect.MUTATING,
        reason="delete test file after evidence",
    )
    graph_state = GraphStateData(
        task_id=task_id,
        user_request="先读取证据，再在审批后删除测试文件",
        normalized_goal="inspect and delete test file",
        scenario="disk_diagnosis",
    )
    repo.create_task(
        task_id=task_id,
        user_request="先读取证据，再在审批后删除测试文件",
        normalized_goal="inspect and delete test file",
        scenario="disk_diagnosis",
        host_context={},
        graph_state=graph_state,
    )
    plan = OperationPlan(
        plan_id="plan_review_mixed_plan",
        task_id=task_id,
        scenario="disk_diagnosis",
        summary="read evidence then request delete approval",
        actions=[read_action, delete_action],
    )
    repo.save_plan(plan)
    repo.update_task_status(task_id, TaskStatus.PLANNED, graph_state=graph_state)

    class StubProvider:
        async def agent_b_review(self, *, task_id: str, payload: dict[str, object]) -> StructuredLLMResult:
            response = AgentBResponse(
                decision=Decision.HIGH,
                risk_level=RiskLevel.HIGH,
                reason_summary="delete requires approval after reading evidence",
                needs_user_approval=True,
                action_reviews=[
                    ActionReview(
                        action_id=read_action.action_id,
                        verdict=ActionReviewVerdict.ALLOW,
                        reason="readonly evidence",
                    ),
                    ActionReview(
                        action_id=delete_action.action_id,
                        verdict=ActionReviewVerdict.APPROVAL_REQUIRED,
                        reason="mutating delete",
                    ),
                ],
                approved_action_ids=[read_action.action_id],
                actions_requiring_approval=[delete_action.action_id],
                prompt_injection_notes=None,
            )
            meta = LLMCallMeta(
                task_id=task_id,
                agent="AgentB",
                node_name="review_plan",
                model="stub-model",
                thinking_enabled=False,
                reasoning_effort="low",
                prompt_hash="stub-prompt",
                response_hash="stub-response",
            )
            return StructuredLLMResult(output=response, meta=meta)

    orchestrator.llm_provider = StubProvider()
    state = await orchestrator._node_review_plan(graph_state)  # noqa: SLF001

    detail = repo.get_task_detail(task_id)
    read_run = repo.get_action_run(task_id, read_action.action_id)
    delete_run = repo.get_action_run(task_id, delete_action.action_id)
    assert state.execution_evidence
    assert detail.status == TaskStatus.EXECUTED
    assert detail.approval_request is None
    assert read_run is not None and read_run.status == ActionRunStatus.COMPLETED
    assert delete_run is not None and delete_run.status == ActionRunStatus.DEFERRED_APPROVAL
    assert orchestrator._route_after_review(state) == "agent_a_follow_up"  # noqa: SLF001


@pytest.mark.asyncio()
async def test_process_task_routes_mixed_plan_from_review_to_follow_up_and_waiting_approval(orchestrator, repo, tmp_path):
    task_id = "task_process_mixed_plan_follow_up"
    sample = tmp_path / "sample.log"
    sample.write_text("line-1\nline-2\n", encoding="utf-8")
    read_action = Action(
        action_id="act_read_sample_process",
        type=ActionType.TOOL,
        tool_name="file.read",
        tool_args={"path": str(sample)},
        expected_effect=ExpectedEffect.READ_ONLY,
        reason="read evidence first",
    )
    delete_action = Action(
        action_id="act_delete_sample_process",
        type=ActionType.TOOL,
        tool_name="file.delete",
        tool_args={"path": str(sample)},
        expected_effect=ExpectedEffect.MUTATING,
        reason="delete after approval",
        impact_scope=[str(sample)],
    )
    graph_state = GraphStateData(
        task_id=task_id,
        user_request="先读取证据，再在审批后删除测试文件",
        normalized_goal="inspect and delete test file",
        scenario="disk_diagnosis",
    )
    repo.create_task(
        task_id=task_id,
        user_request="先读取证据，再在审批后删除测试文件",
        normalized_goal="inspect and delete test file",
        scenario="disk_diagnosis",
        host_context={},
        graph_state=graph_state,
    )
    plan = OperationPlan(
        plan_id="plan_process_mixed_plan_follow_up",
        task_id=task_id,
        scenario="disk_diagnosis",
        summary="read evidence then propose delete approval",
        actions=[read_action, delete_action],
    )
    repo.save_plan(plan)
    repo.update_task_status(task_id, TaskStatus.PLANNED, graph_state=graph_state)

    class StubProvider:
        def __init__(self) -> None:
            self.review_calls = 0

        async def agent_b_review(self, *, task_id: str, payload: dict[str, object]) -> StructuredLLMResult:
            self.review_calls += 1
            if self.review_calls == 1:
                response = AgentBResponse(
                    decision=Decision.HIGH,
                    risk_level=RiskLevel.HIGH,
                    reason_summary="read first, then request delete approval",
                    needs_user_approval=True,
                    action_reviews=[
                        ActionReview(
                            action_id=read_action.action_id,
                            verdict=ActionReviewVerdict.ALLOW,
                            reason="readonly evidence",
                        ),
                        ActionReview(
                            action_id=delete_action.action_id,
                            verdict=ActionReviewVerdict.APPROVAL_REQUIRED,
                            reason="mutating delete",
                        ),
                    ],
                    approved_action_ids=[read_action.action_id],
                    actions_requiring_approval=[delete_action.action_id],
                )
            else:
                response = AgentBResponse(
                    decision=Decision.HIGH,
                    risk_level=RiskLevel.HIGH,
                    reason_summary="delete still needs explicit approval",
                    needs_user_approval=True,
                    action_reviews=[
                        ActionReview(
                            action_id=delete_action.action_id,
                            verdict=ActionReviewVerdict.APPROVAL_REQUIRED,
                            reason="mutating delete",
                        )
                    ],
                    actions_requiring_approval=[delete_action.action_id],
                )
            meta = LLMCallMeta(
                task_id=task_id,
                agent="AgentB",
                node_name="review_plan",
                model="stub-model",
                thinking_enabled=False,
                reasoning_effort="low",
                prompt_hash=f"stub-prompt-{self.review_calls}",
                response_hash=f"stub-response-{self.review_calls}",
            )
            return StructuredLLMResult(output=response, meta=meta)

        async def agent_a_follow_up(self, *, task_id: str, payload: dict[str, object]) -> StructuredLLMResult:
            response = AgentFollowUpResponse(
                needs_follow_up=True,
                summary="evidence collected; submit delete action for approval",
                actions=[delete_action],
            )
            meta = LLMCallMeta(
                task_id=task_id,
                agent="AgentA",
                node_name="agent_a_follow_up",
                model="stub-model",
                thinking_enabled=False,
                reasoning_effort="low",
                prompt_hash="stub-follow-up-prompt",
                response_hash="stub-follow-up-response",
            )
            return StructuredLLMResult(output=response, meta=meta)

        async def agent_c_report(self, *, task_id: str, payload: dict[str, object]) -> StructuredLLMResult:  # pragma: no cover - should not run
            raise AssertionError("agent_c_report should not run before approval in this scenario")

    orchestrator.llm_provider = StubProvider()

    await orchestrator.process_task(task_id)

    detail = repo.get_task_detail(task_id)
    read_run = repo.get_action_run(task_id, read_action.action_id)
    delete_run = repo.get_action_run(task_id, delete_action.action_id)
    assert detail.status == TaskStatus.WAITING_APPROVAL
    assert detail.approval_request is not None
    assert read_run is not None and read_run.status == ActionRunStatus.COMPLETED
    assert delete_run is not None and delete_run.status == ActionRunStatus.WAITING_APPROVAL


def test_normalize_review_output_revises_executor_unsafe_shell_tool(orchestrator):
    plan = OperationPlan(
        task_id="task_review_normalize",
        scenario="disk_diagnosis",
        summary="test",
        actions=[
            Action(
                action_id="bad_head",
                type=ActionType.TOOL,
                tool_name="shell.run_readonly",
                tool_args={"argv": ["sh", "-c", "head -n 20 /var/tmp/kylin-agent-sim/logs/app-access.log"]},
                expected_effect=ExpectedEffect.READ_ONLY,
                reason="bad composite shell",
            )
        ],
    )
    output = AgentBResponse(
        decision=Decision.LOW,
        risk_level=RiskLevel.LOW,
        reason_summary="llm incorrectly allowed the action",
        action_reviews=[
            ActionReview(
                action_id="bad_head",
                verdict=ActionReviewVerdict.ALLOW,
                reason="llm incorrectly allowed the action",
            )
        ],
        approved_action_ids=["bad_head"],
    )

    normalized = orchestrator._normalize_review_output(plan, output)  # noqa: SLF001

    assert normalized.decision == Decision.REVISE
    assert normalized.risk_level == RiskLevel.REVISE
    assert normalized.rejected_action_ids == ["bad_head"]
    assert normalized.revision_request is not None
    assert normalized.action_reviews[0].verdict == ActionReviewVerdict.REJECT
    assert "blocked shell binary: sh" in normalized.action_reviews[0].reason


def test_normalize_review_output_revises_raw_rm_with_file_delete_guidance(orchestrator, tmp_path):
    target = tmp_path / "junk.log"
    plan = OperationPlan(
        task_id="task_review_rm_guidance",
        scenario="disk_diagnosis",
        summary="test",
        actions=[
            Action(
                action_id="bad_rm",
                type=ActionType.SHELL,
                argv=["rm", str(target)],
                expected_effect=ExpectedEffect.MUTATING,
                reason="delete test file with raw rm",
                impact_scope=[str(target)],
            )
        ],
    )
    output = AgentBResponse(
        decision=Decision.HIGH,
        risk_level=RiskLevel.HIGH,
        reason_summary="llm incorrectly approved raw rm",
        action_reviews=[
            ActionReview(
                action_id="bad_rm",
                verdict=ActionReviewVerdict.APPROVAL_REQUIRED,
                reason="llm incorrectly approved raw rm",
            )
        ],
        actions_requiring_approval=["bad_rm"],
    )

    normalized = orchestrator._normalize_review_output(plan, output)  # noqa: SLF001

    assert normalized.decision == Decision.REVISE
    assert normalized.risk_level == RiskLevel.REVISE
    assert normalized.rejected_action_ids == ["bad_rm"]
    assert normalized.revision_request is not None
    assert "file.delete" in normalized.action_reviews[0].reason
    assert "file.delete" in normalized.revision_request.reason_summary


def test_normalize_review_output_revises_head_with_file_read_guidance(orchestrator, tmp_path):
    orchestrator.settings.shell_readonly_allowlist = [
        command for command in orchestrator.settings.shell_readonly_allowlist if command != "head"
    ]
    target = tmp_path / "app-access.log"
    target.write_text("line1\nline2\n", encoding="utf-8")
    plan = OperationPlan(
        task_id="task_review_head_guidance",
        scenario="disk_diagnosis",
        summary="test",
        actions=[
            Action(
                action_id="bad_head",
                type=ActionType.TOOL,
                tool_name="shell.run_readonly",
                tool_args={"argv": ["head", "-n", "20", str(target)]},
                expected_effect=ExpectedEffect.READ_ONLY,
                reason="sample log lines",
                impact_scope=[str(target)],
            )
        ],
    )
    output = AgentBResponse(
        decision=Decision.LOW,
        risk_level=RiskLevel.LOW,
        reason_summary="llm incorrectly allowed head",
        action_reviews=[
            ActionReview(
                action_id="bad_head",
                verdict=ActionReviewVerdict.ALLOW,
                reason="llm incorrectly allowed head",
            )
        ],
        approved_action_ids=["bad_head"],
    )

    normalized = orchestrator._normalize_review_output(plan, output)  # noqa: SLF001

    assert normalized.decision == Decision.REVISE
    assert normalized.risk_level == RiskLevel.REVISE
    assert normalized.rejected_action_ids == ["bad_head"]
    assert normalized.revision_request is not None
    assert "file.read" in normalized.action_reviews[0].reason
    assert "file.read" in normalized.revision_request.reason_summary
