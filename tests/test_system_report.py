"""Cross-layer checks on isolated data only."""

from __future__ import annotations

import logging
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier

import pytest

from samuel.adapters.diagnostics import Diagnostics
from samuel.adapters.function_trace import directory, function_id
from samuel.adapters.system_log import Journal
from samuel.core.bus import Bus
from samuel.core.commands import PlanIssueCommand
from samuel.core.errors import gate_diagnostic_code
from samuel.core.events import Event, PlanBlocked, PlanPosted
from samuel.core.logging import attach_audit_diagnostics, setup_logging

SECRET = "PRIVATE-DO-NOT-INCLUDE"


def test_function_directory_is_unambiguous_and_contains_runtime_code() -> None:
    entries = list(directory())
    assert len(entries) > 2000 and len(dict(entries)) == len(entries)
    assert "gate_diagnostic_code" in dict(entries)[function_id(gate_diagnostic_code.__code__)]
    source = Path(gate_diagnostic_code.__code__.co_filename)
    module = compile(source.read_bytes(), str(source), "exec", dont_inherit=True)
    assert "<module>" in dict(entries)[function_id(module)]


@pytest.mark.parametrize("level", ["INFO", "DEBUG", "ERROR"])
def test_calls_and_outcomes_are_separate(tmp_path: Path, level: str) -> None:
    bus = Bus()
    bus.system_diagnostics = d = Diagnostics(tmp_path, level)

    def handler(cmd):
        gate_diagnostic_code("9", SECRET)
        bus.publish(PlanBlocked(payload={"reason": SECRET}))
        return SECRET

    bus.register_command("PlanIssue", handler)
    try:
        assert bus.send(PlanIssueCommand(issue_number=23, correlation_id=SECRET)) == SECRET
        status = d.snapshot(None, details=True)
        assert not status["trace_failed"]
        assert status["monitoring"] == (level == "DEBUG")
        attempt = next(a for a, s in status["attempts"] if "SAM-40000" in s)
        report = d.snapshot(attempt, details=True)["report"]
        assert "SAM-40004 BLOCKED" in report and "SAM-40000 RETURN" in report
        key = function_id(gate_diagnostic_code.__code__)
        assert (f"{key} START" in report) == (level == "DEBUG")
        assert (f"{key} RETURN" in report) == (level == "DEBUG")
        assert SECRET not in report and SECRET not in str(d.journal.recent())
        assert not d.snapshot(attempt, details=False)["report"]
    finally:
        bus.close()
    assert d.trace.tool is None


def test_debug_unknown_exception_and_shutdown(tmp_path: Path) -> None:
    from samuel.build_info import product_tag

    for level in ("DEBUG", "INFO", "DEBUG"):
        d = Diagnostics(tmp_path, level)
        try:
            with d.command("Implement"):
                token = d.lane.attempt
                with pytest.raises(ValueError):
                    product_tag(SECRET)
            report = d.snapshot(token, details=True)["report"]
            assert ("UNWIND" in report) == (level == "DEBUG")
            assert SECRET not in report
        finally:
            d.close()


def test_parallel_attempts_are_isolated_after_restart(tmp_path: Path) -> None:
    barrier = Barrier(2)
    d = Diagnostics(tmp_path, "DEBUG")

    def record(event: str) -> str:
        with d.command("PlanIssue"):
            barrier.wait(timeout=5)
            d.outcome(event)
            return d.lane.attempt

    try:
        with ThreadPoolExecutor(max_workers=2) as pool:
            one, two = pool.map(record, ["PlanBlocked", "PlanPosted"])
    finally:
        d.close()
    d = Diagnostics(tmp_path, "INFO")
    try:
        first = d.snapshot(one, details=True)["report"]
        second = d.snapshot(two, details=True)["report"]
        assert one != two and "BLOCKED" in first and "POSTED" not in first
        assert "POSTED" in second and "BLOCKED" not in second
        assert one not in second and two not in first
    finally:
        d.close()


