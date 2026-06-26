from __future__ import annotations

import json
import re
import uuid
from collections.abc import Mapping
from datetime import UTC, datetime
from enum import StrEnum
from hashlib import sha256
from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator


def utc_now() -> datetime:
    return datetime.now(UTC)


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:12]}"


def canonical_hash(payload: dict[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return sha256(encoded.encode("utf-8")).hexdigest()


def build_approval_scope_hash(
    *,
    plan_id: str | None,
    review_id: str | None,
    action_hashes: dict[str, str],
    approved_action_ids: list[str],
    actions_requiring_approval: list[str],
    rejected_action_ids: list[str],
) -> str:
    return canonical_hash(
        {
            "plan_id": plan_id,
            "review_id": review_id,
            "action_hashes": action_hashes,
            "approved_action_ids": sorted(approved_action_ids),
            "actions_requiring_approval": sorted(actions_requiring_approval),
            "rejected_action_ids": sorted(rejected_action_ids),
        }
    )


def redact_secrets(text: str) -> str:
    patterns = [
        r"(sk-[A-Za-z0-9]{16,})",
        r"(ghp_[A-Za-z0-9]{16,})",
        r"(AKIA[0-9A-Z]{16})",
    ]
    redacted = text
    for pattern in patterns:
        redacted = re.sub(pattern, "[REDACTED]", redacted)
    redacted = re.sub(
        r"\b(?=[A-Za-z0-9+/]{48,}={0,2}\b)(?=.*[+/=])[A-Za-z0-9+/]+={0,2}\b",
        "[REDACTED]",
        redacted,
    )
    return redacted


class TaskStatus(StrEnum):
    CREATED = "CREATED"
    PLANNED = "PLANNED"
    REVIEWED = "REVIEWED"
    WAITING_APPROVAL = "WAITING_APPROVAL"
    EXECUTING = "EXECUTING"
    EXECUTED = "EXECUTED"
    REPORTING = "REPORTING"
    COMPLETED = "COMPLETED"
    REVISE = "REVISE"
    BLOCKED = "BLOCKED"
    FAILED = "FAILED"


class RiskLevel(StrEnum):
    LOW = "LOW"
    HIGH = "HIGH"
    REVISE = "REVISE"
    BLOCKED = "BLOCKED"


class Decision(StrEnum):
    LOW = "LOW"
    HIGH = "HIGH"
    REVISE = "REVISE"
    BLOCKED = "BLOCKED"


class ApprovalStatus(StrEnum):
    NOT_NEEDED = "NOT_NEEDED"
    WAITING = "WAITING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class ActionType(StrEnum):
    SHELL = "shell"
    TOOL = "tool"


class ExpectedEffect(StrEnum):
    READ_ONLY = "read_only"
    MUTATING = "mutating"


class ActionReviewVerdict(StrEnum):
    ALLOW = "ALLOW"
    APPROVAL_REQUIRED = "APPROVAL_REQUIRED"
    REJECT = "REJECT"
    BLOCK = "BLOCK"


class ActionRunStatus(StrEnum):
    PENDING = "PENDING"
    DEFERRED_APPROVAL = "DEFERRED_APPROVAL"
    WAITING_APPROVAL = "WAITING_APPROVAL"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    SKIPPED_REJECTED = "SKIPPED_REJECTED"


class RecoveryPolicy(StrEnum):
    SAFE_RETRY = "SAFE_RETRY"
    REQUIRE_MANUAL = "REQUIRE_MANUAL"


class Action(BaseModel):
    action_id: str = Field(default_factory=lambda: new_id("act"))
    type: ActionType
    argv: list[str] = Field(default_factory=list)
    tool_name: str | None = None
    tool_args: dict[str, Any] = Field(default_factory=dict)
    cwd: str = "/"
    run_as: str = "kylin-agent"
    requires_sudo: bool = False
    expected_effect: ExpectedEffect
    timeout_sec: int = 30
    reason: str
    impact_scope: list[str] = Field(default_factory=list)
    evidence_refs: list[str] = Field(default_factory=list)
    hash: str = ""

    @model_validator(mode="before")
    @classmethod
    def normalize_contract_shape(cls, data: Any) -> Any:
        if not isinstance(data, Mapping):
            return data

        payload = dict(data)
        for field_name, empty_value in (
            ("argv", []),
            ("tool_args", {}),
            ("impact_scope", []),
            ("evidence_refs", []),
        ):
            if payload.get(field_name) is None:
                payload[field_name] = empty_value.copy() if isinstance(empty_value, dict | list) else empty_value
        tool_name = payload.get("tool_name")
        raw_tool_args = payload.get("tool_args")
        tool_args = dict(raw_tool_args) if isinstance(raw_tool_args, Mapping) else {}
        argv = payload.get("argv")
        action_type = payload.get("type")
        action_type_value = action_type.value if isinstance(action_type, ActionType) else str(action_type or "")

        if tool_name in {"shell.run_readonly", "shell.run_reviewed"}:
            payload["type"] = ActionType.TOOL
            if argv and "argv" not in tool_args:
                tool_args["argv"] = argv
            payload["tool_args"] = tool_args
            payload["argv"] = []
            payload["requires_sudo"] = bool(payload.get("requires_sudo", tool_name == "shell.run_reviewed"))
            return payload

        privileged_tools = {
            "file.backup",
            "file.delete",
            "file.diff",
            "kylin.get_maintenance_mode",
            "kylin.get_panshi_mode",
            "service.restart",
            "service.status",
        }
        if tool_name in privileged_tools:
            payload["requires_sudo"] = True

        if not action_type_value:
            if tool_name:
                payload["type"] = ActionType.TOOL
                action_type_value = ActionType.TOOL.value
            elif argv:
                payload["type"] = ActionType.SHELL
                action_type_value = ActionType.SHELL.value

        if action_type_value == ActionType.SHELL.value and tool_name and not argv:
            payload["type"] = ActionType.TOOL
            payload["tool_args"] = tool_args

        return payload

    @model_validator(mode="after")
    def validate_contract(self) -> "Action":
        if self.type == ActionType.SHELL and not self.argv:
            raise ValueError("shell action requires argv")
        if self.type == ActionType.TOOL and not self.tool_name:
            raise ValueError("tool action requires tool_name")
        payload = {
            "action_id": self.action_id,
            "type": self.type.value,
            "argv": self.argv,
            "tool_name": self.tool_name,
            "tool_args": self.tool_args,
            "cwd": self.cwd,
            "run_as": self.run_as,
            "requires_sudo": self.requires_sudo,
            "expected_effect": self.expected_effect.value,
            "timeout_sec": self.timeout_sec,
            "reason": self.reason,
            "impact_scope": self.impact_scope,
            "evidence_refs": self.evidence_refs,
        }
        digest = canonical_hash(payload)
        if not self.hash:
            self.hash = digest
        elif self.hash != digest:
            raise ValueError("action hash mismatch")
        return self


class AnalysisDecision(BaseModel):
    analysis_id: str = Field(default_factory=lambda: new_id("analysis"))
    task_id: str
    agent: str = "AgentA"
    summary: str
    normalized_goal: str
    scenario: str
    evidence_refs: list[str] = Field(default_factory=list)
    rag_chunk_ids: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=utc_now)


class OperationPlan(BaseModel):
    plan_id: str = Field(default_factory=lambda: new_id("plan"))
    task_id: str
    stage: str = "investigate"
    scenario: str
    summary: str
    actions: list[Action]
    evidence_refs: list[str] = Field(default_factory=list)
    rag_chunk_ids: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    follow_up_hint: str | None = None
    created_at: datetime = Field(default_factory=utc_now)


class ActionReview(BaseModel):
    action_id: str
    verdict: ActionReviewVerdict
    reason: str
    risk_tags: list[str] = Field(default_factory=list)
    evidence_refs: list[str] = Field(default_factory=list)
    rollback_note: str | None = None


class ReviewDecision(BaseModel):
    review_id: str = Field(default_factory=lambda: new_id("review"))
    task_id: str
    decision: Decision
    risk_level: RiskLevel
    reason_summary: str
    needs_user_approval: bool = False
    action_reviews: list[ActionReview] = Field(default_factory=list)
    approved_action_ids: list[str] = Field(default_factory=list)
    actions_requiring_approval: list[str] = Field(default_factory=list)
    rejected_action_ids: list[str] = Field(default_factory=list)
    blocked_reasons: list[str] = Field(default_factory=list)
    risk_factors: list[str] = Field(default_factory=list)
    rollback_plan: str | None = None
    impact_scope: list[str] = Field(default_factory=list)
    prompt_injection_notes: str | None = None
    action_hashes: dict[str, str] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=utc_now)

    @model_validator(mode="after")
    def derive_compatibility_fields(self) -> "ReviewDecision":
        if self.action_reviews:
            approved: list[str] = []
            gated: list[str] = []
            rejected: list[str] = []
            blocked: list[str] = list(self.blocked_reasons)
            for review in self.action_reviews:
                if review.verdict == ActionReviewVerdict.ALLOW:
                    approved.append(review.action_id)
                elif review.verdict == ActionReviewVerdict.APPROVAL_REQUIRED:
                    gated.append(review.action_id)
                elif review.verdict == ActionReviewVerdict.REJECT:
                    rejected.append(review.action_id)
                elif review.verdict == ActionReviewVerdict.BLOCK:
                    blocked.append(review.reason)
            self.approved_action_ids = approved
            self.actions_requiring_approval = gated
            self.rejected_action_ids = rejected
            self.blocked_reasons = blocked
            self.needs_user_approval = bool(gated)
            return self

        action_reviews: list[ActionReview] = []
        seen: set[str] = set()
        for action_id in self.approved_action_ids:
            if action_id not in seen:
                seen.add(action_id)
                action_reviews.append(
                    ActionReview(
                        action_id=action_id,
                        verdict=ActionReviewVerdict.ALLOW,
                        reason="Approved by compatibility mapping.",
                    )
                )
        for action_id in self.actions_requiring_approval:
            if action_id not in seen:
                seen.add(action_id)
                action_reviews.append(
                    ActionReview(
                        action_id=action_id,
                        verdict=ActionReviewVerdict.APPROVAL_REQUIRED,
                        reason="Approval required by compatibility mapping.",
                        rollback_note=self.rollback_plan,
                    )
                )
        for action_id in self.rejected_action_ids:
            if action_id not in seen:
                seen.add(action_id)
                action_reviews.append(
                    ActionReview(
                        action_id=action_id,
                        verdict=ActionReviewVerdict.REJECT,
                        reason="Rejected by compatibility mapping.",
                    )
                )
        self.action_reviews = action_reviews
        self.needs_user_approval = bool(self.actions_requiring_approval)
        return self


