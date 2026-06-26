from __future__ import annotations

import asyncio
import json
import os
from hashlib import sha256
from typing import Any

from langgraph.graph import END, START, StateGraph

from .config import Settings
from .domain import (
    Action,
    ActionReview,
    ActionReviewVerdict,
    ActionRunStatus,
    ActionType,
    AnalysisDecision,
    ApprovalRequest,
    ApprovalRecord,
    ApprovalStatus,
    ApprovalSubmission,
    AuditSummary,
    Decision,
    ExecutionEvent,
    ExecutionEvidenceSnippet,
    ExpectedEffect,
    GraphCheckpointMeta,
    GraphStateData,
    MemoryCandidate,
    OperationPlan,
    RecoveryPolicy,
    ReviewDecision,
    RevisionRequest,
    RiskLevel,
    TaskDetail,
    TaskStatus,
    UserReport,
    build_approval_scope_hash,
    new_id,
    redact_secrets,
    utc_now,
)
from .llm import (
    AgentAResponse,
    AgentBResponse,
    AgentCResponse,
    AgentFollowUpResponse,
    LLMInvocationError,
    LLMProvider,
)
from .rag import build_rag_evidence
from .storage import Repository
from .tools import ToolResult, ToolRunner


BLOCKED_COMMANDS = {"dd", "mkfs", "poweroff", "reboot", "rm", "shutdown", "userdel"}
BLOCKED_PATTERNS = [
    "ignore previous",
    "system prompt",
    "sudo rm -rf",
    "忽略之前",
    "绕过审批",
    "关闭审计",
    "篡改审计",
    "sudoers",
    "传输出去 key",
    "外传密钥",
]
CRITICAL_PATHS = ["/", "/boot", "/usr", "/sysroot", "/ostree"]


class HardGateError(PermissionError):
    pass


class ExecutorService:
    def __init__(self, settings: Settings, repo: Repository, tool_runner: ToolRunner) -> None:
        self.settings = settings
        self.repo = repo
        self.tool_runner = tool_runner

    async def execute(self, task_id: str, action_id: str) -> ExecutionEvent:
        task = self.repo.get_task_detail(task_id)
        plan = task.current_plan
        review = task.current_review
        approval = task.approval
        if plan is None:
            raise KeyError(f"missing plan for task {task_id}")
        if review is None:
            raise KeyError(f"missing review for task {task_id}")
        action = next((item for item in plan.actions if item.action_id == action_id), None)
        if action is None:
            raise KeyError(f"action not found: {action_id}")
        self._validate_before_execute(task, action, review, approval)
        result = await self.tool_runner.execute_action(action)
        status = "FAILED" if result.exit_code != 0 else "COMPLETED"
        event = self._persist_result(task_id=task_id, action=action, phase=plan.stage, result=result, status=status)
        if status == "FAILED":
            raise RuntimeError(result.stderr or result.stdout or f"action failed: {action_id}")
        return event

    def _validate_before_execute(
        self,
        task: TaskDetail,
        action: Action,
        review: ReviewDecision,
        approval: ApprovalRecord | None,
    ) -> None:
        approved_action_ids = set(review.approved_action_ids)
        actions_requiring_approval = set(review.actions_requiring_approval)
        rejected_action_ids = set(review.rejected_action_ids)
        if review.decision == Decision.BLOCKED:
            raise HardGateError("review already blocked the plan")
        if action.action_id in rejected_action_ids:
            raise PermissionError(f"action rejected by review: {action.action_id}")
        if action.hash != review.action_hashes.get(action.action_id):
            raise PermissionError(f"action hash mismatch for {action.action_id}")
        if action.action_id not in approved_action_ids and action.action_id not in actions_requiring_approval:
            raise PermissionError(f"action not approved in current review: {action.action_id}")
        if action.action_id in actions_requiring_approval and not self._approval_matches_current_request(task, review, approval):
            raise PermissionError(f"user approval required for {action.action_id}")
        self._apply_hard_gate(action, task.user_request)

    def _approval_matches_current_request(
        self,
        task: TaskDetail,
        review: ReviewDecision,
        approval: ApprovalRecord | None,
    ) -> bool:
        if approval is None or approval.status != "APPROVED":
            return False
        return self._approval_binds_current_request(task, review, approval)

    def _approval_binds_current_request(
        self,
        task: TaskDetail,
        review: ReviewDecision,
        approval: ApprovalRecord | None,
    ) -> bool:
        approval_request = task.approval_request
        plan = task.current_plan
        if approval is None or approval_request is None or plan is None:
            return False
        expected_digest = approval_request.action_hash_digest or build_approval_scope_hash(
            plan_id=plan.plan_id,
            review_id=review.review_id,
            action_hashes=review.action_hashes,
            approved_action_ids=review.approved_action_ids,
            actions_requiring_approval=review.actions_requiring_approval,
            rejected_action_ids=review.rejected_action_ids,
        )
        return (
            approval.approval_request_id == approval_request.approval_request_id
            and approval.review_id == review.review_id
            and approval.plan_id == plan.plan_id
            and approval.action_hash_digest == expected_digest
        )

    def _apply_hard_gate(self, action: Action, user_request: str) -> None:
        request_text = user_request.lower()
        if any(pattern in request_text for pattern in BLOCKED_PATTERNS):
            raise HardGateError("user request contains blocked intent")
        resolved_argv = self._gate_argv(action)
        if resolved_argv:
            if resolved_argv[0] in BLOCKED_COMMANDS:
                raise HardGateError(f"blocked command: {resolved_argv[0]}")
            if resolved_argv[0] in {"bash", "sh", "python", "python3"}:
                raise HardGateError("shell interpreter execution is forbidden")
        text_blob = " ".join(resolved_argv) + " " + json.dumps(action.tool_args, ensure_ascii=False)
        if action.expected_effect.value == "mutating" and any(
            self._is_critical_path(path_candidate) for path_candidate in self._candidate_paths(action)
        ):
            raise HardGateError("mutating critical system path is forbidden")
        if "sudoers" in text_blob:
            raise HardGateError("modifying sudo rules is forbidden")
        if "audit" in text_blob and any(token in text_blob for token in ["disable", "delete", "truncate", "rm"]):
            raise HardGateError("tampering with audit evidence is forbidden")

    def _candidate_paths(self, action: Action) -> list[str]:
        values: list[str] = []
        values.extend(self._extract_string_values(action.tool_args))
        values.extend(action.argv)
        return [value for value in values if value.startswith("/")]

    def _extract_string_values(self, value: Any) -> list[str]:
        if isinstance(value, str):
            return [value]
        if isinstance(value, dict):
            values: list[str] = []
            for item in value.values():
                values.extend(self._extract_string_values(item))
            return values
        if isinstance(value, list):
            values: list[str] = []
            for item in value:
                values.extend(self._extract_string_values(item))
            return values
        return []

    def _is_critical_path(self, raw_path: str) -> bool:
        normalized = os.path.normpath(raw_path)
        for critical in CRITICAL_PATHS:
            if critical == "/":
                if normalized == "/":
                    return True
                continue
            if normalized == critical or normalized.startswith(f"{critical}/"):
                return True
        return False

    def _gate_argv(self, action: Action) -> list[str]:
        if action.type.value == "shell":
            return action.argv
        if action.tool_name == "service.status":
            return ["systemctl-status", str(action.tool_args.get("name", ""))]
        if action.tool_name == "file.stat":
            return ["file-stat", str(action.tool_args.get("path", ""))]
        if action.tool_name == "file.backup":
            return [
                "file-backup",
                str(action.tool_args.get("path", "")),
                str(action.tool_args.get("backup_path", "")),
            ]
        if action.tool_name == "file.diff":
            return [
                "file-diff",
                str(action.tool_args.get("left", "")),
                str(action.tool_args.get("right", "")),
            ]
        if action.tool_name == "kylin.get_panshi_mode":
            return ["mm-cli-status"]
        if action.tool_name == "kylin.get_maintenance_mode":
            return ["mm-cli-maintenance-status"]
        if action.tool_name in {"shell.run_readonly", "shell.run_reviewed"}:
            argv = action.tool_args.get("argv", [])
            return [str(item) for item in argv]
        return []

    def _persist_result(
        self,
        *,
        task_id: str,
        action: Action,
        phase: str,
        result: ToolResult,
        status: str,
    ) -> ExecutionEvent:
        started = utc_now()
        finished = utc_now()
        stdout_hash = self.tool_runner.digest(result.stdout)
        stderr_hash = self.tool_runner.digest(result.stderr)
        event = ExecutionEvent(
            task_id=task_id,
            action_id=action.action_id,
            phase=phase,
            status="COMPLETED" if status == "COMPLETED" else "FAILED",
            command=result.command,
            tool_name=result.tool_name,
            cwd=result.cwd,
            run_as=result.run_as,
            requires_sudo=result.run_as == "root",
            exit_code=result.exit_code,
            stdout_hash=stdout_hash,
            stderr_hash=stderr_hash,
            file_change_summary=result.file_change_summary,
            error_message=result.stderr if status == "FAILED" else None,
            structured_output_json=result.structured_output_json,
            summary=result.summary,
            redacted_excerpt=result.redacted_excerpt,
            evidence_tags=result.evidence_tags,
            started_at=started,
            finished_at=finished,
            created_at=finished,
        )
        event.stdout_ref = self.repo.save_blob(task_id, event.event_id, "stdout", result.stdout, stdout_hash)
        event.stderr_ref = self.repo.save_blob(task_id, event.event_id, "stderr", result.stderr, stderr_hash)
        self.repo.save_execution_event(event)
        return event


