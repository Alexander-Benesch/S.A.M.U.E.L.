"""Planning-Skeleton-Integration ueber den realen Adapter (#433)."""

from __future__ import annotations

from pathlib import Path

import pytest

from samuel.adapters.skeleton.python_ast import PythonASTBuilder
from samuel.core.attribution import COMMENT_PREFIX
from samuel.core.bus import Bus
from samuel.core.commands import PlanIssueCommand
from samuel.core.config import FileConfig
from samuel.core.test_runner import VerifierRunnerPolicy
from samuel.slices.planning.handler import (
    PlanningHandler,
    _collect_plan_skeleton,
    _plan_test_symbols,
    _render_plan_skeleton,
    _serialize_plan_skeleton,
)
from samuel.slices.planning.tests.test_handler import GOOD_PLAN, MockLLM, MockSCM, _collect_events


def _revising_llm(draft: str, correction: str) -> MockLLM:
    class CorrectingLLM(MockLLM):
        def complete(self, messages, **kwargs):
            if self.call_count:
                self._text = correction
            return super().complete(messages, **kwargs)

    return CorrectingLLM(draft)


@pytest.mark.parametrize("enabled", [True, False])
def test_planner_receives_effective_inline_attribution_for_draft_and_retry(enabled: bool) -> None:
    config = FileConfig(Path(__file__).resolve().parents[1] / "config")
    config.set_override("features.llm_attribution", enabled)
    bus = Bus()
    bus.config = config
    llm = MockLLM(GOOD_PLAN.replace("test_handler — Tests grün", "tests/test_handler.py — Tests"))
    PlanningHandler(bus, scm=MockSCM(), llm=llm).handle(PlanIssueCommand(issue_number=42))

    assert len(llm.prompts) == 2
    for prompt in llm.prompts:
        assert "schreibt ein abschließendes LF" in prompt
        assert "keine zusätzliche Leerzeile" in prompt
        if enabled:
            assert ", ".join(sorted(COMMENT_PREFIX)) in prompt
            assert "keine Gesamtzeilenzahl" in prompt
            assert "bitte um Klärung" in prompt
        else:
            assert "Inline-Attribution ist deaktiviert" in prompt
            assert "Inline-Attribution ist aktiv" not in prompt


def test_planner_receives_health_assertions_and_distinguishes_browser_evidence(tmp_path) -> None:
    path = tmp_path / "tests/api/test_health.py"
    path.parent.mkdir(parents=True)
    path.write_text(
        'def test_health_endpoint(client):\n    response = client.get("/health")\n'
        '    assert response.json() == {"status": "ok"}\n'
    )
    llm = MockLLM(GOOD_PLAN)
    handler = PlanningHandler(
        Bus(), scm=MockSCM(), llm=llm, project_root=tmp_path, skeleton_builders=[PythonASTBuilder()]
    )
    handler.handle(PlanIssueCommand(issue_number=42))
    prompt = llm.prompts[0]
    assert 'client.get("/health")' in prompt
    assert 'assert response.json() == {"status": "ok"}' in prompt
    assert "bestehender Regressionstest bleibt grün" in prompt
    assert "belegt für sich keine Darstellung im Browser" in prompt


def test_real_python_builder_populates_planning_context(tmp_path) -> None:
    source = tmp_path / "module.py"
    source.write_text(
        "def real_planning_symbol():\n    pass\n\ndef unrelated_symbol():\n    pass\n",
    )

    skeleton = _collect_plan_skeleton([PythonASTBuilder()], tmp_path)
    rendered = _render_plan_skeleton(skeleton, ["real_planning_symbol"])
    serialized = _serialize_plan_skeleton(skeleton)

    assert "module.py" in skeleton
    assert "real_planning_symbol" in rendered
    assert "unrelated_symbol" not in rendered
    assert serialized is not None
    assert {entry["name"] for entry in serialized["module.py"]} == {
        "real_planning_symbol",
        "unrelated_symbol",
    }


def test_pet_file_retry_uses_project_symbols_and_runner_binding(tmp_path) -> None:
    path = tmp_path / "tests/unit/test_pet.py"
    path.parent.mkdir(parents=True)
    path.write_text(
        "def test_pet_grows():\n    assert True\n\nclass TestPet:\n    def test_limit(self): pass\n"
    )
    (tmp_path / "handler.py").write_text("def handle(): return True\n")
    rejected = "tests/unit/test_pet.py — bestehende Pet-Tests bleiben grün (keine Regression durch CSS-Änderung)"
    bad = GOOD_PLAN.replace("test_handler — Tests grün", rejected)
    fixed = GOOD_PLAN.replace("test_handler — Tests grün", "test_pet_grows — Regression")

    bus = Bus()
    events = _collect_events(bus)
    llm = _revising_llm(bad, fixed)
    handler = PlanningHandler(
        bus,
        scm=MockSCM(),
        llm=llm,
        project_root=tmp_path,
        plan_approval_required=True,
        skeleton_builders=[PythonASTBuilder()],
        test_runner_policy=VerifierRunnerPolicy("fixture", "pytest -q -k {test}", 60),
    )
    handler.handle(PlanIssueCommand(issue_number=42))
    assert len(llm.prompts) == 2
    retry = llm.prompts[1]
    assert "test name rejected: tests/unit/test_pet.py" in retry
    assert "tests/unit/test_pet.py: test_pet_grows" in retry
    assert all("TestPet.test_limit" in prompt for prompt in llm.prompts)
    assert "einschließlich HTML und CSS" in retry
    assert "bloßer Dateipfad ist kein TEST-Selektor" in retry
    assert "tests/test_x.py::TestClass::test_y" not in retry
    assert any(e.name == "PlanPosted" and e.payload["awaiting_approval"] for e in events)