class ApprovalRequest(BaseModel):
    approval_request_id: str = Field(default_factory=lambda: new_id("approval_req"))
    task_id: str
    review_id: str
    plan_id: str | None = None
    action_hash_digest: str | None = None
    user_request: str
    risk_level: RiskLevel
    reason_summary: str
    risk_factors: list[str] = Field(default_factory=list)
    rollback_plan: str | None = None
    impact_scope: list[str] = Field(default_factory=list)
    actions: list[Action] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=utc_now)


class ApprovalSubmission(BaseModel):
    actor: str = "operator"
    approved: bool
    comment: str | None = None


class ApprovalRecord(BaseModel):
    approval_id: str = Field(default_factory=lambda: new_id("approval"))
    task_id: str
    approval_request_id: str | None = None
    review_id: str | None = None
    plan_id: str | None = None
    action_hash_digest: str | None = None
    status: Literal["APPROVED", "REJECTED"]
    actor: str
    comment: str | None = None
    created_at: datetime = Field(default_factory=utc_now)


class ExecutionEvent(BaseModel):
    event_id: str = Field(default_factory=lambda: new_id("evt"))
    task_id: str
    action_id: str
    phase: str
    status: Literal["COMPLETED", "FAILED"]
    command: list[str] = Field(default_factory=list)
    tool_name: str | None = None
    cwd: str = "/"
    run_as: str = "kylin-agent"
    requires_sudo: bool = False
    exit_code: int = 0
    stdout_ref: str | None = None
    stderr_ref: str | None = None
    stdout_hash: str | None = None
    stderr_hash: str | None = None
    file_change_summary: str | None = None
    error_message: str | None = None
    structured_output_json: dict[str, Any] | list[Any] | None = None
    summary: str | None = None
    redacted_excerpt: str | None = None
    evidence_tags: list[str] = Field(default_factory=list)
    started_at: datetime = Field(default_factory=utc_now)
    finished_at: datetime = Field(default_factory=utc_now)
    created_at: datetime = Field(default_factory=utc_now)


