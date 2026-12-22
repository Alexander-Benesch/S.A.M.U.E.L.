"""Run the real planner, registry, verification and candidate context on local trees."""

from __future__ import annotations

from pathlib import Path

import pytest

from samuel.adapters.skeleton.registry import SKELETON_BUILDERS
from samuel.core.acceptance import AcceptanceContract, parse_acceptance_contract
from samuel.core.bus import Bus
from samuel.core.commands import PlanIssueCommand
from samuel.core.config import FileConfig
from samuel.core.types import Issue
from samuel.slices.ac_verification.handler import ACVerificationHandler, _check_grep_not
from samuel.slices.implementation.context_builder import build_full_context, resolve_slice_request
from samuel.slices.implementation.patch_parser import LinePatchApplier, parse_slice_requests
from samuel.slices.planning.handler import PlanningHandler, detect_scope_creep
from samuel.slices.planning.tests.test_handler import MockLLM, MockSCM, _collect_events


def _plan(*files: str, description: str = "Bearbeite die belegten Stellen.") -> str:
    return (
        "## Analyse\n"
        + description
        + "\n### Änderungsscope\nScope-Schema: 1\n"
        + "".join(f"- [FILE] `{p}`\n" for p in files)
        + "Architecture-Expansion: disabled\n### Akzeptanzkriterien\n"
        + "".join(f"- [ ] [DIFF] `{p}`\n" for p in files)
    )


def _run(root: Path, issue: Issue, plan: str, *, parsers: bool = True):
    bus = Bus()
    bus.config = FileConfig(Path(__file__).parents[1] / "config")
    assert bus.config.feature_flag("scope_guard")
    bus.register_command("VerifyAC", ACVerificationHandler(bus, project_root=root).handle)
    llm = MockLLM(plan)
    scm = MockSCM(issue)
    events = _collect_events(bus)
    handler = PlanningHandler(
        bus,
        scm=scm,
        llm=llm,
        project_root=root,
        skeleton_builders=list(SKELETON_BUILDERS.values()) if parsers else [],
        plan_approval_required=False,
    )
    handler.handle(PlanIssueCommand(issue_number=issue.number, correlation_id="assignment"))
    return {e.name: e.payload for e in events}, llm, scm


@pytest.mark.parametrize("linked", [True, False])
def test_colour_choice_from_business_request(tmp_path, linked):
    page = "app/templates/index.html"
    css = "app/static/css/style.css"
    (tmp_path / page).parent.mkdir(parents=True)
    (tmp_path / css).parent.mkdir(parents=True)
    href = (
        "{{ url_for('static', filename='css/style.css') }}"
        if linked
        else "https://example.invalid/style.css"
    )
    (tmp_path / page).write_text(
        f'<link rel="stylesheet" href="{href}">\n' + "\n" * 157 + "<button>Test</button>"
    )
    (tmp_path / css).write_text("body {background: linear-gradient(white, gray);}")
    issue = Issue(
        9,
        "Hiintergrundfarbe ändern",
        "ich möchte eine kleine Farbauswahl, Rot, Braum, Grün und standart als button haben.\nmit Klick darauf, soll die Hintergunrdfarbe entsprechend geändert werden.\ndie Farbauswahl soll unten rechts sein.",
        "open",
    )
    plan = (
        _plan(
            page,
            css,
            description="Farbauswahl mit vier Buttons unten rechts und Hintergrundwechsel per Klick.",
        )
        + '- [ ] [GREP] "Braun"\n- [ ] [GREP] "Standard"\n- [ ] [MANUAL] Sichtprüfung am Candidate: vier Buttons unten rechts — Begründung: Darstellung und Klickverhalten im Browser sind mit DIFF/GREP nicht beobachtbar.\n'
    )
    events, llm, scm = _run(tmp_path, issue, plan)
    if not linked:
        assert "PlanPosted" not in events and events["ScopeCreepDetected"]["files"] == [css]
        assert llm.call_count == 2
        return
    assert llm.call_count == 1 and events["PlanPosted"]["awaiting_approval"]
    contract = AcceptanceContract.from_dict(events["PlanValidated"]["acceptance_contract"])
    assert contract.inferred_scope and contract.approval.state == "unapproved"
    assert "L159" in scm.posted_comments[0][1] and "CSS-Regel" in scm.posted_comments[0][1]
    assert events["PlanContextLoaded"]["relevant_files_count"] == 2
    assert "linear-gradient" not in str(events["PlanContextLoaded"])


