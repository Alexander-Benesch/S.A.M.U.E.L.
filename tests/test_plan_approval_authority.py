from __future__ import annotations

import hashlib
import hmac
import json
from dataclasses import replace
from pathlib import Path

import pytest

from samuel.adapters.api.webhooks import WebhookIngressAdapter
from samuel.adapters.state.sqlite import SQLiteStateStore
from samuel.core.acceptance import (
    PLAN_APPROVAL_AUTHORITY_KIND,
    AcceptanceApproval,
    AcceptanceContract,
    ClarificationBasis,
    ClarificationRequest,
    PlanApprovalAuthorityError,
    PlanningSourceSnapshot,
    PlanRevocation,
    comment_body_digest,
    comment_revision,
    issue_revision_digest,
    parse_acceptance_contract,
    persist_plan_approval,
    persist_plan_approval_with_status,
    render_clarification_basis,
    render_clarification_request,
    render_plan_revocation,
    render_planning_source,
    resolve_plan_approval,
    text_digest,
)
from samuel.core.bus import Bus
from samuel.core.commands import CreatePRCommand
from samuel.core.evaluation_subject import EvaluationSubject
from samuel.core.events import Event
from samuel.core.state import StateStoreError, WorkflowBudgetAdmissionRecord
from samuel.core.types import Comment, GateContext, Issue, Label, SCMLabelEvent
from samuel.slices.pr_gates.gates import gate_7b_contract_scope, gate_11_ac_verification
from samuel.slices.pr_gates.handler import PRGatesHandler


class _SCM:
    repository_identity = "owner/repo"

    def __init__(self, *, base_sha: str, issue: Issue, event: SCMLabelEvent) -> None:
        self.base_sha = base_sha
        self.issue = issue
        self.event = event

    def get_issue(self, number: int) -> Issue:
        assert number == self.issue.number
        return self.issue

    def resolve_ref(self, ref: str) -> str:
        assert ref == "main"
        return self.base_sha

    def get_label_events(self, number: int, label: str) -> list[SCMLabelEvent]:
        assert number == self.issue.number
        assert label in {"", "status:approved"}
        return [self.event]


def _state(tmp_path: Path) -> SQLiteStateStore:
    mountinfo = tmp_path / "mountinfo"
    mountinfo.write_text(
        f"36 25 0:32 / {tmp_path} rw,relatime - ext4 device rw\n",
        encoding="utf-8",
    )
    return SQLiteStateStore(tmp_path / "state", mountinfo_path=mountinfo)


def _fixture() -> tuple[
    str,
    Issue,
    Comment,
    AcceptanceContract,
    AcceptanceApproval,
    SCMLabelEvent,
]:
    base_sha = "a" * 40
    issue = Issue(
        42,
        "Durable approval",
        "Human approval must survive MANUAL pending.",
        "open",
        labels=[Label(1, "status:failed")],
    )
    source = PlanningSourceSnapshot(
        schema_version=1,
        repository="owner/repo",
        base_ref="main",
        base_sha=base_sha,
        issue_digest=issue_revision_digest(
            number=issue.number,
            title=issue.title,
            body=issue.body,
        ),
    )
    plan = Comment(
        71,
        "## Plan\n### Akzeptanzkriterien\n- [ ] [MANUAL] Human verifies candidate\n\n"
        + render_planning_source(source),
        "samuel",
        "2026-09-25T10:00:00Z",
    )
    contract = parse_acceptance_contract(plan.body)
    event = SCMLabelEvent(
        source_id="gitea-timeline:72",
        label="status:approved",
        actor="alice",
        actor_type="human",
        timestamp="2026-09-25T10:01:00Z",
    )
    approval = AcceptanceApproval(
        state="approved",
        actor="alice",
        method="status:approved/polling",
        source_id="plan:71;gitea-timeline:72",
        approved_at=event.timestamp,
        contract_hash=contract.contract_hash,
        plan_comment_id=plan.id,
    )
    return base_sha, issue, plan, contract, approval, event


