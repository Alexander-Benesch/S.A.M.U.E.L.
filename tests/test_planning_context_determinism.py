from __future__ import annotations

import hashlib
from collections.abc import Iterable
from pathlib import Path

import pytest

from samuel.core.project_files import iter_project_files
from samuel.core.types import Issue
from samuel.slices.planning.handler import (
    _build_plan_prompt,
    _render_plan_files,
    _render_plan_grep,
)

_SOURCES = {
    "z.py": "needle = 'z'\n",
    "package/b.py": "needle = 'b'\n",
    "a.py": "needle = 'a'\n",
    "package/a.py": "needle = 'package-a'\n",
}


def _materialize(root: Path, order: Iterable[str]) -> None:
    for relative in order:
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(_SOURCES[relative])


def _grep(root: Path, *, limit: int = 3) -> str:
    return _render_plan_grep(
        root,
        ["needle"],
        frozenset({".py"}),
        [],
        limit_per_kw=limit,
    )


def _planning_prompt(root: Path) -> str:
    files = [path.relative_to(root).as_posix() for path in iter_project_files(root)]
    sections = {
        "skeleton": "## Skeleton\n\n### a.py\n  L1-1: module a",
        "plan_files": _render_plan_files(root, files),
        "grep": _grep(root, limit=10),
        "constraints": "## Architektur-Constraints\n- Repositorygrenze bleibt unverändert.",
    }
    issue = Issue(
        number=892,
        title="Planning-Kontext deterministisch ordnen",
        body="Alle needle-Treffer müssen stabil und vollständig eingebunden werden.",
        state="open",
    )
    return _build_plan_prompt(
        issue,
        context_sections=sections,
        test_selector_guidance=(
            "  - [ ] [TEST] tests.test_context — Test grün\n    Wirksamer Runner: unittest."
        ),
    )


def test_grep_output_is_identical_across_creation_orders(tmp_path: Path) -> None:
    forward = tmp_path / "forward"
    reverse = tmp_path / "reverse"
    paths = tuple(_SOURCES)
    _materialize(forward, paths)
    _materialize(reverse, reversed(paths))

    assert _grep(forward) == _grep(reverse)


def test_full_planning_prompt_digest_is_identical_across_creation_orders(
    tmp_path: Path,
) -> None:
    forward = tmp_path / "forward"
    reverse = tmp_path / "reverse"
    paths = tuple(_SOURCES)
    _materialize(forward, paths)
    _materialize(reverse, reversed(paths))

    forward_prompt = _planning_prompt(forward)
    reverse_prompt = _planning_prompt(reverse)

    assert forward_prompt.encode() == reverse_prompt.encode()
    assert (
        hashlib.sha256(forward_prompt.encode()).digest()
        == hashlib.sha256(reverse_prompt.encode()).digest()
    )


def test_grep_sorting_preserves_every_hit_and_reference(tmp_path: Path) -> None:
    root = tmp_path / "repository"
    _materialize(root, reversed(tuple(_SOURCES)))

    output = _grep(root, limit=10)
    observed = [line.removeprefix("  ") for line in output.splitlines() if ":L" in line]
    expected = [f"{relative}:L1: {_SOURCES[relative].strip()}" for relative in sorted(_SOURCES)]

    assert observed == expected
    assert len(observed) == len(_SOURCES)
    assert len(set(observed)) == len(_SOURCES)


def test_planning_and_implementation_show_linked_behavior_beyond_local_windows(
    tmp_path: Path,
) -> None:
    from samuel.slices.implementation.context_builder import render_files_section

    files = ["layout.css", "panel.html"]
    (tmp_path / files[1]).write_text(
        "\n" * 170
        + '<aside class="dock">\n<button class="switch">Ocean</button>\n</aside>\n'
        + "\n" * 45
        + '<script>\ndocument.querySelector(".switch").addEventListener("click", apply);\n'
        + "document.body.style.background = selected;\n</script>\n"
    )
    (tmp_path / files[0]).write_text(
        "\n" * 180 + ".dock {\n  bottom: 8px;\n}\n" + "\n" * 40 + ".dock .switch { color: teal; }\n"
    )
    (tmp_path / "other.js").write_text('document.querySelector(".switch"); // unrelated')
    for excerpt in (
        _render_plan_files(tmp_path, files, ("Ocean",)),
        render_files_section(tmp_path, files, grep_hits={"Ocean": [(files[1], 172, "Ocean")]}),
    ):
        for fragment in (
            "172 | <button",
            "addEventListener",
            "body.style",
            "bottom:",
            "color: teal",
        ):
            assert excerpt.count(fragment) == 1
        assert "unrelated" not in excerpt


