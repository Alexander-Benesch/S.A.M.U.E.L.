# Dashboard, Einrichtung und Betriebsdienste

<!-- Pfadanzeige -->
[Startseite](../../index.md) → [Integrieren und entwickeln](../index.md) → [Modulverzeichnis des Produktpakets](index.md) → **Dashboard, Einrichtung und Betriebsdienste**
<!-- /Pfadanzeige -->

Diese Fachkomponenten bedienen Einrichtung, Projektstatus, Diagnose und weitere Betriebsaufgaben. Das Dashboard führt die Daten zu bedienbaren Ansichten zusammen.

[Zur fachlichen Anleitung](../../operations/dashboard.md) · [Gesamtes Modulverzeichnis](index.md)

## samuel/slices/__init__.py

Kennzeichnet den Paketnamensraum `samuel.slices`.

## samuel/slices/changelog/__init__.py

Kennzeichnet den Paketnamensraum `samuel.slices.changelog`.

## samuel/slices/changelog/aggregate.py

Ermittelt Changelogeinträge aus dem Git-Verlauf ab einem Bezugsstand.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `aggregate_from_git(project_root: Path, since_rev: str=…, until_rev: str=…) → list[dict[str, str]]`
- `latest_tag(project_root: Path) → str`
- `phase_tag(phase: int) → str`

</details>

## samuel/slices/changelog/handler.py

Bereitet die Änderungsübersicht auf und bedient die angeforderte Ausgabe.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `ChangelogHandler`
- `ChangelogHandler.__init__(self, bus: Bus, scm: IVersionControl | None=None) → None`
- `ChangelogHandler.handle(self, cmd: Command) → Any`

</details>

## samuel/slices/changelog/tests/__init__.py

Kennzeichnet das Testpaket für changelog.

## samuel/slices/changelog/tests/test_aggregate.py