def test_rotation_retention_and_bad_lines(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    journal = Journal(tmp_path / "diagnostics")
    line = b"1797535383708 1234567890abcdef unknown INFO SAM-40004 BLOCKED 0\n"
    journal.limit = len(line) * 2
    journal.capacity = 4 * len(line)
    # Converting the segment timestamp back to float loses a fraction of a microsecond.
    now = 1797535383.0000489
    monkeypatch.setattr(time, "time", lambda: now)
    journal.append(line)
    now += 12 * 3600
    journal.append(line)
    assert len(list(journal.directory.glob("*.gz"))) == 1
    assert len(journal.recent()[0]) == 2
    for _ in range(10):
        now += 1
        journal.append(line * 2)
        assert journal.recent()[1] <= journal.capacity
    now += 7 * 86400
    assert journal.recent() == ([], 0, False)
    journal.append(SECRET.encode() + b"\n")
    rows, _, gap = journal.recent()
    assert not rows and gap


def test_storage_failure_leaves_command_and_event_intact(tmp_path: Path) -> None:
    other = tmp_path / "untouched"
    other.mkdir()
    (tmp_path / "diagnostics").symlink_to(other)
    bus = Bus()
    bus.system_diagnostics = d = Diagnostics(tmp_path, "DEBUG")
    events: list[Event] = []
    bus.subscribe("*", events.append)

    def approved(cmd):
        bus.publish(PlanPosted())
        return 42

    bus.register_command("PlanIssue", approved)
    try:
        assert bus.send(PlanIssueCommand()) == 42
        assert [e.name for e in events] == ["PlanPosted"]
        status = d.snapshot(None, details=True)
        assert d.write_failed and status["read_failed"]
        assert status["write_error"] == "SAM-10006" and status["error"] == "SAM-10007"
        assert not list(other.iterdir())
    finally:
        bus.close()


def test_warning_bridge_does_not_forward_diagnostic_rows(tmp_path: Path) -> None:
    bus = Bus()
    events: list[Event] = []
    bus.subscribe("*", events.append)
    setup_logging("DEBUG")
    bus.audit_diagnostic_handler = attach_audit_diagnostics(bus)
    bus.system_diagnostics = d = Diagnostics(tmp_path, "DEBUG")
    try:
        marker = "example-4711"
        logging.getLogger("samuel.example").warning("warning %s", marker)
        d.outcome("PlanBlocked")
        assert [e.name for e in events] == ["DiagnosticRaised"]
        rows, _, gap = d.journal.recent()
        assert not gap
        assert "SAM-10002 WARNING" in str(rows) and marker not in str(rows)
    finally:
        bus.close()


@pytest.mark.parametrize("case", ["linked", "duplicate", "external"])
def test_planning_discloses_missing_anchor_without_source_or_audit(
    tmp_path: Path, case: str
) -> None:
    from samuel.adapters.skeleton.registry import SKELETON_BUILDERS
    from samuel.core.config import FileConfig
    from samuel.core.types import Issue
    from samuel.slices.ac_verification.handler import ACVerificationHandler
    from samuel.slices.planning.handler import PlanningHandler
    from samuel.slices.planning.tests.test_handler import MockLLM, MockSCM

    html, css = "app/templates/index.html", "app/static/css/style.css"
    project = tmp_path / "project"
    for filename in (html, css):
        (project / filename).parent.mkdir(parents=True)
    href = "https://example.invalid/style.css" if case == "external" else "/static/css/style.css"
    (project / html).write_text(
        f'<link rel="stylesheet" href="{href}">\n' + "\n" * 157 + "<button>Test</button>"
    )
    if case == "duplicate":
        (project / html).with_name("other.html").write_bytes((project / html).read_bytes())
    if case == "external":
        with (project / html).open("a") as source:
            source.write("<p>Wähle deine Farbe</p>")
    (project / css).write_text("\n" * 282 + "button { color: red }")
    bus = Bus()
    bus.config = FileConfig(Path(__file__).parents[1] / "config")
    bus.register_command("VerifyAC", ACVerificationHandler(bus, project_root=project).handle)
    request = Issue(
        10,
        "Hintergrundfarbe ändern",
        "ich möchte eine kleine Farbauswahl als button haben. "
        + SECRET
        + (" Siehe „Wähle deine Farbe“." if case == "external" else ""),
        "open",
    )
    plan = (
        "## Analyse\nFarbauswahl unten rechts.\n### Änderungsscope\nScope-Schema: 1\n"
        f"- [FILE] `{html}`\n- [FILE] `{css}`\nArchitecture-Expansion: disabled\n"
        f"### Akzeptanzkriterien\n- [ ] [DIFF] `{html}`\n- [ ] [DIFF] `{css}`\n"
    )
    handler = PlanningHandler(
        bus,
        scm=MockSCM(request),
        llm=MockLLM(plan),
        project_root=project,
        skeleton_builders=list(SKELETON_BUILDERS.values()),
        plan_approval_required=False,
    )
    bus.register_command("PlanIssue", handler.handle)
    bus.system_diagnostics = d = Diagnostics(tmp_path, "DEBUG")
    try:
        bus.send(PlanIssueCommand(issue_number=10))
        attempts = d.snapshot(None, details=True)["attempts"]
        token = next(t for t, s in attempts if "SAM-40000" in s)
        report = d.snapshot(token, details=True)["report"]
        recorded = {row.split()[4] for row in report.splitlines() if " F-" in row}
        assert recorded and recorded <= dict(directory()).keys()
        if case == "linked":
            assert "SAM-40001 POSTED" in report
            assert not any(
                key in report for key in ("SAM-40004", "SAM-40006", "SAM-40007", "SAM-40008")
            )
        else:
            assert "SAM-40004 BLOCKED" in report and "SAM-40001 POSTED" not in report
            assert (
                "SAM-40006 SKIPPED" if case == "duplicate" else "SAM-40007 UNAVAILABLE"
            ) in report
        assert not any(term in report for term in (SECRET, html, css, "button"))
    finally:
        bus.close()


def test_gate_outcomes_distinguish_error_retry_and_pending(tmp_path: Path) -> None:
    d = Diagnostics(tmp_path, "INFO")
    try:
        with d.command("Evaluate"):
            token = d.lane.attempt
            for status in ("start", "error", "start", "passed"):
                d.gate("7b", status)
            d.gate(11, "manual_pending")
            d.gate(SECRET, "failed")
        report = d.snapshot(token, details=True)["report"]
        assert report.count("G-7b START") == 2
        assert (
            report.index("G-7b ERROR")
            < report.index("G-7b PASSED")
            < report.index("G-11 MANUAL_PENDING")
        )
        assert SECRET not in report
    finally:
        d.close()


def test_monitoring_errors_expose_only_fixed_codes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from samuel.adapters.function_trace import FunctionTrace

    def fail(*args):
        raise RuntimeError(SECRET)

    monkeypatch.setattr(FunctionTrace, "start", fail)
    d = Diagnostics(tmp_path, "DEBUG")
    try:
        status = d.snapshot(None, details=True)
        assert status["trace_failed"] and status["trace_error"] == "SAM-10001"
        assert not status["monitoring"] and SECRET not in str(status)
        d.trace.sink = fail
        d.trace._callback("START")(gate_diagnostic_code.__code__)
        d._record(SECRET, "START")
        status = d.snapshot(None, details=True)
        assert status["trace_error"] == "SAM-10004" and status["write_error"] == "SAM-10005"
        assert SECRET not in str(status) and SECRET not in str(d.journal.recent())
    finally:
        d.close()