@pytest.fixture
def clarified_plan() -> tuple[_SCM, list[Comment], AcceptanceContract, AcceptanceApproval]:
    base_sha, issue, plan, original, approval, event = _fixture()
    assert original.source_snapshot is not None
    request = ClarificationRequest(
        1, "clr-label", 1, original.source_snapshot.digest, event.timestamp, ("Welcher Text?",)
    )
    question = Comment(69, render_clarification_request(request), "samuel", "2026-09-25T09:50:00Z")
    answer = Comment(
        70, "S.A.M.U.E.L.-Klärung: clr-label/R1\n1. Pflegefenster", "alice", "2026-09-25T09:55:00Z"
    )
    basis = ClarificationBasis(
        1,
        request.series_key,
        request.source_digest,
        (
            {
                "round_number": 1,
                "questions": list(request.questions),
                "question_comment_id": question.id,
                "question_digest": comment_body_digest(question),
                "question_revision": comment_revision(question),
                "answers": ["Pflegefenster"],
                "answer_comment_id": answer.id,
                "answer_digest": comment_body_digest(answer),
                "answer_actor": answer.user,
                "answer_created_at": answer.created_at,
                "answer_revision": comment_revision(answer),
            },
        ),
    )
    scope = "### Änderungsscope\nScope-Schema: 1\n- [FILE] `app/etikett.txt`\nArchitecture-Expansion: disabled"
    plan = replace(
        plan, body=plan.body + "\n\n" + scope + "\n\n" + render_clarification_basis(basis)
    )
    contract = parse_acceptance_contract(plan.body)
    assert contract.schema_version == 3
    return (
        _SCM(base_sha=base_sha, issue=issue, event=event),
        [question, answer, plan],
        contract,
        replace(approval, contract_hash=contract.contract_hash),
    )


@pytest.mark.parametrize("changed", ["app/etikett.txt", "app/anderer.txt"])
def test_clarified_contract_enforces_approved_scope(clarified_plan, changed: str) -> None:
    scm, comments, contract, _ = clarified_plan
    subject = EvaluationSubject(
        "owner/repo",
        scm.base_sha,
        "b" * 40,
        contract.contract_hash,
        "test.v1",
        "sha256:" + "d" * 64,
    )
    result = gate_7b_contract_scope(
        GateContext(
            scm.issue.number,
            "samuel/issue-42",
            [changed],
            "+Pflegefenster",
            plan_comment=comments[-1].body,
            subject=subject,
            acceptance_contract=contract.as_dict(),
        )
    )
    if changed == "app/etikett.txt":
        assert result.status == "passed"
    else:
        assert result.status == "failed"
        assert result.tool and result.tool["out_of_scope"] == [changed]


@pytest.mark.parametrize(
    ("case", "status"),
    [
        ("pending", "manual_pending"),
        ("receipt", "passed"),
        ("stale_receipt", "missing_evidence"),
        ("missing_basis", "error"),
        ("future_version", "error"),
        ("missing_source", "missing_evidence"),
    ],
)
def test_gate11_handles_clarified_contract_and_receipt(
    clarified_plan, case: str, status: str
) -> None:
    scm, comments, contract, approval = clarified_plan
    bound = contract.with_approval(approval).as_dict()
    subject = EvaluationSubject(
        "owner/repo",
        scm.base_sha,
        "b" * 40,
        contract.contract_hash,
        "test.v1",
        "sha256:" + "d" * 64,
    )
    criterion = contract.criteria[0].criterion_id
    receipt = {
        "criterion_id": criterion,
        "contract_hash": contract.contract_hash,
        "head_sha": subject.head_sha,
        "actor": "alice",
        "source_id": "comment:90",
    }
    if case == "missing_basis":
        bound["clarification_basis"] = None
    if case == "missing_source":
        bound["source_snapshot"] = None
    if case == "future_version":
        bound["schema_version"] = 4
    if case == "stale_receipt":
        receipt["head_sha"] = "c" * 40
    result = {
        "criterion_id": criterion,
        "status": "manual_pending" if case == "pending" else "passed",
        "tag": "MANUAL",
        "evidence": None if case == "pending" else {"human_receipt": receipt},
    }
    ctx = GateContext(
        scm.issue.number,
        "samuel/issue-42",
        ["app/etikett.txt"],
        "+Pflegefenster",
        plan_comment=comments[-1].body,
        subject=subject,
        acceptance_evidence={
            "schema_version": 1,
            "evaluation_subject": subject.as_dict(),
            "contract": bound,
            "results": [result],
        },
    )
    assert gate_11_ac_verification(ctx).status == status


