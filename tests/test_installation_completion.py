from __future__ import annotations

import json
import os
import sqlite3
from copy import deepcopy
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import Mock

import pytest

from samuel.adapters.state.sqlite import DATABASE_FILENAME, SQLiteStateStore
from samuel.core.configuration_session import ConfigurationConflict, ConfigurationSession
from samuel.core.installation_completion import (
    InstallationCompletionProof,
    installation_completion_document,
    read_installation_completion_proof,
)
from samuel.core.state import (
    HealingClaimRecord,
    LLMBudgetAttemptRecord,
    OperationIntentRecord,
    PlanningClarificationRecord,
    StateStoreError,
    WorkflowBudgetAdmissionRecord,
    WorkflowCheckpointRecord,
    utc_now,
)

BINDING = "a" * 64


@pytest.fixture
def proof_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    path = tmp_path / "installation-completion.json"
    path.write_text(json.dumps(installation_completion_document(BINDING)))
    path.chmod(0o444)
    if os.geteuid() != 0:
        # Unprivileged CI models only the issuer's UID, not regular-file/mode checks.
        fstat = os.fstat
        inode = path.stat().st_ino

        def root_metadata(fd: int) -> Any:
            metadata = fstat(fd)
            if metadata.st_ino == inode:
                return SimpleNamespace(st_uid=0, st_mode=metadata.st_mode, st_size=metadata.st_size)
            return metadata

        monkeypatch.setattr(os, "fstat", root_metadata)
    return path


@pytest.fixture
def proof(proof_path: Path) -> InstallationCompletionProof:
    return read_installation_completion_proof(proof_path, BINDING)


@pytest.fixture
def session(tmp_path: Path) -> ConfigurationSession:
    result = ConfigurationSession(SQLiteStateStore(tmp_path / "state", timeout=0.05).authority)
    result.external_blockers = Mock(side_effect=AssertionError("work-label lookup"))
    result.observed_scm_work = Mock(side_effect=AssertionError("observed-SCM lookup"))
    return result


def _complete(
    session: ConfigurationSession, proof: InstallationCompletionProof, target: str
) -> dict[str, Any]:
    with session.host_transition(
        target, "operator", "explicit", BINDING, installation_proof=proof
    ) as done:
        return done()


def _replace_document(path: Path, document: Any) -> None:
    path.chmod(0o600)
    path.write_text(json.dumps(document))
    path.chmod(0o444)


def test_publisher_and_root_file_loader(proof_path: Path, proof: InstallationCompletionProof):
    document = json.loads(proof_path.read_text())
    assert set(document) == {"schema_version", "purpose", "binding", "nonce"}
    assert document["schema_version"] == 1
    assert document["purpose"] == "initial-production"
    assert proof.binding == BINDING and proof.nonce == document["nonce"]
    assert len(bytes.fromhex(proof.nonce)) == 32
    assert installation_completion_document(BINDING)["nonce"] != proof.nonce
    proof.validate(BINDING)
    with pytest.raises(ValueError):
        read_installation_completion_proof(proof_path, "b" * 64)


@pytest.mark.parametrize("binding", ["", "a" * 63, "A" * 64, "g" * 64, True, None])
def test_publisher_rejects_unverified_binding(binding):
    with pytest.raises(ValueError):
        installation_completion_document(binding)


@pytest.mark.parametrize(
    "change",
    [
        {"schema_version": 2},
        {"schema_version": True},
        {"schema_version": 1.0},
        {"purpose": "update"},
        {"binding": "b" * 64},
        {"nonce": "A" * 64},
        {"nonce": "0" * 63},
        {"nonce": None},
        {"skip_scm": True},
    ],
)
def test_loader_rejects_invalid_schema(proof_path: Path, change):
    _replace_document(proof_path, json.loads(proof_path.read_text()) | change)
    with pytest.raises(ValueError):
        read_installation_completion_proof(proof_path, BINDING)


@pytest.mark.parametrize("document", [None, True, [], {}, {"schema_version": 1}])
def test_loader_requires_full_document(proof_path: Path, document):
    _replace_document(proof_path, document)
    with pytest.raises(ValueError):
        read_installation_completion_proof(proof_path, BINDING)


