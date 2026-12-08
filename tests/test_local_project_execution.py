import json
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import pytest

from samuel.core.acceptance import (
    PlanningSourceSnapshot,
    latest_active_plan,
    parse_acceptance_contract,
    render_planning_source,
)
from samuel.core.bus import Bus
from samuel.core.commands import VerifyACCommand
from samuel.core.config import EvalSchema, GatesConfigSchema, load_eval_config
from samuel.core.evaluation_subject import EvaluationSubject, gate_policy_binding
from samuel.core.events import TestRunCompleted
from samuel.core.test_runner import VerifierRunnerPolicy, resolve_test_runner
from samuel.core.types import Comment, Issue
from samuel.slices.ac_verification.handler import ACVerificationHandler
from samuel.slices.planning.handler import (
    _acceptance_semantic_failures,
    _build_plan_prompt,
    _required_issue_execution,
    _test_selector_prompt_guidance,
)


def source(policy: VerifierRunnerPolicy) -> PlanningSourceSnapshot:
    return PlanningSourceSnapshot(
        1, "owner/repo", "main", "a" * 40, "sha256:" + "1" * 64, policy.digest
    )


@pytest.mark.parametrize("tag,argument", [("TEST", "test_anzeige"), ("IMPORT", "anzeige")])
@pytest.mark.parametrize("phase", ["planning", "post_implementation", "bound"])
def test_disabled_execution_never_calls_local_verifiers(
    tmp_path: Path, tag: str, argument: str, phase: str
):
    config = EvalSchema(local_project_execution=False, test_cmd="python -m unittest {test}")
    bus = Bus()
    bus.verifier_policy = VerifierRunnerPolicy.from_eval_config(config)
    marker = tmp_path / "import-ran"
    (tmp_path / "anzeige.py").write_text(
        f"from pathlib import Path\nPath({str(marker)!r}).touch()\n"
    )
    (tmp_path / "pyproject.toml").write_text("[project]\n")
    plan = render_planning_source(source(bus.verifier_policy)) + f"\n- [ ] [{tag}] {argument}"
    contract = parse_acceptance_contract(plan)
    subject = EvaluationSubject(
        repository="owner/repo",
        base_sha="a" * 40,
        head_sha="b" * 40,
        contract_hash=contract.contract_hash,
        policy_version="test.v1",
        policy_digest="sha256:" + "2" * 64,
    )
    observed: list[TestRunCompleted] = []
    bus.subscribe("TestRunCompleted", observed.append)
    verifier = ACVerificationHandler(bus, tmp_path, eval_config=config)
    with (
        patch("samuel.slices.ac_verification.handler._check_test") as execute,
        patch(
            "samuel.slices.ac_verification.handler._check_import_at_candidate"
        ) as candidate_import,
        patch.dict(
            "samuel.slices.ac_verification.handler._AC_REGISTRY",
            IMPORT=lambda *_: pytest.fail("unbound import"),
        ),
        patch("samuel.slices.ac_verification.handler._check_test_readiness") as probe,
    ):
        result = verifier.handle(
            VerifyACCommand(
                subject=subject if phase == "bound" else None,
                payload={"plan_text": plan, "phase": phase, "local_project_execution": True},
            )
        )
    assert not result["verified"]
    if phase == "bound":
        assert result["reason"] == "plan_verification_method_unavailable"
    else:
        assert result["results"][0]["executed"] is False
        assert result["results"][0]["status"] == "missing_evidence"
    execute.assert_not_called()
    candidate_import.assert_not_called()
    probe.assert_not_called()
    assert not observed and not marker.exists()
    assert resolve_test_runner(tmp_path, argument, bus.verifier_policy) is None


