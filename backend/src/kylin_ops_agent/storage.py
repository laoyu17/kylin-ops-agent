from __future__ import annotations

import json
import re
import time
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from typing import Any, Iterator

from sqlalchemy import Column, Text, text
from sqlmodel import Field, SQLModel, Session, create_engine, select

from .config import Settings
from .domain import (
    Action,
    ActionReviewVerdict,
    ActionRun,
    ActionRunStatus,
    AnalysisDecision,
    ApprovalRequest,
    ApprovalRecord,
    ArtifactRef,
    AuditSummary,
    ExecutionEvent,
    GraphCheckpointMeta,
    GraphStateData,
    LLMCallMeta,
    MemoryCandidate,
    OperationPlan,
    RagChunk,
    RagIndexManifest,
    RecoveryPolicy,
    ReviewDecision,
    TaskDetail,
    TaskStatus,
    TaskSummary,
    TimelineEvent,
    UserReport,
    utc_now,
)


def _to_aware(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)
    return dt.astimezone(UTC)


def _coerce_aware_datetime(value: datetime | str | None) -> datetime | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return _to_aware(value)
    return _to_aware(datetime.fromisoformat(value))


def _dump_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False)


def _load_json(value: str | None, default: Any) -> Any:
    if not value:
        return default
    return json.loads(value)


class TaskTable(SQLModel, table=True):
    __tablename__ = "tasks"

    id: str = Field(primary_key=True)
    user_request: str
    normalized_goal: str = ""
    scenario: str = ""
    status: str
    host_context_json: str = Field(default="{}", sa_column=Column(Text))
    report_json: str | None = Field(default=None, sa_column=Column(Text))
    audit_summary_json: str | None = Field(default=None, sa_column=Column(Text))
    graph_state_json: str | None = Field(default=None, sa_column=Column(Text))
    claimed_by: str | None = None
    lease_until: datetime | None = None
    claim_version: int = 0
    last_heartbeat_at: datetime | None = None
    active_run_id: str | None = None
    created_at: datetime
    updated_at: datetime
    last_error: str | None = None


class AnalysisDecisionTable(SQLModel, table=True):
    __tablename__ = "analysis_decisions"

    id: str = Field(primary_key=True)
    task_id: str = Field(index=True)
    payload_json: str = Field(sa_column=Column(Text))
    created_at: datetime


class OperationPlanTable(SQLModel, table=True):
    __tablename__ = "operation_plans"

    id: str = Field(primary_key=True)
    task_id: str = Field(index=True)
    payload_json: str = Field(sa_column=Column(Text))
    created_at: datetime


class ReviewDecisionTable(SQLModel, table=True):
    __tablename__ = "review_decisions"

    id: str = Field(primary_key=True)
    task_id: str = Field(index=True)
    payload_json: str = Field(sa_column=Column(Text))
    created_at: datetime


class ApprovalRequestTable(SQLModel, table=True):
    __tablename__ = "approval_requests"

    id: str = Field(primary_key=True)
    task_id: str = Field(index=True)
    payload_json: str = Field(sa_column=Column(Text))
    created_at: datetime


class ApprovalRecordTable(SQLModel, table=True):
    __tablename__ = "approval_records"

    id: str = Field(primary_key=True)
    task_id: str = Field(index=True)
    payload_json: str = Field(sa_column=Column(Text))
    created_at: datetime


class ActionRunTable(SQLModel, table=True):
    __tablename__ = "action_runs"

    id: str = Field(primary_key=True)
    task_id: str = Field(index=True)
    plan_id: str
    review_id: str
    action_id: str = Field(index=True)
    action_hash: str
    status: str
    attempt: int = 0
    claimed_by: str | None = None
    lease_until: datetime | None = None
    event_id: str | None = None
    last_error: str | None = None
    recovery_policy: str
    payload_json: str = Field(sa_column=Column(Text))
    created_at: datetime
    updated_at: datetime


class ExecutionEventTable(SQLModel, table=True):
    __tablename__ = "execution_events"

    id: str = Field(primary_key=True)
    task_id: str = Field(index=True)
    action_id: str = Field(index=True)
    payload_json: str = Field(sa_column=Column(Text))
    created_at: datetime


class ExecutionBlobTable(SQLModel, table=True):
    __tablename__ = "execution_blobs"

    id: str = Field(primary_key=True)
    task_id: str = Field(index=True)
    event_id: str = Field(index=True)
    stream: str
    content: str = Field(sa_column=Column(Text))
    sha256: str
    created_at: datetime


class AuditEventTable(SQLModel, table=True):
    __tablename__ = "audit_events"

    id: str = Field(primary_key=True)
    task_id: str = Field(index=True)
    event_type: str
    title: str
    detail: str
    payload_json: str = Field(default="{}", sa_column=Column(Text))
    created_at: datetime


class RagChunkTable(SQLModel, table=True):
    __tablename__ = "rag_chunks"

    chunk_id: str = Field(primary_key=True)
    doc_id: str = Field(index=True)
    source_path: str = Field(index=True)
    title: str
    heading_path_json: str = Field(default="[]", sa_column=Column(Text))
    content: str = Field(sa_column=Column(Text))
    chunk_hash: str
    updated_at: datetime