@pytest.mark.parametrize("parsers", [True, False])
@pytest.mark.parametrize(
    "case", ["linked", "remote", "comment", "wrong_rule", "wrong_element", "duplicate", "excluded"]
)
def test_shared_term_needs_one_verified_local_connection(tmp_path, parsers, case):
    page, css = "app/templates/index.html", "app/static/css/style.css"
    (tmp_path / page).parent.mkdir(parents=True)
    (tmp_path / css).parent.mkdir(parents=True)
    href = "{{ url_for('static', path='/css/style.css') }}"
    if case == "remote":
        href = "https://example.invalid/css/style.css"
    markup = (
        '<div id="button">Test</div>'
        if case == "wrong_element"
        else '<button type="submit">Test</button>'
    )
    html = "\n" * 12 + f'<link\n rel="stylesheet"\n href="{href}">\n' + "\n" * 143 + markup
    (tmp_path / page).write_text(html)
    if case == "duplicate":
        (tmp_path / "app/templates/other.html").write_text(html)
    rule = {
        "comment": "/* button {color: red} */\n.other-button {color: red}",
        "wrong_rule": ".button {color: red}",
    }.get(case, "button {color: red}")
    (tmp_path / css).write_text(
        "body {background: linear-gradient(white, gray);}\n" + "\n" * 281 + rule
    )
    body = (
        "ich möchte eine kleine Farbauswahl, Rot, Braum, Grün und standart als button haben.\n"
        "mit Klick darauf, soll die Hintergunrdfarbe entsprechend geändert werden.\n"
        "die Farbauswahl soll unten rechts sein."
    )
    if case == "excluded":
        body += f"\n`{css}` nicht ändern"
    plan = _plan(
        page,
        css,
        description=f"Einbindung: `{css}` in `{page}`:L15 `url_for('static', path='/css/style.css')`",
    ) + (
        '- [ ] [GREP] "data-bg-color"\n- [ ] [MANUAL] Sichtprüfung am Candidate: vier Buttons unten rechts — Begründung: Darstellung und Klickverhalten im Browser sind mit DIFF/GREP nicht beobachtbar.\n'
    )
    events, llm, scm = _run(
        tmp_path, Issue(10, "Hiintergrundfarbe ändern", body, "open"), plan, parsers=parsers
    )
    if case != "linked":
        assert "PlanPosted" not in events and "PlanBlocked" in events
        assert css in events["ScopeCreepDetected"]["files"]
        assert events["PlanRevised"]["reason"] == "scope_guard"
        assert llm.call_count == 2
        return
    assert llm.call_count == 1 and events["PlanPosted"]["awaiting_approval"]
    reasons = {v["path"]: v["reason"] for v in events["PlanContextLoaded"]["selection"]}
    assert "L159" in reasons[page] and "L283" in reasons[css]
    assert all(reason in scm.posted_comments[0][1] for reason in reasons.values())
    assert "linear-gradient" not in str(events["PlanContextLoaded"])
    assert events["PlanValidated"]["acceptance_contract"]["inferred_scope"]


@pytest.mark.parametrize("declaration", ["function abrechnen()", "function andere()"])
def test_shared_term_in_named_import_needs_corresponding_definition(tmp_path, declaration):
    (tmp_path / "main.zq").write_text('import { abrechnen } from "./preis.zq"\n')
    (tmp_path / "preis.zq").write_text(declaration + " { return 1; }\nabrechnen()")
    events, _, _ = _run(
        tmp_path,
        Issue(8, "Abrechnen korrigieren", "Beim Abrechnen diese Rundung prüfen.", "open"),
        _plan("main.zq", "preis.zq"),
        parsers=False,
    )
    if declaration == "function abrechnen()":
        assert events["PlanPosted"]["awaiting_approval"]
    else:
        assert "PlanBlocked" in events


