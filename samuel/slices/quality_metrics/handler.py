"""Associate an observation only with the preceding call in its own issue and run."""

from __future__ import annotations

import logging
import re

from samuel.core.bus import Bus
from samuel.core.evaluation_observation import ScoreAttribution
from samuel.core.events import Event, QualityCheckCompleted
from samuel.core.ports import IQualityMetricsRegistry

log = logging.getLogger(__name__)

SUBSCRIBES_TO = ["LLMCallCompleted", "CodeGenerated", "ScoreObserved"]
_DIGEST_RE = re.compile(r"sha256:[0-9a-f]{64}\Z")


class QualityMetricsHandler:
    def __init__(
        self,
        bus: Bus,
        registry: IQualityMetricsRegistry,
        max_tracked: int = 512,
    ) -> None:
        self._bus = bus
        self._registry = registry
        self._calls = ScoreAttribution[tuple[str, str, str]](max_tracked)

    def register(self, bus: Bus | None = None) -> None:
        b = bus or self._bus
        b.subscribe("LLMCallCompleted", self.on_llm_call)
        b.subscribe("CodeGenerated", self.on_llm_call)
        b.subscribe("ScoreObserved", self.on_eval)

    def on_llm_call(self, event: Event) -> None:
        payload = event.payload or {}
        if event.correlation_id:
            self._calls.track(
                event.name,
                payload,
                event.correlation_id,
                (
                    str(payload.get("provider", "")),
                    str(payload.get("model", "")),
                    str(payload.get("task", "")),
                ),
            )

    def on_eval(self, event: Event) -> None:
        payload = event.payload or {}
        issue = payload.get("issue")
        score = payload.get("score")
        if issue is None or not isinstance(score, (int, float)):
            return
        try:
            issue_i = int(issue)
        except (TypeError, ValueError):
            return
        if event.name != "ScoreObserved":
            return
        required = (
            payload.get("non_binding") is True,
            payload.get("evidence_origin") == "bound_acceptance_evidence",
            bool(_DIGEST_RE.fullmatch(str(payload.get("observation_key", "")))),
            bool(_DIGEST_RE.fullmatch(str(payload.get("score_key", "")))),
            bool(_DIGEST_RE.fullmatch(str(payload.get("scoring_policy_digest", "")))),
            bool(str(payload.get("scoring_policy_version", ""))),
            bool(str(payload.get("formula_version", ""))),
        )
        if not all(required) or payload.get("scoreability") != "scoreable":
            return
        key = self._calls.track(event.name, payload, event.correlation_id)
        if key is None:
            return
        provider, model, task = key
        passed: bool | None = None
        criteria = payload.get("categories") if isinstance(payload.get("categories"), dict) else {}
        metadata = {
            "observation_key": payload["observation_key"],
            "scoring_policy_version": payload["scoring_policy_version"],
            "scoring_policy_digest": payload.get("scoring_policy_digest"),
            "formula_version": payload["formula_version"],
            "observation_schema": str(payload.get("observation_schema") or "bound.v1"),
            "evidence_origin": payload["evidence_origin"],
            "non_binding": True,
        }

        try:
            self._registry.record(
                provider,
                model,
                task,
                float(score),
                passed,
                metadata=metadata,
            )
        except Exception:
            log.exception("quality registry record failed")
            return

        try:
            self._bus.publish(
                QualityCheckCompleted(
                    payload={
                        "provider": provider,
                        "model": model,
                        "task": task,
                        "score": float(score),
                        "passed": passed,
                        "non_binding": True,
                        "observation": metadata,
                        "criteria": criteria,
                        "issue": issue_i,
                    },
                    correlation_id=event.correlation_id,
                )
            )
        except Exception:
            log.exception("publish QualityCheckCompleted failed")
