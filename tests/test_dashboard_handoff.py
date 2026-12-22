import json
import os
from pathlib import Path

import pytest

from samuel.adapters.api.dashboard_handoff import DashboardHandoff


def test_host_requires_a_single_dashboard_authorization(tmp_path: Path) -> None:
    pipe = tmp_path / "request"
    os.mkfifo(pipe)
    host = os.open(pipe, os.O_RDONLY | os.O_NONBLOCK)
    control = DashboardHandoff(tmp_path)
    try:
        assert control.available()
        with pytest.raises(ValueError):
            control.request("unknown")
        identifier = control.request("setup")
        verb, received, proof = os.read(host, 256).decode().split()
        assert received == identifier
        with pytest.raises(ValueError):
            control.request("start")
        assert not control.claim("start", identifier, proof)
        assert not control.claim(verb, identifier, "a" * 31)
        assert control.claim(verb, identifier, proof)
        assert not control.claim(verb, identifier, proof)
        (tmp_path / "result").write_text(identifier + " failed")
        assert control.request("setup") != identifier
    finally:
        os.close(host)
    with pytest.raises(OSError):
        DashboardHandoff(tmp_path).request("start")


def _installation_record(**changes):
    return {
        "kind": "installation",
        "request": "a" * 64,
        "status": "failed",
        "code": "production_health_failed",
        "reason": "Die Produktionsprüfung ist fehlgeschlagen.",
        **changes,
    }


@pytest.mark.parametrize("status", ["running", "failed", "done"])
def test_installation_result_is_read_only_without_a_worker(tmp_path, status):
    record = _installation_record(status=status, code="A0_.-" + "x" * 59, reason="ü" * 512)
    result = tmp_path / "result"
    raw = json.dumps(record)
    result.write_text(raw)
    result.chmod(0o400)
    control = DashboardHandoff(tmp_path)
    assert not control.available()
    assert control.installation_result(record["request"]) == record
    assert control.result() == raw
    assert not control.claim("start", record["request"], "a" * 32)
    assert list(tmp_path.iterdir()) == [result]
    assert result.read_text() == raw


@pytest.mark.parametrize(
    "changes",
    [
        {"kind": "worker"},
        {"request": "b" * 64},
        {"request": "a" * 32},
        {"request": "A" * 64},
        {"request": "g" * 64},
        {"request": "a" * 64 + "\n"},
        {"status": "success"},
        {"status": []},
        {"code": ""},
        {"code": "x" * 65},
        {"code": "not a code"},
        {"code": "ü"},
        {"code": "failed\n"},
        {"reason": ""},
        {"reason": " "},
        {"reason": "x" * 513},
        {"reason": "line\nbreak"},
        {"reason": "unsafe\x00text"},
        {"reason": "unsafe\u202etext"},
        {"reason": "unsafe\ud800text"},
        {"reason": {"message": "failed"}},
        {"extra": "not part of the diagnostic contract"},
    ],
)
def test_installation_result_rejects_invalid_or_stale_records(tmp_path, changes):
    (tmp_path / "result").write_text(json.dumps(_installation_record(**changes)))
    assert DashboardHandoff(tmp_path).installation_result("a" * 64) is None


@pytest.mark.parametrize("expected", ["", "a" * 32, "A" * 64, "g" * 64, "a" * 64 + "\n", None])
def test_installation_result_requires_a_valid_expected_hash(tmp_path, expected):
    (tmp_path / "result").write_text(json.dumps(_installation_record(request=expected)))
    assert DashboardHandoff(tmp_path).installation_result(expected) is None


@pytest.mark.parametrize(
    "raw",
    [b"", b"{", b"[]", b"null", b"42", b"{}", b"\xff", b"a" * 8193, b"[" * 2000],
)
def test_installation_result_ignores_bad_json(tmp_path, raw):
    (tmp_path / "result").write_bytes(raw)
    assert DashboardHandoff(tmp_path).installation_result("a" * 64) is None


@pytest.mark.parametrize("kind", ["missing", "directory", "fifo", "symlink"])
def test_installation_result_requires_a_regular_file(tmp_path, kind):
    result = tmp_path / "result"
    if kind == "directory":
        result.mkdir()
    elif kind == "fifo":
        os.mkfifo(result)
    elif kind == "symlink":
        target = tmp_path / "target"
        target.write_text(json.dumps(_installation_record()))
        result.symlink_to(target)
    assert DashboardHandoff(tmp_path).installation_result("a" * 64) is None


@pytest.mark.parametrize("status", ["failed", "done"])
def test_installation_json_does_not_complete_a_legacy_worker_request(tmp_path, status):
    pipe = tmp_path / "request"
    os.mkfifo(pipe)
    host = os.open(pipe, os.O_RDONLY | os.O_NONBLOCK)
    control = DashboardHandoff(tmp_path)
    try:
        identifier = control.request("setup")
        _, received, proof = os.read(host, 256).decode().split()
        assert identifier == received and len(identifier) == 32
        record = _installation_record(status=status)
        (tmp_path / "result").write_text(json.dumps(record))
        with pytest.raises(ValueError, match="bereits"):
            control.request("start")
        assert control.claim("setup", identifier, proof)
        (tmp_path / "result").write_text(identifier + " " + status + "\n")
        assert control.result() == identifier + " " + status
        assert control.installation_result(record["request"]) is None
        assert control.request("start") != identifier
    finally:
        os.close(host)


def test_previous_failure_is_not_an_answer_to_a_repeated_project_request(tmp_path):
    control = DashboardHandoff(tmp_path)
    old = _installation_record(status="failed")
    request = old["request"]
    (tmp_path / "last-failure").write_text(json.dumps(old))
    assert control.installation_result(request, previous=True) == old
    assert control.installation_result(request) is None
    current = {**old, "status": "running", "code": "installer_starting"}
    (tmp_path / "result").write_text(json.dumps(current))
    assert control.installation_result(request) == current
    (tmp_path / "last-failure").write_text(json.dumps(current))
    assert control.installation_result(request, previous=True) is None