@pytest.mark.parametrize("suffix", [".xyz", ".py", ""])
@pytest.mark.parametrize("size", [20480, 20481])
@pytest.mark.parametrize("valid", [True, False])
def test_path_and_symbol_are_bound_together(tmp_path, suffix, size, valid):
    name = "rechnung" + suffix
    code = "def berechnen(): return 1\n" if valid else "def andere(): return 1\n"
    (tmp_path / name).write_text(code.ljust(size))
    (tmp_path / "hilfe.py").write_text("def berechnen(): return 2\ndef call(): return berechnen()")
    plan = _plan(name, description=f"Ändere `berechnen()` in `{name}`.")
    events, llm, _ = _run(
        tmp_path,
        Issue(8, "Rundung korrigieren", f"In `{name}` die Rundung korrigieren.", "open"),
        plan,
    )
    assert ("PlanPosted" in events) == valid
    assert ("PlanBlocked" in events) != valid
    assert llm.call_count == (1 if valid else 2)


def test_unknown_language_new_module_has_bound_integration(tmp_path):
    (tmp_path / "main.zq").write_text("function zeitwert() { return 1; }\n")
    issue = Issue(
        6, "Zeitwert korrigieren", "Die Rundung führt bei Zeitwert zu einem Fehler.", "open"
    )
    for symbol, accepted in [("zeitwert", True), ("fremd", False)]:
        plan = _plan(
            "main.zq",
            "round.zq",
            description=f"Neue Datei für gemeinsame Rundung.\nEinbindung: `round.zq` in `main.zq`:L1 `{symbol}`",
        )
        events, _, _ = _run(tmp_path, issue, plan)
        assert ("PlanPosted" in events) == accepted


@pytest.mark.parametrize("separator", [" ", "\n"])
def test_separate_preservation_sentence_keeps_explicit_change(tmp_path, separator):
    target = "tests/test_start.py"
    (tmp_path / "tests").mkdir()
    (tmp_path / target).write_text("class TestList:\n    def test_existing_task(self): pass\n")
    body = (
        "Ergänze ausschließlich in tests/test_start.py den Test test_mobile_viewport."
        + separator
        + "Lass den bestehenden Test test_existing_task und die Anwendung unverändert."
    )
    plan = _plan(target, description="Ergänze test_mobile_viewport. Erhalte test_existing_task.")
    assert detect_scope_creep(plan, body) == []
    events, _, _ = _run(tmp_path, Issue(3, "Mobilansicht absichern", body, "open"), plan)
    assert "PlanPosted" in events
    assert "PlanBlocked" not in events


def test_separate_exclusion_still_overrides_context_and_previous_mention():
    css, other = "src/layout.css", "docs/layout.css"
    permitted = f"Ergänze die Regel in `{css}`."
    excluded = f"Lass `{other}` unverändert."
    body = f"{permitted} {excluded}"
    evidence = frozenset({css, other})
    assert detect_scope_creep(_plan(css), body, grounded_files=evidence) == []
    assert detect_scope_creep(_plan(other), body, grounded_files=evidence) == [other]
    for reason in (
        f"Lass `{css}` unverändert.",
        "Diese Datei nicht ändern.",
        "Nicht ändern.",
        "Diese Datei wegen legacy_layout nicht ändern.",
    ):
        body = f"{permitted} {reason}"
        assert detect_scope_creep(_plan(css), body, grounded_files=evidence) == [css]


@pytest.mark.parametrize("separator", [" ", "\n"])
@pytest.mark.parametrize(
    ("notice", "extra", "blocked"),
    [
        ("tests/test_preis.py nicht ändern.", "", None),
        ("`tests/test_preis.py` nicht ändern.", "", None),
        ("Diese Datei nicht ändern.", "", "preis.py"),
        ("tests/test_preis.py nicht ändern.", "[PATH] `tests/`", "tests/"),
        ("Prüfen mit tests/test_preis.py.", "[FILE] `tests/test_preis.py`", "tests/test_preis.py"),
        ("Prüfen mit tests/test_preis.py.", "", None),
    ],
)
def test_autonomous_plan_respects_test_references_and_exclusions(
    tmp_path, separator, notice, extra, blocked
):
    (tmp_path / "preis.py").write_text("endpreis = 1\n")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests/test_preis.py").write_text("def test_preis(): pass\n")
    body = "Ändere ausschließlich preis.py, damit der Endpreis stimmt." + separator + notice
    plan = _plan(
        "preis.py",
        description="In preis.py die Rundung korrigieren. Tests unverändert lassen. Prüfe tests/test_preis.py.",
    )
    if extra:
        plan = plan.replace("Architecture-Expansion:", f"- {extra}\nArchitecture-Expansion:")
    events, llm, _ = _run(tmp_path, Issue(12, "Endpreis korrigieren", body, "open"), plan)
    if blocked:
        assert events["ScopeCreepDetected"]["files"] == [blocked]
        assert "PlanPosted" not in events and "PlanBlocked" in events
        assert events["PlanRevised"]["reason"] == "scope_guard"
        assert llm.call_count == 2
    else:
        assert "PlanPosted" in events and not events["PlanPosted"]["awaiting_approval"]
        assert llm.call_count == 1