def test_planning_shows_body_of_distant_symbol_and_preserves_limits(tmp_path: Path) -> None:
    from samuel.core.types import SkeletonEntry

    (tmp_path / "price.py").write_text(
        "# padding\n" * 110
        + "def total(cost):\n"
        + "    # step\n" * 19
        + "    return round(cost, 2)\n"
        + "x" * 1000
        + "\n"
    )
    (tmp_path / ".env").write_text("private-input")
    result = _render_plan_files(
        tmp_path,
        ["price.py", ".env"],
        ("total",),
        skeleton={"price.py": [SkeletonEntry("total", "function", "price.py", 111, 131)]},
    )
    assert result.count("131 |     return round") == 1
    assert "private-input" not in result and "x" * 513 not in result
    assert len(result) <= 32000


def test_file_budget_keeps_later_source_visible_and_marks_truncation(tmp_path: Path) -> None:
    (tmp_path / "large.ts").write_text(("const selected = '" + "z" * 510 + "';\n") * 78)
    (tmp_path / "last.ts").write_text("export function selected() {}\n")
    excerpt = _render_plan_files(tmp_path, ["large.ts", "last.ts"], ("selected",))
    assert "Auszug gekürzt" in excerpt and "export function selected" in excerpt
    assert len(excerpt) <= 32000 and excerpt.count("```") % 2 == 0


@pytest.mark.parametrize("lookup", ['querySelector("#switch")', "getElementById('switch')"])
def test_multiline_label_in_selected_html_without_parser(tmp_path: Path, lookup: str) -> None:
    from samuel.slices.implementation.context_builder import build_full_context

    files = ["panel.html", "layout.css"]
    (tmp_path / files[0]).write_text(
        "\n" * 170
        + '<aside class="dock">\n<button id="switch">\n Ocean\n</button>\n</aside>\n'
        + "\n" * 50
        + f'<script>document.{lookup}.addEventListener("click", apply)</script>'
    )
    (tmp_path / files[1]).write_text("\n" * 190 + ".dock { bottom: 8px; }\n" + "\n" * 40)
    ctx = build_full_context(
        issue_number=71,
        issue_title="Änderung",
        issue_body="Passe Ocean in panel.html und layout.css an.",
        plan_text="Änderung in `panel.html` und `layout.css` mit Akzeptanzkriterien.",
        project_root=tmp_path,
        skeleton_builders=[],
        keyword_extensions={".html", ".css"},
    )
    for source in (_render_plan_files(tmp_path, files, ("Ocean",)), ctx["relevant_files"]):
        assert "addEventListener" in source and "bottom: 8px" in source


def test_earlier_hits_cannot_displace_a_matching_symbol_within_the_line_budget(
    tmp_path: Path,
) -> None:
    from samuel.core.types import SkeletonEntry
    from samuel.slices.implementation.context_builder import render_files_section

    (tmp_path / "calc.py").write_text(
        ("# cart\n" + "\n" * 21) * 5
        + "def compute():\n"
        + "    digit = 23\n" * 510
        + "    return 412366\n"
    )
    excerpt = render_files_section(
        tmp_path,
        ["calc.py"],
        skeleton_matches=[("calc.py", SkeletonEntry("compute", "function", "calc.py", 111, 622))],
        grep_hits={"cart": [("calc.py", n * 22 + 1, "cart") for n in range(5)]},
    )
    assert "def compute" in excerpt and "return 412366" in excerpt
    numbers = [int(line.split("|")[0]) for line in excerpt.splitlines() if "|" in line]
    assert len(numbers) <= 600 and numbers == sorted(set(numbers))
    assert "Auszug gekürzt" in excerpt