@pytest.mark.parametrize("edit", [False, True])
def test_clarified_approval_rechecks_answer(clarified_plan, tmp_path: Path, edit: bool) -> None:
    scm, comments, contract, approval = clarified_plan
    state = _state(tmp_path)
    persist_plan_approval(
        state.authority,
        repository="owner/repo",
        issue_number=scm.issue.number,
        contract=contract,
        approval=approval,
        transport="authenticated_scm_polling",
    )
    if edit:
        comments[1] = replace(comments[1], body=comments[1].body + " geändert")
        with pytest.raises(PlanApprovalAuthorityError) as raised:
            resolve_plan_approval(
                state.authority,
                scm=scm,
                repository="owner/repo",
                issue_number=scm.issue.number,
                plan_comment=comments[-1],
                contract=contract,
                comments=comments,
            )
        assert raised.value.code == "clarification_answer_edited"
    else:
        assert (
            resolve_plan_approval(
                state.authority,
                scm=scm,
                repository="owner/repo",
                issue_number=scm.issue.number,
                plan_comment=comments[-1],
                contract=contract,
                comments=comments,
            )
            == approval
        )


def test_clarified_plan_requires_human_approval(clarified_plan) -> None:
    scm, comments, contract, approval = clarified_plan
    automatic = replace(approval, actor="samuel:planning-policy", method="plan_validated")
    cmd = CreatePRCommand(
        issue_number=scm.issue.number, payload={"acceptance_approval": automatic.as_dict()}
    )
    handler = PRGatesHandler(Bus())
    assert handler._contract_approval(cmd, contract, comments[-1], comments).state == "unapproved"


def test_durable_approval_survives_status_projection_and_restart(tmp_path: Path) -> None:
    base_sha, issue, plan, contract, approval, event = _fixture()
    state = _state(tmp_path)
    persisted = persist_plan_approval(
        state.authority,
        repository="owner/repo",
        issue_number=issue.number,
        contract=contract,  # type: ignore[arg-type]
        approval=approval,
        transport="authenticated_scm_polling",
    )
    assert persisted.kind == PLAN_APPROVAL_AUTHORITY_KIND

    # The mutable projection has moved to failed and no approved label remains.
    assert {label.name for label in issue.labels} == {"status:failed"}
    restarted = _state(tmp_path)
    resolved = resolve_plan_approval(
        restarted.authority,
        scm=_SCM(base_sha=base_sha, issue=issue, event=event),  # type: ignore[arg-type]
        repository="owner/repo",
        issue_number=issue.number,
        plan_comment=plan,
        contract=contract,  # type: ignore[arg-type]
        comments=[plan],
        expected_base_sha=base_sha,
    )
    assert resolved == approval


def test_replan_revokes_durable_approval(tmp_path: Path) -> None:
    base_sha, issue, plan, contract, approval, event = _fixture()
    state = _state(tmp_path)
    persist_plan_approval(
        state.authority,
        repository="owner/repo",
        issue_number=issue.number,
        contract=contract,  # type: ignore[arg-type]
        approval=approval,
        transport="authenticated_scm_polling",
    )
    revocation = PlanRevocation(
        schema_version=1,
        plan_comment_id=plan.id,
        contract_hash=contract.contract_hash,  # type: ignore[attr-defined]
        reason_digest=text_digest("new requirements"),
        revoked_at="2026-09-25T10:02:00Z",
        actor="operator:local-cli",
    )
    revocation_comment = Comment(
        73,
        render_plan_revocation(revocation),
        plan.user,
        revocation.revoked_at,
    )

    with pytest.raises(PlanApprovalAuthorityError) as exc:
        resolve_plan_approval(
            state.authority,
            scm=_SCM(base_sha=base_sha, issue=issue, event=event),  # type: ignore[arg-type]
            repository="owner/repo",
            issue_number=issue.number,
            plan_comment=plan,
            contract=contract,  # type: ignore[arg-type]
            comments=[plan, revocation_comment],
        )
    assert exc.value.code == "plan_approval_revoked_or_superseded"