@pytest.mark.parametrize(
    "example",
    [
        "```md\n- [ ] [DIFF] old.py\n```",
        "> - [ ] [DIFF] old.py",
        "```md\n- [ ] [DIFF] old.py\n- [ ] [DIFF] another.py\n```",
        "> - [ ] [DIFF] old.py\n> - [ ] [TEST] tests/example.py::test_old",
        "    - [ ] [DIFF] old.py",
        "   > Ändere old.py.",
        "- ~~~\n  Ändere old.py.\n  ~~~",
    ],
)
def test_example_cannot_extend_an_automatic_assignment(tmp_path, example):
    for name in ("price.py", "old.py"):
        (tmp_path / name).write_text("value = 1\n")
    issue = Issue(12, "Rundung", f"Ändere die Rundung in price.py.\n\n{example}", "open")
    events, llm, _ = _run(tmp_path, issue, _plan("price.py", "old.py"))
    assert "PlanBlocked" in events and "PlanValidated" not in events
    assert "PlanPosted" not in events
    assert events["PlanRevised"]["reason"] == "scope_guard"
    assert llm.call_count == 2

    events, llm, _ = _run(tmp_path, issue, _plan("price.py"))
    assert not events["PlanPosted"]["awaiting_approval"]
    assert llm.call_count == 1

    # An independent instruction outside the example remains effective.
    issue = Issue(12, "Rundung", f"{issue.body}\n\nÄndere auch old.py.", "open")
    events, llm, _ = _run(tmp_path, issue, _plan("price.py", "old.py"))
    assert not events["PlanPosted"]["awaiting_approval"]
    assert llm.call_count == 1


def test_directory_scope_requires_the_directory_and_respects_protected_children():
    plan = _plan("tests/").replace("[FILE]", "[PATH]")
    allowed = "Ändere das Verzeichnis `tests/`."
    assert detect_scope_creep(plan, allowed) == []
    for issue in (
        "Ändere nur `tests/test_preis.py`.",
        "Prüfen mit `tests/`.",
        "Tests für den Endpreis ergänzen.",
        allowed + " tests/test_preis.py nicht ändern.",
        allowed + "\n## Nicht-Ziele\n`tests/anders.xyz`",
        allowed + " tests/anderes.rs nicht ändern.",
        "Ändere ausschließlich preis.py. Siehe tests/.",
        allowed + "\nPrüfen mit tests/test_preis.py.",
    ):
        assert detect_scope_creep(plan, issue, grounded_files=frozenset({"tests/"})) == ["tests/"]
    assert detect_scope_creep(
        _plan("tests/test_preis.py"), "Erweitere tests/test_preis.py. Lass `tests/` unverändert."
    ) == ["tests/test_preis.py"]


def test_test_command_does_not_authorize_mutation_or_cancel_a_separate_request():
    target = "tests/test_preis.py"
    plan = _plan(target)
    for check in (
        f"Prüfen mit {target}.",
        f"pytest {target}::test_preis",
        f"[TEST] `{target}`",
        f"Prüfe {target}.",
    ):
        assert detect_scope_creep(plan, check, grounded_files=frozenset({target})) == [target]
        assert detect_scope_creep(plan, f"Ändere {target}. {check}") == []