@pytest.mark.parametrize(
    "bad_file",
    [
        "missing",
        "symlink",
        "directory",
        "fifo",
        "oversize",
        "empty",
        "json",
        "utf8",
        "group",
        "other",
        "owner",
    ],
)
def test_loader_rejects_unsafe_files(proof_path: Path, monkeypatch, bad_file):
    proof_path.chmod(0o600)
    if bad_file in {"missing", "symlink", "directory", "fifo"}:
        proof_path.unlink()
        if bad_file == "symlink":
            target = proof_path.with_name("other.json")
            target.write_text(json.dumps(installation_completion_document(BINDING)))
            proof_path.symlink_to(target)
        elif bad_file == "directory":
            proof_path.mkdir()
        elif bad_file == "fifo":
            os.mkfifo(proof_path)
    elif bad_file in {"oversize", "empty", "json", "utf8"}:
        proof_path.write_bytes(
            {"oversize": b" " * 4097, "empty": b"", "json": b"{", "utf8": b"\xff"}[bad_file]
        )
    elif bad_file in {"group", "other"}:
        proof_path.chmod(0o464 if bad_file == "group" else 0o446)
    else:
        metadata = proof_path.stat()
        monkeypatch.setattr(
            os,
            "fstat",
            lambda fd: SimpleNamespace(
                st_uid=1000, st_mode=metadata.st_mode, st_size=metadata.st_size
            ),
        )
    with pytest.raises(ValueError):
        read_installation_completion_proof(proof_path, BINDING)


def test_loader_fails_closed_without_nofollow(proof_path: Path, monkeypatch):
    monkeypatch.delattr(os, "O_NOFOLLOW")
    with pytest.raises(ValueError, match="unavailable"):
        read_installation_completion_proof(proof_path, BINDING)


@pytest.mark.parametrize("actor", ["local_operator:0", "dashboard:admin"])
def test_manual_and_dashboard_core_contract_has_zero_work_label_callbacks(session, proof, actor):
    authority = session.store.authority_status()
    events: list[dict[str, Any]] = []
    session.audit = events.append
    for target in ("setup", "production"):
        with session.host_transition(
            target, actor, "operator-reviewed transition", BINDING, installation_proof=proof
        ) as done:
            grant = session.state()["installation_completion"]
            assert grant == {
                "binding": BINDING,
                "nonce": proof.nonce,
                "instance_uuid": authority["instance"],
                "authority_epoch": authority["epoch"],
                "status": "pending_setup" if target == "setup" else "ready",
            }
            assert session.state()["phase"] == "maintenance"
            final = done()
        assert final["installation_completion"]["status"] == (
            "ready" if target == "setup" else "consumed"
        )
    assert final["phase"] == "idle" and "maintenance" not in final
    assert [event["installation_completion"]["status"] for event in events] == [
        "pending_setup",
        "pending_setup",
        "pending_setup",
        "ready",
        "ready",
        "ready",
    ]
    session.external_blockers.assert_not_called()
    session.observed_scm_work.assert_not_called()
    with session.admission():
        pass


@pytest.mark.parametrize("fake", [True, False, {}, "proof", "constructed", "replaced"])
def test_bare_flags_and_forged_objects_cannot_enroll(session, proof, fake):
    if fake == "constructed":
        fake = InstallationCompletionProof(binding=proof.binding, nonce=proof.nonce)
    elif fake == "replaced":
        fake = replace(proof, nonce="b" * 64)
    before = session.state()
    with (
        pytest.raises(ValueError),
        session.host_transition(
            "setup", "operator", "initial install", BINDING, installation_proof=fake
        ),
    ):
        pass
    assert session.state() == before