@pytest.mark.parametrize("change", ["contract", "subject", "source", "event"])
def test_foreign_or_stale_approval_blocks(tmp_path: Path, change: str) -> None:
    base_sha, issue, plan, contract, approval, event = _fixture()
    state = _state(tmp_path)
    persist_plan_approval(
        state.authority,
        repository="owner/repo",
        issue_number=issue.number,
        contract=contract,  # type: ignore[arg-type]
        approval=approval,
        transport="authenticated_scm_polling",
    )
    repository = "other/repo" if change == "subject" else "owner/repo"
    used_contract = contract
    if change == "contract":
        used_contract = parse_acceptance_contract(
            "## Plan\n### Akzeptanzkriterien\n- [ ] [MANUAL] Different contract"
        )
    scm = _SCM(base_sha=("b" * 40 if change == "source" else base_sha), issue=issue, event=event)
    if change == "event":
        scm.event = SCMLabelEvent(
            source_id="gitea-timeline:999",
            label="status:approved",
            actor="alice",
            actor_type="human",
            timestamp=event.timestamp,
        )

    with pytest.raises(PlanApprovalAuthorityError):
        resolve_plan_approval(
            state.authority,
            scm=scm,  # type: ignore[arg-type]
            repository=repository,
            issue_number=issue.number,
            plan_comment=plan,
            contract=used_contract,  # type: ignore[arg-type]
            comments=[plan],
        )


def test_missing_authority_and_label_alone_cannot_fabricate_approval(tmp_path: Path) -> None:
    base_sha, issue, plan, contract, _approval, event = _fixture()
    state = _state(tmp_path)
    issue.labels = [Label(2, "status:approved")]

    with pytest.raises(PlanApprovalAuthorityError) as exc:
        resolve_plan_approval(
            state.authority,
            scm=_SCM(base_sha=base_sha, issue=issue, event=event),  # type: ignore[arg-type]
            repository="owner/repo",
            issue_number=issue.number,
            plan_comment=plan,
            contract=contract,  # type: ignore[arg-type]
            comments=[plan],
        )
    assert exc.value.code == "plan_approval_authority_missing"


def test_approval_replay_is_idempotent_and_different_receipt_conflicts(tmp_path: Path) -> None:
    _base_sha, issue, _plan, contract, approval, _event = _fixture()
    state = _state(tmp_path)
    first, first_created = persist_plan_approval_with_status(
        state.authority,
        repository="owner/repo",
        issue_number=issue.number,
        contract=contract,  # type: ignore[arg-type]
        approval=approval,
        transport="authenticated_scm_polling",
    )
    second, second_created = persist_plan_approval_with_status(
        state.authority,
        repository="owner/repo",
        issue_number=issue.number,
        contract=contract,  # type: ignore[arg-type]
        approval=approval,
        transport="authenticated_scm_polling",
    )
    assert first_created is True
    assert second_created is False
    assert first.payload == second.payload
    assert (
        len(
            [
                record
                for record in state.authority.list_authority_records()
                if record.kind == first.kind
            ]
        )
        == 1
    )

    changed = AcceptanceApproval(
        state="approved",
        actor="bob",
        method=approval.method,
        source_id="plan:71;gitea-timeline:74",
        approved_at="2026-09-25T10:03:00Z",
        contract_hash=approval.contract_hash,
        plan_comment_id=approval.plan_comment_id,
    )
    with pytest.raises(StateStoreError) as exc:
        persist_plan_approval(
            state.authority,
            repository="owner/repo",
            issue_number=issue.number,
            contract=contract,  # type: ignore[arg-type]
            approval=changed,
            transport="authenticated_scm_polling",
        )
    assert exc.value.code == "plan_approval_replay_conflict"