def test_only_named_targets_survive_an_explicit_file_limit():
    plan = _plan("preis.py", "tests/test_preis.py")
    for separator in (" ", "\n"):
        issue = "Ändere ausschließlich preis.py." + separator + "Fehler in tests/test_preis.py."
        assert detect_scope_creep(plan, issue) == ["tests/test_preis.py"]
    assert detect_scope_creep(plan, "Ändere ausschließlich preis.py und tests/test_preis.py.") == []
    assert detect_scope_creep(_plan("pytest.ini"), "Ändere `pytest.ini`.") == []


@pytest.mark.parametrize(
    ("body", "allowed"),
    [
        ("Ändere ausschließlich preis.py, damit tests/test_preis.py wieder besteht.", False),
        (
            "Ändere ausschließlich preis.py, um den Fehler aus tests/test_preis.py zu beheben.",
            False,
        ),
        ("Ändere preis.py. Führe anschließend tests/test_preis.py aus.", False),
        ("Siehe tests/test_preis.py und ändere nur preis.py.", False),
        ("Ändere nur `preis.py` (Beispiel tests/test_preis.py).", False),
        ("Ändere nur `preis.py`, `tests/test_preis.py`.", True),
        ("Ändere preis.py. tests/test_preis.py nur ausführen.", False),
        (
            "Ändere in preis.py nur die Rundung. Ergänze in tests/test_preis.py den fehlenden Test.",
            True,
        ),
        ("Ändere nur preis.py und tests/test_preis.py.", True),
    ],
)
def test_limit_targets_and_purpose_are_distinct(tmp_path, body, allowed):
    (tmp_path / "preis.py").write_text("endpreis = 1\n")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests/test_preis.py").write_text("def test_preis(): pass\n")
    plan = _plan("preis.py", "tests/test_preis.py", description="Endpreis korrigieren und testen.")
    events, llm, _ = _run(tmp_path, Issue(12, "Endpreis korrigieren", body, "open"), plan)
    if allowed:
        assert "PlanPosted" in events and llm.call_count == 1
    else:
        assert "PlanPosted" not in events and llm.call_count == 2
        assert events["ScopeCreepDetected"]["files"] == ["tests/test_preis.py"]


def test_negative_and_partial_references():
    plan = _plan("archive/index.xyz")
    assert detect_scope_creep(plan, "Preisindex korrigieren") == ["archive/index.xyz"]
    for body in [
        "`archive/index.xyz` unverändert lassen",
        "## Nicht-Ziele\n`archive/index.xyz`",
        "Nur als Referenz `archive/index.xyz`",
    ]:
        assert detect_scope_creep(plan, body, grounded_files=frozenset({"archive/index.xyz"})) == [
            "archive/index.xyz"
        ]


def test_exact_context_and_bounded_slices(tmp_path):
    name = "Rechnung neu.äö"
    (tmp_path / name).write_text("berechnen()\n" + "x" * 70000)
    for n in range(10):
        (tmp_path / f"other{n}.py").write_text("pass")
    body = " ".join(f"`other{n}.py`" for n in range(10))
    plan = _plan(name)
    ctx = build_full_context(
        issue_number=1,
        issue_title="Rundung",
        issue_body=body,
        plan_text=plan,
        project_root=tmp_path,
        contract=parse_acceptance_contract(plan),
    )
    assert name in ctx["plan_files"] and "berechnen()" in ctx["relevant_files"]
    assert "other0" not in ctx["relevant_files"] and len(ctx["relevant_files"]) < 2000
    assert parse_slice_requests(f"SLICE: {name}:1-2") == [(name, 1, 2)]
    (tmp_path / ".env").write_text("VERTRAULICH")
    (tmp_path / "alias").symlink_to(tmp_path / ".env")
    for path in [".env", "alias", "../outside", "./" + name]:
        assert resolve_slice_request(tmp_path, path, 1, 1) is None
    assert not _check_grep_not("needle", None)["passed"]
    (tmp_path / "bad.py").write_bytes(b"\xff")
    assert not _check_grep_not("needle", tmp_path)["passed"]


@pytest.mark.parametrize(
    "patch", [{"search": "alte Zeile"}, {"type": "replace_lines", "lines": [2, 2]}]
)
def test_candidate_preserves_bytes_and_final_newline(tmp_path, patch):
    file = tmp_path / "text.custom"
    original = b"\xef\xbb\xbfAnfang \t\r\nalte Zeile\r\nEnde  "
    file.write_bytes(original)
    LinePatchApplier().apply(file, [dict(patch, replace="neu")])
    assert file.read_bytes() == original.replace(b"alte Zeile", b"neu")


