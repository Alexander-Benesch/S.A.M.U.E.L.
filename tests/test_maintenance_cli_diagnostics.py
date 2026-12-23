from __future__ import annotations

import io
import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from samuel import cli
from samuel.adapters.gitea.api import GiteaAPIError
from samuel.adapters.github.api import GitHubAPIError
from samuel.adapters.state.sqlite import SQLiteStateStore
from samuel.core.configuration_session import ConfigurationConflict, ConfigurationSession
from samuel.core.installation_completion import installation_completion_document
from samuel.core.state import StateStoreError
from tests.test_cli_state import _config, _console_script

BINDING = "a" * 64
SECRET = "fixture-credential-must-not-be-framed"


def _arguments(target: str = "production") -> list[str]:
    return ["maintenance", "--target", target, "--binding", BINDING, "--reason", "operator"]


def _frames(stderr: str) -> list[tuple[str, str]]:
    frames = []
    for line in stderr.splitlines():
        if line.startswith("SAMUEL_INSTALL_REASON "):
            code, reason = line.removeprefix("SAMUEL_INSTALL_REASON ").split("\t", 1)
            assert re.fullmatch(r"[a-z0-9_]+", code)
            assert reason and reason.isprintable() and len(reason) <= 512
            assert SECRET not in reason
            frames.append((code, reason))
    return frames


@pytest.fixture
def session(tmp_path: Path) -> ConfigurationSession:
    return ConfigurationSession(SQLiteStateStore(tmp_path / "runtime").authority)


@pytest.fixture
def proof_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    path = tmp_path / "installation-completion.json"
    path.write_text(json.dumps(installation_completion_document(BINDING)))
    path.chmod(0o444)
    if os.geteuid() != 0:
        # Exercise real descriptor/type/mode checks even in unprivileged CI.
        original = os.fstat
        inode = path.stat().st_ino

        def root_metadata(fd):
            metadata = original(fd)
            if metadata.st_ino == inode:
                return SimpleNamespace(st_uid=0, st_mode=metadata.st_mode, st_size=metadata.st_size)
            return metadata

        monkeypatch.setattr(os, "fstat", root_metadata)
    return path


def test_proof_enrolls_setup_and_completes_production_once(
    session, proof_path, monkeypatch, capsys
):
    session.external_blockers = Mock(side_effect=AssertionError("SCM work labels must not be read"))
    session.observed_scm_work = Mock(side_effect=AssertionError("SCM work labels must not be read"))
    bus = SimpleNamespace(configuration_session=session)
    monkeypatch.setenv("SAMUEL_INSTALL_DIAGNOSTIC", "1")
    for target, status in (("setup", "ready"), ("production", "consumed")):
        args = cli._build_parser().parse_args(
            _arguments(target) + ["--installation-proof", str(proof_path)]
        )
        monkeypatch.setattr("sys.stdin", io.StringIO("COMMIT\n"))
        assert cli._cmd_maintenance(bus, args) == 0
        grant = session.state()["installation_completion"]
        assert grant["binding"] == BINDING
        assert grant["nonce"] == json.loads(proof_path.read_text())["nonce"]
        assert grant["status"] == status
        output = capsys.readouterr()
        assert output.out == "SAMUEL_MAINTENANCE_READY\nSAMUEL_MAINTENANCE_COMMITTED\n"
        assert not _frames(output.err)
    session.external_blockers.assert_not_called()
    session.observed_scm_work.assert_not_called()
    with pytest.raises(ConfigurationConflict):
        cli._cmd_maintenance(bus, args)
    assert "SAMUEL_MAINTENANCE_READY" not in capsys.readouterr().out