@pytest.mark.parametrize("first_transport", ["signed_webhook", "authenticated_scm_polling"])
def test_same_label_decision_replays_across_webhook_and_polling(
    tmp_path: Path,
    first_transport: str,
) -> None:
    _base_sha, issue, _plan, contract, polling, _event = _fixture()
    state = _state(tmp_path)
    webhook = AcceptanceApproval(
        state="approved",
        actor=polling.actor,
        method="status:approved",
        source_id="plan:71;label:9:2026-09-25T10:01:00Z",
        approved_at=polling.approved_at,
        contract_hash=polling.contract_hash,
        plan_comment_id=polling.plan_comment_id,
    )
    first = webhook if first_transport == "signed_webhook" else polling
    second = polling if first_transport == "signed_webhook" else webhook
    second_transport = (
        "authenticated_scm_polling" if first_transport == "signed_webhook" else "signed_webhook"
    )

    persisted = persist_plan_approval(
        state.authority,
        repository="owner/repo",
        issue_number=issue.number,
        contract=contract,  # type: ignore[arg-type]
        approval=first,
        transport=first_transport,
    )
    replayed = persist_plan_approval(
        state.authority,
        repository="owner/repo",
        issue_number=issue.number,
        contract=contract,  # type: ignore[arg-type]
        approval=second,
        transport=second_transport,
    )

    assert replayed == persisted
    assert replayed.payload["approval"] == first.as_dict()
    assert len(state.authority.list_authority_records()) == 1


def test_changed_source_on_same_transport_is_not_treated_as_cross_channel_replay(
    tmp_path: Path,
) -> None:
    _base_sha, issue, _plan, contract, approval, _event = _fixture()
    state = _state(tmp_path)
    persist_plan_approval(
        state.authority,
        repository="owner/repo",
        issue_number=issue.number,
        contract=contract,  # type: ignore[arg-type]
        approval=approval,
        transport="authenticated_scm_polling",
    )
    changed_source = replace(approval, source_id="plan:71;gitea-timeline:999")

    with pytest.raises(StateStoreError) as exc:
        persist_plan_approval(
            state.authority,
            repository="owner/repo",
            issue_number=issue.number,
            contract=contract,  # type: ignore[arg-type]
            approval=changed_source,
            transport="authenticated_scm_polling",
        )

    assert exc.value.code == "plan_approval_replay_conflict"


def test_signed_webhook_materializes_same_durable_authority(tmp_path: Path) -> None:
    state = _state(tmp_path)
    plan = Comment(
        71,
        "## Plan\n### Akzeptanzkriterien\n- [ ] [DIFF] candidate.py",
        "samuel",
        "2026-09-25T10:00:00Z",
    )
    contract = parse_acceptance_contract(plan.body)

    class WebhookSCM:
        repository_identity = "owner/repo"

        def get_comments(self, number: int) -> list[Comment]:
            assert number == 42
            return [plan]

    admission = WorkflowBudgetAdmissionRecord(
        admission_key="webhook-plan-42",
        repository="owner/repo",
        issue_number=42,
        invocation_digest="sha256:" + "1" * 64,
        source_digest="sha256:" + "2" * 64,
        policy_digest="sha256:" + "3" * 64,
        correlation_id="planning-42",
        token_limit=1000,
    )
    state.authority.put_budget_admission(admission)
    state.authority.bind_budget_plan(
        admission.admission_key,
        plan_contract_hash=contract.contract_hash,
        plan_comment_id=plan.id,
    )
    bus = Bus()
    bus.scm = WebhookSCM()
    bus.authority_state_store = state.authority
    events: list[Event] = []
    bus.subscribe("*", events.append)
    secret = "synthetic-webhook-secret"
    adapter = WebhookIngressAdapter(bus, secret=secret, bot_user="samuel")
    payload = {
        "issue": {
            "number": 42,
            "updated_at": "2026-09-25T10:01:00Z",
            "labels": [{"name": "status:plan"}],
        },
        "label": {"id": 9, "name": "status:approved"},
        "sender": {"login": "alice"},
    }
    body = json.dumps(payload, separators=(",", ":")).encode()
    signature = "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()

    result = adapter.handle_webhook("issue-labeled", payload, signature, raw_body=body)

    assert result["action"] == "plan_approved"
    approved = next(event for event in events if event.name == "PlanApproved")
    record = next(
        row
        for row in state.authority.list_authority_records()
        if row.kind == PLAN_APPROVAL_AUTHORITY_KIND
    )
    assert record.payload["approval"] == approved.payload["acceptance_approval"]
    assert record.payload["source"]["transport"] == "signed_webhook"


