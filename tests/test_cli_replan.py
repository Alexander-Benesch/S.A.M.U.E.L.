from __future__ import annotations

import argparse

import pytest

from samuel.cli import _cmd_replan, _cmd_run
from samuel.core.bus import Bus
from samuel.core.events import Event, PlanBlocked, PlanPosted, PlanReplanRejected


def test_run_returns_nonzero_when_active_plan_blocks_replanning(capsys) -> None:
    bus = Bus()
    bus.subscribe(
        "IssueReady",
        lambda event: bus.publish(
            PlanReplanRejected(
                payload={"issue": 42, "reason": "active_plan_requires_explicit_replan"},
                correlation_id=event.correlation_id,
            )
        ),
    )

    result = _cmd_run(bus, argparse.Namespace(issue=42))

    assert result == 1
    assert "samuel replan" in capsys.readouterr().err


def test_run_with_revoked_plan_reports_recovery_status(capsys) -> None:
    bus = Bus()
    bus.subscribe(
        "IssueReady",
        lambda event: bus.publish(
            PlanReplanRejected(
                payload={"issue": 42, "reason": "revoked_plan_requires_explicit_replan"},
                correlation_id=event.correlation_id,
            )
        ),
    )
    assert _cmd_run(bus, argparse.Namespace(issue=42)) == 1
    message = capsys.readouterr().err
    assert "revoked_plan_requires_explicit_replan" in message
    assert "samuel recovery inspect 42" in message
    assert "aktiven Plan" not in message


def test_run_returns_nonzero_for_own_plan_block_and_redacts_reason(capsys) -> None:
    bus = Bus()
    bus.subscribe(
        "IssueReady",
        lambda event: bus.publish(
            PlanBlocked(
                payload={
                    "issue": 42,
                    "reason": "provider blocked sk-abcdefghijklmnopqrstuvwxyz123456",
                },
                correlation_id=event.correlation_id,
            )
        ),
    )

    result = _cmd_run(bus, argparse.Namespace(issue=42))

    assert result == 1
    stderr = capsys.readouterr().err
    assert "Planung für Issue #42 blockiert" in stderr
    assert "***REDACTED***" in stderr
    assert "sk-abcdefghijklmnopqrstuvwxyz123456" not in stderr


def test_run_ignores_foreign_terminal_events_and_returns_zero(capsys) -> None:
    bus = Bus()

    def publish_foreign_events(event) -> None:
        bus.publish(
            PlanBlocked(
                payload={"issue": 7, "reason": "other_issue"},
                correlation_id=event.correlation_id,
            )
        )
        bus.publish(
            PlanBlocked(
                payload={"issue": 42, "reason": "other_invocation"},
                correlation_id="foreign-invocation",
            )
        )
        bus.publish(
            PlanReplanRejected(
                payload={"issue": 42, "reason": "other_invocation"},
                correlation_id="foreign-invocation",
            )
        )
        bus.publish(
            PlanPosted(
                payload={"issue": 42, "plan_comment_id": 17},
                correlation_id=event.correlation_id,
            )
        )

    bus.subscribe("IssueReady", publish_foreign_events)

    result = _cmd_run(bus, argparse.Namespace(issue=42))

    assert result == 0
    assert capsys.readouterr().err == ""


def test_replan_dispatches_required_reason() -> None:
    bus = Bus()
    captured = []

    def handle_replan(command):
        captured.append(command)
        return {"score": 100}

    bus.register_command("ReplanIssue", handle_replan)

    result = _cmd_replan(
        bus,
        argparse.Namespace(issue=42, reason="Plan ist unvollständig"),
    )

    assert result == 0
    assert captured[0].issue_number == 42
    assert captured[0].reason == "Plan ist unvollständig"


@pytest.mark.parametrize("labels_first", [True, False])
def test_run_preserves_active_plan_labels_through_complete_bus_path(
    labels_first: bool, capsys
) -> None:
    from unittest.mock import Mock

    from samuel.core.ports import ILLMProvider, IVersionControl
    from samuel.core.types import Comment, Issue, Label
    from samuel.core.workflow import WorkflowEngine
    from samuel.slices.labels.handler import LabelsHandler
    from samuel.slices.planning.handler import PlanningHandler

    scm = Mock(spec=IVersionControl)
    plan = Comment(17, "## Plan\nAgent-Metadaten\n- [ ] [DIFF] safe.py", "samuel")
    scm.get_comments.return_value = [plan]
    scm.get_issue.return_value = Issue(
        42, "Existing task", "Body", "open", [Label(1, "status:plan"), Label(2, "status:approved")]
    )
    llm = Mock(spec=ILLMProvider)
    bus = Bus()
    bus.register_command("PlanIssue", PlanningHandler(bus, scm=scm, llm=llm).handle)
    labels = LabelsHandler(bus, scm=scm)
    if labels_first:
        labels.register()
    WorkflowEngine(bus, {"steps": [{"on": "IssueReady", "send": "PlanIssue"}]})
    if not labels_first:
        labels.register()

    assert _cmd_run(bus, argparse.Namespace(issue=42)) == 1
    assert "samuel replan" in capsys.readouterr().err
    scm.swap_label.assert_not_called()
    scm.post_comment.assert_not_called()
    llm.complete.assert_not_called()
    assert scm.get_comments.return_value == [plan]


@pytest.mark.parametrize("review_first", [False, True])
def test_run_reports_own_review_stop_after_creation(capsys, review_first: bool) -> None:
    bus = Bus()

    def workflow(event: Event) -> None:
        names = ["PRCreated", "ReviewBlocked"]
        for name in reversed(names) if review_first else names:
            bus.publish(
                Event(
                    name=name,
                    correlation_id=event.correlation_id,
                    payload={
                        "issue": 42,
                        "review_required": True,
                        "reason_code": "review_contract_invalid",
                        "reason": "untrusted model payload",
                    },
                )
            )

    bus.subscribe("IssueReady", workflow)
    assert _cmd_run(bus, argparse.Namespace(issue=42)) == 1
    error = capsys.readouterr().err
    assert "ReviewBlocked" in error and "review_contract_invalid" in error
    assert "samuel recovery inspect 42" in error
    assert "untrusted model payload" not in error


@pytest.mark.parametrize(
    ("events", "exit_code"),
    [
        (["WorkflowAborted"], 1),
        (["WorkflowBlocked"], 1),
        (["PRCreationFailed"], 1),
        (["GateFailed", "PRCreated", "ReviewCompleted"], 0),
        (["GateEvaluationCompleted"], 0),
        (["PRCreated", "ReviewBlocked", "PRMerged"], 0),
    ],
)
def test_run_observes_only_own_terminal_outcome(capsys, events: list[str], exit_code: int) -> None:
    bus = Bus()

    def workflow(event: Event) -> None:
        for issue, correlation in ((7, event.correlation_id), (42, "another")):
            bus.publish(
                Event(name="ReviewBlocked", payload={"issue": issue}, correlation_id=correlation)
            )
        for name in events:
            bus.publish(
                Event(
                    name=name,
                    correlation_id=event.correlation_id,
                    payload={
                        "issue": 42,
                        "manual_pending": True,
                        "reason_code": "untrusted code",
                    },
                )
            )

    bus.subscribe("IssueReady", workflow)
    assert _cmd_run(bus, argparse.Namespace(issue=42)) == exit_code
    error = capsys.readouterr().err
    assert "untrusted code" not in error
    if not exit_code:
        assert not error