class RagManifestTable(SQLModel, table=True):
    __tablename__ = "rag_manifest"

    id: str = Field(primary_key=True)
    payload_json: str = Field(sa_column=Column(Text))
    created_at: datetime


class MemoryItemTable(SQLModel, table=True):
    __tablename__ = "memory_items"

    id: str = Field(primary_key=True)
    task_id: str = Field(index=True)
    memory_type: str
    host_id: str
    title: str
    summary: str
    ttl_days: int
    dedupe_key: str = Field(index=True)
    expires_at: datetime
    payload_json: str = Field(default="{}", sa_column=Column(Text))
    created_at: datetime


class MemorySourceTable(SQLModel, table=True):
    __tablename__ = "memory_sources"

    id: str = Field(primary_key=True)
    memory_item_id: str = Field(index=True)
    source_event_id: str | None = None
    source_chunk_id: str | None = None


class LLMCallMetaTable(SQLModel, table=True):
    __tablename__ = "llm_call_meta"

    id: str = Field(primary_key=True)
    task_id: str = Field(index=True)
    payload_json: str = Field(sa_column=Column(Text))
    created_at: datetime


class GraphCheckpointMetaTable(SQLModel, table=True):
    __tablename__ = "graph_checkpoint_meta"

    id: str = Field(primary_key=True)
    task_id: str = Field(index=True)
    payload_json: str = Field(sa_column=Column(Text))
    created_at: datetime


