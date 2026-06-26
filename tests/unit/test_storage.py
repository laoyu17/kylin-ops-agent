from kylin_ops_agent.domain import (
    Action,
    ActionReview,
    ActionReviewVerdict,
    ActionRun,
    ActionRunStatus,
    ActionType,
    ExpectedEffect,
    MemoryCandidate,
    OperationPlan,
    ReviewDecision,
    Decision,
    RiskLevel,
)


def test_plan_roundtrip(repo):
    plan = OperationPlan(
        task_id="task_1",
        scenario="disk_diagnosis",
        summary="test",
        actions=[
            Action(
                type=ActionType.SHELL,
                argv=["df", "-h"],
                expected_effect=ExpectedEffect.READ_ONLY,
                reason="check",
            )
        ],
    )
    repo.save_plan(plan)
    loaded = repo.latest_plan("task_1")
    assert loaded is not None
    assert loaded.actions[0].argv == ["df", "-h"]


def test_memory_candidate_requires_existing_event(repo):
    memory = MemoryCandidate(
        task_id="task_1",
        memory_type="incident_summary",
        host_id="test-host",
        title="demo",
        summary="demo",
        source_event_ids=["missing_event"],
    )
    try:
        repo.save_memory_candidate(memory)
    except ValueError as exc:
        assert "missing source event ids" in str(exc)
    else:
        raise AssertionError("expected missing source event validation")


def test_ensure_action_runs_preserves_approved_pending_state(repo):
    task_id = "task_preserve_approved"
    action = Action(
        action_id="act_delete_logs",
        type=ActionType.TOOL,
        tool_name="file.delete",
        tool_args={"path": "/var/tmp/kylin-agent-sim/logs/app-access.log"},
        expected_effect=ExpectedEffect.MUTATING,
        reason="cleanup test log",
    )
    plan = OperationPlan(
        plan_id="plan_preserve_approved",
        task_id=task_id,
        scenario="disk_diagnosis",
        summary="cleanup test logs",
        actions=[action],
    )
    review = ReviewDecision(
        review_id="review_preserve_approved",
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

    repo.ensure_action_runs(plan, review)
    repo.activate_approved_action_runs(task_id, [action.action_id])
    repo.ensure_action_runs(plan, review)

    action_run = repo.get_action_run(task_id, action.action_id)
    assert action_run is not None
    assert action_run.status == ActionRunStatus.PENDING


def test_claim_action_run_returns_none_for_already_claimed_running_action(repo):
    task_id = "task_running_claim"
    action = Action(
        action_id="act_running_claim",
        type=ActionType.SHELL,
        argv=["df", "-h"],
        expected_effect=ExpectedEffect.READ_ONLY,
        reason="inspect disk",
    )
    plan = OperationPlan(
        plan_id="plan_running_claim",
        task_id=task_id,
        scenario="disk_diagnosis",
        summary="inspect disk",
        actions=[action],
    )
    review = ReviewDecision(
        review_id="review_running_claim",
        task_id=task_id,
        decision=Decision.LOW,
        risk_level=RiskLevel.LOW,
        reason_summary="safe",
        needs_user_approval=False,
        action_reviews=[
            ActionReview(
                action_id=action.action_id,
                verdict=ActionReviewVerdict.ALLOW,
                reason="readonly allowed",
            )
        ],
        approved_action_ids=[action.action_id],
        action_hashes={action.action_id: action.hash},
    )

    repo.ensure_action_runs(plan, review)
    first = repo.claim_action_run(task_id, action.action_id, "worker-a")
    second = repo.claim_action_run(task_id, action.action_id, "worker-b")

    assert first is not None
    assert second is None