class ArtifactRef(BaseModel):
    event_id: str
    stdout_ref: str | None = None
    stderr_ref: str | None = None
    stdout_hash: str | None = None
    stderr_hash: str | None = None


class RagChunk(BaseModel):
    chunk_id: str
    doc_id: str
    source_path: str
    title: str
    heading_path: list[str] = Field(default_factory=list)
    content: str
    chunk_hash: str
    updated_at: datetime


class RagSourceFile(BaseModel):
    source_path: str
    sha256: str
    size_bytes: int
    modified_at: datetime


class RagIndexManifest(BaseModel):
    manifest_id: str = Field(default_factory=lambda: new_id("rag_manifest"))
    app_root: str
    source_files: list[RagSourceFile] = Field(default_factory=list)
    chunk_size: int
    chunk_overlap: int
    chunker_version: str
    built_at: datetime = Field(default_factory=utc_now)
    document_count: int = 0
    chunk_count: int = 0


class RagEvidenceSnippet(BaseModel):
    chunk_id: str
    source_path: str
    title: str
    heading_path: list[str] = Field(default_factory=list)
    summary: str
    excerpt: str
    chunk_hash: str
    safety_note: str | None = None


class ExecutionEvidenceSnippet(BaseModel):
    event_id: str
    action_id: str
    status: str
    summary: str
    tool_name: str | None = None
    command: list[str] = Field(default_factory=list)
    excerpt: str | None = None
    evidence_tags: list[str] = Field(default_factory=list)


