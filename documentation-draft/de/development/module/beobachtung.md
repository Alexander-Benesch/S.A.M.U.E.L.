# Audit, Auswertung und Projektionen

<!-- Pfadanzeige -->
[Startseite](../../index.md) → [Integrieren und entwickeln](../index.md) → [Modulverzeichnis des Produktpakets](index.md) → **Audit, Auswertung und Projektionen**
<!-- /Pfadanzeige -->

Ereignisse lassen sich aufzeichnen, klassifizieren und auswerten. Für eine bindende Entscheidung ist zusätzlich der jeweils geltende Nachweisvertrag maßgeblich.

[Zur fachlichen Anleitung](../../assurance/evidence.md) · [Gesamtes Modulverzeichnis](index.md)

## samuel/slices/audit_trail/__init__.py

Kennzeichnet den Paketnamensraum `samuel.slices.audit_trail`.

## samuel/slices/audit_trail/bridge.py

Überführt Busereignisse in Audit-Einträge mit fachlicher Klassifikation.

**Übergaben im Code**

- `log_event` ruft `classify(cat, evt)` in [owasp.py](beobachtung.md#samuelslicesaudit_trailowasppy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `set_bus(bus: Any) → None`
- `set_correlation_id(cid: str) → None`
- `set_jsonl_path(path: Path | str) → None`
- `log_event(evt: str, cat: str, msg: str, *, lvl: str=…, issue: int=0, step: str=…, branch: str=…, trigger: str=…, source: str=…, caused_by: str=…, parent_evt: str=…, meta: dict | None=None) → str`
- `_write_jsonl(event_id: str, correlation_id: str, payload: dict) → str`

</details>

## samuel/slices/audit_trail/handler.py

Schreibt und liest Audit-Einträge über den konfigurierten Sink.

**Übergaben im Code**

- `AuditHandler.handle` ruft `classify(cat, evt)` in [owasp.py](beobachtung.md#samuelslicesaudit_trailowasppy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `AuditHandler`
- `AuditHandler.__init__(self, sinks: list[IAuditSink])`
- `AuditHandler.register(self, bus: Any) → None`
- `AuditHandler.handle(self, event: Event) → None`

</details>

## samuel/slices/audit_trail/owasp.py

Macht die gemeinsame OWASP-Klassifikation im Audit-Slice verfügbar.

## samuel/slices/audit_trail/tests/__init__.py

Kennzeichnet das Testpaket für audit_trail.

## samuel/slices/audit_trail/tests/test_bridge.py

Regressionstests zu [bridge.py](beobachtung.md#samuelslicesaudit_trailbridgepy). Konkrete Prüffälle: `test_log_event_publishes_to_bus`, `test_log_event_with_correlation_id`, `test_log_event_with_causation`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/audit_trail/tests/test_bridge.py`.

## samuel/slices/audit_trail/tests/test_handler.py

Regressionstests zu [handler.py](beobachtung.md#samuelslicesaudit_trailhandlerpy). Konkrete Prüffälle: `test_handler_receives_all_events`, `test_handler_includes_correlation_id`, `test_handler_owasp_classification`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/audit_trail/tests/test_handler.py`.

## samuel/slices/audit_trail/tests/test_owasp.py

Regressionstests zu [owasp.py](beobachtung.md#samuelslicesaudit_trailowasppy). Konkrete Prüffälle: `test_classify_exact_match`, `test_classify_cat_fallback`, `test_classify_unknown_returns_none`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/audit_trail/tests/test_owasp.py`.

## samuel/slices/evaluation/__init__.py

Kennzeichnet den Paketnamensraum `samuel.slices.evaluation`.

## samuel/slices/evaluation/baseline_store.py

Speichert issuebezogene Vergleichswerte für die Auswertung.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_path(data_dir: Path | str) → Path`
- `load_baselines(data_dir: Path | str) → dict[int, float]`
- `get_baseline(data_dir: Path | str, issue_number: int, default: float=0.0) → float`
- `promote_baseline(data_dir: Path | str, issue_number: int, score: float) → float`
- `_write_atomic(data_dir: Path | str, baselines: dict[int, float]) → None`

</details>

## samuel/slices/evaluation/bound_scoring.py

Berechnet eine informative Bewertung aus der gebundenen Gate-Beobachtung.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `derive_bound_score(acceptance_evidence: dict[str, Any] | None, config: EvalSchema) → dict[str, Any]`
- `_coverage(evaluated: int, total: int) → dict[str, Any]`
- `_not_scoreable(config: EvalSchema, reason: str, *, criteria: list[dict[str, Any]] | None=None, categories: dict[str, dict[str, Any]] | None=None, coverage: dict[str, Any] | None=None) → dict[str, Any]`

</details>

## samuel/slices/evaluation/events.py

Definiert die Ereignistypen und Nutzdaten für den Fachbereich `evaluation`.

## samuel/slices/evaluation/handler.py

Verarbeitet gebundene Gate-Ergebnisse als passive Qualitätsbeobachtung.

**Übergaben im Code**

- `EvaluationHandler.handle` ruft `EvalFailed(payload=…, correlation_id=correlation_id)` in [events.py](kern.md#samuelcoreeventspy) auf.
- `EvaluationHandler.observe` ruft `EvaluationTerminalRecord(terminal_key=terminal_key, issue_number=…, status=…, payload=payload, observed_at=event.ts)` in [state.py](laufzeit.md#samuelcorestatepy) auf.
- `EvaluationHandler.__init__` ruft `load_eval_config(config_dir)` in [config.py](laufzeit.md#samuelcoreconfigpy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `EvaluationHandler`
- `EvaluationHandler.__init__(self, bus: Bus, scm: IVersionControl | None=None, config_dir: str | Path=…, data_dir: str | Path=…, config: IConfig | None=None, eval_config: EvalSchema | None=None, observation_store: IObservationStore | None=None) → None`
- `EvaluationHandler.register_bound_observer(self) → None`
- `EvaluationHandler.observe(self, event: Event) → dict[str, Any]`
- `EvaluationHandler._effective_baseline(self, issue_number: int) → float`
- `EvaluationHandler.handle(self, cmd: Command) → Any`
- `_format_eval_comment(issue_number: int, result: EvalResult) → str`

</details>

## samuel/slices/evaluation/observation_store.py

Verwaltet die deduplizierte Projektion gebundener Beobachtungen.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `ObservationConflictError` · Basistypen `ValueError`
- Typ `EvaluationObservationStore`
- `EvaluationObservationStore.__init__(self, data_dir: str | Path) → None`
- Eigenschaft `EvaluationObservationStore.path → Path`
- Statische Methode `EvaluationObservationStore._empty() → dict[str, Any]`
- `EvaluationObservationStore.load(self) → dict[str, Any]`
- `EvaluationObservationStore.record_observation(self, payload: dict[str, Any]) → Literal['created', 'duplicate']`
- `EvaluationObservationStore._record_observation(self, payload: dict[str, Any]) → Literal['created', 'duplicate']`
- `EvaluationObservationStore.record_score(self, payload: dict[str, Any]) → Literal['created', 'duplicate']`
- `EvaluationObservationStore._record_score(self, payload: dict[str, Any]) → Literal['created', 'duplicate']`
- `EvaluationObservationStore.record_unavailable(self, payload: dict[str, Any]) → Literal['created', 'duplicate']`
- `EvaluationObservationStore._record_unavailable(self, payload: dict[str, Any]) → Literal['created', 'duplicate']`
- `EvaluationObservationStore._write(self, document: dict[str, Any]) → None`

</details>

## samuel/slices/evaluation/presentation.py

Bereitet Beobachtungen und Score für die Anzeige auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `render_score_observation(payload: dict[str, Any]) → str`
- Typ `ScorePresentationHandler`
- `ScorePresentationHandler.__init__(self, bus: Any, *, scm: IVersionControl | None, request_timeout: float=10.0) → None`
- `ScorePresentationHandler.register(self) → None`
- Statische Methode `ScorePresentationHandler._key(payload: dict[str, Any]) → tuple[int, str]`
- `ScorePresentationHandler.on_score_observed(self, event: Event) → dict[str, Any]`
- `ScorePresentationHandler.on_pr_created(self, event: Event) → dict[str, Any]`
- `ScorePresentationHandler._post(self, pr_number: int, score: dict[str, Any]) → None`
- Statische Methode `ScorePresentationHandler._report_timeout(thread: threading.Thread, pr_number: int) → None`

</details>

## samuel/slices/evaluation/replay.py

Leitet Bewertungen aus vorhandenen Beobachtungen ohne erneute Ausführung der Gates ab.

**Übergaben im Code**

- `build_score_derivation` ruft `canonical_digest(scoring_policy)` in [evaluation_observation.py](vertraege.md#samuelcoreevaluation_observationpy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `ScoreReplay`
- `ScoreReplay.__init__(self, store: IObservationStore, policies: Iterable[EvalSchema]) → None`
- `ScoreReplay.replay(self, *, issue_number: int | None=None) → dict[str, Any]`
- `build_score_derivation(observation: ObservationRecord, config: EvalSchema) → ScoreDerivationRecord`
- `_gate_blocked(value: Any) → bool`

</details>

## samuel/slices/evaluation/scoring.py

Berechnet Bewertungswerte aus den übergebenen Merkmalen.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `CriterionResult`
    - Deklarierte Felder: `name: str`, `score: float`, `weight: float`, `passed: bool`, `reason: str`.
- Typ `EvalResult`
    - Deklarierte Felder: `passed: bool`, `score: float`, `baseline: float`, `criteria: list[CriterionResult]`, `fail_fast_blocked: list[str]`.
- `compute_score(criteria_scores: dict[str, float], config: EvalSchema) → EvalResult`
- `append_history(data_dir: Path, issue_number: int, result: EvalResult, history_max: int=…) → list[dict[str, Any]]`

</details>

## samuel/slices/evaluation/tests/__init__.py

Kennzeichnet das Testpaket für evaluation.

## samuel/slices/evaluation/tests/test_baseline_store.py

Regressionstests zu [baseline_store.py](beobachtung.md#samuelslicesevaluationbaseline_storepy). Konkrete Prüffälle: `test_returns_empty_when_file_missing`, `test_corrupt_json_treated_as_empty`, `test_non_dict_payload_treated_as_empty`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/evaluation/tests/test_baseline_store.py`.

## samuel/slices/evaluation/tests/test_bound_observer.py

Regressionstests im Paket `samuel.slices.evaluation`. Konkrete Prüffälle: `test_bound_observer_scores_each_tag_once_and_keeps_empty_families_na`, `test_bound_observer_is_idempotent_but_tracks_replayed_correlation`, `test_manual_only_observation_is_explicitly_not_scoreable`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/evaluation/tests/test_bound_observer.py`.

## samuel/slices/evaluation/tests/test_config.py

Regressionstests im Paket `samuel.slices.evaluation`. Konkrete Prüffälle: `test_valid_defaults`, `test_weights_must_sum_to_one`, `test_fail_fast_on_unknown_check`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/evaluation/tests/test_config.py`.

## samuel/slices/evaluation/tests/test_handler.py

Regressionstests zu [handler.py](beobachtung.md#samuelslicesevaluationhandlerpy). Konkrete Prüffälle: `test_invalid_eval_config_fails_instead_of_silently_relabelling_policy`, `test_eval_pass`, `test_eval_fail_low_score`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/evaluation/tests/test_handler.py`.

## samuel/slices/evaluation/tests/test_presentation.py

Regressionstests zu [presentation.py](beobachtung.md#samuelslicesevaluationpresentationpy). Konkrete Prüffälle: `test_markdown_is_explicitly_non_binding`, `test_score_subscriber_does_no_external_io_and_pr_queues_presentation`, `test_bus_delivery_joins_observation_and_pr`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/evaluation/tests/test_presentation.py`.

## samuel/slices/evaluation/tests/test_scoring.py

Regressionstests zu [scoring.py](beobachtung.md#samuelslicesevaluationscoringpy). Konkrete Prüffälle: `test_all_perfect`, `test_all_zero`, `test_weighted_score_correct`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/evaluation/tests/test_scoring.py`.

## samuel/slices/privacy/__init__.py

Kennzeichnet den Paketnamensraum `samuel.slices.privacy`.

## samuel/slices/privacy/ai_act.py

Erschließt die Risikoeinstufung des Einsatzes im Datenschutz-Slice.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `enrich_llm_event_payload(payload: dict[str, Any], *, prompt: str=…, system_prompt_version: str=…, temperature: float | None=None, model_version: str=…) → dict[str, Any]`
- `get_risk_classification() → dict[str, Any]`

</details>

## samuel/slices/privacy/ai_act_mapping.py

Stellt die Zuordnung von Produktdaten zu den unterstützten AI-Act-Artikeln bereit.

## samuel/slices/privacy/handler.py

Verarbeitet die Datenschutzfunktionen und gibt die entsprechenden Ansichten zurück.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `load_configured_provider_names(config_dir: Path | str=…) → tuple[str, ...]`
- Typ `PromptSanitizer`
- `PromptSanitizer.__init__(self, config: dict[str, Any] | None=None) → None`
- `PromptSanitizer.sanitize(self, text: str) → tuple[str, list[dict[str, Any]]]`
- Typ `TransferWarning`
- `TransferWarning.__init__(self, config: dict[str, Any] | None=None, providers: tuple[str, ...] | list[str] | None=None) → None`
- `TransferWarning.check_provider(self, provider: str) → dict[str, Any]`
- `TransferWarning.check_all_providers(self) → list[dict[str, Any]]`
- Typ `PrivacyHandler`
- `PrivacyHandler.__init__(self, bus: Bus, config: IConfig | None=None, config_dir: Path | str=…) → None`
- Statische Methode `PrivacyHandler._load_privacy_config(config_dir: Path | str) → dict[str, Any]`
- `PrivacyHandler.check_retention(self) → dict[str, Any]`
- `PrivacyHandler.handle_delete_user_data(self, user_identifier: str) → dict[str, Any]`
- `_anonymize_value(value: Any, needle: str, replacement: str) → tuple[Any, int]`

</details>

## samuel/slices/privacy/retention.py

Ermittelt den Aufbewahrungsbestand und verarbeitet die ausdrücklich zugelassenen Maßnahmen.

**Übergaben im Code**

- `create_managed_backup` ruft `ManagedBackupRecord(backup_id=backup_id, path=destination, digest=digest, instance_uuid=status.authority_instance, authority_epoch=status.authority_epoch, created_at=now)` in [state.py](laufzeit.md#samuelcorestatepy) auf.
- `RetentionCoordinator._execution_plan` ruft `retention_plan_digest(category_id=category.category_id, category_digest=…, profile_role_digest=self._policy.profile_role_digest, cutoff_utc=cutoff, anchor=category.anchor, object_ids=object_ids)` in [retention.py](laufzeit.md#samuelcoreretentionpy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `RetentionCoordinator`
- `RetentionCoordinator.__init__(self, *, policy: RetentionPolicyConfig, state: IRetentionStateStore, authority: IAuthorityStateStore, execution: IRetentionExecutionStore, audit_files: Iterable[Path]=…, workspaces: Iterable[WorkspaceRecord]=…, clock: Callable[[], datetime] | None=None) → None`
- `RetentionCoordinator.validate_catalog(self) → list[dict[str, str]]`
- `RetentionCoordinator.approve(self, category_id: str, *, reason: str) → dict[str, Any]`
- `RetentionCoordinator.suspend(self, category_id: str, *, reason: str) → dict[str, Any]`
- `RetentionCoordinator.set_emergency_stop(self, enabled: bool, *, reason: str) → dict[str, Any]`
- `RetentionCoordinator.activate(self, category_id: str, *, plan_digest: str, cutoff_utc: datetime, reason: str) → dict[str, Any]`
- `RetentionCoordinator.execute(self, category_id: str, *, plan_digest: str, cutoff_utc: datetime, reason: str) → dict[str, Any]`
- Statische Methode `RetentionCoordinator._receipt_payload(receipt: RetentionExecutionRecord) → dict[str, Any]`
- `RetentionCoordinator.dry_run(self, *, at: datetime | None=None) → dict[str, Any]`
- `RetentionCoordinator.status(self) → dict[str, Any]`
- `RetentionCoordinator._category_report(self, category_id: str, category: RetentionCategoryPolicy, now: datetime, findings: list[dict[str, str]]) → dict[str, Any]`
- `RetentionCoordinator._category(self, category_id: str) → RetentionCategoryPolicy`
- `RetentionCoordinator._execution_plan(self, category: RetentionCategoryPolicy, cutoff: datetime, *, rows: list[dict[str, Any]] | None=None) → dict[str, Any]`
- `RetentionCoordinator._managed_backup_files(self, category_id: str, rows: list[dict[str, Any]], findings: list[dict[str, str]]) → dict[str, int]`
- `RetentionCoordinator._row_counts(self, category: RetentionCategoryPolicy, rows: list[dict[str, Any]], cutoff: datetime | None) → dict[str, Any]`
- `RetentionCoordinator._audit_counts(self, category_id: str, cutoff: datetime | None, findings: list[dict[str, str]]) → dict[str, Any]`
- Statische Methode `RetentionCoordinator._workspace_counts(category: RetentionCategoryPolicy, rows: list[WorkspaceRecord], cutoff: datetime | None) → dict[str, Any]`
- `_parse_timestamp(value: Any) → datetime | None`
- `_row_protection(category_id: str, row: dict[str, Any]) → str | None`
- `_last_audit_timestamp(path: Path) → tuple[str, datetime | None]`
- `create_managed_backup(*, policy: RetentionPolicyConfig, diagnostics: IStateDiagnostics, state: IRetentionStateStore, at: datetime | None=None) → ManagedBackupRecord`

</details>

## samuel/slices/privacy/tests/__init__.py

Kennzeichnet das Testpaket für privacy.

## samuel/slices/privacy/tests/test_ai_act.py

Regressionstests zu [ai_act.py](beobachtung.md#samuelslicesprivacyai_actpy). Konkrete Prüffälle: `test_trailer_with_version`, `test_trailer_without_version`, `test_trailer_format_machine_readable`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/privacy/tests/test_ai_act.py`.

## samuel/slices/privacy/tests/test_handler.py

Regressionstests zu [handler.py](beobachtung.md#samuelslicesprivacyhandlerpy). Konkrete Prüffälle: `test_preserves_literal_localhost`, `test_localhost_exception_keeps_other_addresses_private`, `test_localhost_with_mixed_private_data_and_custom_replacement`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/privacy/tests/test_handler.py`.

## samuel/slices/quality_metrics/__init__.py

Kennzeichnet den Paketnamensraum `samuel.slices.quality_metrics`.

## samuel/slices/quality_metrics/events.py

Definiert die Ereignistypen und Nutzdaten für den Fachbereich `quality_metrics`.

## samuel/slices/quality_metrics/handler.py

Ordnet passive Qualitätsbeobachtungen dem vorangegangenen Modellaufruf zu.

**Übergaben im Code**

- `QualityMetricsHandler.on_eval` ruft `QualityCheckCompleted(payload=…, correlation_id=event.correlation_id)` in [events.py](kern.md#samuelcoreeventspy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `QualityMetricsHandler`
- `QualityMetricsHandler.__init__(self, bus: Bus, registry: IQualityMetricsRegistry, max_tracked: int=512) → None`
- `QualityMetricsHandler.register(self, bus: Bus | None=None) → None`
- `QualityMetricsHandler.on_llm_call(self, event: Event) → None`
- `QualityMetricsHandler.on_eval(self, event: Event) → None`

</details>

## samuel/slices/quality_metrics/tests/__init__.py

Kennzeichnet das Testpaket für quality_metrics.

## samuel/slices/quality_metrics/tests/test_handler.py

Regressionstests zu [handler.py](beobachtung.md#samuelslicesquality_metricshandlerpy). Konkrete Prüffälle: `test_llm_then_bound_observation_records_and_publishes`, `test_eval_without_prior_llm_is_ignored`, `test_historical_eval_events_are_not_consumed`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/quality_metrics/tests/test_handler.py`.

## samuel/slices/run_projection/__init__.py

Kennzeichnet den Paketnamensraum `samuel.slices.run_projection`.

## samuel/slices/run_projection/handler.py

Verdichtet Ereignisse eines Versuchs zu einer lesbaren, redigierten Laufansicht.

**Übergaben im Code**

- `RunProjectionHandler._outcome` ruft `reduce_workflow_outcome(facts)` in [workflow_outcome.py](laufzeit.md#samuelcoreworkflow_outcomepy) auf.
- `RunProjectionHandler._record_projection` ruft `RunProjectionRecord(projection_key=projection_key, issue_number=issue_number, correlation_id=correlation_id, series=…, status=outcome.projection_status, payload=projection_payload, updated_at=updated_at)` in [state.py](laufzeit.md#samuelcorestatepy) auf.
- `_safe` ruft `redact_secrets(value)` in [security_policy.py](vertraege.md#samuelcoresecurity_policypy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_safe(value: Any) → Any`
- `_digest(value: Any) → str`
- `_parse_ts(value: Any) → datetime`
- Typ `RunProjectionHandler`
- `RunProjectionHandler.__init__(self, bus: Bus, store: IRunProjectionStore) → None`
- `RunProjectionHandler.register(self) → None`
- `RunProjectionHandler.observe(self, event: Event) → None`
- `RunProjectionHandler.record(self, *, issue_number: int, correlation_id: str, event_name: str, payload: dict[str, Any], timestamp: datetime | str) → None`
- `RunProjectionHandler._record_projection(self, *, projection_key: str, issue_number: int, correlation_id: str, event_key: str, envelope: dict[str, Any], observed_at: datetime) → None`
- Statische Methode `RunProjectionHandler._outcome(events: list[dict[str, Any]]) → WorkflowOutcome`
- Statische Methode `RunProjectionHandler._outcome_payload(outcome: WorkflowOutcome) → dict[str, Any]`
- `RunProjectionHandler.reconcile_existing(self) → dict[str, int]`
- `RunProjectionHandler.backfill_audit(self, data_dir: str | Path) → dict[str, int]`

</details>

## samuel/slices/scoring/__init__.py

Kennzeichnet den Paketnamensraum `samuel.slices.scoring`.

## samuel/slices/scoring/handler.py

Leitet kriteriumsbezogene Bewertungen aus der Akzeptanzverifikation ab.

**Übergaben im Code**

- `ScoringHandler.handle` ruft `VerifyACCommand(payload=…)` in [commands.py](kern.md#samuelcorecommandspy) auf.
- `ScoringHandler._publish` ruft `Scored(payload=payload, correlation_id=correlation_id)` in [events.py](kern.md#samuelcoreeventspy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `map_ac_results_to_criteria(results: list[dict[str, Any]]) → dict[str, float]`
- `_extract_plan_comment(scm: IVersionControl, issue_number: int) → str`
- Typ `ScoringHandler`
- `ScoringHandler.__init__(self, bus: Bus, scm: IVersionControl | None=None) → None`
- `ScoringHandler.handle(self, cmd: Command) → Any`
- `ScoringHandler._publish(self, carried: dict[str, Any], issue_number: int, criteria_scores: dict[str, float], reason: str | None, correlation_id: str, *, ac_total: int=0, ac_verified: int=0, ac_automatic_total: int=0, ac_automatic_passed: int=0, ac_automatic_failed: int=0, ac_manual_pending: int=0) → None`

</details>

## samuel/slices/scoring/tests/__init__.py

Kennzeichnet das Testpaket für scoring.

## samuel/slices/scoring/tests/test_handler.py

Regressionstests zu [handler.py](beobachtung.md#samuelslicesscoringhandlerpy). Konkrete Prüffälle: `test_all_passed_diff_only`, `test_partial_diff_failures`, `test_grep_maps_to_scope_compliant`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/scoring/tests/test_handler.py`.

## samuel/slices/sequence/__init__.py

Kennzeichnet den Paketnamensraum `samuel.slices.sequence`.

## samuel/slices/sequence/handler.py

Zeichnet Ereignisfolgen auf und prüft sie bei vorgegebener Erwartung.

**Übergaben im Code**

- `SequenceHandler.validate_sequence` ruft `Event(name=…, payload=…)` in [events.py](kern.md#samuelcoreeventspy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `SequenceHandler`
- `SequenceHandler.__init__(self, bus: Bus, *, mode: str=…, patterns_path: Path | str | None=None) → None`
- `SequenceHandler.record_event(self, event_name: str) → None`
- `SequenceHandler.get_patterns(self, min_count: int=2) → list[dict[str, Any]]`
- `SequenceHandler.validate_sequence(self, expected: list[str]) → dict[str, Any]`
- `SequenceHandler.save_patterns(self, path: Path | str | None=None) → Path`
- `SequenceHandler._load_patterns(self) → None`
- Eigenschaft `SequenceHandler.mode → str`
- `SequenceHandler.mode(self, value: str) → None`
- `SequenceHandler.get_log(self) → list[str]`
- `SequenceHandler.clear(self) → None`

</details>

## samuel/slices/sequence/tests/__init__.py

Kennzeichnet das Testpaket für sequence.

## samuel/slices/sequence/tests/test_handler.py

Regressionstests zu [handler.py](beobachtung.md#samuelslicessequencehandlerpy). Konkrete Prüffälle: `test_record_single_event`, `test_record_multiple_events_creates_bigrams`, `test_patterns_with_min_count`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/sequence/tests/test_handler.py`.

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#audit-auswertung-und-projektionen) |