Regressionstests zu [aggregate.py](bedienung.md#samuelsliceschangelogaggregatepy). Konkrete Prüffälle: `test_parses_conventional_commits_with_issue_ref`, `test_skips_commits_without_issue_ref`, `test_skips_non_conventional_subjects`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/changelog/tests/test_aggregate.py`.

## samuel/slices/changelog/tests/test_handler.py

Regressionstests zu [handler.py](bedienung.md#samuelsliceschangeloghandlerpy). Konkrete Prüffälle: `test_generates_changelog`, `test_empty_entries_returns_not_generated`, `test_no_entries_key_returns_not_generated`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/changelog/tests/test_handler.py`.

## samuel/slices/code_analysis/__init__.py

Kennzeichnet den Paketnamensraum `samuel.slices.code_analysis`.

## samuel/slices/code_analysis/handler.py

Analysiert Code für die unterstützten Analyseanfragen.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `CodeAnalysisHandler`
- `CodeAnalysisHandler.__init__(self, bus: Bus, project_root: Path | None=None) → None`
- `CodeAnalysisHandler.run_checks(self, files: list[str] | None=None) → dict[str, Any]`
- `CodeAnalysisHandler._check_syntax(self, files: list[str] | None=None) → dict[str, Any]`
- `CodeAnalysisHandler._check_imports(self, files: list[str] | None=None) → dict[str, Any]`
- `CodeAnalysisHandler._find_python_files(self) → list[str]`

</details>

## samuel/slices/code_analysis/tests/__init__.py

Kennzeichnet das Testpaket für code_analysis.

## samuel/slices/code_analysis/tests/test_handler.py

Regressionstests zu [handler.py](bedienung.md#samuelslicescode_analysishandlerpy). Konkrete Prüffälle: `test_syntax_check_pass`, `test_syntax_check_fail`, `test_syntax_check_multiple_files`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/code_analysis/tests/test_handler.py`.

## samuel/slices/dashboard/__init__.py

Kennzeichnet den Paketnamensraum `samuel.slices.dashboard`.

## samuel/slices/dashboard/data.py

Aggregiert gespeicherte Ereignisse und Betriebsdaten für die angeforderten Dashboardansichten.

**Übergaben im Code**

- `get_compliance_legend` ruft `load_mapping(…, controls_key=controls_key, reference_key=reference_key, control_key=control_key)` in [compliance_mapping.py](vertraege.md#samuelcorecompliance_mappingpy) auf.
- `get_llm_routing_schedule` ruft `schedule_active(sched)` in [schedule.py](laufzeit.md#samuelcoreschedulepy) auf.
- `get_log_entries` ruft `classify(cat, evt_key)` in [owasp.py](vertraege.md#samuelcoreowasppy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_cached_validate(provider_name: str, adapter: Any) → dict[str, Any]`
- `_parse_audit_ts(ts: str) → datetime | None`
- `load_audit_events(data_dir: str=…, limit: int=200) → list[dict]`
- `load_runtime_events(data_dir: str=…, limit: int=200, projection_store: IRunProjectionStore | None=None) → list[dict]`
- `get_log_entries(data_dir: str=…, limit: int=200) → list[dict]`
- `get_log_level_counts(data_dir: str=…, limit: int=200) → dict[str, int]`
- `get_problems(data_dir: str=…, limit: int=200) → list[dict[str, Any]]`
- `_related_diagnostics(contexts: dict[tuple[str, str], list[tuple[int, dict[str, Any]]]], payload: dict[str, Any], own_index: int) → list[dict[str, Any]]`
- `_diagnostic_fingerprint(category: str, logger_name: str, reason: str, file: str) → str`
- `_contains_legacy_test_marker(reason: str) → bool`
- `_legacy_test_diagnostic_indexes(events: list[dict[str, Any]]) → set[int]`
- `_event_key(payload: dict) → str`
- `_ts_key(ts: str) → str`
- `_ts_human(ts: str) → str`
- `_gate_label(gate_id: Any, fallback: str=…) → str`
- `_build_owasp_name_to_id() → dict[str, str]`
- `get_security_overview(data_dir: str=…) → dict[str, Any]`
- `get_compliance_legend(risk_class: str | None=None, risk_class_source: str | None=None) → dict[str, Any]`
- `get_dlq_entries(data_dir: str=…, limit: int=50) → list[dict]`
- `_workflow_event_order(event: tuple[str, str, dict[str, Any]], source_index: int) → tuple[int, float, str, int]`
- `_latest_workflow_run_facts(events: list[tuple[str, str, dict[str, Any]]]) → list[tuple[str, str, dict[str, Any]]]`
- `_derive_workflow_issue_state(events: list[tuple[str, str, dict[str, Any]]]) → tuple[str, str, str]`
- `get_workflow_issues(data_dir: str=…, projection_store: IRunProjectionStore | None=None) → list[dict]`
- `_is_bound_score_observation(payload: dict[str, Any]) → bool`
- `_bound_observation_schema(payload: dict[str, Any]) → str`
- `_selected_quality_series(events: list[dict]) → tuple[str, str, str, str]`
- `_quality_series_for_payload(payload: dict[str, Any]) → tuple[str, str, str, str] | None`
- `_matches_quality_series(payload: dict[str, Any], series: tuple[str, str, str, str]) → bool`
- `_diagnostic_reason(payload: dict[str, Any], event_name: str=…) → str`
- `_diagnostic_files(payload: dict[str, Any]) → list[str]`
- `_stage_for_event(event_name: str, payload: dict[str, Any]) → str | None`
- `_empty_pipeline_stage() → dict[str, Any]`
- `_events_for_latest_correlation(issue_events: list[tuple[str, str, dict, dict]], *, signal_names: set[str]) → list[tuple[str, str, dict, dict]]`
- `_derive_planning_stage(issue_events: list[tuple[str, str, dict, dict]]) → dict[str, Any]`
- `_derive_llm_stage(issue_events: list[tuple[str, str, dict, dict]]) → dict[str, Any]`
- `_derive_implementation_stage(issue_events: list[tuple[str, str, dict, dict]]) → dict[str, Any]`
- `_derive_healing_stage(issue_events: list[tuple[str, str, dict, dict]]) → dict[str, Any]`
- `_derive_pr_stage(issue_events: list[tuple[str, str, dict, dict]]) → dict[str, Any]`
- `_derive_review_stage(issue_events: list[tuple[str, str, dict, dict]]) → dict[str, Any]`
- `_derive_gates_stage(issue_events: list[tuple[str, str, dict, dict]], current: dict[str, Any]) → dict[str, Any]`
- `get_workflow_issue_detail(issue_num: int, data_dir: str=…, limit: int=1000, projection_store: IRunProjectionStore | None=None) → dict[str, Any] | None`
- `_classify_run_final_status(events: list[tuple[str, str, dict]]) → str`
- `get_workflow_runs(issue_num: int, data_dir: str=…, limit: int=2000, projection_store: IRunProjectionStore | None=None) → list[dict[str, Any]]`
- `_classify_workflow_trend(runs: list[dict[str, Any]]) → str`
- `get_command_metrics(data_dir: str=…, limit: int=2000) → dict[str, Any]`
- `get_score_history(data_dir: str=…, limit: int=15, observation_store: IObservationStore | None=None, projection_store: IRunProjectionStore | None=None) → list[dict]`
- `get_runtime_anomalies(data_dir: str=…, hours: int=24, limit: int=50) → list[dict]`
- `_disk_usage_for(path: str) → dict[str, Any]`
- `get_system_tiles(data_dir: str=…, config: Any=None, scm: Any=None, *, llm_default: dict[str, Any] | None=None) → list[dict]`
- `get_otel_gen_ai_calls(data_dir: str=…, limit: int=30) → list[dict]`
- `get_token_history(data_dir: str=…, limit: int=50) → list[dict]`
- `get_llm_quality_scores(data_dir: str=…, limit: int=500, projection_store: IRunProjectionStore | None=None) → list[dict]`
- `get_quality_from_log(data_dir: str=…, limit: int=5000, projection_store: IRunProjectionStore | None=None) → list[dict]`
- `build_quality_heatmap(rows: list[dict]) → dict`
- `get_quality_overview(data_dir: str=…, min_params_b: float=7.0, registry: Any=None, projection_store: IRunProjectionStore | None=None) → dict`
- `get_scm_activity(data_dir: str=…, limit: int=3000) → list[dict]`
- `get_finding_stats(data_dir: str=…, limit: int=1000) → dict`
- `_load_json_file(path: Path) → dict`
- `get_api_key_status(config_dir: str=…, *, balance_resolver: Callable[[str, str | None, str | None], tuple[float | None, str]] | None=None) → list[dict]`
- `get_llm_usage(data_dir: str=…) → dict[str, Any]`
- `get_branches() → list[dict]`
- `get_feature_flags(config: IConfig | None) → list[dict]`
- `_reasoning_budget_guidance(*, task: str, provider: str, content_max_tokens: Any, reserve: Any, reserve_source: str, reasoning: dict[str, Any]) → dict[str, Any]`
- `get_llm_routing(config: IConfig | None, config_dir: str=…, prompt_source_resolver: Callable[[str, str, str | None, str | None, dict | None], dict[str, Any]] | None=None, model_quality_resolver: Callable[[str, str, float, float], dict[str, Any]] | None=None) → list[dict]`
- `get_llm_routing_schedule(config: IConfig | None, config_dir: str=…) → dict[str, Any]`
- `get_tamper_events(data_dir: str=…, limit: int=20) → list[dict]`
- `_classify_level(evt: dict) → str`
- `_classify_category(evt: dict) → str`
- `_build_message(evt: dict) → str`
- `get_system_diagnostics(projected: dict[str, Any], configuration: dict[str, Any]) → dict[str, Any]`

</details>

## samuel/slices/dashboard/handler.py

Verarbeitet Bedienhandlungen und führt Zustände, Konfiguration und Ergebnisse für die Weboberfläche zusammen.

**Übergaben im Code**

- `DashboardHandler.get_compliance_legend` ruft `get_compliance_legend(risk_class=rc, risk_class_source=source)` in [data.py](bedienung.md#samuelslicesdashboarddatapy) auf.
- `DashboardHandler.get_llm` ruft `get_llm_usage(data_dir)` in [data.py](bedienung.md#samuelslicesdashboarddatapy) auf.
- `DashboardHandler.get_logs` ruft `log_entries(self._run_projection_store)` in [approval_diagnostics.py](vertraege.md#samuelcoreapproval_diagnosticspy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `DashboardHandler`
- `DashboardHandler.__init__(self, bus: Bus, scm: IVersionControl | None=None, config: IConfig | None=None, transfer_warning_fn: Callable[[], list[dict[str, Any]]] | None=None, balance_resolver: Callable[[str, str | None, str | None], tuple[float | None, str]] | None=None, connection_tester: Callable[[str, dict], dict[str, Any]] | None=None, prompt_source_resolver: Callable[[str, str, str | None, str | None, dict | None], dict[str, Any]] | None=None, model_quality_resolver: Callable[[str, str, float, float], dict[str, Any]] | None=None, model_cache_status_resolver: Callable[[], dict[str, Any]] | None=None, llm_activity_resolver: Callable[[], dict[str, Any]] | None=None, quality_registry: Any=None, observation_store: Any=None, run_projection_store: Any=None, product_version: str=…, build_revision: str | None=None, build_dirty: bool | None=None, build_revision_source: str=…, configuration_authority: ConfigurationAuthority | None=None, project_status: Callable[[], dict[str, Any]] | None=None) → None`
- `DashboardHandler.configuration_status(self) → dict[str, Any]`
- `DashboardHandler.routing_action(self, body: dict, principal: str) → dict[str, Any]`
- `DashboardHandler.configuration_action(self, body: dict, actor: str) → dict[str, Any]`
- `DashboardHandler.configuration_probe(self, body: dict, actor: str) → dict[str, Any]`
- `DashboardHandler.configuration_activated(self, config: IConfig | None=None) → None`
- `DashboardHandler.configuration_mutation_blocked(self) → dict[str, Any] | None`
- `DashboardHandler.mark_configuration_persisted(self) → None`
- `DashboardHandler.get_transfer_warnings(self) → list[dict[str, Any]]`
- `DashboardHandler.get_display_timezone(self) → str`
- `DashboardHandler.get_status(self) → dict[str, Any]`
- `DashboardHandler.get_viewer_status(self) → dict[str, Any]`
- `DashboardHandler._passive_readiness(self) → dict[str, Any]`
- `DashboardHandler.get_health(self) → dict[str, Any]`
- `DashboardHandler.get_diagnostics(self) → dict[str, Any]`
- `DashboardHandler.get_metrics(self) → dict[str, Any]`
- `DashboardHandler._data_dir(self) → str`
- `DashboardHandler._get_metrics(self) → dict[str, Any]`
- `DashboardHandler.system_report(self, attempt: str | None, *, details: bool) → dict[str, Any]`
- `DashboardHandler.get_logs(self) → dict[str, Any]`
- `DashboardHandler.get_problems(self) → dict[str, Any]`
- `DashboardHandler.get_security(self) → dict[str, Any]`
- `DashboardHandler._get_branch_protection_status(self) → dict[str, Any]`
- `DashboardHandler._risk_class_path(self) → Path`
- `DashboardHandler._read_persisted_risk_class(self) → str | None`
- `DashboardHandler.get_compliance_legend(self) → dict[str, Any]`
- `DashboardHandler.set_risk_class(self, value: str) → dict[str, Any]`
- `DashboardHandler._persist_json_key(self, filename: str, key_path: str, value: Any) → tuple[bool, str]`
- `DashboardHandler.get_attribution(self) → dict[str, Any]`
- `DashboardHandler.set_attribution(self, enabled: bool, verbosity: str | None=None) → dict[str, Any]`
- `DashboardHandler.get_dlq(self) → dict[str, Any]`
- `DashboardHandler.get_workflow(self) → dict[str, Any]`
- `DashboardHandler.get_workflow_detail(self, issue_number: int) → dict[str, Any]`
- `DashboardHandler.get_recovery(self, issue: int) → dict[str, Any]`
- `DashboardHandler.recovery_action(self, issue: int, body: dict[str, Any], actor: str) → dict[str, Any]`
- `DashboardHandler._config_dir(self) → str`
- `DashboardHandler.get_llm(self) → dict[str, Any]`
- Statische Methode `DashboardHandler._add_reasoning_feedback(routing: list[dict], history: list[dict]) → None`
- `DashboardHandler.get_quality(self) → dict[str, Any]`
- `DashboardHandler.get_activity(self) → dict[str, Any]`
- `DashboardHandler.get_settings(self) → dict[str, Any]`
- `DashboardHandler.get_extension_configuration(self) → dict[str, Any]`
- `DashboardHandler._extension_configuration_snapshot(self) → dict[str, Any]`
- `DashboardHandler.set_extension_configuration(self, value: dict[str, Any]) → dict[str, Any]`
- `DashboardHandler.get_llm_global_config(self) → dict[str, Any]`
- `DashboardHandler.set_llm_global_config(self, cfg: dict) → dict[str, Any]`
- `DashboardHandler.prepare_llm_global_config(self, cfg: dict, data: dict) → dict[str, Any]`
- Statische Methode `DashboardHandler._validate_prompt_by_provider_map(m: Any, known_providers: frozenset) → tuple[bool, str]`
- Statische Methode `DashboardHandler._validate_schedule(schedule: Any) → tuple[bool, str]`
- `DashboardHandler.set_llm_task_config(self, task: str, cfg: dict) → dict[str, Any]`
- `DashboardHandler.prepare_llm_task_config(self, task: str, cfg: dict, data: dict, default_provider: str=…) → dict[str, Any]`
- `DashboardHandler.test_connection(self, provider: str, cfg: dict) → dict[str, Any]`
- `DashboardHandler.set_feature_flag(self, name: str, enabled: bool) → dict[str, Any]`
- `DashboardHandler.get_self_mode_health(self, limit: int=50) → dict[str, Any]`
- `DashboardHandler.get_self_check(self) → dict[str, Any]`
- `DashboardHandler._run_active_provider_probes(self) → dict[str, Any] | None`
- `DashboardHandler.get_api_data(self, endpoint: str) → dict[str, Any]`

- `DashboardHandler.save_configuration(self, body: dict, principal: str, *, routing_only: bool) → dict`

</details>

## samuel/slices/dashboard/tests/__init__.py

Kennzeichnet das Testpaket für dashboard.

## samuel/slices/dashboard/tests/test_data.py

Regressionstests zu [data.py](bedienung.md#samuelslicesdashboarddatapy). Konkrete Prüffälle: `test_workflow_detail_exposes_tri_state_gate_results`, `test_llm_usage_surfaces_truncations_with_issue_context`, `test_review_and_unfinished_runs_have_honest_trend`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/dashboard/tests/test_data.py`.

## samuel/slices/dashboard/tests/test_handler.py

Regressionstests zu [handler.py](bedienung.md#samuelslicesdashboardhandlerpy). Konkrete Prüffälle: `test_project_readiness_preserves_other_reasons_and_is_passive`, `test_stored_llm_save_does_not_relabel_frozen_process_default`, `test_llm_factory_snapshot_wins_over_later_environment_and_config_values`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/dashboard/tests/test_handler.py`.

## samuel/slices/dashboard/tests/test_permission_diagnostics.py

Regressionstests im Paket `samuel.slices.dashboard`. Konkrete Prüffälle: `test_rule_read_denial_does_not_infer_repository_admin`, `test_rule_unknown_error_does_not_copy_exception_into_log`, `test_non_admin_readable_rule_is_reported_without_privilege_advice`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/dashboard/tests/test_permission_diagnostics.py`.

## samuel/slices/health/__init__.py

Kennzeichnet den Paketnamensraum `samuel.slices.health`.

## samuel/slices/health/handler.py

Ermittelt den technischen Zustand der angebundenen Komponenten.

**Übergaben im Code**

- `HealthHandler.handle` ruft `StartupBlocked(payload=…, correlation_id=correlation_id)` in [events.py](kern.md#samuelcoreeventspy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_git_runtime_status() → dict[str, Any]`
- Typ `HealthHandler`
- `HealthHandler.__init__(self, bus: Bus, scm: IVersionControl | None=None, llm: ILLMProvider | None=None, config: IConfig | None=None, state: IStateDiagnostics | None=None, resume_status: Callable[[], dict[str, Any]] | None=None, execution_provider_status: dict[str, Any] | None=None, projection_store: IRunProjectionStore | None=None, project_status: Callable[[], dict[str, Any]] | None=None) → None`
- `HealthHandler.handle(self, cmd: Command) → Any`

</details>

## samuel/slices/health/tests/__init__.py

Kennzeichnet das Testpaket für health.

## samuel/slices/health/tests/test_handler.py

Regressionstests zu [handler.py](bedienung.md#samuelsliceshealthhandlerpy). Konkrete Prüffälle: `test_active_check_persists_passive_layers_without_qualification_claim`, `test_self_check_provider_probe_makes_readiness_ready`, `test_failed_self_check_provider_probe_blocks_without_provider_detail`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/health/tests/test_handler.py`.

## samuel/slices/labels/__init__.py

Kennzeichnet den Paketnamensraum `samuel.slices.labels`.

## samuel/slices/labels/handler.py

Verarbeitet Labeloperationen am zugehörigen SCM-Issue.

**Übergaben im Code**

- `LabelsHandler.register` ruft `BoundLabelProjection(self._bus.workflow_recovery, self._scm)` in [projection.py](bedienung.md#samuelsliceslabelsprojectionpy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `LabelsHandler`
- `LabelsHandler.__init__(self, bus: Bus, scm: IVersionControl | None=None) → None`
- `LabelsHandler.register(self) → None`
- `LabelsHandler._on_event(self, event: Event) → None`
- `LabelsHandler._remember_healing_attempt(self, issue: int, event: Event) → None`
- `LabelsHandler._complete_healing_attempt(self, issue: int, event: Event) → None`
- `LabelsHandler._forget_healing_attempt(self, issue: int, event: Event) → None`
- Statische Methode `LabelsHandler._run_key(issue: int, event: Event) → tuple[int, str] | None`
- `LabelsHandler._extract_issue(self, event: Event) → int | None`
- `LabelsHandler._safe_swap(self, issue: int, remove: str, add: str) → None`

</details>

## samuel/slices/labels/projection.py

Leitet sichtbare SCM-Zustände aus gebundenen Ausführungsergebnissen ab.

**Übergaben im Code**

- `BoundLabelProjection.finish` ruft `digest(ended.record_key)` in [workflow_recovery.py](laufzeit.md#samuelcoreworkflow_recoverypy) auf.
- `BoundLabelProjection._record` ruft `AuthorityRecord(record_key=key, kind=…, payload=payload)` in [state.py](laufzeit.md#samuelcorestatepy) auf.
- `BoundLabelProjection._terminal_comment` ruft `describe_diagnostic(logger=…, reason=…, category=…, event_name=…)` in [errors.py](kern.md#samuelcoreerrorspy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `BoundLabelProjection`
- `BoundLabelProjection.__init__(self, recovery: WorkflowRecovery, scm: IVersionControl) → None`
- `BoundLabelProjection._record(self, key: str, kind: str, **payload: Any) → None`
- `BoundLabelProjection._claim(self, key: str, **payload: Any) → bool`
- `BoundLabelProjection.finish(self, ended: AuthorityRecord, events: list[Event], drafts: list[str] | None=None) → None`
- `BoundLabelProjection._bound(self, payload: dict[str, Any], events: list[Event]) → bool`
- `BoundLabelProjection._candidate_bound(self, issue: int, event: Event, events: list[Event]) → bool`
- `BoundLabelProjection._delivery_bound(self, issue: int, event: Event, *, native_merge: bool=False) → bool`
- `BoundLabelProjection._desired(self, payload: dict[str, Any], events: list[Event]) → set[str] | None`
- `BoundLabelProjection._apply(self, key: str, issue: int, desired: set[str]) → None`
- `BoundLabelProjection._terminal_comment(self, payload: dict[str, Any], events: list[Event], drafts: list[str]) → None`
- `BoundLabelProjection.merge(self, event: Event) → None`

</details>

## samuel/slices/labels/tests/__init__.py

Kennzeichnet das Testpaket für labels.

## samuel/slices/labels/tests/test_handler.py

Regressionstests zu [handler.py](bedienung.md#samuelsliceslabelshandlerpy). Konkrete Prüffälle: `test_issue_ready_does_not_project_start_when_plan_source_is_unavailable`, `test_confirmed_merge_cleans_workflow_labels_without_closing_issue`, `test_old_candidate_merge_does_not_finish_new_active_plan`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/labels/tests/test_handler.py`.

## samuel/slices/resume/__init__.py

Stellt beim Import des Pakets folgende Namen aus den jeweiligen Implementierungsmodulen bereit: `ResumeCoordinator`.

## samuel/slices/resume/handler.py

Setzt unterstützte unterbrochene Abschlussschritte anhand des gesicherten Zustands fort.

**Übergaben im Code**

- `ResumeCoordinator.handle` ruft `ResumeAttempted(payload=…, correlation_id=checkpoint.correlation_id)` in [events.py](kern.md#samuelcoreeventspy) auf.
- `ResumeCoordinator.observe_terminal` ruft `AuthorityRecord(record_key=tombstone_key, kind=…, payload=…)` in [state.py](laufzeit.md#samuelcorestatepy) auf.
- `ResumeCoordinator._advance_provider` ruft `CreatePRCommand(issue_number=checkpoint.issue_number, branch=branch, base=base, subject=request.subject, payload=command_payload, correlation_id=checkpoint.correlation_id)` in [commands.py](kern.md#samuelcorecommandspy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_authority_key(kind: str, *parts: str) → str`
- Typ `ResumeDiagnostics`
- `ResumeDiagnostics.__init__(self, *, authority_store: IAuthorityStateStore, config: IConfig, workspace_reader: Callable[[str], WorkspaceRecord | None], projection_store: IRunProjectionStore | None=None) → None`
- Eigenschaft `ResumeDiagnostics.enabled → bool`
- `ResumeDiagnostics.status(self) → dict[str, Any]`
- `ResumeDiagnostics.list(self) → list[dict[str, Any]]`
- `ResumeDiagnostics.inspect(self, checkpoint_key: str) → dict[str, Any]`
- Statische Methode `ResumeDiagnostics._checkpoint_summary(checkpoint: WorkflowCheckpointRecord) → dict[str, Any]`
- Typ `ResumeCoordinator` · Basistypen `ResumeDiagnostics`
- `ResumeCoordinator.__init__(self, bus: Bus, *, authority_store: IAuthorityStateStore, workspace_manager: IWorkspaceManager, config: IConfig, owner_id: str, projection_store: IRunProjectionStore | None=None, provider_verification: IProviderVerificationCoordinator | None=None) → None`
- `ResumeCoordinator._record_outcome(self, outcome: dict[str, Any]) → None`
- `ResumeCoordinator.handle(self, command: Command) → dict[str, Any]`
- `ResumeCoordinator._resume_provider(self, checkpoint: WorkflowCheckpointRecord) → dict[str, Any]`
- `ResumeCoordinator._advance_provider(self, checkpoint: WorkflowCheckpointRecord) → dict[str, Any]`
- `ResumeCoordinator.observe_terminal(self, event: Event) → None`
- `ResumeCoordinator._complete_terminal_cleanup(self, checkpoint: WorkflowCheckpointRecord, *, acquire_lock: bool) → None`
- `ResumeCoordinator.abandon(self, checkpoint_key: str, *, reason: str) → dict[str, Any]`
- `ResumeCoordinator.cleanup(self, checkpoint_key: str, *, reason: str) → dict[str, Any]`
- `ResumeCoordinator._quarantine_unbound_orphans(self, eligible_ids: set[str]) → None`

</details>

## samuel/slices/session/__init__.py

Kennzeichnet den Paketnamensraum `samuel.slices.session`.

## samuel/slices/session/handler.py

Verarbeitet den Sitzungszustand und die zugehörigen Anfragen.

**Übergaben im Code**

- `SessionHandler.save_checkpoint` ruft `WorkflowCheckpoint(issue=issue, phase=phase, step=step, state=state)` in [types.py](vertraege.md#samuelcoretypespy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `SessionHandler`
- `SessionHandler.__init__(self, bus: Bus, config: IConfig | None=None, authority_store: IAuthorityStateStore | None=None) → None`
- Eigenschaft `SessionHandler._token_budget → int`
- Eigenschaft `SessionHandler._time_limit → int`
- `SessionHandler.track_tokens(self, tokens: int) → None`
- `SessionHandler.budget_remaining(self) → int`
- `SessionHandler.time_remaining(self) → float`
- `SessionHandler.is_within_budget(self) → bool`
- `SessionHandler.is_within_time(self) → bool`
- `SessionHandler.save_checkpoint(self, issue: int, phase: str, step: str, state: dict) → None`
- `SessionHandler.get_checkpoint(self, issue: int) → WorkflowCheckpoint | None`
- `SessionHandler.clear_checkpoint(self, issue: int) → None`
- `SessionHandler.get_status(self) → dict[str, Any]`

</details>

## samuel/slices/session/tests/__init__.py

Kennzeichnet das Testpaket für session.

## samuel/slices/session/tests/test_handler.py

Regressionstests zu [handler.py](bedienung.md#samuelslicessessionhandlerpy). Konkrete Prüffälle: `test_default_budget`, `test_track_tokens_reduces_budget`, `test_budget_exhausted`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/session/tests/test_handler.py`.

## samuel/slices/setup/__init__.py

Kennzeichnet den Paketnamensraum `samuel.slices.setup`.

## samuel/slices/setup/env_io.py

Liest und aktualisiert unterstützte Umgebungsangaben für das Setup.

**Übergaben im Code**

- `build_doctor_report` ruft `resolve_scm_required_status_context(get)` in [config.py](laufzeit.md#samuelcoreconfigpy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `ensure_security_keys(values: Mapping[str, str]) → dict[str, str]`
- `gitea_release_policy_deviations(rules: dict, *, required_context: str=…) → list[str]`
- `github_release_policy_deviations(rules: dict, *, required_context: str) → list[str]`
- `_decode_env_value(raw: str) → str`
- `parse_env(text: str) → dict[str, str]`
- `merge_env(existing: str, updates: dict[str, str]) → str`
- `missing_workflow_labels(labels_file: Path, observed: list[dict]) → list[str] | None`
- `build_doctor_report(get: Callable[[str], str | None], config_dir: Path, scm_probe: dict | None=None, *, project_status: dict | None=None) → list[dict]`

</details>

## samuel/slices/setup/handler.py

Verarbeitet Einrichtung und Diagnose der konfigurierten Produktzugänge.

**Übergaben im Code**

- `SetupHandler.configure_dashboard` ruft `parse_env(existing_text)` in [env_io.py](bedienung.md#samuelslicessetupenv_iopy) auf.
- `SetupHandler.dashboard_status` ruft `resolve_scm_required_status_context(get_raw)` in [config.py](laufzeit.md#samuelcoreconfigpy) auf.
- `SetupHandler.label_inventory` ruft `missing_workflow_labels(…, observed)` in [env_io.py](bedienung.md#samuelslicessetupenv_iopy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_mapping(value: Any) → dict[str, Any]`
- `_setup_value(stored: dict[str, str], key: str, *, raw: bool=False) → str | None`
- Typ `SetupHandler`
- `SetupHandler.__init__(self, bus: Bus, config: IConfig | None=None, project_root: Path | None=None, secrets: ISecretsProvider | None=None, scm: IVersionControl | None=None, scm_tester: SCMTester | None=None, llm_tester: LLMTester | None=None, configuration_authority: ConfigurationAuthority | None=None, project_status: Callable[[], dict[str, Any]] | None=None, label_scm: Callable[[], IVersionControl | None] | None=None, managed_checkout: Callable[[str, str, str, str, str], tuple[dict[str, Any], str]] | None=None, local_execution_probe: Callable[[], bool] | None=None, ci_proposal: Callable[[str, str, str, str, str, str], dict[str, Any]] | None=None) → None`
- `SetupHandler.dashboard_status(self) → dict[str, Any]`
- `SetupHandler.configure_dashboard(self, payload: dict[str, Any], *, action: str='configure', live_probe: bool=False) → dict[str, Any]`
- `SetupHandler.configuration_mutation_blocked(self) → dict[str, Any] | None`
- `SetupHandler._config_dir(self) → Path`
- Statische Methode `SetupHandler._read_json(path: Path, *, strict: bool=False) → dict[str, Any]`
- Statische Methode `SetupHandler._atomic_write(path: Path, content: str, mode: int | None=None) → None`
- Statische Methode `SetupHandler._read_regular_bytes(path: Path) → bytes`
- Statische Methode `SetupHandler._atomic_write_many(entries: list[tuple[Path, str | None, int | None]], *, bind_mount_fallback_paths: frozenset[Path]=…, preserve_metadata: bool=False) → None`
- Statische Methode `SetupHandler._stage_private_file(content: bytes, *, suffix: str, directory: Path | None=None, prefix: str=…, mode: int | None=None) → Path`
- Statische Methode `SetupHandler._write_staged_in_place(path: Path, staged: Path, *, mode: int | None) → None`
- Statische Methode `SetupHandler._scm_errors(provider: str, url: str, token: str, repo: str) → list[str]`
- Statische Methode `SetupHandler._model_errors(provider: str, url: str, secret: str) → list[str]`
- `SetupHandler.check_prerequisites(self) → dict[str, Any]`
- `SetupHandler.ensure_directories(self) → list[str]`
- `SetupHandler.label_inventory(self, observed: list[dict[str, Any]]) → dict[str, Any]`
- `SetupHandler.sync_labels(self, labels_file: Path | None=None) → dict[str, Any]`

</details>

## samuel/slices/setup/tests/__init__.py

Kennzeichnet das Testpaket für setup.

## samuel/slices/setup/tests/test_env_io.py

Regressionstests zu [env_io.py](bedienung.md#samuelslicessetupenv_iopy). Konkrete Prüffälle: `test_doctor_webhook_key_presence_does_not_claim_signature_or_native_delivery`, `test_security_keys_preserve_existing_values_without_rotation`, `test_security_keys_generate_only_missing_values_with_existing_lengths`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/setup/tests/test_env_io.py`.

## samuel/slices/setup/tests/test_handler.py

Regressionstests zu [handler.py](bedienung.md#samuelslicessetuphandlerpy). Konkrete Prüffälle: `test_setup_writer_rejects_env_symlinks_and_preserves_other_files`, `test_predictable_setup_temp_symlink_cannot_overwrite_external_file`, `test_bindmount_fallback_permission_failure_precedes_any_secret_write`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/setup/tests/test_handler.py`.

## samuel/slices/state_reconcile/__init__.py

Stellt beim Import des Pakets folgende Namen aus den jeweiligen Implementierungsmodulen bereit: `StateReconcileCoordinator`.

## samuel/slices/state_reconcile/handler.py

Gleicht wiederhergestellte Zustände mit dem tatsächlichen Außenstand ab.

**Übergaben im Code**

- `StateReconcileCoordinator._entry` ruft `ReconcileEntryRecord(operation_id=operation_id, object_type=object_type, object_key=object_key, classification=classification, reason=reason, evidence=…)` in [state.py](laufzeit.md#samuelcorestatepy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `StateReconcileCoordinator`
- `StateReconcileCoordinator.__init__(self, *, authority_store: IAuthorityStateStore, workspace_manager: IWorkspaceManager | None, scm: IVersionControl | None) → None`
- `StateReconcileCoordinator._workspaces_required(self) → IWorkspaceManager`
- Statische Methode `StateReconcileCoordinator._entry(operation_id: str, object_type: str, object_key: str, classification: str, reason: str, evidence: dict[str, Any] | None=None) → ReconcileEntryRecord`
- `StateReconcileCoordinator._scm_required(self) → IVersionControl`
- `StateReconcileCoordinator._classify_intent(self, operation_id: str, intent: Any) → ReconcileEntryRecord`
- `StateReconcileCoordinator.scan(self, operation_id: str) → dict[str, Any]`
- `StateReconcileCoordinator.status(self, operation_id: str) → dict[str, Any]`
- `StateReconcileCoordinator.classify(self, operation_id: str, object_type: str, object_key: str, *, classification: str, reason: str) → dict[str, Any]`
- `StateReconcileCoordinator.complete(self, operation_id: str, *, audit_epoch: int=0) → dict[str, Any]`

</details>

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#dashboard-einrichtung-und-betriebsdienste) |