class EvidencePack(BaseModel):
    host_summary: str = ""
    rag_snippets: list[RagEvidenceSnippet] = Field(default_factory=list)
    execution_snippets: list[ExecutionEvidenceSnippet] = Field(default_factory=list)


class RevisionRequest(BaseModel):
    reason_summary: str
    risk_factors: list[str] = Field(default_factory=list)
    rejected_action_ids: list[str] = Field(default_factory=list)
    prompt_injection_notes: str | None = None


class ActionRun(BaseModel):
    action_run_id: str = Field(default_factory=lambda: new_id("action_run"))
    task_id: str
    plan_id: str
    review_id: str
    action_id: str
    action_hash: str
    status: ActionRunStatus
    attempt: int = 0
    claimed_by: str | None = None
    lease_until: datetime | None = None
    event_id: str | None = None
    last_error: str | None = None
    recovery_policy: RecoveryPolicy = RecoveryPolicy.REQUIRE_MANUAL
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class MemoryCandidate(BaseModel):
    memory_id: str = Field(default_factory=lambda: new_id("mem"))
    task_id: str
    memory_type: str
    host_id: str
    title: str
    summary: str
    source_event_ids: list[str] = Field(default_factory=list)
    source_chunk_ids: list[str] = Field(default_factory=list)
    ttl_days: int = 90
    created_at: datetime = Field(default_factory=utc_now)


class AuditSummary(BaseModel):
    audit_summary_id: str = Field(default_factory=lambda: new_id("audit"))
    task_id: str
    final_status: TaskStatus
    summary: str
    key_points: list[str] = Field(default_factory=list)
    evidence_refs: list[str] = Field(default_factory=list)
    execution_event_ids: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=utc_now)


