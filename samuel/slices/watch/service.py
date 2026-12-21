"""Lifetime and operator controls for the existing watch scanner."""

from __future__ import annotations

import logging
from contextlib import AbstractContextManager, nullcontext
from datetime import datetime, timezone
from threading import Condition, Thread
from typing import cast

from samuel.core.bus import Bus
from samuel.core.commands import ScanIssuesCommand
from samuel.core.configuration_session import ConfigurationConflict
from samuel.core.state import StateStoreConflict
from samuel.core.workflow_recovery import digest

log = logging.getLogger(__name__)


def watch_lock(bus: Bus) -> AbstractContextManager[None]:
    authority = getattr(bus, "authority_state_store", None)
    if authority is None:
        return nullcontext()
    return cast(AbstractContextManager[None], authority.workflow_lock(digest("samuel:watch")))


def scan_once(bus: Bus, *, managed: bool = False) -> bool:
    try:
        result = bus.send(ScanIssuesCommand(payload={"dashboard_watch": True} if managed else {}))
    except ConfigurationConflict:
        log.info("Konfigurationsmodus aktiv; Watch wartet auf den nächsten Zyklus")
        return False
    except Exception:
        log.exception("Fehler im Watch-Loop")
        return False
    log.info("Scan abgeschlossen: %s", result)
    return (
        isinstance(result, dict)
        and not result.get("dispatched_failed")
        and result.get("activity_poll") != "no_scm"
    )


class DashboardWatch:
    """One dashboard worker per service, sharing the CLI's process lock and scan."""

    def __init__(self, bus: Bus):
        self.bus = bus
        self.marker = bus.state_store.data_dir / "dashboard-watch.enabled"
        self.cv = Condition()
        self.enabled = self.marker.is_file()
        self.closing = False
        self.state = "starting" if self.enabled else "manual"
        self.last_scan: str | None = None
        self.thread = Thread(target=self._serve, name="samuel-watch")

    def accepting(self) -> bool:
        with self.cv:
            return self.enabled and not self.closing

    def status(self) -> dict[str, object]:
        with self.cv:
            return {"enabled": self.enabled, "state": self.state, "last_scan": self.last_scan}

    def configure(self, enabled: bool) -> None:
        with self.cv:
            if enabled:
                self.marker.touch(mode=0o600, exist_ok=True)
            else:
                self.marker.unlink(missing_ok=True)
            if enabled != self.enabled:
                self.state = "starting" if enabled else "stopping"
            self.enabled = enabled
            self.cv.notify_all()

    def close(self) -> None:
        with self.cv:
            self.closing = True
            self.cv.notify_all()
        # A signal can interrupt Thread.start() before the worker gets an ID.
        # If it starts later, it observes closing before its first scan.
        if self.thread.ident is not None:
            self.thread.join()

    def _serve(self) -> None:
        while True:
            with self.cv:
                if not self.enabled:
                    self.state = "manual"
                self.cv.wait_for(lambda: self.enabled or self.closing)
                if self.closing:
                    return
            try:
                with watch_lock(self.bus):
                    while self.accepting():
                        with self.cv:
                            self.state = "scanning"
                        success = scan_once(self.bus, managed=True)
                        with self.cv:
                            self.last_scan = datetime.now(timezone.utc).isoformat()
                            self.state = "running" if success else "scan_failed"
                            interval = max(
                                1, int(self.bus.config.get("agent.auto.poll_interval", 30))
                            )
                            self.cv.wait_for(lambda: not self.accepting(), timeout=interval)
            except Exception as exc:
                log.warning("Watch-Dienst konnte den Scan nicht starten: %s", type(exc).__name__)
                with self.cv:
                    self.state = "busy" if isinstance(exc, StateStoreConflict) else "error"
                    self.cv.wait_for(lambda: not self.accepting(), timeout=30)