class Repository:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.settings.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.engine = create_engine(
            self.settings.resolved_database_url,
            connect_args={"check_same_thread": False},
        )

    @contextmanager
    def session(self) -> Iterator[Session]:
        with Session(self.engine) as session:
            yield session

    def init_db(self) -> None:
        SQLModel.metadata.create_all(self.engine)
        with self.engine.begin() as conn:
            conn.execute(
                text(
                    "CREATE VIRTUAL TABLE IF NOT EXISTS rag_chunks_fts "
                    "USING fts5(chunk_id, title, content, source_path)"
                )
            )

    def create_task(
        self,
        task_id: str,
        user_request: str,
        normalized_goal: str,
        scenario: str,
        host_context: dict[str, Any],
        graph_state: GraphStateData,
    ) -> TaskSummary:
        now = utc_now()
        record = TaskTable(
            id=task_id,
            user_request=user_request,
            normalized_goal=normalized_goal,
            scenario=scenario,
            status=TaskStatus.CREATED.value,
            host_context_json=_dump_json(host_context),
            graph_state_json=graph_state.model_dump_json(),
            created_at=now,
            updated_at=now,
        )
        with self.session() as session:
            session.add(record)
            session.commit()
        self.append_audit_event(task_id, "USER_REQUEST", "用户请求", user_request, {"scenario": scenario})
        return self.get_task_summary(task_id)

    def get_task_record(self, task_id: str) -> TaskTable:
        with self.session() as session:
            record = session.get(TaskTable, task_id)
            if record is None:
                raise KeyError(task_id)
            session.expunge(record)
            return record

    def update_task_status(
        self,
        task_id: str,
        status: TaskStatus,
        *,
        last_error: str | None = None,
        report: UserReport | None = None,
        scenario: str | None = None,
        normalized_goal: str | None = None,
        host_context: dict[str, Any] | None = None,
        graph_state: GraphStateData | None = None,
        audit_summary: AuditSummary | None = None,
    ) -> None:
        with self.session() as session:
            record = session.get(TaskTable, task_id)
            if record is None:
                raise KeyError(task_id)
            record.status = status.value
            record.updated_at = utc_now()
            record.last_error = last_error
            if scenario is not None:
                record.scenario = scenario
            if normalized_goal is not None:
                record.normalized_goal = normalized_goal
            if host_context is not None:
                record.host_context_json = _dump_json(host_context)
            if graph_state is not None:
                record.graph_state_json = graph_state.model_dump_json()
            if report is not None:
                record.report_json = report.model_dump_json()
            if audit_summary is not None:
                record.audit_summary_json = audit_summary.model_dump_json()
            if status in {TaskStatus.WAITING_APPROVAL, TaskStatus.COMPLETED, TaskStatus.BLOCKED, TaskStatus.FAILED}:
                record.claimed_by = None
                record.lease_until = None
                record.active_run_id = None
            session.add(record)
            session.commit()

    def claim_next_task(self, worker_id: str, eligible_statuses: list[TaskStatus] | None = None) -> TaskSummary | None:
        statuses = eligible_statuses or [
            TaskStatus.CREATED,
            TaskStatus.PLANNED,
            TaskStatus.REVIEWED,
            TaskStatus.WAITING_APPROVAL,
            TaskStatus.EXECUTED,
            TaskStatus.REPORTING,
        ]
        params: dict[str, Any] = {"now": utc_now(), "lease_until": utc_now() + timedelta(seconds=self.settings.task_lease_sec)}
        status_placeholders: list[str] = []
        for index, status in enumerate(statuses):
            key = f"status_{index}"
            params[key] = status.value
            status_placeholders.append(f":{key}")
        params["worker_id"] = worker_id
        params["active_run_id"] = f"task_claim_{time.time_ns()}"
        select_sql = (
            "SELECT id FROM tasks "
            f"WHERE status IN ({', '.join(status_placeholders)}) "
            "AND (claimed_by IS NULL OR lease_until IS NULL OR lease_until < :now) "
            "ORDER BY updated_at ASC, created_at ASC LIMIT 5"
        )
        with self.engine.begin() as conn:
            rows = conn.execute(text(select_sql), params).fetchall()
            for row in rows:
                result = conn.execute(
                    text(
                        "UPDATE tasks SET claimed_by=:worker_id, lease_until=:lease_until, "
                        "claim_version=claim_version+1, last_heartbeat_at=:now, active_run_id=:active_run_id "
                        "WHERE id=:task_id AND (claimed_by IS NULL OR lease_until IS NULL OR lease_until < :now)"
                    ),
                    {**params, "task_id": row[0]},
                )
                if result.rowcount == 1:
                    return self.get_task_summary(row[0])
        return None

    def heartbeat_task_claim(self, task_id: str, worker_id: str) -> bool:
        with self.engine.begin() as conn:
            result = conn.execute(
                text(
                    "UPDATE tasks SET lease_until=:lease_until, last_heartbeat_at=:now "
                    "WHERE id=:task_id AND claimed_by=:worker_id"
                ),
                {
                    "task_id": task_id,
                    "worker_id": worker_id,
                    "now": utc_now(),
                    "lease_until": utc_now() + timedelta(seconds=self.settings.task_lease_sec),
                },
            )
            return result.rowcount == 1

    def release_task_claim(self, task_id: str, worker_id: str | None = None) -> None:
        where = "id=:task_id"
        params: dict[str, Any] = {"task_id": task_id}
        if worker_id is not None:
            where += " AND claimed_by=:worker_id"
            params["worker_id"] = worker_id
        with self.engine.begin() as conn:
            conn.execute(
                text(
                    "UPDATE tasks SET claimed_by=NULL, lease_until=NULL, active_run_id=NULL "
                    f"WHERE {where}"
                ),
                params,
            )

    def get_host_context(self, task_id: str) -> dict[str, Any]:
        record = self.get_task_record(task_id)
        return _load_json(record.host_context_json, {})

    def save_graph_state(self, task_id: str, state: GraphStateData) -> None:
        self.update_task_status(task_id, TaskStatus(state.final_status or self.get_task_summary(task_id).status), graph_state=state)

    def get_graph_state(self, task_id: str) -> GraphStateData | None:
        record = self.get_task_record(task_id)
        if not record.graph_state_json:
            return None
        return GraphStateData.model_validate_json(record.graph_state_json)

    def save_analysis(self, analysis: AnalysisDecision) -> None:
        self._save_payload(AnalysisDecisionTable(id=analysis.analysis_id, task_id=analysis.task_id, payload_json=analysis.model_dump_json(), created_at=analysis.created_at))
        self.append_audit_event(analysis.task_id, "ANALYSIS_DECISION", "AnalysisDecision", analysis.summary, analysis.model_dump(mode="json"))

    def latest_analysis(self, task_id: str) -> AnalysisDecision | None:
        return self._latest_payload(AnalysisDecisionTable, task_id, AnalysisDecision)

    def save_plan(self, plan: OperationPlan) -> None:
        self._save_payload(OperationPlanTable(id=plan.plan_id, task_id=plan.task_id, payload_json=plan.model_dump_json(), created_at=plan.created_at))
        self.append_audit_event(plan.task_id, "OPERATION_PLAN", "OperationPlan", plan.summary, plan.model_dump(mode="json"))

    def latest_plan(self, task_id: str) -> OperationPlan | None:
        return self._latest_payload(OperationPlanTable, task_id, OperationPlan)

    def save_review(self, review: ReviewDecision) -> None:
        self._save_payload(ReviewDecisionTable(id=review.review_id, task_id=review.task_id, payload_json=review.model_dump_json(), created_at=review.created_at))
        self.append_audit_event(review.task_id, "REVIEW_DECISION", "ReviewDecision", review.reason_summary, review.model_dump(mode="json"))

    def latest_review(self, task_id: str) -> ReviewDecision | None:
        return self._latest_payload(ReviewDecisionTable, task_id, ReviewDecision)

    def save_approval_request(self, approval_request: ApprovalRequest) -> None:
        self._save_payload(ApprovalRequestTable(id=approval_request.approval_request_id, task_id=approval_request.task_id, payload_json=approval_request.model_dump_json(), created_at=approval_request.created_at))
        self.append_audit_event(
            approval_request.task_id,
            "APPROVAL_REQUEST",
            "ApprovalRequest",
            approval_request.reason_summary,
            approval_request.model_dump(mode="json"),
        )

    def latest_approval_request(self, task_id: str) -> ApprovalRequest | None:
        return self._latest_payload(ApprovalRequestTable, task_id, ApprovalRequest)

    def save_approval(self, approval: ApprovalRecord) -> None:
        self._save_payload(ApprovalRecordTable(id=approval.approval_id, task_id=approval.task_id, payload_json=approval.model_dump_json(), created_at=approval.created_at))
        self.append_audit_event(approval.task_id, "APPROVAL_RECORD", "ApprovalRecord", approval.status, approval.model_dump(mode="json"))

    def latest_approval(self, task_id: str) -> ApprovalRecord | None:
        return self._latest_payload(ApprovalRecordTable, task_id, ApprovalRecord)

    def ensure_action_runs(
        self,
        plan: OperationPlan,
        review: ReviewDecision,
        *,
        defer_approval_actions: bool = False,
    ) -> list[ActionRun]:
        review_by_action = {item.action_id: item for item in review.action_reviews}
        with self.session() as session:
            for action in plan.actions:
                row = session.get(ActionRunTable, f"{plan.task_id}:{action.action_id}")
                action_review = review_by_action.get(action.action_id)
                verdict = action_review.verdict if action_review else ActionReviewVerdict.REJECT
                if verdict == ActionReviewVerdict.ALLOW:
                    status = ActionRunStatus.PENDING
                elif verdict == ActionReviewVerdict.APPROVAL_REQUIRED:
                    status = ActionRunStatus.DEFERRED_APPROVAL if defer_approval_actions else ActionRunStatus.WAITING_APPROVAL
                else:
                    status = ActionRunStatus.SKIPPED_REJECTED
                recovery_policy = self._default_recovery_policy(action)
                payload = {
                    "action_id": action.action_id,
                    "verdict": verdict.value,
                    "reason": action_review.reason if action_review else "No action review found.",
                    "action": action.model_dump(mode="json"),
                }
                now = utc_now()
                if row is None:
                    row = ActionRunTable(
                        id=f"{plan.task_id}:{action.action_id}",
                        task_id=plan.task_id,
                        plan_id=plan.plan_id,
                        review_id=review.review_id,
                        action_id=action.action_id,
                        action_hash=action.hash,
                        status=status.value,
                        recovery_policy=recovery_policy.value,
                        payload_json=_dump_json(payload),
                        created_at=now,
                        updated_at=now,
                    )
                elif row.status != ActionRunStatus.COMPLETED.value:
                    current_status = ActionRunStatus(row.status)
                    same_action_revision = (
                        row.plan_id == plan.plan_id
                        and row.review_id == review.review_id
                        and row.action_hash == action.hash
                    )
                    row.plan_id = plan.plan_id
                    row.review_id = review.review_id
                    row.action_hash = action.hash
                    if not (
                        same_action_revision
                        and status in {ActionRunStatus.DEFERRED_APPROVAL, ActionRunStatus.WAITING_APPROVAL}
                        and current_status in {ActionRunStatus.PENDING, ActionRunStatus.RUNNING, ActionRunStatus.FAILED}
                    ):
                        row.status = status.value
                    row.recovery_policy = recovery_policy.value
                    row.payload_json = _dump_json(payload)
                    row.updated_at = now
                    if row.status != ActionRunStatus.RUNNING.value:
                        row.claimed_by = None
                        row.lease_until = None
                session.add(row)
            session.commit()
        return self.list_action_runs(plan.task_id)

    def activate_approved_action_runs(self, task_id: str, action_ids: list[str]) -> None:
        if not action_ids:
            return
        with self.session() as session:
            statement = select(ActionRunTable).where(ActionRunTable.task_id == task_id).where(ActionRunTable.action_id.in_(action_ids))
            rows = session.exec(statement).all()
            for row in rows:
                if row.status in {
                    ActionRunStatus.WAITING_APPROVAL.value,
                    ActionRunStatus.DEFERRED_APPROVAL.value,
                }:
                    row.status = ActionRunStatus.PENDING.value
                    row.updated_at = utc_now()
                    session.add(row)
            session.commit()

    def claim_action_run(self, task_id: str, action_id: str, worker_id: str) -> ActionRun | None:
        now = utc_now()
        lease_until = now + timedelta(seconds=self.settings.action_lease_sec)
        row_id = f"{task_id}:{action_id}"
        with self.engine.begin() as conn:
            row = conn.execute(
                text(
                    "SELECT status, lease_until, recovery_policy, attempt FROM action_runs "
                    "WHERE id=:row_id"
                ),
                {"row_id": row_id},
            ).first()
            if row is None:
                raise KeyError(f"missing action run for {row_id}")
            status = ActionRunStatus(row[0])
            current_lease = _coerce_aware_datetime(row[1])
            recovery_policy = RecoveryPolicy(row[2])
            attempt = int(row[3] or 0)
            if status in {
                ActionRunStatus.COMPLETED,
                ActionRunStatus.SKIPPED_REJECTED,
                ActionRunStatus.DEFERRED_APPROVAL,
                ActionRunStatus.WAITING_APPROVAL,
            }:
                return None
            if status == ActionRunStatus.RUNNING and current_lease is not None and current_lease >= now:
                return None
            if status == ActionRunStatus.RUNNING and recovery_policy == RecoveryPolicy.REQUIRE_MANUAL:
                conn.execute(
                    text(
                        "UPDATE action_runs SET status=:status, last_error=:last_error, claimed_by=NULL, lease_until=NULL, updated_at=:updated_at "
                        "WHERE id=:row_id"
                    ),
                    {
                        "row_id": row_id,
                        "status": ActionRunStatus.FAILED.value,
                        "last_error": "Previous RUNNING lease expired; manual recovery required.",
                        "updated_at": now,
                    },
                )
                return self.get_action_run(task_id, action_id)
            result = conn.execute(
                text(
                    "UPDATE action_runs SET status=:status, claimed_by=:claimed_by, lease_until=:lease_until, attempt=:attempt, updated_at=:updated_at "
                    "WHERE id=:row_id AND ("
                    "status=:pending_status OR "
                    "status=:failed_status OR "
                    "(status=:running_status AND lease_until < :now)"
                    ")"
                ),
                {
                    "row_id": row_id,
                    "status": ActionRunStatus.RUNNING.value,
                    "claimed_by": worker_id,
                    "lease_until": lease_until,
                    "attempt": attempt + 1,
                    "updated_at": now,
                    "pending_status": ActionRunStatus.PENDING.value,
                    "failed_status": ActionRunStatus.FAILED.value,
                    "running_status": ActionRunStatus.RUNNING.value,
                    "now": now,
                },
            )
            if result.rowcount != 1:
                return None
        return self.get_action_run(task_id, action_id)

    def heartbeat_action_run(self, task_id: str, action_id: str, worker_id: str) -> bool:
        with self.engine.begin() as conn:
            result = conn.execute(
                text(
                    "UPDATE action_runs SET lease_until=:lease_until, updated_at=:updated_at "
                    "WHERE id=:row_id AND claimed_by=:worker_id AND status=:status"
                ),
                {
                    "row_id": f"{task_id}:{action_id}",
                    "worker_id": worker_id,
                    "status": ActionRunStatus.RUNNING.value,
                    "lease_until": utc_now() + timedelta(seconds=self.settings.action_lease_sec),
                    "updated_at": utc_now(),
                },
            )
            return result.rowcount == 1

    def finish_action_run(
        self,
        task_id: str,
        action_id: str,
        *,
        status: ActionRunStatus,
        event_id: str | None = None,
        last_error: str | None = None,
    ) -> None:
        with self.engine.begin() as conn:
            conn.execute(
                text(
                    "UPDATE action_runs SET status=:status, event_id=:event_id, last_error=:last_error, "
                    "claimed_by=NULL, lease_until=NULL, updated_at=:updated_at WHERE id=:row_id"
                ),
                {
                    "row_id": f"{task_id}:{action_id}",
                    "status": status.value,
                    "event_id": event_id,
                    "last_error": last_error,
                    "updated_at": utc_now(),
                },
            )

    def get_action_run(self, task_id: str, action_id: str) -> ActionRun | None:
        with self.session() as session:
            row = session.get(ActionRunTable, f"{task_id}:{action_id}")
            return self._action_run_row_to_model(row) if row is not None else None

    def list_action_runs(self, task_id: str) -> list[ActionRun]:
        with self.session() as session:
            statement = select(ActionRunTable).where(ActionRunTable.task_id == task_id).order_by(ActionRunTable.created_at.asc())
            rows = session.exec(statement).all()
            return [self._action_run_row_to_model(row) for row in rows]

    def _action_run_row_to_model(self, row: ActionRunTable) -> ActionRun:
        return ActionRun(
            action_run_id=row.id,
            task_id=row.task_id,
            plan_id=row.plan_id,
            review_id=row.review_id,
            action_id=row.action_id,
            action_hash=row.action_hash,
            status=ActionRunStatus(row.status),
            attempt=row.attempt,
            claimed_by=row.claimed_by,
            lease_until=row.lease_until,
            event_id=row.event_id,
            last_error=row.last_error,
            recovery_policy=RecoveryPolicy(row.recovery_policy),
            created_at=row.created_at,
            updated_at=row.updated_at,
        )

    def _default_recovery_policy(self, action: Action) -> RecoveryPolicy:
        if action.expected_effect.value == "read_only" and not action.requires_sudo:
            return RecoveryPolicy.SAFE_RETRY
        return RecoveryPolicy.REQUIRE_MANUAL

    def save_blob(self, task_id: str, event_id: str, stream: str, content: str, sha: str) -> str:
        blob_id = f"{event_id}:{stream}"
        record = ExecutionBlobTable(
            id=blob_id,
            task_id=task_id,
            event_id=event_id,
            stream=stream,
            content=content,
            sha256=sha,
            created_at=utc_now(),
        )
        with self.session() as session:
            session.add(record)
            session.commit()
        return blob_id

    def get_blobs_by_event(self, task_id: str, event_id: str) -> dict[str, dict[str, str]]:
        with self.session() as session:
            statement = (
                select(ExecutionBlobTable)
                .where(ExecutionBlobTable.task_id == task_id)
                .where(ExecutionBlobTable.event_id == event_id)
            )
            rows = session.exec(statement).all()
            return {row.stream: {"id": row.id, "content": row.content, "sha256": row.sha256} for row in rows}

    def save_execution_event(self, event: ExecutionEvent) -> None:
        self._save_payload(ExecutionEventTable(id=event.event_id, task_id=event.task_id, action_id=event.action_id, payload_json=event.model_dump_json(), created_at=event.created_at))
        self.append_audit_event(
            event.task_id,
            "EXECUTION_EVENT",
            f"ExecutionEvent {event.action_id}",
            event.summary or event.status,
            event.model_dump(mode="json"),
        )

    def get_execution_event(self, task_id: str, action_id: str) -> ExecutionEvent | None:
        with self.session() as session:
            statement = (
                select(ExecutionEventTable)
                .where(ExecutionEventTable.task_id == task_id)
                .where(ExecutionEventTable.action_id == action_id)
                .order_by(ExecutionEventTable.created_at.desc())
            )
            row = session.exec(statement).first()
            if row is None:
                return None
            return ExecutionEvent.model_validate_json(row.payload_json)

    def list_execution_events(self, task_id: str) -> list[ExecutionEvent]:
        with self.session() as session:
            statement = (
                select(ExecutionEventTable)
                .where(ExecutionEventTable.task_id == task_id)
                .order_by(ExecutionEventTable.created_at.asc())
            )
            rows = session.exec(statement).all()
            return [ExecutionEvent.model_validate_json(row.payload_json) for row in rows]

    def append_audit_event(
        self,
        task_id: str,
        event_type: str,
        title: str,
        detail: str,
        payload: dict[str, Any] | None = None,
    ) -> None:
        record = AuditEventTable(
            id=f"audit_{time.time_ns()}",
            task_id=task_id,
            event_type=event_type,
            title=title,
            detail=detail,
            payload_json=_dump_json(payload or {}),
            created_at=utc_now(),
        )
        with self.session() as session:
            session.add(record)
            session.commit()

    def list_audit_events(self, task_id: str) -> list[TimelineEvent]:
        with self.session() as session:
            statement = (
                select(AuditEventTable)
                .where(AuditEventTable.task_id == task_id)
                .order_by(AuditEventTable.created_at.asc())
            )
            rows = session.exec(statement).all()
            return [
                TimelineEvent(
                    event_id=row.id,
                    event_type=row.event_type,
                    title=row.title,
                    detail=row.detail,
                    status=self.get_task_summary(task_id).status.value,
                    created_at=row.created_at,
                    payload=_load_json(row.payload_json, {}),
                )
                for row in rows
            ]

    def save_report(self, task_id: str, report: UserReport) -> None:
        with self.session() as session:
            record = session.get(TaskTable, task_id)
            if record is None:
                raise KeyError(task_id)
            record.report_json = report.model_dump_json()
            record.updated_at = utc_now()
            session.add(record)
            session.commit()
        self.append_audit_event(task_id, "USER_REPORT", "UserReport", report.summary, report.model_dump(mode="json"))

    def save_audit_summary(self, audit_summary: AuditSummary) -> None:
        with self.session() as session:
            record = session.get(TaskTable, audit_summary.task_id)
            if record is None:
                raise KeyError(audit_summary.task_id)
            record.audit_summary_json = audit_summary.model_dump_json()
            record.updated_at = utc_now()
            session.add(record)
            session.commit()
        self.append_audit_event(
            audit_summary.task_id,
            "AUDIT_SUMMARY",
            "AuditSummary",
            audit_summary.summary,
            audit_summary.model_dump(mode="json"),
        )

    def save_memory_candidate(self, memory: MemoryCandidate) -> None:
        self._validate_memory_candidate(memory)
        dedupe_key = f"{memory.memory_type}:{memory.host_id}:{memory.title}:{memory.summary}"
        with self.session() as session:
            statement = select(MemoryItemTable).where(MemoryItemTable.dedupe_key == dedupe_key)
            if session.exec(statement).first() is not None:
                return
            record = MemoryItemTable(
                id=memory.memory_id,
                task_id=memory.task_id,
                memory_type=memory.memory_type,
                host_id=memory.host_id,
                title=memory.title,
                summary=memory.summary,
                ttl_days=memory.ttl_days,
                dedupe_key=dedupe_key,
                expires_at=memory.created_at + timedelta(days=memory.ttl_days),
                payload_json=memory.model_dump_json(),
                created_at=memory.created_at,
            )
            session.add(record)
            session.commit()
            for event_id in memory.source_event_ids:
                session.add(
                    MemorySourceTable(
                        id=f"{memory.memory_id}:{event_id}",
                        memory_item_id=memory.memory_id,
                        source_event_id=event_id,
                    )
                )
            for chunk_id in memory.source_chunk_ids:
                session.add(
                    MemorySourceTable(
                        id=f"{memory.memory_id}:{chunk_id}",
                        memory_item_id=memory.memory_id,
                        source_chunk_id=chunk_id,
                    )
                )
            session.commit()

    def _validate_memory_candidate(self, memory: MemoryCandidate) -> None:
        if memory.memory_type not in self.settings.memory_type_whitelist:
            raise ValueError(f"unsupported memory type: {memory.memory_type}")
        if not (self.settings.memory_ttl_min_days <= memory.ttl_days <= self.settings.memory_ttl_max_days):
            raise ValueError("memory ttl out of range")
        if memory.source_event_ids:
            existing_events = {event.event_id for event in self.list_execution_events(memory.task_id)}
            missing = [event_id for event_id in memory.source_event_ids if event_id not in existing_events]
            if missing:
                raise ValueError(f"missing source event ids: {missing}")
        if memory.source_chunk_ids:
            existing_chunks = {chunk.chunk_id for chunk in self.list_rag_chunks(limit=5000)}
            missing = [chunk_id for chunk_id in memory.source_chunk_ids if chunk_id not in existing_chunks]
            if missing:
                raise ValueError(f"missing source chunk ids: {missing}")

    def list_memory_candidates(self, task_id: str) -> list[MemoryCandidate]:
        with self.session() as session:
            statement = (
                select(MemoryItemTable)
                .where(MemoryItemTable.task_id == task_id)
                .order_by(MemoryItemTable.created_at.asc())
            )
            rows = session.exec(statement).all()
            return [MemoryCandidate.model_validate_json(row.payload_json) for row in rows]

    def rag_count(self) -> int:
        with self.session() as session:
            return len(session.exec(select(RagChunkTable)).all())

    def replace_rag_chunks(self, chunks: list[RagChunk]) -> None:
        with self.session() as session:
            session.exec(text("DELETE FROM rag_chunks_fts"))
            for row in session.exec(select(RagChunkTable)).all():
                session.delete(row)
            session.commit()
            for chunk in chunks:
                session.add(
                    RagChunkTable(
                        chunk_id=chunk.chunk_id,
                        doc_id=chunk.doc_id,
                        source_path=chunk.source_path,
                        title=chunk.title,
                        heading_path_json=_dump_json(chunk.heading_path),
                        content=chunk.content,
                        chunk_hash=chunk.chunk_hash,
                        updated_at=chunk.updated_at,
                    )
                )
            session.commit()
            for chunk in chunks:
                session.execute(
                    text(
                        "INSERT INTO rag_chunks_fts(chunk_id, title, content, source_path) "
                        "VALUES (:chunk_id, :title, :content, :source_path)"
                    ),
                    [
                        {
                            "chunk_id": chunk.chunk_id,
                            "title": chunk.title,
                            "content": chunk.content,
                            "source_path": chunk.source_path,
                        }
                    ],
                )
            session.commit()

    def save_rag_manifest(self, manifest: RagIndexManifest) -> None:
        with self.session() as session:
            for row in session.exec(select(RagManifestTable)).all():
                session.delete(row)
            session.add(RagManifestTable(id=manifest.manifest_id, payload_json=manifest.model_dump_json(), created_at=manifest.built_at))
            session.commit()

    def get_rag_manifest(self) -> RagIndexManifest | None:
        with self.session() as session:
            statement = select(RagManifestTable).order_by(RagManifestTable.created_at.desc())
            row = session.exec(statement).first()
            return RagIndexManifest.model_validate_json(row.payload_json) if row is not None else None

    def search_rag(self, query: str, limit: int = 5, source_path_prefix: str | None = None) -> list[RagChunk]:
        tokens = re.findall(r"[A-Za-z0-9_\u4e00-\u9fff]+", query)
        sanitized = " ".join(tokens)
        if not sanitized:
            return []
        with self.session() as session:
            try:
                rows = session.execute(
                    text(
                        "SELECT chunk_id FROM rag_chunks_fts "
                        "WHERE rag_chunks_fts MATCH :query ORDER BY bm25(rag_chunks_fts) LIMIT :limit"
                    ),
                    {"query": sanitized, "limit": limit * 4},
                ).all()
            except Exception:
                rows = session.execute(
                    text(
                        "SELECT chunk_id FROM rag_chunks "
                        "WHERE title LIKE :query OR content LIKE :query OR source_path LIKE :query "
                        "LIMIT :limit"
                    ),
                    {"query": f"%{tokens[0]}%", "limit": limit * 4},
                ).all()
            chunk_ids = [row[0] for row in rows]
            if not chunk_ids:
                return []
            statement = select(RagChunkTable).where(RagChunkTable.chunk_id.in_(chunk_ids))
            chunks = session.exec(statement).all()
            by_id = {chunk.chunk_id: chunk for chunk in chunks}
            ordered: list[RagChunk] = []
            seen_chunks: set[str] = set()
            for chunk_id in chunk_ids:
                row = by_id.get(chunk_id)
                if row is None or chunk_id in seen_chunks:
                    continue
                if source_path_prefix and not row.source_path.startswith(source_path_prefix):
                    continue
                seen_chunks.add(chunk_id)
                ordered.append(
                    RagChunk(
                        chunk_id=row.chunk_id,
                        doc_id=row.doc_id,
                        source_path=row.source_path,
                        title=row.title,
                        heading_path=_load_json(row.heading_path_json, []),
                        content=row.content,
                        chunk_hash=row.chunk_hash,
                        updated_at=row.updated_at,
                    )
                )
                if len(ordered) >= limit:
                    break
            return ordered

    def open_rag_chunk(self, chunk_id: str) -> RagChunk | None:
        with self.session() as session:
            row = session.get(RagChunkTable, chunk_id)
            if row is None:
                return None
            return RagChunk(
                chunk_id=row.chunk_id,
                doc_id=row.doc_id,
                source_path=row.source_path,
                title=row.title,
                heading_path=_load_json(row.heading_path_json, []),
                content=row.content,
                chunk_hash=row.chunk_hash,
                updated_at=row.updated_at,
            )

    def list_rag_chunks(self, limit: int = 10) -> list[RagChunk]:
        with self.session() as session:
            statement = select(RagChunkTable).order_by(RagChunkTable.chunk_id.asc()).limit(limit)
            rows = session.exec(statement).all()
            return [
                RagChunk(
                    chunk_id=row.chunk_id,
                    doc_id=row.doc_id,
                    source_path=row.source_path,
                    title=row.title,
                    heading_path=_load_json(row.heading_path_json, []),
                    content=row.content,
                    chunk_hash=row.chunk_hash,
                    updated_at=row.updated_at,
                )
                for row in rows
            ]

    def save_llm_call_meta(self, meta: LLMCallMeta) -> None:
        self._save_payload(LLMCallMetaTable(id=meta.call_id, task_id=meta.task_id, payload_json=meta.model_dump_json(), created_at=meta.created_at))

    def list_llm_call_meta(self, task_id: str) -> list[LLMCallMeta]:
        with self.session() as session:
            statement = (
                select(LLMCallMetaTable)
                .where(LLMCallMetaTable.task_id == task_id)
                .order_by(LLMCallMetaTable.created_at.asc())
            )
            rows = session.exec(statement).all()
            return [LLMCallMeta.model_validate_json(row.payload_json) for row in rows]

    def save_graph_checkpoint(self, checkpoint: GraphCheckpointMeta) -> None:
        self._save_payload(GraphCheckpointMetaTable(id=checkpoint.checkpoint_id, task_id=checkpoint.task_id, payload_json=checkpoint.model_dump_json(), created_at=checkpoint.created_at))

    def latest_graph_checkpoint(self, task_id: str) -> GraphCheckpointMeta | None:
        return self._latest_payload(GraphCheckpointMetaTable, task_id, GraphCheckpointMeta)

    def get_task_summary(self, task_id: str) -> TaskSummary:
        record = self.get_task_record(task_id)
        return TaskSummary(
            id=record.id,
            user_request=record.user_request,
            normalized_goal=record.normalized_goal,
            scenario=record.scenario,
            status=TaskStatus(record.status),
            created_at=record.created_at,
            updated_at=record.updated_at,
            claimed_by=record.claimed_by,
            lease_until=record.lease_until,
        )

    def list_tasks(self) -> list[TaskSummary]:
        with self.session() as session:
            rows = session.exec(select(TaskTable).order_by(TaskTable.created_at.desc())).all()
            return [
                TaskSummary(
                    id=row.id,
                    user_request=row.user_request,
                    normalized_goal=row.normalized_goal,
                    scenario=row.scenario,
                    status=TaskStatus(row.status),
                    created_at=row.created_at,
                    updated_at=row.updated_at,
                    claimed_by=row.claimed_by,
                    lease_until=row.lease_until,
                )
                for row in rows
            ]

    def task_timeline(self, task_id: str) -> list[TimelineEvent]:
        events = self.list_audit_events(task_id)
        for event in self.list_execution_events(task_id):
            detail = " ".join(event.command) if event.command else (event.tool_name or event.phase)
            events.append(
                TimelineEvent(
                    event_id=event.event_id,
                    event_type="EXECUTION",
                    title=f"{event.phase} {event.action_id}",
                    detail=detail,
                    status=event.status,
                    created_at=event.created_at,
                    payload=event.model_dump(mode="json"),
                )
            )
        return sorted(events, key=lambda item: _to_aware(item.created_at))

    def get_task_detail(self, task_id: str) -> TaskDetail:
        record = self.get_task_record(task_id)
        report = UserReport.model_validate_json(record.report_json) if record.report_json else None
        audit_summary = AuditSummary.model_validate_json(record.audit_summary_json) if record.audit_summary_json else None
        graph_state = GraphStateData.model_validate_json(record.graph_state_json) if record.graph_state_json else None
        current_review = self.latest_review(task_id)
        execution_events = self.list_execution_events(task_id)
        artifact_refs = [
            ArtifactRef(
                event_id=event.event_id,
                stdout_ref=event.stdout_ref,
                stderr_ref=event.stderr_ref,
                stdout_hash=event.stdout_hash,
                stderr_hash=event.stderr_hash,
            )
            for event in execution_events
        ]
        return TaskDetail(
            id=record.id,
            user_request=record.user_request,
            normalized_goal=record.normalized_goal,
            scenario=record.scenario,
            status=TaskStatus(record.status),
            created_at=record.created_at,
            updated_at=record.updated_at,
            claimed_by=record.claimed_by,
            lease_until=record.lease_until,
            host_context=_load_json(record.host_context_json, {}),
            graph_state=graph_state,
            current_plan=self.latest_plan(task_id),
            current_review=current_review,
            approval_request=self.latest_approval_request(task_id),
            approval=self.latest_approval(task_id),
            report=report,
            audit_summary=audit_summary,
            memory_candidates=self.list_memory_candidates(task_id),
            latest_events=self.task_timeline(task_id),
            artifact_refs=artifact_refs,
            llm_runs=self.list_llm_call_meta(task_id),
            action_runs=self.list_action_runs(task_id),
            action_reviews=current_review.action_reviews if current_review else [],
            evidence_preview=graph_state.build_evidence_pack() if graph_state else None,
        )

    def _save_payload(self, record: SQLModel) -> None:
        with self.session() as session:
            session.add(record)
            session.commit()

    def _latest_payload(self, table_model: type[SQLModel], task_id: str, output_model: type[Any]) -> Any | None:
        with self.session() as session:
            statement = select(table_model).where(table_model.task_id == task_id).order_by(table_model.created_at.desc())  # type: ignore[attr-defined]
            row = session.exec(statement).first()
            return output_model.model_validate_json(row.payload_json) if row is not None else None