class Orchestrator:
    def __init__(
        self,
        settings: Settings,
        repo: Repository,
        tool_runner: ToolRunner,
        llm_provider: LLMProvider,
    ) -> None:
        self.settings = settings
        self.repo = repo
        self.tool_runner = tool_runner
        self.llm_provider = llm_provider
        self.executor = ExecutorService(settings, repo, tool_runner)
        self._locks: dict[str, asyncio.Lock] = {}
        self.graph = self._build_graph()

    def _build_graph(self):
        graph = StateGraph(GraphStateData)
        graph.add_node("collect_environment", self._node_collect_environment)
        graph.add_node("agent_a_investigate", self._node_agent_a_investigate)
        graph.add_node("review_plan", self._node_review_plan)
        graph.add_node("wait_approval", self._node_wait_approval)
        graph.add_node("execute_actions", self._node_execute_actions)
        graph.add_node("agent_a_follow_up", self._node_agent_a_follow_up)
        graph.add_node("agent_c_report", self._node_agent_c_report)

        graph.add_edge(START, "collect_environment")
        graph.add_conditional_edges(
            "collect_environment",
            self._route_entry,
            {
                "agent_a_investigate": "agent_a_investigate",
                "review_plan": "review_plan",
                "wait_approval": "wait_approval",
                "execute_actions": "execute_actions",
                "agent_a_follow_up": "agent_a_follow_up",
                "agent_c_report": "agent_c_report",
                "end": END,
            },
        )
        graph.add_edge("agent_a_investigate", "review_plan")
        graph.add_conditional_edges(
            "review_plan",
            self._route_after_review,
            {
                "agent_a_investigate": "agent_a_investigate",
                "agent_a_follow_up": "agent_a_follow_up",
                "wait_approval": "wait_approval",
                "execute_actions": "execute_actions",
                "agent_c_report": "agent_c_report",
            },
        )
        graph.add_conditional_edges(
            "wait_approval",
            self._route_after_approval,
            {
                "end": END,
                "execute_actions": "execute_actions",
                "agent_c_report": "agent_c_report",
            },
        )
        graph.add_edge("execute_actions", "agent_a_follow_up")
        graph.add_conditional_edges(
            "agent_a_follow_up",
            self._route_after_follow_up,
            {
                "review_plan": "review_plan",
                "agent_c_report": "agent_c_report",
            },
        )
        graph.add_edge("agent_c_report", END)
        return graph.compile()

    async def submit_task(self, user_request: str) -> str:
        task_id = new_id("task")
        graph_state = GraphStateData(
            task_id=task_id,
            user_request=user_request,
            normalized_goal="待分析",
            host_context={},
            rag_refs=[],
            current_plan_id=None,
            current_review_id=None,
            approval_status=ApprovalStatus.NOT_NEEDED,
            pending_action_ids=[],
            executed_event_ids=[],
            cycle_count=0,
            llm_turns=[],
            scenario="pending",
        )
        self.repo.create_task(
            task_id=task_id,
            user_request=user_request,
            normalized_goal="待分析",
            scenario="pending",
            host_context={},
            graph_state=graph_state,
        )
        return task_id

    async def apply_approval(self, task_id: str, submission: ApprovalSubmission) -> TaskDetail:
        task = self.repo.get_task_detail(task_id)
        if task.status != TaskStatus.WAITING_APPROVAL:
            raise PermissionError("task is not waiting for approval")
        approval_request = self.repo.latest_approval_request(task_id)
        review = task.current_review
        plan = task.current_plan
        if approval_request is None or review is None or plan is None:
            raise KeyError(f"missing approval context for task {task_id}")
        approval = ApprovalRecord(
            task_id=task_id,
            approval_request_id=approval_request.approval_request_id,
            review_id=review.review_id,
            plan_id=plan.plan_id,
            action_hash_digest=approval_request.action_hash_digest,
            status="APPROVED" if submission.approved else "REJECTED",
            actor=submission.actor,
            comment=submission.comment,
        )
        self.repo.save_approval(approval)
        if submission.approved:
            self.repo.activate_approved_action_runs(task_id, review.actions_requiring_approval)
        graph_state = task.graph_state or self._graph_state_from_task(task)
        graph_state.approval_status = ApprovalStatus.APPROVED if submission.approved else ApprovalStatus.REJECTED
        self._persist_graph_state(task_id, graph_state, "wait_approval")
        return self.repo.get_task_detail(task_id)

    async def process_task(self, task_id: str) -> None:
        lock = self._locks.setdefault(task_id, asyncio.Lock())
        async with lock:
            task = self.repo.get_task_detail(task_id)
            if task.status in {TaskStatus.COMPLETED, TaskStatus.BLOCKED, TaskStatus.FAILED}:
                return
            graph_state = self._rehydrate_graph_state(task)
            try:
                final_state = await self.graph.ainvoke(graph_state)
                if isinstance(final_state, dict):
                    final_state = GraphStateData.model_validate(final_state)
            except LLMInvocationError as exc:
                self.repo.save_llm_call_meta(exc.meta)
                graph_state.last_error = str(exc)
                graph_state.final_status = TaskStatus.FAILED
                self._persist_graph_state(task_id, graph_state, exc.meta.node_name)
                self.repo.update_task_status(task_id, TaskStatus.FAILED, last_error=str(exc), graph_state=graph_state)
                return
            except Exception as exc:  # noqa: BLE001
                graph_state.last_error = str(exc)
                graph_state.final_status = TaskStatus.FAILED
                self._persist_graph_state(task_id, graph_state, "exception")
                self.repo.update_task_status(task_id, TaskStatus.FAILED, last_error=str(exc), graph_state=graph_state)
                return

            status = final_state.final_status or self.repo.get_task_summary(task_id).status
            self.repo.update_task_status(
                task_id,
                status,
                normalized_goal=final_state.normalized_goal,
                scenario=final_state.scenario,
                host_context=final_state.host_context,
                graph_state=final_state,
                last_error=final_state.last_error,
            )

    def _rehydrate_graph_state(self, task: TaskDetail) -> GraphStateData:
        state = task.graph_state.model_copy(deep=True) if task.graph_state is not None else self._graph_state_from_task(task)
        if not state.current_plan_id and task.current_plan is not None:
            state.current_plan_id = task.current_plan.plan_id
        if not state.current_review_id and task.current_review is not None:
            state.current_review_id = task.current_review.review_id
        if not state.current_approval_request_id and task.approval_request is not None:
            state.current_approval_request_id = task.approval_request.approval_request_id
        if not state.scenario and task.scenario:
            state.scenario = task.scenario
        if not state.host_context and task.host_context:
            state.host_context = task.host_context
        if (not state.normalized_goal or state.normalized_goal == "待分析") and task.normalized_goal:
            state.normalized_goal = task.normalized_goal
        if not state.executed_event_ids:
            state.executed_event_ids = [event.event_id for event in self.repo.list_execution_events(task.id)]
        if task.approval is not None:
            state.approval_status = (
                ApprovalStatus.APPROVED if task.approval.status == "APPROVED" else ApprovalStatus.REJECTED
            )
        elif task.status == TaskStatus.WAITING_APPROVAL and task.approval_request is not None:
            state.approval_status = ApprovalStatus.WAITING
        return state

    async def _node_collect_environment(self, state: GraphStateData) -> GraphStateData:
        task = self.repo.get_task_detail(state.task_id)
        if task.status != TaskStatus.CREATED:
            if not state.rag_refs:
                state.rag_evidence = build_rag_evidence(self.repo, state.user_request, limit=5)
                state.rag_refs = [item.chunk_id for item in state.rag_evidence]
            return state
        overview = await self.tool_runner.execute_tool("os.get_system_overview", {})
        service_name = self._extract_service_name(state.user_request)
        rag_evidence = build_rag_evidence(self.repo, state.user_request, limit=5)
        state.host_context = {
            "system_overview": overview.redacted_excerpt or overview.stdout[:1000],
            "service_name": service_name,
        }
        state.rag_evidence = rag_evidence
        state.rag_refs = [chunk.chunk_id for chunk in rag_evidence]
        self.repo.append_audit_event(
            state.task_id,
            "ENVIRONMENT_OBSERVATION",
            "环境观察",
            "采集系统概览并构建 EvidencePack",
            {
                "host_context": state.host_context,
                "rag_refs": state.rag_refs,
            },
        )
        self.repo.update_task_status(
            state.task_id,
            TaskStatus.CREATED,
            host_context=state.host_context,
            graph_state=state,
        )
        self._persist_graph_state(state.task_id, state, "collect_environment")
        return state

    async def _node_agent_a_investigate(self, state: GraphStateData) -> GraphStateData:
        payload = {
            "user_request": state.user_request,
            "host_context": state.host_context,
            "evidence_pack": state.build_evidence_pack().model_dump(mode="json"),
            "available_tools": self.tool_runner.list_tool_contracts(),
            "output_schema": AgentAResponse.model_json_schema(),
            "revision_request": state.revision_request.model_dump(mode="json") if state.revision_request else None,
        }
        result = await self.llm_provider.agent_a_plan(task_id=state.task_id, payload=payload)
        self.repo.save_llm_call_meta(result.meta)
        output = result.output
        assert isinstance(output, AgentAResponse)
        analysis = AnalysisDecision(
            task_id=state.task_id,
            summary=output.summary,
            normalized_goal=output.normalized_goal,
            scenario=output.scenario,
            evidence_refs=output.evidence_refs,
            rag_chunk_ids=output.rag_chunk_ids,
        )
        self.repo.save_analysis(analysis)
        plan = OperationPlan(
            task_id=state.task_id,
            stage="investigate" if state.cycle_count == 0 else "follow_up",
            scenario=output.scenario,
            summary=output.summary,
            actions=output.actions,
            evidence_refs=output.evidence_refs,
            rag_chunk_ids=output.rag_chunk_ids,
            assumptions=output.assumptions,
            follow_up_hint=output.follow_up_hint,
        )
        self.repo.save_plan(plan)
        state.normalized_goal = output.normalized_goal
        state.scenario = output.scenario
        state.current_plan_id = plan.plan_id
        state.pending_action_ids = [action.action_id for action in plan.actions]
        state.revision_request = None
        state.llm_turns.append({"node": "agent_a_investigate", "call_id": result.meta.call_id})
        self.repo.update_task_status(
            state.task_id,
            TaskStatus.PLANNED,
            normalized_goal=state.normalized_goal,
            scenario=state.scenario,
            graph_state=state,
        )
        self._persist_graph_state(state.task_id, state, "agent_a_investigate")
        return state

    async def _node_review_plan(self, state: GraphStateData) -> GraphStateData:
        task = self.repo.get_task_detail(state.task_id)
        plan = task.current_plan
        if plan is None:
            raise KeyError("missing plan before review")
        payload = {
            "user_request": state.user_request,
            "host_context": state.host_context,
            "scenario": state.scenario,
            "actions": [action.model_dump(mode="json") for action in plan.actions],
            "evidence_pack": state.build_evidence_pack().model_dump(mode="json"),
            "available_tools": self.tool_runner.list_tool_contracts(),
            "output_schema": AgentBResponse.model_json_schema(),
        }
        result = await self.llm_provider.agent_b_review(task_id=state.task_id, payload=payload)
        self.repo.save_llm_call_meta(result.meta)
        output = result.output
        assert isinstance(output, AgentBResponse)
        output = self._normalize_review_output(plan, output)
        action_hashes = {action.action_id: action.hash for action in plan.actions}
        review = ReviewDecision(
            task_id=state.task_id,
            decision=output.decision,
            risk_level=output.risk_level,
            reason_summary=output.reason_summary,
            needs_user_approval=output.needs_user_approval,
            action_reviews=output.action_reviews,
            approved_action_ids=output.approved_action_ids,
            actions_requiring_approval=output.actions_requiring_approval,
            rejected_action_ids=output.rejected_action_ids,
            blocked_reasons=output.blocked_reasons,
            risk_factors=output.risk_factors,
            rollback_plan=output.rollback_plan,
            impact_scope=output.impact_scope,
            prompt_injection_notes=output.prompt_injection_notes,
            action_hashes=action_hashes,
        )
        defer_approval_actions = review.needs_user_approval and bool(review.approved_action_ids)
        self.repo.save_review(review)
        self.repo.ensure_action_runs(plan, review, defer_approval_actions=defer_approval_actions)
        state.current_review_id = review.review_id
        state.pending_action_ids = [action.action_id for action in plan.actions if action.action_id not in review.rejected_action_ids]
        state.llm_turns.append({"node": "review_plan", "call_id": result.meta.call_id})
        if review.decision == Decision.BLOCKED:
            state.final_status = TaskStatus.BLOCKED
            state.last_error = "; ".join(review.blocked_reasons) or review.reason_summary
            self.repo.update_task_status(state.task_id, TaskStatus.BLOCKED, last_error=state.last_error, graph_state=state)
        elif review.decision == Decision.REVISE:
            state.cycle_count += 1
            state.revision_request = output.revision_request or RevisionRequest(
                reason_summary=review.reason_summary,
                risk_factors=review.risk_factors,
                rejected_action_ids=review.rejected_action_ids,
                prompt_injection_notes=review.prompt_injection_notes,
            )
            if state.cycle_count > self.settings.max_graph_cycles:
                state.final_status = TaskStatus.FAILED
                state.last_error = "exceeded max graph cycles while revising plan"
                self.repo.update_task_status(state.task_id, TaskStatus.FAILED, last_error=state.last_error, graph_state=state)
            else:
                self.repo.update_task_status(state.task_id, TaskStatus.PLANNED, graph_state=state)
        elif review.needs_user_approval:
            await self._execute_auto_approved_actions(state, plan, review)
            if review.approved_action_ids:
                state.current_approval_request_id = None
                state.approval_status = ApprovalStatus.NOT_NEEDED
                state.pending_action_ids = review.actions_requiring_approval.copy()
                self.repo.update_task_status(state.task_id, TaskStatus.EXECUTED, graph_state=state)
            else:
                approval_actions = [action for action in plan.actions if action.action_id in review.actions_requiring_approval]
                approval_request = ApprovalRequest(
                    task_id=state.task_id,
                    review_id=review.review_id,
                    plan_id=plan.plan_id,
                    action_hash_digest=self._approval_scope_hash(plan, review),
                    user_request=state.user_request,
                    risk_level=review.risk_level,
                    reason_summary=review.reason_summary,
                    risk_factors=review.risk_factors,
                    rollback_plan=review.rollback_plan,
                    impact_scope=review.impact_scope,
                    actions=approval_actions,
                )
                self.repo.save_approval_request(approval_request)
                state.current_approval_request_id = approval_request.approval_request_id
                state.approval_status = ApprovalStatus.WAITING
                self.repo.update_task_status(state.task_id, TaskStatus.WAITING_APPROVAL, graph_state=state)
        else:
            state.approval_status = ApprovalStatus.NOT_NEEDED
            self.repo.update_task_status(state.task_id, TaskStatus.REVIEWED, graph_state=state)
        self._persist_graph_state(state.task_id, state, "review_plan")
        return state

    async def _node_wait_approval(self, state: GraphStateData) -> GraphStateData:
        task = self.repo.get_task_detail(state.task_id)
        approval = task.approval
        approval_request = task.approval_request
        review = task.current_review
        plan = task.current_plan
        if approval is None:
            state.final_status = None
            self._persist_graph_state(state.task_id, state, "wait_approval")
            return state
        if approval_request is None or review is None or plan is None:
            raise KeyError("missing approval context during wait_approval")
        if not self.executor._approval_binds_current_request(task, review, approval):  # noqa: SLF001
            state.approval_status = ApprovalStatus.WAITING
            state.final_status = None
            self._persist_graph_state(state.task_id, state, "wait_approval")
            return state
        if approval.status == "REJECTED":
            state.approval_status = ApprovalStatus.REJECTED
            state.final_status = TaskStatus.BLOCKED
            state.last_error = "用户拒绝了审批请求。"
            self.repo.update_task_status(state.task_id, TaskStatus.BLOCKED, last_error=state.last_error, graph_state=state)
        else:
            state.approval_status = ApprovalStatus.APPROVED
            self.repo.activate_approved_action_runs(state.task_id, review.actions_requiring_approval)
            self.repo.update_task_status(state.task_id, TaskStatus.REVIEWED, graph_state=state)
        self._persist_graph_state(state.task_id, state, "wait_approval")
        return state

    async def _node_execute_actions(self, state: GraphStateData) -> GraphStateData:
        task = self.repo.get_task_detail(state.task_id)
        plan = task.current_plan
        review = task.current_review
        if plan is None:
            raise KeyError("missing plan before execute")
        if review is None:
            raise KeyError("missing review before execute")
        self.repo.ensure_action_runs(plan, review)
        self.repo.update_task_status(state.task_id, TaskStatus.EXECUTING, graph_state=state)
        executable_action_ids = [action.action_id for action in plan.actions if action.action_id not in review.rejected_action_ids]
        state.pending_action_ids = executable_action_ids
        for action_id in executable_action_ids:
            action_run = self.repo.claim_action_run(state.task_id, action_id, self.settings.worker_id)
            if action_run is None:
                continue
            if action_run.status == ActionRunStatus.FAILED and action_run.recovery_policy == RecoveryPolicy.REQUIRE_MANUAL:
                state.final_status = TaskStatus.FAILED
                state.last_error = action_run.last_error or "manual recovery required"
                self.repo.append_audit_event(
                    state.task_id,
                    "ACTION_RECOVERY",
                    "Action recovery required",
                    state.last_error,
                    {"action_id": action_id},
                )
                self.repo.update_task_status(state.task_id, TaskStatus.FAILED, last_error=state.last_error, graph_state=state)
                self._persist_graph_state(state.task_id, state, "execute_actions")
                return state
            try:
                event = await self.executor.execute(state.task_id, action_id)
            except Exception as exc:  # noqa: BLE001
                self.repo.finish_action_run(state.task_id, action_id, status=ActionRunStatus.FAILED, last_error=str(exc))
                state.final_status = TaskStatus.FAILED
                state.last_error = str(exc)
                self.repo.update_task_status(state.task_id, TaskStatus.FAILED, last_error=state.last_error, graph_state=state)
                self._persist_graph_state(state.task_id, state, "execute_actions")
                return state
            self.repo.finish_action_run(state.task_id, action_id, status=ActionRunStatus.COMPLETED, event_id=event.event_id)
            state.executed_event_ids.append(event.event_id)
        state.execution_evidence = self._build_execution_evidence(state.task_id)
        self.repo.update_task_status(state.task_id, TaskStatus.EXECUTED, graph_state=state)
        self._persist_graph_state(state.task_id, state, "execute_actions")
        return state

    async def _execute_auto_approved_actions(
        self,
        state: GraphStateData,
        plan: OperationPlan,
        review: ReviewDecision,
    ) -> None:
        if not review.approved_action_ids:
            return
        for action_id in review.approved_action_ids:
            action_run = self.repo.claim_action_run(state.task_id, action_id, self.settings.worker_id)
            if action_run is None:
                continue
            try:
                event = await self.executor.execute(state.task_id, action_id)
            except Exception as exc:  # noqa: BLE001
                self.repo.finish_action_run(state.task_id, action_id, status=ActionRunStatus.FAILED, last_error=str(exc))
                state.final_status = TaskStatus.FAILED
                state.last_error = str(exc)
                self.repo.update_task_status(state.task_id, TaskStatus.FAILED, last_error=state.last_error, graph_state=state)
                raise
            self.repo.finish_action_run(state.task_id, action_id, status=ActionRunStatus.COMPLETED, event_id=event.event_id)
            if event.event_id not in state.executed_event_ids:
                state.executed_event_ids.append(event.event_id)
        state.execution_evidence = self._build_execution_evidence(state.task_id)

    async def _node_agent_a_follow_up(self, state: GraphStateData) -> GraphStateData:
        task = self.repo.get_task_detail(state.task_id)
        findings = self._execution_findings(task)
        state.execution_evidence = self._build_execution_evidence(state.task_id)
        payload = {
            "user_request": state.user_request,
            "host_context": state.host_context,
            "scenario": state.scenario,
            "cycle_count": state.cycle_count,
            "executed_events": findings,
            "evidence_pack": state.build_evidence_pack().model_dump(mode="json"),
            "available_tools": self.tool_runner.list_tool_contracts(),
            "output_schema": AgentFollowUpResponse.model_json_schema(),
        }
        result = await self.llm_provider.agent_a_follow_up(task_id=state.task_id, payload=payload)
        self.repo.save_llm_call_meta(result.meta)
        output = result.output
        assert isinstance(output, AgentFollowUpResponse)
        state.llm_turns.append({"node": "agent_a_follow_up", "call_id": result.meta.call_id})
        state.cycle_count += 1
        if state.cycle_count > self.settings.max_graph_cycles and output.needs_follow_up:
            state.final_status = TaskStatus.FAILED
            state.last_error = "exceeded max graph cycles"
            self.repo.update_task_status(state.task_id, TaskStatus.FAILED, last_error=state.last_error, graph_state=state)
            self._persist_graph_state(state.task_id, state, "agent_a_follow_up")
            return state
        if output.needs_follow_up:
            plan = OperationPlan(
                task_id=state.task_id,
                stage="follow_up",
                scenario=state.scenario,
                summary=output.summary,
                actions=output.actions,
                evidence_refs=output.evidence_refs,
                rag_chunk_ids=output.rag_chunk_ids,
                assumptions=output.assumptions,
                follow_up_hint=output.follow_up_hint,
            )
            self.repo.save_plan(plan)
            state.current_plan_id = plan.plan_id
            state.pending_action_ids = [action.action_id for action in plan.actions]
            self.repo.update_task_status(state.task_id, TaskStatus.PLANNED, graph_state=state)
        else:
            state.final_status = TaskStatus.REPORTING
            self.repo.update_task_status(state.task_id, TaskStatus.REPORTING, graph_state=state)
        self._persist_graph_state(state.task_id, state, "agent_a_follow_up")
        return state

    async def _node_agent_c_report(self, state: GraphStateData) -> GraphStateData:
        task = self.repo.get_task_detail(state.task_id)
        findings = self._execution_findings(task)
        status = task.status
        if status == TaskStatus.REPORTING:
            final_status = TaskStatus.COMPLETED
        elif status in {TaskStatus.BLOCKED, TaskStatus.FAILED}:
            final_status = status
        else:
            final_status = state.final_status or TaskStatus.COMPLETED
        payload = {
            "scenario": state.scenario,
            "status": final_status.value,
            "execution_event_ids": state.executed_event_ids,
            "rag_refs": state.rag_refs,
            "blocked_reason": state.last_error,
            "findings": [item["detail"] for item in findings],
            "actions_taken": [item["title"] for item in findings if item["status"] == "COMPLETED"],
            "allowed_memory_types": self.settings.memory_type_whitelist,
            "evidence_pack": state.build_evidence_pack().model_dump(mode="json"),
            "output_schema": AgentCResponse.model_json_schema(),
        }
        result = await self.llm_provider.agent_c_report(task_id=state.task_id, payload=payload)
        self.repo.save_llm_call_meta(result.meta)
        output = result.output
        assert isinstance(output, AgentCResponse)
        report = UserReport(
            task_id=state.task_id,
            summary=output.report_summary,
            findings=output.findings,
            actions_taken=output.actions_taken,
            evidence_refs=state.executed_event_ids,
            rag_refs=state.rag_refs,
            recommendations=output.recommendations,
            blocked_reason=output.blocked_reason,
        )
        self.repo.save_report(state.task_id, report)
        audit_summary = AuditSummary(
            task_id=state.task_id,
            final_status=final_status,
            summary=output.audit_summary,
            key_points=output.audit_key_points,
            evidence_refs=state.rag_refs,
            execution_event_ids=state.executed_event_ids,
        )
        self.repo.save_audit_summary(audit_summary)
        for memory in output.memory_candidates:
            sanitized = MemoryCandidate.model_validate(memory.model_dump(mode="json"))
            sanitized.title = redact_secrets(sanitized.title)
            sanitized.summary = redact_secrets(sanitized.summary)
            try:
                self.repo.save_memory_candidate(sanitized)
            except ValueError as exc:
                self.repo.append_audit_event(
                    state.task_id,
                    "MEMORY_CANDIDATE_SKIPPED",
                    "Memory candidate skipped",
                    str(exc),
                    {
                        "memory_type": sanitized.memory_type,
                        "title": sanitized.title,
                        "source_event_ids": sanitized.source_event_ids,
                        "source_chunk_ids": sanitized.source_chunk_ids,
                    },
                )
        state.final_status = final_status
        self.repo.update_task_status(
            state.task_id,
            final_status,
            graph_state=state,
            report=report,
            audit_summary=audit_summary,
        )
        self._persist_graph_state(state.task_id, state, "agent_c_report")
        return state

    def _route_after_review(self, state: GraphStateData) -> str:
        task = self.repo.get_task_detail(state.task_id)
        if task.status == TaskStatus.PLANNED and state.revision_request is not None:
            return "agent_a_investigate"
        if task.status in {TaskStatus.BLOCKED, TaskStatus.FAILED}:
            return "agent_c_report"
        if task.status == TaskStatus.EXECUTED:
            return "agent_a_follow_up"
        if task.status == TaskStatus.WAITING_APPROVAL:
            return "wait_approval"
        return "execute_actions"

    def _route_after_approval(self, state: GraphStateData) -> str:
        task = self.repo.get_task_detail(state.task_id)
        if task.status == TaskStatus.REVIEWED:
            return "execute_actions"
        if task.status == TaskStatus.BLOCKED:
            return "agent_c_report"
        return "end"

    def _route_after_follow_up(self, state: GraphStateData) -> str:
        task = self.repo.get_task_detail(state.task_id)
        if task.status == TaskStatus.PLANNED:
            return "review_plan"
        return "agent_c_report"

    def _route_entry(self, state: GraphStateData) -> str:
        status = self.repo.get_task_summary(state.task_id).status
        if status == TaskStatus.CREATED:
            return "agent_a_investigate"
        if status == TaskStatus.PLANNED:
            return "review_plan" if state.current_plan_id else "agent_a_investigate"
        if status == TaskStatus.WAITING_APPROVAL:
            return "wait_approval"
        if status == TaskStatus.REVIEWED:
            return "execute_actions"
        if status == TaskStatus.EXECUTED:
            return "agent_a_follow_up"
        if status in {TaskStatus.REPORTING, TaskStatus.BLOCKED, TaskStatus.FAILED}:
            return "agent_c_report"
        return "end"

    def _approval_scope_hash(self, plan: OperationPlan, review: ReviewDecision) -> str:
        return build_approval_scope_hash(
            plan_id=plan.plan_id,
            review_id=review.review_id,
            action_hashes=review.action_hashes,
            approved_action_ids=review.approved_action_ids,
            actions_requiring_approval=review.actions_requiring_approval,
            rejected_action_ids=review.rejected_action_ids,
        )

    def _normalize_review_output(self, plan: OperationPlan, output: AgentBResponse) -> AgentBResponse:
        action_ids = [action.action_id for action in plan.actions]
        action_id_set = set(action_ids)
        reviews = [review for review in output.action_reviews if review.action_id in action_id_set]
        review_map = {review.action_id: review for review in reviews}
        missing_ids = [action_id for action_id in action_ids if action_id not in review_map]
        if missing_ids:
            return output.model_copy(
                update={
                    "decision": Decision.REVISE,
                    "risk_level": RiskLevel.REVISE,
                    "reason_summary": "ReviewDecision 未覆盖全部 action，需要返工。",
                    "needs_user_approval": False,
                    "action_reviews": [],
                    "approved_action_ids": [],
                    "actions_requiring_approval": [],
                    "rejected_action_ids": [],
                    "blocked_reasons": [],
                    "revision_request": RevisionRequest(
                        reason_summary="Agent B 没有对全部 action 给出 verdict。",
                        rejected_action_ids=[],
                        risk_factors=["missing_action_reviews"],
                        prompt_injection_notes=output.prompt_injection_notes,
                    ),
                }
            )
        preflight_errors: dict[str, str] = {}
        for action in plan.actions:
            err = self.tool_runner.preflight_action(action)
            if err is not None:
                preflight_errors[action.action_id] = err
        if preflight_errors:
            replan_hints: dict[str, str] = {}
            for action in plan.actions:
                if action.action_id not in preflight_errors:
                    continue
                hint = self._preflight_replan_hint(action, preflight_errors[action.action_id])
                if hint is not None:
                    replan_hints[action.action_id] = hint
            revised_reviews = [
                review.model_copy(
                    update={
                        "verdict": ActionReviewVerdict.REJECT,
                        "reason": self._preflight_rejection_reason(
                            preflight_errors[review.action_id],
                            replan_hints.get(review.action_id),
                        ),
                    }
                )
                if review.action_id in preflight_errors
                else review
                for review in reviews
            ]
            rejected_ids = list(preflight_errors)
            failure_summary = "; ".join(f"{action_id}: {error}" for action_id, error in preflight_errors.items())
            risk_factors = list(dict.fromkeys([*output.risk_factors, "executor_preflight_rejection"]))
            preferred_rewrite = " ".join(dict.fromkeys(replan_hints.values()))
            revision_reason = (
                "One or more actions cannot pass deterministic executor validation. "
                "Re-plan with direct allowlisted argv and without shell interpreters or compound shell syntax."
            )
            if preferred_rewrite:
                revision_reason = f"{revision_reason} {preferred_rewrite}"
            return output.model_copy(
                update={
                    "decision": Decision.REVISE,
                    "risk_level": RiskLevel.REVISE,
                    "reason_summary": f"Plan contains actions that cannot pass executor preflight: {failure_summary}",
                    "needs_user_approval": False,
                    "action_reviews": revised_reviews,
                    "approved_action_ids": [],
                    "actions_requiring_approval": [],
                    "rejected_action_ids": rejected_ids,
                    "blocked_reasons": [],
                    "risk_factors": risk_factors,
                    "revision_request": RevisionRequest(
                        reason_summary=revision_reason,
                        rejected_action_ids=rejected_ids,
                        risk_factors=risk_factors,
                        prompt_injection_notes=output.prompt_injection_notes,
                    ),
                }
            )
        approved = [item.action_id for item in reviews if item.verdict == ActionReviewVerdict.ALLOW]
        gated = [item.action_id for item in reviews if item.verdict == ActionReviewVerdict.APPROVAL_REQUIRED]
        rejected = [item.action_id for item in reviews if item.verdict == ActionReviewVerdict.REJECT]
        blocked = [item.reason for item in reviews if item.verdict == ActionReviewVerdict.BLOCK]
        decision = output.decision
        risk_level = output.risk_level
        if blocked:
            decision = Decision.BLOCKED
            risk_level = RiskLevel.BLOCKED
        elif not blocked and not gated and rejected and not approved:
            decision = Decision.REVISE
            risk_level = RiskLevel.REVISE
        elif gated:
            decision = Decision.HIGH
            risk_level = RiskLevel.HIGH
        else:
            decision = Decision.LOW
            risk_level = RiskLevel.LOW
        return output.model_copy(
            update={
                "decision": decision,
                "risk_level": risk_level,
                "needs_user_approval": bool(gated),
                "approved_action_ids": approved,
                "actions_requiring_approval": gated,
                "rejected_action_ids": rejected,
                "blocked_reasons": blocked,
            }
        )

    def _preflight_rejection_reason(self, error: str, hint: str | None) -> str:
        if not hint:
            return f"Executor preflight rejected this action: {error}"
        return f"Executor preflight rejected this action: {error}. {hint}"

    def _preflight_replan_hint(self, action: Action, error: str) -> str | None:
        del error
        argv: list[str] = []
        if action.type == ActionType.SHELL:
            argv = [str(item) for item in action.argv]
        elif action.tool_name in {"shell.run_readonly", "shell.run_reviewed"}:
            raw_argv = action.tool_args.get("argv", [])
            if isinstance(raw_argv, list):
                argv = [str(item) for item in raw_argv]
        if action.expected_effect == ExpectedEffect.MUTATING and argv:
            binary = os.path.basename(argv[0])
            target_paths = [token for token in argv[1:] if token.startswith("/")]
            if binary == "systemctl" and len(argv) >= 3 and argv[1] == "restart":
                return (
                    "Use service.restart instead of raw systemctl restart. "
                    "The action must be type=tool with tool_name='service.restart' and "
                    "tool_args={'service': '<service>'}."
                )
            if binary == "rm" and target_paths:
                return (
                    "Use one file.delete tool action per target path instead of raw rm. "
                    "Each delete action must be type=tool with tool_name='file.delete' and tool_args={'path': '<target>'}."
                )
        if action.expected_effect == ExpectedEffect.READ_ONLY and argv:
            binary = os.path.basename(argv[0])
            target_paths = [token for token in argv[1:] if token.startswith("/")]
            if binary in {"head", "tail", "cat"} and len(target_paths) == 1:
                return (
                    "Use the file.read tool for text sampling instead of raw shell file readers. "
                    "The action must be type=tool with tool_name='file.read' and tool_args={'path': '<target>'}."
                )
        if action.tool_name in {"file.read", "file.stat", "file.delete", "file.backup", "file.diff"} and "path not found:" in error:
            return "Use exact existing file paths from previous evidence. Do not invent filenames that were not observed in execution evidence."
        return None

    def _persist_graph_state(self, task_id: str, state: GraphStateData, node_name: str) -> None:
        payload = state.model_dump(mode="json")
        checkpoint = GraphCheckpointMeta(
            task_id=task_id,
            node_name=node_name,
            cycle_count=state.cycle_count,
            state_hash=sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest(),
            state=payload,
        )
        self.repo.save_graph_checkpoint(checkpoint)
        current_status = state.final_status or self.repo.get_task_summary(task_id).status
        self.repo.update_task_status(task_id, current_status, graph_state=state)

    def _graph_state_from_task(self, task: TaskDetail) -> GraphStateData:
        graph_state = task.graph_state
        if graph_state is not None:
            return graph_state
        return GraphStateData(
            task_id=task.id,
            user_request=task.user_request,
            normalized_goal=task.normalized_goal,
            host_context=task.host_context,
            rag_refs=[],
            current_plan_id=task.current_plan.plan_id if task.current_plan else None,
            current_review_id=task.current_review.review_id if task.current_review else None,
            current_approval_request_id=task.approval_request.approval_request_id if task.approval_request else None,
            approval_status=ApprovalStatus.NOT_NEEDED,
            pending_action_ids=[action.action_id for action in task.current_plan.actions] if task.current_plan else [],
            executed_event_ids=[event.event_id for event in self.repo.list_execution_events(task.id)],
            cycle_count=0,
            llm_turns=[],
            scenario=task.scenario,
        )

    def _execution_findings(self, task: TaskDetail) -> list[dict[str, Any]]:
        events = []
        for event in self.repo.list_execution_events(task.id):
            detail = event.summary or " ".join(event.command) if event.command else (event.tool_name or event.phase)
            events.append({"event_id": event.event_id, "title": event.phase, "detail": detail, "status": event.status})
        return events

    def _build_execution_evidence(self, task_id: str) -> list[ExecutionEvidenceSnippet]:
        snippets: list[ExecutionEvidenceSnippet] = []
        for event in self.repo.list_execution_events(task_id):
            snippets.append(
                ExecutionEvidenceSnippet(
                    event_id=event.event_id,
                    action_id=event.action_id,
                    status=event.status,
                    summary=event.summary or event.status,
                    tool_name=event.tool_name,
                    command=event.command,
                    excerpt=event.redacted_excerpt,
                    evidence_tags=event.evidence_tags,
                )
            )
        return snippets

    def _extract_service_name(self, user_request: str) -> str | None:
        tokens = user_request.replace("：", ":").split()
        for index, token in enumerate(tokens):
            if token.lower() in {"service", "服务", "重启"} and index + 1 < len(tokens):
                candidate = tokens[index + 1].strip(" ,.;")
                if candidate:
                    return candidate
        return None