@pytest.mark.parametrize(
    "prior", ["virgin", "setup", "stopped", "production", "history", "empty_saved", "grant"]
)
def test_proof_requires_virgin_setup_or_existing_bound_context(session, proof, prior):
    session.external_blockers = Mock(return_value=[])
    if prior in {"setup", "stopped", "production"}:
        with session.host_transition(prior, "operator", "initial", BINDING) as done:
            done()
    elif prior != "virgin":
        state = session.state()
        if prior == "history":
            state["history"] = [{"target": "production"}]
        elif prior == "grant":
            state["installation_completion"] = {}
        session._save(state)
    before = session.state()
    with (
        pytest.raises(ConfigurationConflict),
        session.host_transition(
            "production" if prior == "virgin" else "setup",
            "operator",
            "initial install",
            BINDING,
            installation_proof=proof,
        ),
    ):
        pass
    assert session.state() == before


@pytest.mark.parametrize("target", ["setup", "production"])
@pytest.mark.parametrize("option", ["backup", "require_pending"])
def test_proof_cannot_be_combined_with_update_maintenance(session, proof, target, option):
    options = {"before_transition": Mock()} if option == "backup" else {"require_pending": True}
    before = session.state()
    with (
        pytest.raises(ValueError, match="Update"),
        session.host_transition(
            target, "operator", "explicit", BINDING, installation_proof=proof, **options
        ),
    ):
        pass
    assert session.state() == before


@pytest.mark.parametrize("preparation", ["project", "toolchain"])
@pytest.mark.parametrize("return_to_setup", [False, True])
def test_generic_preparation_preserves_but_never_creates_or_consumes_grant(
    session, proof, preparation, return_to_setup
):
    _complete(session, proof, "setup")
    grant = session.state()["installation_completion"]
    with session.host_transition("stopped", "operator", preparation, BINDING) as done:
        done()
    assert session.state()["installation_completion"] == grant
    if return_to_setup:
        with session.host_transition("setup", "operator", "return to setup", BINDING) as done:
            done()
        with session.configuration_write(setup=True):
            pass
    assert session.state()["installation_completion"] == grant
    _complete(session, proof, "production")


@pytest.mark.parametrize("with_proof", [True, False])
def test_production_permanently_spends_or_expires_provenance(session, proof, with_proof):
    _complete(session, proof, "setup")
    session.external_blockers = Mock(return_value=[])
    if with_proof:
        _complete(session, proof, "production")
    else:
        with session.host_transition("production", "operator", "normal start", BINDING) as done:
            done()
        assert session.external_blockers.call_count == 2
    assert session.state()["installation_completion"]["status"] == (
        "consumed" if with_proof else "expired"
    )
    productive = session.state()
    session.observed_scm_work = Mock(return_value=["Issue #7: status:wip"])
    with (
        pytest.raises(ConfigurationConflict, match="status:wip.*Betriebsmodus"),
        session.host_transition("setup", "operator", "initial install", BINDING),
    ):
        pass
    assert session.state() == productive
    session.observed_scm_work.assert_called_once()
    # Even after replacing the last transition, the old initial grant cannot revive.
    with session.host_transition("stopped", "operator", "preparation", BINDING) as done:
        done()
    before = session.state()
    for target in ("setup", "production"):
        with (
            pytest.raises(ConfigurationConflict),
            session.host_transition(
                target, "operator", "initial install", BINDING, installation_proof=proof
            ),
        ):
            pass
    assert session.state() == before
    session.external_blockers = Mock(return_value=["Issue #7: status:wip"])
    with (
        pytest.raises(ConfigurationConflict, match="status:wip"),
        session.host_transition("production", "operator", "initial install", BINDING),
    ):
        pass
    session.external_blockers.assert_called_once()


def test_unproven_setup_retry_does_not_mark_provenance_ready(session, proof):
    with session.host_transition("setup", "operator", "initial", BINDING, installation_proof=proof):
        pass
    grant = session.state()["installation_completion"]
    with session.host_transition("setup", "operator", "generic retry", BINDING) as done:
        done()
    assert session.state()["installation_completion"] == grant
    with (
        pytest.raises(ConfigurationConflict),
        session.host_transition(
            "production", "operator", "start", BINDING, installation_proof=proof
        ),
    ):
        pass
    _complete(session, proof, "setup")
    _complete(session, proof, "production")


