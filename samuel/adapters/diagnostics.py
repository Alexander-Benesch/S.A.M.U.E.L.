"""One local, fixed-schema diagnostic stream per installation. No audit dependency."""

from __future__ import annotations

import logging
import re
import secrets
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from samuel import __build_info__
from samuel.adapters.function_trace import FunctionTrace
from samuel.adapters.system_log import ROW, Journal
from samuel.core.gate_metadata import GATE_NAMES, GATE_STATUSES

# Fixed identifiers are deliberately independent of translated event messages.
_OUTCOMES = {
    "NoTemplateAnchor": ("SAM-40006", "SKIPPED"),
    "NoLocalStylesheet": ("SAM-40007", "UNAVAILABLE"),
    "NoMatchingRule": ("SAM-40008", "UNAVAILABLE"),
    "PlanPosted": ("SAM-40001", "POSTED"),
    "PlanRetry": ("SAM-40002", "RETRY"),
    "PlanReplanRejected": ("SAM-40003", "REJECTED"),
    "PlanBlocked": ("SAM-40004", "BLOCKED"),
    "ScopeCreepDetected": ("SAM-40005", "WARNING"),
    "ImplementationFailed": ("SAM-50001", "FAILED"),
    "CandidateSubmissionRejected": ("SAM-50002", "REJECTED"),
    "GateFailed": ("SAM-60001", "FAILED"),
    "ACFailed": ("SAM-60002", "FAILED"),
    "ReviewBlocked": ("SAM-70001", "BLOCKED"),
    "PRCreationFailed": ("SAM-70002", "FAILED"),
    "WorkflowBlocked": ("SAM-80001", "BLOCKED"),
    "IssueSkipped": ("SAM-80002", "SKIPPED"),
    "ResumeBlocked": ("SAM-80003", "BLOCKED"),
    "LLMBudgetBlocked": ("SAM-30001", "BLOCKED"),
}
_COMMANDS = {
    "PlanIssue": "SAM-40000",
    "ReplanIssue": "SAM-40000",
    "Implement": "SAM-50000",
    "Evaluate": "SAM-60000",
    "Review": "SAM-70000",
}


class _Lane(threading.local):
    def __init__(self) -> None:
        self.attempt = secrets.token_hex(8)
        self.depth = 0
        self.command = False


