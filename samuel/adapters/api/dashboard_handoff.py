"""Submit fixed lifecycle requests to the managed installer's host wrapper."""

from __future__ import annotations

import os
import secrets
import threading
import time
from pathlib import Path


class DashboardHandoff:
    def __init__(self, directory: Path = Path("/run/samuel-dashboard-control")) -> None:
        self.directory = directory
        self._lock = threading.Lock()
        self._pending: tuple[str, str, str] | None = None
        self._expires = 0.0

    def available(self) -> bool:
        return (self.directory / "request").is_fifo()

    def result(self) -> str:
        try:
            return (self.directory / "result").read_text().strip()
        except FileNotFoundError:
            return ""

    def request(self, operation: str) -> str:
        if operation not in {"setup", "start"}:
            raise ValueError("Unbekannte Hostaktion.")
        with self._lock:
            if self._pending and time.monotonic() < self._expires:
                prior = self._pending[1]
                if not self.result().startswith(prior + " "):
                    raise ValueError("Eine Änderung wird bereits übernommen.")
            request_id, proof = secrets.token_hex(16), secrets.token_hex(16)
            fd = os.open(self.directory / "request", os.O_WRONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
            try:
                os.write(fd, f"{operation} {request_id} {proof}\n".encode("ascii"))
            finally:
                os.close(fd)
            self._pending = (operation, request_id, proof)
            self._expires = time.monotonic() + 300
            return request_id

    def claim(self, operation: str, request_id: str, proof: str) -> bool:
        """A write to the FIFO alone never authorizes a host transition."""
        with self._lock:
            if self._pending is None or time.monotonic() >= self._expires:
                return False
            verb, identifier, expected = self._pending
            if (operation, request_id) != (verb, identifier) or not expected:
                return False
            if (
                len(proof) != 32
                or not proof.isascii()
                or not secrets.compare_digest(expected, proof)
            ):
                return False
            self._pending = (operation, request_id, "")
            return True