def test_pending_setup_is_not_ready_and_retry_cannot_change_target(session, proof):
    with session.host_transition("setup", "operator", "initial", BINDING, installation_proof=proof):
        pass
    before = session.state()
    with (
        pytest.raises(ConfigurationConflict),
        session.host_transition(
            "production", "operator", "start", BINDING, installation_proof=proof
        ),
    ):
        pass
    assert session.state() == before
    _complete(session, proof, "setup")
    with session.host_transition(
        "production", "operator", "start", BINDING, installation_proof=proof
    ):
        pass
    with (
        pytest.raises(ConfigurationConflict),
        session.host_transition(
            "setup", "operator", "change target", BINDING, installation_proof=proof
        ),
    ):
        pass


@pytest.mark.parametrize("target", ["setup", "production"])
@pytest.mark.parametrize("failure", ["started", "commit_requested", "commit_recorded", "final_cas"])
def test_audit_and_commit_failure_preserve_grant_for_bound_restart(
    session, proof, tmp_path, target, failure
):
    if target == "production":
        _complete(session, proof, "setup")
    events = []
    with sqlite3.connect(tmp_path / "state" / DATABASE_FILENAME) as reservation:

        def fail(payload):
            events.append(deepcopy(payload))
            if failure == "final_cas" and payload["action"] == "host_transition_commit_recorded":
                reservation.execute("BEGIN IMMEDIATE")
            elif payload["action"] == "host_transition_" + failure:
                raise OSError("audit unavailable")

        session.audit = fail
        with (
            pytest.raises((OSError, StateStoreError)),
            session.host_transition(
                target, "operator", "initial", BINDING, installation_proof=proof
            ) as done,
        ):
            done()
        reservation.rollback()
    pending = session.state()
    assert pending["phase"] == "maintenance" and pending["maintenance"]["step"] == "pending"
    assert pending["installation_completion"]["status"] == (
        "pending_setup" if target == "setup" else "ready"
    )
    restarted = ConfigurationSession(SQLiteStateStore(tmp_path / "state").authority)
    restarted.external_blockers = session.external_blockers
    restarted.observed_scm_work = session.observed_scm_work
    restarted.audit = events.append
    final = _complete(restarted, proof, target)
    same_operation = failure in {"commit_recorded", "final_cas"}
    assert (
        final["last_host_transition"]["operation_id"] == pending["maintenance"]["operation_id"]
    ) is same_operation
    assert final["installation_completion"] == pending["installation_completion"] | {
        "status": "ready" if target == "setup" else "consumed"
    }
    session.external_blockers.assert_not_called()
    session.observed_scm_work.assert_not_called()


@pytest.mark.parametrize("target", ["setup", "production"])
def test_interrupted_unrecorded_attempt_replaces_operation_not_provenance(session, proof, target):
    if target == "production":
        _complete(session, proof, "setup")
    with session.host_transition(target, "operator", "initial", BINDING, installation_proof=proof):
        pass
    pending = session.state()
    final = _complete(session, proof, target)
    assert final["last_host_transition"]["operation_id"] != pending["maintenance"]["operation_id"]
    assert final["installation_completion"]["nonce"] == pending["installation_completion"]["nonce"]