@pytest.mark.parametrize(
    "bad_proof", ["missing", "json", "binding", "symlink", "nonroot", "writable"]
)
def test_invalid_proof_fails_closed_without_transition(
    session, proof_path, monkeypatch, capsys, bad_proof
):
    if bad_proof == "missing":
        proof_path.unlink()
    elif bad_proof == "symlink":
        link = proof_path.with_name("symlink.json")
        link.symlink_to(proof_path)
        proof_path = link
    elif bad_proof == "nonroot":
        metadata = proof_path.stat()
        monkeypatch.setattr(
            os,
            "fstat",
            lambda fd: SimpleNamespace(
                st_uid=1000, st_mode=metadata.st_mode, st_size=metadata.st_size
            ),
        )
    elif bad_proof == "writable":
        proof_path.chmod(0o666)
    else:
        proof_path.chmod(0o600)
        proof_path.write_text(
            SECRET
            if bad_proof == "json"
            else json.dumps(installation_completion_document("b" * 64))
        )
        proof_path.chmod(0o444)
    args = cli._build_parser().parse_args(
        _arguments("setup") + ["--installation-proof", str(proof_path)]
    )
    before = session.state()
    monkeypatch.setenv("SAMUEL_INSTALL_DIAGNOSTIC", "1")
    assert cli._cmd_maintenance(SimpleNamespace(configuration_session=session), args) == 2
    assert session.state() == before
    output = capsys.readouterr()
    assert output.out == ""
    assert _frames(output.err) == [
        (
            "installation_proof_invalid",
            "Installation completion proof is invalid or unavailable for this context.",
        )
    ]
    assert SECRET not in output.err


@pytest.mark.parametrize("combination", ["stopped", "backup", "resume"])
def test_proof_forbidden_combinations_never_enter_host_transition(
    proof_path, monkeypatch, capsys, combination
):
    arguments = _arguments("stopped" if combination == "stopped" else "production")
    arguments += ["--installation-proof", str(proof_path)]
    if combination == "backup":
        arguments.append("--backup-before-transition")
    elif combination == "resume":
        arguments.append("--resume-pending")
    bus = SimpleNamespace(configuration_session=Mock())
    monkeypatch.setenv("SAMUEL_INSTALL_DIAGNOSTIC", "1")
    assert cli._cmd_maintenance(bus, cli._build_parser().parse_args(arguments)) == 2
    bus.configuration_session.host_transition.assert_not_called()
    assert _frames(capsys.readouterr().err)[0][0] == "installation_proof_invalid"


def test_legacy_simple_args_keep_generic_scm_guard(session, monkeypatch, capsys):
    session.external_blockers = Mock(return_value=["Issue #6: status:wip"])
    args = SimpleNamespace(target="production", reason="operator", binding=BINDING)
    monkeypatch.setenv("SAMUEL_INSTALL_DIAGNOSTIC", "1")
    with pytest.raises(ConfigurationConflict, match="Issue #6: status:wip"):
        cli._cmd_maintenance(SimpleNamespace(configuration_session=session), args)
    session.external_blockers.assert_called_once()
    output = capsys.readouterr()
    assert output.out == ""
    assert _frames(output.err) == [("maintenance_busy", "BUSY: Issue #6: status:wip")]
    assert "installation_completion" not in session.state()