@pytest.mark.parametrize(
    "items",
    [
        [
            ("tsx", "export function View() { return <section/>; }", "View"),
            ("js", "class Client {}", "Client"),
            ("ts", "function amount(): number { return 1 }", "amount"),
            ("jsx", "function Page(){return <b/>}", "Page"),
        ],
        [
            ("go", "package a\ntype Box struct{}\nfunc (b *Box) Open(){}", "Box.Open"),
            ("java", "class Demo { void run() {} }", "run"),
            ("css", "body { background: white; }", "background"),
            ("html", '<link href="theme.css">', "theme.css"),
        ],
    ],
)
def test_grammar_is_selected_per_file(tmp_path, items):
    for suffix, source, symbol in items + items[::-1]:
        path = tmp_path / ("sample." + suffix)
        path.write_text(source)
        builder = SKELETON_BUILDERS["." + suffix]
        assert symbol in {s.name for s in builder.extract(path)}


@pytest.mark.parametrize(
    "profile", ["watch", "standard", "self", "chat", "autonomous", "night", "patch"]
)
def test_profile_approval(profile):
    import json

    from samuel.core.events import PlanApproved, PlanValidated
    from samuel.core.workflow import WorkflowEngine

    definition = json.loads(
        (Path(__file__).parents[1] / "config/workflows" / (profile + ".json")).read_text()
    )
    for inferred in (True, False):
        bus = Bus()
        implemented: list[object] = []
        bus.register_command("Implement", implemented.append)
        WorkflowEngine(bus, definition)
        payload = {"issue": 41, "acceptance_contract": {"inferred_scope": inferred}}
        bus.publish(PlanValidated(payload=payload, correlation_id="attempt"))
        automatic = profile in {"autonomous", "night", "patch"} and not inferred
        assert len(implemented) == int(automatic)
        if not automatic:
            bus.publish(PlanApproved(payload=payload, correlation_id="attempt"))
            assert len(implemented) == 1


def test_missing_parser_and_exclusions_never_disclose_source(tmp_path, monkeypatch):
    from samuel.adapters.skeleton import grammars

    monkeypatch.setattr(grammars, "parser_for", lambda ext: None)
    (tmp_path / "Page.java").write_text("class Page { int zeitwert() { return 1; } }")
    (tmp_path / ".env").write_text("zeitwert=DO_NOT_FORWARD")
    (tmp_path / "credentials.json").write_text('{"zeitwert":"DO_NOT_FORWARD"}')
    events, llm, _ = _run(
        tmp_path, Issue(8, "Zeitwert", "Rundung korrigieren.", "open"), _plan("Page.java")
    )
    assert "PlanPosted" in events
    assert "Textanalyse" in str(events["PlanContextLoaded"]["selection"])
    assert "DO_NOT_FORWARD" not in repr(llm.prompts)


def test_quality_attribution_does_not_follow_late_review_or_other_candidate():
    from samuel.core.evaluation_observation import ScoreAttribution

    calls = ScoreAttribution[str]()
    for name in ("A", "B"):
        calls.track("LLMCallCompleted", {"issue": 8, "task": "implementation"}, "round", name)
        calls.track(
            "CodeGenerated",
            {"issue": 8, "evaluation_subject": {"contract_hash": "C", "head_sha": name}},
            "round",
        )
    calls.track("LLMCallCompleted", {"issue": 8, "task": "review"}, "round", "review")
    payload = {"issue": 8, "evaluation_subject": {"contract_hash": "C", "head_sha": "A"}}
    assert calls.track("ScoreObserved", payload, "other") is None
    assert (
        calls.track(
            "ScoreObserved",
            {**payload, "evaluation_subject": {"head_sha": "A", "contract_hash": "D"}},
            "round",
        )
        is None
    )
    assert calls.track("ScoreObserved", payload, "round") == "A"
    assert calls.track("ScoreObserved", payload, "round") is None
    assert (
        calls.track(
            "ScoreObserved",
            {**payload, "evaluation_subject": {"head_sha": "B", "contract_hash": "C"}},
            "round",
        )
        == "B"
    )