def _local_blocker(session: ConfigurationSession, blocker: str, monkeypatch) -> None:
    store = session.store
    if blocker in {"active", "issues", "phase"}:
        state = session.state()
        state[blocker] = "editing" if blocker == "phase" else {"7": "waiting"}
        session._save(state)
    elif blocker == "intent":
        store.put_intent(
            OperationIntentRecord("intent", "create_pr", "pending", 7, "run", "subject", {})
        )
    elif blocker == "checkpoint":
        store.put_checkpoint(
            WorkflowCheckpointRecord(
                "checkpoint",
                7,
                "run",
                "implementation",
                "pending",
                "owner/repo",
                "branch",
                "main",
                "a" * 40,
                "workspace",
                {},
                True,
                {},
            )
        )
    elif blocker == "clarification":
        store.put_budget_admission(
            WorkflowBudgetAdmissionRecord(
                "admission", "owner/repo", 7, "invocation", "source", "policy", "run", 100
            )
        )
        store.put_planning_clarification(
            PlanningClarificationRecord(
                "series",
                "owner/repo",
                7,
                "sha256:" + "a" * 64,
                "admission",
                "run",
                "waiting",
                1,
                utc_now(),
                ({"question": "Which target?"},),
            )
        )
    elif blocker == "budget":
        store.put_budget_admission(
            WorkflowBudgetAdmissionRecord(
                "budget",
                "owner/repo",
                7,
                "invocation",
                "source",
                "policy",
                "run",
                100,
            )
        )
        store.reserve_budget_attempt(
            LLMBudgetAttemptRecord(
                "attempt",
                "budget",
                "call",
                "provider",
                "model",
                "task",
                10,
                10,
                20,
            )
        )
    elif blocker == "healing":
        store.claim_healing(HealingClaimRecord("observation", 7, "run"))
    else:
        authority = store.authority_status() | {"reconcile_required": True}
        monkeypatch.setattr(store, "authority_status", lambda: authority)


@pytest.mark.parametrize(
    "blocker",
    [
        "active",
        "issues",
        "phase",
        "intent",
        "checkpoint",
        "clarification",
        "budget",
        "healing",
        "reconcile",
    ],
)
@pytest.mark.parametrize("target", ["setup", "production"])
@pytest.mark.parametrize("when", ["admission", "completion"])
def test_initial_installation_keeps_all_local_blockers(
    session, proof, monkeypatch, blocker, target, when
):
    if target == "production":
        _complete(session, proof, "setup")
    if when == "admission":
        _local_blocker(session, blocker, monkeypatch)
        before = session.state()
        with (
            pytest.raises(ConfigurationConflict),
            session.host_transition(
                target, "operator", "initial", BINDING, installation_proof=proof
            ),
        ):
            pass
        assert session.state() == before
    else:
        with session.host_transition(
            target, "operator", "initial", BINDING, installation_proof=proof
        ) as done:
            _local_blocker(session, blocker, monkeypatch)
            before = session.state()
            with pytest.raises(ConfigurationConflict):
                done()
            assert session.state() == before
    session.external_blockers.assert_not_called()
    session.observed_scm_work.assert_not_called()


@pytest.mark.parametrize("when", ["admission", "completion"])
@pytest.mark.parametrize(
    "change", ["instance", "epoch", "witness", "missing", "nonce", "binding", "status", "file"]
)
def test_context_and_proof_are_revalidated_not_cached(
    session, proof, proof_path, monkeypatch, when, change
):
    session.store.put_intent(
        OperationIntentRecord("settled", "create_pr", "pending", 7, "run", "subject", {})
    )
    session.store.finish_intent("settled", status="applied", postcondition={})
    _complete(session, proof, "setup")

    def invalidate():
        if change in {"instance", "epoch", "witness"}:
            authority = session.store.authority_status()
            if change == "instance":
                authority["instance"] = "b" * 32
            elif change == "epoch":
                authority["epoch"] = authority["witness_epoch"] = 0
            else:
                authority["witness_epoch"] += 1
            monkeypatch.setattr(session.store, "authority_status", lambda: authority)
        elif change == "file":
            _replace_document(proof_path, installation_completion_document(BINDING))
        else:
            # Preserve version to prove complete revalidates context, not only CAS.
            current = session.state()
            if change == "missing":
                del current["installation_completion"]
            else:
                current["installation_completion"][change] = (
                    "consumed" if change == "status" else "b" * 64
                )
            monkeypatch.setattr(session, "state", lambda: deepcopy(current))

    errors = (ConfigurationConflict, ValueError, StateStoreError)
    if when == "admission":
        invalidate()
        with (
            pytest.raises(errors),
            session.host_transition(
                "production", "operator", "start", BINDING, installation_proof=proof
            ),
        ):
            pass
    else:
        with session.host_transition(
            "production", "operator", "start", BINDING, installation_proof=proof
        ) as done:
            invalidate()
            with pytest.raises(errors):
                done()
    assert session.store.configuration_state()["installation_completion"]["status"] == "ready"
    session.external_blockers.assert_not_called()