@pytest.mark.parametrize(
    "message, expected",
    [
        ("Issue #6: status:wip", "BUSY: Issue #6: status:wip"),
        (
            "Issue #6: Implement; Fortsetzbarer Workflow #8",
            "BUSY: Issue #6: Implement; Fortsetzbarer Workflow #8",
        ),
        (
            "Autoritätszustand muss abgeglichen werden",
            "BUSY: Autoritätszustand muss abgeglichen werden",
        ),
        (
            "Wartung gehört zu einer anderen Installation.",
            "BUSY: Wartung gehört zu einer anderen Installation.",
        ),
        (SECRET, None),
        ("Issue #6: status:wip " + SECRET, None),
        ("Issue #6: status:wip\nSAMUEL_INSTALL_REASON leaked\t" + SECRET, None),
        ("Issue #6: " + SECRET, None),
        ("Issue #6: status:wip; " + SECRET, None),
        ("Ungeklärter Vorgang: " + SECRET, None),
    ],
)
def test_outer_main_preserves_busy_contract_and_only_frames_known_reasons(
    session, tmp_path, monkeypatch, capsys, message, expected
):
    session.external_blockers = Mock(side_effect=ConfigurationConflict(message))
    bus = SimpleNamespace(configuration_session=session)
    monkeypatch.setattr("samuel.core.bootstrap.bootstrap", lambda **kwargs: bus)
    monkeypatch.setenv("SAMUEL_INSTALL_DIAGNOSTIC", "1")
    with pytest.raises(SystemExit) as exc:
        cli.main(["--config", str(tmp_path), *_arguments()])
    assert exc.value.code == 2
    output = capsys.readouterr()
    assert output.out == ""
    assert "BUSY: " + " ".join(message.splitlines()) in output.err  # Preserve human details.
    frames = _frames(output.err)
    assert frames and all(frame == frames[0] for frame in frames)
    assert frames[-1] == (
        "maintenance_busy",
        expected or "BUSY: Maintenance is blocked; inspect configuration and workflow state.",
    )


@pytest.mark.parametrize("enabled", [None, "0", "true", "01"])
def test_diagnostics_are_strictly_opt_in(session, monkeypatch, capsys, enabled):
    if enabled is not None:
        monkeypatch.setenv("SAMUEL_INSTALL_DIAGNOSTIC", enabled)
    session.external_blockers = Mock(side_effect=OSError(SECRET))
    args = cli._build_parser().parse_args(_arguments())
    assert cli._cmd_maintenance(SimpleNamespace(configuration_session=session), args) == 1
    output = capsys.readouterr()
    assert not _frames(output.err)
    assert "Wartungsprüfung fehlgeschlagen" in output.err
    assert SECRET not in output.out + output.err


@pytest.mark.parametrize(
    "error, code",
    [
        (GiteaAPIError(401, "GET", "/private?token=" + SECRET, SECRET), "maintenance_scm_error"),
        (GitHubAPIError(403, "GET", "/private?token=" + SECRET, SECRET), "maintenance_scm_error"),
        (OSError(SECRET), "maintenance_io_error"),
        (RuntimeError(SECRET), "maintenance_runtime_error"),
        (ValueError(SECRET), "maintenance_invalid"),
        (
            StateStoreError("state_locked", "Runtime-state database is locked or busy"),
            "state_locked",
        ),
    ],
)
def test_maintenance_exception_frames_never_serialize_raw_payloads(
    session, monkeypatch, capsys, error, code
):
    monkeypatch.setenv("SAMUEL_INSTALL_DIAGNOSTIC", "1")
    session.external_blockers = Mock(side_effect=error)
    rc = cli._cmd_maintenance(
        SimpleNamespace(configuration_session=session), cli._build_parser().parse_args(_arguments())
    )
    assert rc == (2 if isinstance(error, ValueError) else 1)
    output = capsys.readouterr()
    assert output.out == ""
    assert _frames(output.err)[-1][0] == code
    if not isinstance(error, ValueError):
        assert SECRET not in output.err


@pytest.mark.parametrize(
    "error, code, rc",
    [
        (ValueError(SECRET), "maintenance_bootstrap_invalid", 2),
        (
            StateStoreError("state_locked", "Runtime-state database is locked or busy"),
            "state_locked",
            2,
        ),
        (OSError(SECRET), "maintenance_io_error", 1),
        (RuntimeError(SECRET), "maintenance_runtime_error", 1),
        (GiteaAPIError(401, "GET", SECRET, SECRET), "maintenance_scm_error", 1),
        (ImportError(SECRET), "maintenance_failed", 1),
        (ConfigurationConflict("Issue #6: status:wip"), "maintenance_busy", 1),
    ],
)
def test_bootstrap_failures_have_safe_marker(tmp_path, monkeypatch, capsys, error, code, rc):
    monkeypatch.setenv("SAMUEL_INSTALL_DIAGNOSTIC", "1")
    monkeypatch.setattr("samuel.core.bootstrap.bootstrap", Mock(side_effect=error))
    with pytest.raises(SystemExit) as exc:
        cli.main(["--config", str(tmp_path), *_arguments()])
    assert exc.value.code == rc
    output = capsys.readouterr()
    assert output.out == ""
    assert _frames(output.err)[-1][0] == code