def test_policy_is_bound_to_plan_candidate_and_existing_approvals():
    local = VerifierRunnerPolicy.from_eval_config(EvalSchema())
    limited = replace(local, local_project_execution=False)
    external = replace(limited, external_profile_digest="sha256:" + "3" * 64)
    text = (
        "## Plan für Issue #1\n"
        + render_planning_source(source(limited))
        + "\n- [ ] [DIFF] index.html"
    )
    comments = [Comment(id=1, user="worker", body=text)]
    assert latest_active_plan(comments, verification_policy=limited)
    for policy in (local, external):
        with pytest.raises(ValueError, match="plan_verification_policy_changed"):
            latest_active_plan(comments, verification_policy=policy)
    legacy = parse_acceptance_contract("- [ ] [DIFF] index.html")
    assert local.plan_failure(legacy) is None
    assert limited.plan_failure(legacy) == "plan_verification_policy_changed"
    assert gate_policy_binding(GatesConfigSchema(), EvalSchema(), None) != gate_policy_binding(
        GatesConfigSchema(), EvalSchema(local_project_execution=False), None
    )
    with pytest.raises(ValueError):
        EvalSchema.model_validate({"local_project_execution": "false"})


def test_external_planning_readiness_does_not_inspect_or_execute_a_local_runner(tmp_path: Path):
    bus = Bus()
    bus.verifier_policy = VerifierRunnerPolicy.from_eval_config(
        EvalSchema(local_project_execution=False), external_profile_digest="sha256:" + "3" * 64
    )
    with patch("samuel.slices.ac_verification.handler._check_test_readiness") as probe:
        result = ACVerificationHandler(bus, tmp_path).handle(
            VerifyACCommand(
                payload={
                    "phase": "planning",
                    "plan_text": "- [ ] [TEST] test_anzeige\n- [ ] [IMPORT] anzeige",
                }
            )
        )
    probe.assert_not_called()
    assert all(
        r["deferred"] and r["passed"] is None and r["executed"] is False for r in result["results"]
    )
    assert "extern" in _test_selector_prompt_guidance(tmp_path, bus.verifier_policy)


def test_planning_and_validation_keep_the_requested_test_class_and_import():
    issue = Issue(
        1, "Begrüßung", "- [ ] [TEST] test_gruss.BegruessungTest\n- [ ] [IMPORT] gruss", "open"
    )
    prompt = _build_plan_prompt(issue)
    assert "[TEST] `test_gruss.BegruessungTest`" in prompt
    assert "[IMPORT] `gruss`" in prompt
    assert "Einzelmethoden ersetzen ihn nicht" in prompt
    valid = "- [ ] [TEST] test_gruss.BegruessungTest — beide Funktionen\n- [ ] [IMPORT] `gruss`"
    assert not _acceptance_semantic_failures(issue.body, valid)
    narrowed = valid.replace("BegruessungTest —", "BegruessungTest.test_ohne_namen —")
    assert _acceptance_semantic_failures(issue.body, narrowed) == [
        "Verbindliches Kriterium aus dem Issue fehlt: [TEST] test_gruss.BegruessungTest"
    ]


def test_an_explicit_obligation_survives_a_model_retry():
    required = "- [ ] [TEST] test_kalender — muss antworten\n- [ ] [IMPORT] kalender"
    rejected = _acceptance_semantic_failures(required, "- [ ] [MANUAL] Der Kalender wirkt lesbar")
    assert len(rejected) == 2
    assert _acceptance_semantic_failures(required, required) == []
    assert _required_issue_execution("Ein automatisierter Funktionstest ist verpflichtend.") == [
        ("TEST", "")
    ]
    assert not _required_issue_execution(
        "Ein automatisierter Funktionstest ist nicht erforderlich."
    )
    assert not _required_issue_execution("```markdown\n- [ ] [TEST] text_im_beispiel\n```")


@pytest.mark.parametrize(
    "settings,enabled",
    [
        (None, False),
        ({}, False),
        ({"test_policy_version": "2026-08-29.runner.v1"}, True),
        ({"test_cmd": "python -m unittest {test}"}, True),
        ({"test_cmd": "python -m unittest {test}", "local_project_execution": False}, False),
        ({"local_project_execution": True}, True),
    ],
)
def test_installation_selects_effective_verification_policy(tmp_path, settings, enabled):
    if settings is not None:
        (tmp_path / "eval.json").write_text(json.dumps(settings))
    assert load_eval_config(tmp_path).local_project_execution is enabled
    shipped = Path(__file__).resolve().parents[1] / "config"
    assert load_eval_config(shipped).local_project_execution is False