def test_plan_test_symbols_preserve_classes_and_skip_local_helpers(tmp_path) -> None:
    path = tmp_path / "test_pet.py"
    path.write_text(
        "class TestPet:\n"
        "    def test_limit(self):\n"
        "        def test_helper(): pass\n"
        "    class TestAge:\n"
        "        async def test_limit(self): pass\n"
        "def test_limit(): pass\n"
    )
    assert _plan_test_symbols(PythonASTBuilder().extract(path)) == [
        "TestPet.test_limit",
        "TestPet.TestAge.test_limit",
        "test_limit",
    ]


def test_healthcheck_render_claim_retries_before_human_approval(tmp_path: Path) -> None:
    source = tmp_path / "tests/api/test_health.py"
    source.parent.mkdir(parents=True)
    source.write_text(
        "def test_health_endpoint():\n"
        "    with TestClient(app) as client:\n"
        "        response = client.get('/health')\n"
        "    assert response.status_code == 200\n"
        "    assert response.json() == {'status': 'ok'}\n"
    )
    selector = "tests/api/test_health.py::test_health_endpoint"
    bad = GOOD_PLAN.replace(
        "test_handler — Tests grün",
        f"{selector} — bestehender Regressionstest bleibt grün (Template rendert weiterhin).",
    )
    revised = bad.replace(" (Template rendert weiterhin)", "")
    bus = Bus()
    events = _collect_events(bus)
    llm = _revising_llm(bad, revised)
    handler = PlanningHandler(
        bus, scm=MockSCM(), llm=llm, project_root=tmp_path, plan_approval_required=True
    )
    handler.handle(PlanIssueCommand(issue_number=42))
    assert len(llm.prompts) == 2
    assert "Assertions prüfen nur HTTP-Status oder JSON" in llm.prompts[1]
    assert sum(e.name == "PlanPosted" and e.payload["awaiting_approval"] for e in events) == 1


@pytest.mark.parametrize(
    ("text", "extra_check", "edit_test", "fails"),
    [
        ("Die Seite wird gerendert.", "", False, True),
        ("JSON bleibt korrekt; prüft keine Browserdarstellung.", "", False, False),
        ("Das Layout wird manuell geprüft.", "", False, False),
        (
            "Die Seite wird gerendert.",
            "    assert page.locator('footer').is_visible()\n",
            False,
            False,
        ),
        ("Die Seite wird gerendert.", "", True, False),
    ],
)
def test_bound_http_claim_tracks_selected_test_only(
    tmp_path: Path, text: str, extra_check: str, edit_test: bool, fails: bool
) -> None:
    from samuel.core.acceptance import parse_acceptance_contract
    from samuel.slices.planning.http_evidence import http_test_claim_failures

    path = "test_app.py"
    (tmp_path / path).write_text(
        "def test_page(page):\n"
        "    assert page.locator('footer').is_visible()\n"
        "def test_api(client, page):\n"
        "    response = client.get('/example')\n"
        "    assert response.json() == {'ok': True}\n" + extra_check
    )
    plan = GOOD_PLAN.replace("test_handler — Tests grün", f"{path}::test_api — {text}")
    criterion = next(c for c in parse_acceptance_contract(plan).criteria if c.tag == "TEST")
    assert (
        bool(http_test_claim_failures([criterion], tmp_path, {path} if edit_test else set()))
        == fails
    )


def test_dotted_http_check_uses_the_bound_method(tmp_path: Path) -> None:
    from samuel.core.acceptance import parse_acceptance_contract
    from samuel.slices.planning.http_evidence import http_test_claim_failures

    (tmp_path / "test_app.py").write_text(
        "class TestAPI:\n"
        "    def test_api(self):\n"
        "        response = self.client.get('/health')\n"
        "        assert response.json() == {'ok': True}\n"
    )
    plan = GOOD_PLAN.replace(
        "test_handler — Tests grün", "test_app.TestAPI.test_api — Template rendert."
    )
    tests = [c for c in parse_acceptance_contract(plan).criteria if c.tag == "TEST"]
    assert http_test_claim_failures(tests, tmp_path, set())


def test_html_status_smoke_test_can_describe_server_side_rendering(tmp_path: Path) -> None:
    from samuel.core.acceptance import parse_acceptance_contract
    from samuel.slices.planning.http_evidence import http_test_claim_failures

    (tmp_path / "test_app.py").write_text(
        "def test_home(client):\n"
        "    response = client.get('/')\n"
        "    assert response.status_code == 200\n"
    )
    plan = GOOD_PLAN.replace(
        "test_handler — Tests grün", "test_app.py::test_home — Template rendert."
    )
    tests = [c for c in parse_acceptance_contract(plan).criteria if c.tag == "TEST"]
    assert not http_test_claim_failures(tests, tmp_path, set())