@pytest.mark.parametrize("operation", ["add", "remove"])
def test_signed_webhook_timeline_source_is_revalidated_as_label_addition(
    tmp_path: Path,
    operation: str,
) -> None:
    base_sha, issue, plan, contract, polling, event = _fixture()
    event = SCMLabelEvent(
        source_id=event.source_id,
        label=event.label,
        actor=event.actor,
        actor_type=event.actor_type,
        timestamp=event.timestamp,
        operation=operation,
    )
    approval = replace(
        polling,
        method="status:approved",
        source_id=(
            f"plan:{plan.id};{event.source_id};delivery:aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
        ),
    )
    state = _state(tmp_path)
    persist_plan_approval(
        state.authority,
        repository="owner/repo",
        issue_number=issue.number,
        contract=contract,  # type: ignore[arg-type]
        approval=approval,
        transport="signed_webhook",
    )

    if operation == "add":
        assert (
            resolve_plan_approval(
                state.authority,
                scm=_SCM(base_sha=base_sha, issue=issue, event=event),  # type: ignore[arg-type]
                repository="owner/repo",
                issue_number=issue.number,
                plan_comment=plan,
                contract=contract,  # type: ignore[arg-type]
                comments=[plan],
            )
            == approval
        )
    else:
        with pytest.raises(PlanApprovalAuthorityError) as exc:
            resolve_plan_approval(
                state.authority,
                scm=_SCM(base_sha=base_sha, issue=issue, event=event),  # type: ignore[arg-type]
                repository="owner/repo",
                issue_number=issue.number,
                plan_comment=plan,
                contract=contract,  # type: ignore[arg-type]
                comments=[plan],
            )
        assert exc.value.code == "plan_approval_source_stale"


@pytest.mark.parametrize("drift", ["base", "issue"])
def test_approval_diagnostic_explains_source_drift_without_webhook_repair(tmp_path, drift):
    from samuel.core.approval_diagnostics import snapshot

    base_sha, issue, plan, contract, approval, event = _fixture()
    state = _state(tmp_path)
    persist_plan_approval(
        state.authority,
        repository="owner/repo",
        issue_number=issue.number,
        contract=contract,  # type: ignore[arg-type]
        approval=approval,
        transport="authenticated_scm_polling",
    )

    class ReadbackSCM(_SCM):
        def get_comments(self, number: int) -> list[Comment]:
            assert number == self.issue.number
            return [plan]

    scm = ReadbackSCM(base_sha=base_sha, issue=issue, event=event)
    before = snapshot(scm=scm, authority=state.authority, projections=None, issue=issue.number)  # type: ignore[arg-type]
    assert before["status"] == "accepted"
    if drift == "base":
        scm.base_sha = "b" * 40
        scm.issue = replace(issue, state="closed")
    else:
        scm.issue = replace(issue, body=issue.body + " Source edited.")
    after = snapshot(scm=scm, authority=state.authority, projections=None, issue=issue.number)  # type: ignore[arg-type]
    assert after["status"] == "unknown"
    assert after["reason_code"] == "plan_approval_source_revision_mismatch"
    assert after["label_is_authority"] is False
    assert after["contract_hash"] == contract.contract_hash
    assert "Basisrevision" in after["next_action"]
    assert "abgeschlossen" in after["next_action"]
    assert "Webhook" not in after["next_action"]


def test_unavailable_approval_source_keeps_transport_diagnostic(tmp_path):
    from samuel.core.approval_diagnostics import snapshot

    base_sha, issue, plan, contract, approval, event = _fixture()
    state = _state(tmp_path)
    persist_plan_approval(
        state.authority,
        repository="owner/repo",
        issue_number=issue.number,
        contract=contract,  # type: ignore[arg-type]
        approval=approval,
        transport="authenticated_scm_polling",
    )

    class UnavailableSCM(_SCM):
        def get_comments(self, number: int) -> list[Comment]:
            return [plan]

        def resolve_ref(self, ref: str) -> str:
            raise ConnectionError("synthetic unavailable SCM source")

    result = snapshot(
        scm=UnavailableSCM(base_sha=base_sha, issue=issue, event=event),  # type: ignore[arg-type]
        authority=state.authority,
        projections=None,
        issue=issue.number,
    )
    assert result["status"] == "unknown"
    assert result["reason_code"] == "plan_approval_source_revision_unavailable"
    assert "Erreichbarkeit" in result["next_action"]