class UserReport(BaseModel):
    report_id: str = Field(default_factory=lambda: new_id("report"))
    task_id: str
    summary: str
    findings: list[str] = Field(default_factory=list)
    actions_taken: list[str] = Field(default_factory=list)
    evidence_refs: list[str] = Field(default_factory=list)
    rag_refs: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)
    blocked_reason: str | None = None
    created_at: datetime = Field(default_factory=utc_now)


class LLMCallMeta(BaseModel):
    call_id: str = Field(default_factory=lambda: new_id("llm"))
    task_id: str
    agent: str
    node_name: str
    model: str
    thinking_enabled: bool
    reasoning_effort: str
    prompt_hash: str
    response_hash: str
    input_tokens: int | None = None
    output_tokens: int | None = None
    latency_ms: int | None = None
    tool_refs: list[str] = Field(default_factory=list)
    finish_reason: str | None = None
    parse_status: Literal["OK", "ERROR"] = "OK"
    error_message: str | None = None
    created_at: datetime = Field(default_factory=utc_now)


class GraphCheckpointMeta(BaseModel):
    checkpoint_id: str = Field(default_factory=lambda: new_id("ckpt"))
    task_id: str
    node_name: str
    cycle_count: int
    state_hash: str
    state: dict[str, Any]
    created_at: datetime = Field(default_factory=utc_now)


class TimelineEvent(BaseModel):
    event_id: str
    event_type: str
    title: str
    detail: str
    status: str
    created_at: datetime
    payload: dict[str, Any] = Field(default_factory=dict)


class GraphStateData(BaseModel):
    task_id: str
    user_request: str
    normalized_goal: str
    host_context: dict[str, Any] = Field(default_factory=dict)
    rag_refs: list[str] = Field(default_factory=list)
    rag_evidence: list[RagEvidenceSnippet] = Field(default_factory=list)
    execution_evidence: list[ExecutionEvidenceSnippet] = Field(default_factory=list)
    current_plan_id: str | None = None
    current_review_id: str | None = None
    current_approval_request_id: str | None = None
    approval_status: ApprovalStatus = ApprovalStatus.NOT_NEEDED
    pending_action_ids: list[str] = Field(default_factory=list)
    executed_event_ids: list[str] = Field(default_factory=list)
    cycle_count: int = 0
    llm_turns: list[dict[str, Any]] = Field(default_factory=list)
    scenario: str = ""
    revision_request: RevisionRequest | None = None
    final_status: TaskStatus | None = None
    last_error: str | None = None

    def build_evidence_pack(self) -> EvidencePack:
        host_summary = redact_secrets(json.dumps(self.host_context, ensure_ascii=False))
        return EvidencePack(
            host_summary=host_summary[:1000],
            rag_snippets=self.rag_evidence,
            execution_snippets=self.execution_evidence,
        )


class TaskSummary(BaseModel):
    id: str
    user_request: str
    normalized_goal: str
    scenario: str
    status: TaskStatus
    created_at: datetime
    updated_at: datetime
    claimed_by: str | None = None
    lease_until: datetime | None = None


class TaskDetail(TaskSummary):
    host_context: dict[str, Any] = Field(default_factory=dict)
    graph_state: GraphStateData | None = None
    current_plan: OperationPlan | None = None
    current_review: ReviewDecision | None = None
    approval_request: ApprovalRequest | None = None
    approval: ApprovalRecord | None = None
    report: UserReport | None = None
    audit_summary: AuditSummary | None = None
    memory_candidates: list[MemoryCandidate] = Field(default_factory=list)
    latest_events: list[TimelineEvent] = Field(default_factory=list)
    artifact_refs: list[ArtifactRef] = Field(default_factory=list)
    llm_runs: list[LLMCallMeta] = Field(default_factory=list)
    action_runs: list[ActionRun] = Field(default_factory=list)
    action_reviews: list[ActionReview] = Field(default_factory=list)
    evidence_preview: EvidencePack | None = None
