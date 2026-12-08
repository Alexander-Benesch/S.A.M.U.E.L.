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
