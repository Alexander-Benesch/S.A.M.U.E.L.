"""Recognize visual claims that contradict a directly selected HTTP-only test."""

from __future__ import annotations

import ast
import re
from pathlib import Path

from samuel.core.acceptance import AcceptanceCriterion, parse_test_criterion_argument

_VISUAL_WORD = re.compile(
    r"\b(?:render\w*|gerendert\w*|darstellung\w*|layout\w*|visuell\w*|"
    r"browser\w*|sichtbar\w*|schriftgr(?:öß|öss|oess)e\w*|stylesheet\w*)\b",
    re.I,
)
_SEPARATE_CHECK = re.compile(
    r"\b(?:manual|manuell\w*|separat\w*|reviewauftrag|sichtprüfung|separate\w*|"
    r"nicht|kein\w*|ohne|not|doesn.t|no)\b",
    re.I,
)


def _asserts_only_http_result(function: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    """A direct request and only status/JSON assertions on that response."""
    calls = [node for node in ast.walk(function) if isinstance(node, ast.Call)]
    requests = [
        node
        for node in ast.walk(function)
        if isinstance(node, ast.Assign)
        and len(node.targets) == 1
        and isinstance(node.targets[0], ast.Name)
        and isinstance(node.value, ast.Call)
        and isinstance(node.value.func, ast.Attribute)
        and node.value.func.attr == "get"
    ]
    if len(requests) != 1:
        return False
    target = requests[0].targets[0]
    assert isinstance(target, ast.Name)
    allowed_calls = {requests[0].value}
    checks_json = False
    checks = [node.test for node in ast.walk(function) if isinstance(node, ast.Assert)]
    if not checks:
        return False
    for check in checks:
        if not isinstance(check, ast.Compare) or len(check.comparators) != 1:
            return False
        left = check.left
        if isinstance(left, ast.Call) and isinstance(left.func, ast.Attribute):
            if left.func.attr != "json" or left.args or left.keywords:
                return False
            allowed_calls.add(left)
            checks_json = True
            left = left.func
        elif not isinstance(left, ast.Attribute) or left.attr != "status_code":
            return False
        if not isinstance(left.value, ast.Name) or left.value.id != target.id:
            return False
        try:
            ast.literal_eval(check.comparators[0])
        except (ValueError, TypeError):
            return False
    # A status-only GET can be a smoke test of an actual HTML endpoint.
    return checks_json and all(
        call in allowed_calls or isinstance(call.func, ast.Name) and call.func.id == "TestClient"
        for call in calls
    )


def _source_target(selector: str, root: Path) -> tuple[str, list[str]] | None:
    if "::" in selector:
        path, *names = selector.split("::")
        return path, names
    # A dotted unittest address can bind to a module with a class and method.
    # An unqualified pytest keyword may select several tests across the suite.
    parts = selector.split(".")
    for length in range(len(parts) - 1, 0, -1):
        path = "/".join(parts[:length]) + ".py"
        if (root / path).is_file():
            return path, parts[length:]
    return None


def http_test_claim_failures(
    criteria: list[AcceptanceCriterion], project_root: Path | None, planned_test_files: set[str]
) -> list[str]:
    if project_root is None:
        return []
    failures = []
    for criterion in criteria:
        selector = parse_test_criterion_argument(criterion.text)
        description = criterion.text[len(selector) :]
        clauses = re.split(r"[.;()\n]|\s+[—–]\s+", description)
        if not any(_VISUAL_WORD.search(c) and not _SEPARATE_CHECK.search(c) for c in clauses):
            continue
        target = _source_target(selector, project_root)
        if target is None:
            continue
        path, names = target
        if path in planned_test_files:
            continue
        try:
            source = (project_root / path).resolve()
            if not source.is_relative_to(project_root.resolve()) or source.stat().st_size > 65536:
                continue
            tree = ast.parse(source.read_bytes(), filename=path)
        except (OSError, ValueError, SyntaxError, RecursionError, RuntimeError):
            continue
        nodes = tree.body
        for name in names[:-1]:
            nodes = [
                child
                for item in nodes
                if isinstance(item, ast.ClassDef) and item.name == name
                for child in item.body
            ]
        test_name = names[-1].partition("[")[0]
        if any(
            isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
            and item.name == test_name
            and _asserts_only_http_result(item)
            for item in nodes
        ):
            failures.append(
                f"TEST {selector}: Die Assertions prüfen nur HTTP-Status oder JSON. "
                "Beschreibe diesen Test als Regressionstest oder nenne seine tatsächlichen "
                "Assertions. Belege die Darstellung mit einer eigenen geeigneten Prüfung."
            )
    return failures
