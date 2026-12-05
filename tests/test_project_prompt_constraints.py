"""Both workflow stages must use the architecture declared by the target project."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from samuel.core.bus import Bus
from samuel.slices.architecture.handler import ArchitectureHandler
from samuel.slices.implementation.context_builder import build_full_context
from samuel.slices.planning.handler import _render_plan_constraints


@pytest.mark.parametrize(
    ("profile", "expected"),
    [
        (None, []),
        ({"modules": []}, []),
        ({"global_constraints": []}, []),
        ({"global_constraints": "invalid"}, []),
        ({"global_constraints": ["Tests liegen in spec/"]}, ["Tests liegen in spec/"]),
    ],
)
def test_project_constraints_reach_both_prompts(
    tmp_path: Path, profile: dict | None, expected: list[str]
) -> None:
    if profile is not None:
        (tmp_path / "config").mkdir()
        (tmp_path / "config/architecture.json").write_text(json.dumps(profile))
    (tmp_path / "test_temperatur.py").write_text("def test_einheit(): pass\n")
    rules = ArchitectureHandler(Bus(), project_root=tmp_path).get_constraints()
    assert rules == expected
    plan = _render_plan_constraints(rules)
    context = build_full_context(
        issue_number=2,
        issue_title="Gefrierpunkt prüfen",
        issue_body="Ergänze test_einheit in test_temperatur.py.",
        plan_text="Ändere test_temperatur.py",
        project_root=tmp_path,
        architecture_constraints=rules,
    )
    for section in (plan, context["constraints"]):
        assert bool(section) == bool(expected)
        assert all(rule in section for rule in expected)
        assert "samuel/slices" not in section