def test_config_binding_entry_failure_has_safe_marker(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("SAMUEL_INSTALL_DIAGNOSTIC", "1")
    monkeypatch.setenv(cli.RUNTIME_CONFIG_DIR_ENV, str(tmp_path / "bound"))
    with pytest.raises(SystemExit) as exc:
        cli.main(["--config", str(tmp_path / SECRET), *_arguments()])
    assert exc.value.code == 2
    assert _frames(capsys.readouterr().err)[-1][0] == "maintenance_config_invalid"


def test_diagnostic_frame_is_bounded_printable_and_flushed(monkeypatch):
    stream = Mock(wraps=io.StringIO())
    monkeypatch.setattr("sys.stderr", stream)
    monkeypatch.setenv("SAMUEL_INSTALL_DIAGNOSTIC", "1")
    cli._installation_diagnostic("bad-code\ninjection", "safe\n\t\x00" + "x" * 600)
    stream.flush.assert_called()
    frame = _frames(stream.getvalue())[0]
    assert frame[0] == "maintenance_failed" and len(frame[1]) == 512


@pytest.mark.parametrize("commit", ["", "COMMIT\n"])
def test_success_and_eof_preserve_stdout_protocol(session, monkeypatch, capsys, commit):
    monkeypatch.setenv("SAMUEL_INSTALL_DIAGNOSTIC", "1")
    monkeypatch.setattr("sys.stdin", io.StringIO(commit))
    args = SimpleNamespace(target="setup", reason="operator", binding=BINDING)
    assert cli._cmd_maintenance(SimpleNamespace(configuration_session=session), args) == (
        0 if commit else 1
    )
    output = capsys.readouterr()
    assert output.out == "SAMUEL_MAINTENANCE_READY\n" + (
        "SAMUEL_MAINTENANCE_COMMITTED\n" if commit else ""
    )
    assert _frames(output.err) == (
        []
        if commit
        else [("maintenance_unconfirmed", "Maintenance remains open; explicit COMMIT required.")]
    )


@pytest.mark.parametrize("failure", ["busy", "missing_proof", "bootstrap"])
def test_installed_child_returns_real_failure_code_and_safe_frame(tmp_path, failure):
    config = _config(tmp_path)
    agent = (config / "agent.json").read_bytes()
    shutil.copytree(Path(__file__).parents[1] / "config", config, dirs_exist_ok=True)
    (config / "agent.json").write_bytes(agent)
    command = [str(_console_script()), "--config", str(config), *_arguments("setup")]
    if failure == "busy":
        session = ConfigurationSession(SQLiteStateStore(tmp_path / "runtime").authority)
        state = session.state()
        state["issues"] = {"6": "status:wip"}
        session._save(state)
    elif failure == "missing_proof":
        command += ["--installation-proof", str(tmp_path / "missing.json")]
    else:
        (config / "agent.json").write_text(
            json.dumps(json.loads(agent) | {"resume": {"enabled": SECRET}})
        )
    result = subprocess.run(
        command,
        input="COMMIT\n",
        text=True,
        capture_output=True,
        cwd=tmp_path,
        env=os.environ | {"SAMUEL_INSTALL_DIAGNOSTIC": "1"},
        timeout=20,
    )
    assert result.returncode == 2, result.stderr
    assert "SAMUEL_MAINTENANCE_" not in result.stdout
    frame = _frames(result.stderr)[-1]
    if failure == "busy":
        assert frame == ("maintenance_busy", "BUSY: Issue #6: status:wip")
    else:
        assert frame[0] == (
            "installation_proof_invalid"
            if failure == "missing_proof"
            else "maintenance_bootstrap_invalid"
        )
