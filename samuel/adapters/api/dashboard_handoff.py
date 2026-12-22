"""Submit fixed lifecycle requests to the managed installer's host wrapper."""

from __future__ import annotations

import json
import os
import re
import secrets
import stat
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

    def installation_result(self, request: str, *, previous: bool = False) -> dict[str, str] | None:
        """Read initial-installation diagnostics, never host-transition authority.

        The shared result file also carries legacy worker receipts. Installation
        records have exactly these five string fields; codes are 1–64 ASCII
        identifier characters and reasons are 1–512 printable characters.
        """
        if not isinstance(request, str) or re.fullmatch(r"[0-9a-f]{64}", request) is None:
            return None
        if not hasattr(os, "O_NOFOLLOW"):
            return None
        try:
            descriptor = os.open(
                self.directory / ("last-failure" if previous else "result"),
                os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
            )
            with os.fdopen(descriptor, "rb") as stream:
                if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                    return None
                raw = stream.read(8193)
            if len(raw) > 8192:
                return None
            value = json.loads(raw)
        except (OSError, ValueError, UnicodeError, RecursionError):
            return None
        fields = {"kind", "request", "status", "code", "reason"}
        if (
            not isinstance(value, dict)
            or set(value) != fields
            or any(not isinstance(value[key], str) for key in fields)
            or value["kind"] != "installation"
            or value["request"] != request
            or (previous and value["status"] != "failed")
            or value["status"] not in {"running", "failed", "done"}
            or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", value["code"]) is None
            or not 1 <= len(value["reason"]) <= 512
            or not value["reason"].isprintable()
            or not value["reason"].strip()
        ):
            return None
        return {key: value[key] for key in fields}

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