class Diagnostics(logging.Handler):
    def __init__(self, data_dir: Path, level: str) -> None:
        super().__init__(logging.WARNING)
        self.journal = Journal(data_dir / "diagnostics")
        self.effective = level
        self.lane = _Lane()
        self._buffer_lock = threading.RLock()
        self.pending = bytearray()
        self.last_flush = time.monotonic()
        self.write_failure: dict[str, str] = {}
        self.trace = FunctionTrace(self._call)
        self.stopped = False
        build = __build_info__
        self.revision = build.revision or "unknown"
        if build.dirty:
            self.revision += "+"
        elif build.dirty is None:
            self.revision += "?"
        logger = logging.getLogger("samuel")
        for prior in list(logger.handlers):
            if isinstance(prior, Diagnostics):
                prior.close()
        logger.addHandler(self)
        self._record("SAM-10000", "START", True)
        if level == "DEBUG":
            try:
                self.trace.start()
            except Exception:
                self.trace.failure.update({"error": "SAM-10001"})
                self._record("SAM-10001", "UNAVAILABLE", True)

    @property
    def write_failed(self) -> bool:
        return bool(self.write_failure)

    def _call(self, key: str, kind: str) -> None:
        lane = self.lane
        if kind in {"RETURN", "YIELD", "UNWIND"}:
            lane.depth = max(0, lane.depth - 1)
        self._record(key, kind)
        if kind in {"START", "RESUME", "THROW"}:
            lane.depth += 1

    def _record(self, key: str, kind: str, immediate: bool = False) -> None:
        try:
            lane = self.lane
            row = (
                f"{time.time_ns() // 1_000_000} {lane.attempt} {self.revision} "
                f"{self.effective} {key} {kind} {lane.depth}"
            ).encode("ascii")
            if not ROW.fullmatch(row):
                self.write_failure.update({"error": "SAM-10005"})
                return
            with self._buffer_lock:
                if self.stopped:
                    return
                self.pending.extend(row + b"\n")
                if (
                    immediate
                    or len(self.pending) >= 16384
                    or time.monotonic() - self.last_flush >= 1
                ):
                    self.flush()
        except Exception:
            self.write_failure.update({"error": "SAM-10005"})

    def flush(self) -> None:
        with self._buffer_lock:
            if not self.pending:
                return
            try:
                self.journal.append(bytes(self.pending))
            except Exception:
                self.write_failure.update({"error": "SAM-10006"})
            finally:
                self.pending.clear()
                self.last_flush = time.monotonic()

    def close(self) -> None:
        if self.stopped:
            return
        self.trace.stop()
        logging.getLogger("samuel").removeHandler(self)
        self._record("SAM-10000", "STOP", True)
        self.stopped = True
        super().close()

    def emit(self, record: logging.LogRecord) -> None:
        # Never call getMessage(), format(), or inspect exception data.
        kind = (
            "CRITICAL" if record.levelno >= 50 else "ERROR" if record.levelno >= 40 else "WARNING"
        )
        self._record("SAM-10002", kind, True)

    @contextmanager
    def command(self, name: str) -> Iterator[None]:
        lane = self.lane
        if lane.command and name not in _COMMANDS:
            yield
            return
        previous = lane.attempt, lane.command
        lane.attempt, lane.command = secrets.token_hex(8), True
        code = _COMMANDS.get(name, "SAM-10003")
        self._record(code, "START")
        try:
            yield
        except BaseException:
            self._record(code, "UNWIND", True)
            raise
        else:
            self._record(code, "RETURN", True)
        finally:
            lane.attempt, lane.command = previous

    def gate(self, gate: int | str, status: str | None) -> None:
        if gate in GATE_NAMES and status in GATE_STATUSES | {"start"}:
            self._record(f"G-{gate}", str(status).upper(), status != "start")

    def outcome(self, name: str) -> None:
        if item := _OUTCOMES.get(name):
            self._record(*item, True)

    def snapshot(self, attempt: str | None, *, details: bool) -> dict[str, Any]:
        if details:
            self.flush()
        result: dict[str, Any] = {
            "level": self.effective,
            "revision": self.revision,
            "monitoring": self.trace.tool is not None,
            "trace_failed": bool(self.trace.failure),
            "trace_error": self.trace.failure.get("error"),
            "write_error": self.write_failure.get("error"),
            "write_failed": self.write_failed,
            "attempts": [],
            "report": "",
        }
        if not details:
            return result
        try:
            rows, size, partial = self.journal.recent()
        except Exception:
            return {**result, "read_failed": True, "error": "SAM-10007"}
        choices: dict[str, str] = {}
        selected: list[str] = []
        calls = 0
        for row in reversed(rows):
            timestamp, token, _, _, key, kind, _ = row.split()
            if len(choices) < 100:
                choices.setdefault(token, f"{timestamp} {key} {kind}")
            if token == attempt:
                # Reserve room for earlier decisions even in a very busy trace.
                if key.startswith("F-"):
                    calls += 1
                if len(selected) >= 2000 or (key.startswith("F-") and calls > 1800):
                    partial = True
                    continue
                selected.append(row)
        result.update(
            bytes=size,
            partial=partial,
            attempts=list(choices.items()),
            write_failed=self.write_failed,
        )
        if selected and attempt and re.fullmatch("[a-f0-9]{16}", attempt):
            result["report"] = "\n".join(
                [
                    "S.A.M.U.E.L. / Systemdiagnose v1",
                    "UTC-ms Versuch Revision Stufe Kennung Ergebnis Tiefe",
                    *reversed(selected),
                    "Ausschnitt begrenzt oder unvollständig"
                    if partial or self.write_failed or self.trace.failure
                    else "Ende des Ausschnitts",
                    "",
                ]
            )
        return result
