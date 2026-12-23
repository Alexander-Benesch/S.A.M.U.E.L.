# Core-Konfiguration, Zustand und Wiederaufnahme

<!-- Pfadanzeige -->
[Startseite](../../index.md) → [Integrieren und entwickeln](../index.md) → [Modulverzeichnis des Produktpakets](index.md) → **Core-Konfiguration, Zustand und Wiederaufnahme**
<!-- /Pfadanzeige -->

Konfiguration und Laufzeitstatus besitzen getrennte Zuständigkeiten. Bei einem Neustart werden persistierte Daten für den betroffenen Versuch erneut geprüft.

[Zur fachlichen Anleitung](../../reference/state.md) · [Gesamtes Modulverzeichnis](index.md)

## samuel/core/config.py

Lädt und validiert Konfigurationen und stellt die aufgelösten Werte den Fachkomponenten bereit.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `dashboard_access() → str`
- `prompt_filename_error(value: object) → str`
- `configured_llm_model(config: IConfig | None, provider: str, override: str | None=None) → str`
- Typ `WorkflowStepSchema` · Basistypen `BaseModel`
    - Deklarierte Felder: `on: str`, `send: str`, `condition: str | None`.
- Klassenmethode `WorkflowStepSchema.validate_condition(cls, value: str | None) → str | None`
- Typ `WorkflowSchema` · Basistypen `BaseModel`
    - Deklarierte Felder: `name: str`, `steps: list[WorkflowStepSchema]`, `max_risk: int`, `max_parallel: int`.
- Klassenmethode `WorkflowSchema.validate_max_parallel(cls, value: Any) → int`
- `resolve_watch_parallelism(agent_max_parallel: Any, workflow_max_parallel: Any) → int`
- `load_workflow_config(config_dir: Path | str, name: str) → dict[str, Any]`
- `resolve_gate_profile(workflow_mode: str, requested_profile: str | None=None) → str`
- Typ `GateSchema` · Basistypen `BaseModel`
    - Deklarierte Felder: `id: int | str`, `name: str`, `enabled: bool`, `owasp_risk: str | None`.
- Typ `GatesSchema` · Basistypen `BaseModel`
    - Deklarierte Felder: `gates: list[GateSchema]`.
- Typ `GateParametersSchema` · Basistypen `BaseModel`
    - Deklarierte Felder: `max_diff_bytes: int`, `max_quality_file_bytes: int`.
- Typ `GatesConfigSchema` · Basistypen `BaseModel`
    - Deklarierte Felder: `policy_version: str`, `required: list[int | str]`, `optional: list[int | str]`, `disabled: list[int | str]`, `custom: list[dict[str, Any]]`, `parameters: GateParametersSchema`.
- `GatesConfigSchema.validate_gate_sets(self) → GatesConfigSchema`
- Typ `EvalCriterionSchema` · Basistypen `BaseModel`
    - Deklarierte Felder: `name: str`, `weight: float`, `threshold: float`.
- Typ `VerifierToolchainSchema` · Basistypen `BaseModel`
    - Deklarierte Felder: `manifest: str`, `sha256: str`.
- Klassenmethode `VerifierToolchainSchema.absolute_manifest(cls, value: str) → str`
- Typ `EvalSchema` · Basistypen `BaseModel`
    - Deklarierte Felder: `policy_version: str`, `formula_version: str`, `test_policy_version: str`, `criteria: list[EvalCriterionSchema]`, `weights: dict[str, float]`, `baseline: float`, `fail_fast_on: list[str]`, `local_project_execution: bool`, `test_cmd: str | None`, `test_timeout: int`, `verifier_toolchain: VerifierToolchainSchema | None`.
- Klassenmethode `EvalSchema.validate_test_cmd(cls, value: str | None) → str | None`
- `EvalSchema.model_post_init(self, __context: Any) → None`
- Typ `AuditSinkSchema` · Basistypen `BaseModel`
    - Deklarierte Felder: `type: str`, `path: str | None`, `url: str | None`, `auth: str | None`, `host: str | None`, `index: str | None`, `rotation: str | None`.
- Typ `AuditSchema` · Basistypen `BaseModel`
    - Deklarierte Felder: `sinks: list[AuditSinkSchema]`.
- Klassenmethode `AuditSchema.default(cls) → AuditSchema`
- Typ `HookSchema` · Basistypen `BaseModel`
    - Deklarierte Felder: `event: str`, `action: str`, `config: dict[str, Any]`.
- Typ `HooksSchema` · Basistypen `BaseModel`
    - Deklarierte Felder: `hooks: list[HookSchema]`.
- `resolve_scm_required_status_context(get: Callable[[str], str | None] | None=None) → tuple[str, str]`
- Typ `SCMConfig` · Basistypen `BaseModel`
    - Deklarierte Felder: `provider: str`, `url: str`, `token: str`, `repo: str`, `user: str`, `bot_user: str`, `required_status_context: str`.
- Klassenmethode `SCMConfig.validate_required_status_context(cls, value: str) → str`
- `scm_policy_binding(config: SCMConfig | None) → dict[str, str] | None`
- `load_scm_config() → SCMConfig`
- Typ `FileConfig` · Basistypen `IConfig`
- `FileConfig.__init__(self, config_dir: Path | str, *, required_sections: tuple[str, ...]=…)`
- `FileConfig._load(self) → None`
- `FileConfig.get(self, key: str, default: Any=None) → Any`
- `FileConfig.feature_flag(self, name: str) → bool`
- `FileConfig.set_override(self, key: str, value: Any) → None`
- `FileConfig.reload(self) → None`
- `load_gates_config(config_dir: Path | str, profile: str | None=None) → GatesConfigSchema`
- `load_eval_config(config_dir: Path | str) → EvalSchema`
- `load_audit_config(config_dir: Path | str) → AuditSchema`

</details>

## samuel/core/configuration_mode.py

Entscheidet, ob eine Einstellungsänderung im aktuellen Betriebsmodus zulässig ist.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `serialized_configuration_write(*, success_field: str=…) → Callable[[Callable[..., dict[str, Any]]], Callable[..., dict[str, Any]]]`
- `resolve_configuration_mode(value: str | None=None) → tuple[ConfigurationMode, str]`
- `_configuration_digest(config_dir: Path, *, exclude_llm: bool=False) → str | None`
- `doctor_configuration_stamp(config_dir: Path) → str | None`
- Typ `ConfigurationAuthority`
- `ConfigurationAuthority.__init__(self, mode: ConfigurationMode, *, source: str, config_dir: Path | str) → None`
- Klassenmethode `ConfigurationAuthority.resolve(cls, config_dir: Path | str, value: str | None=None) → ConfigurationAuthority`
- Eigenschaft `ConfigurationAuthority.writable → bool`
- `ConfigurationAuthority.mark_persisted(self) → None`
- `ConfigurationAuthority.activated(self) → None`
- `ConfigurationAuthority.status(self) → dict[str, Any]`
- `ConfigurationAuthority.blocked_result(self, *, success_field: str=…) → dict[str, Any] | None`

</details>

## samuel/core/installation_completion.py

Der Installer stellt für die Ersteinrichtung einen Nachweis aus. Die CLI liest ihn aus der geschützten Datei. Beim Eintritt in die Wartung und beim Abschluss prüft die Konfigurationssitzung, ob der Nachweis zur Installation und zum offenen Vorgang gehört. Beim ersten erfolgreichen Wechsel in den Betrieb verbraucht sie die Freigabe. Danach können laufende Aufträge den Wechsel in die Administration wieder sperren.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_hex_digest(value: object) → bool`
- Typ `InstallationCompletionProof`
    - Die Felder sind `binding: str`, `nonce: str` und `_source: Path | None`.
- `InstallationCompletionProof.validate(self, binding: str) → None`
- `installation_completion_document(binding: str) → dict[str, Any]`
- `read_installation_completion_proof(path: Path, binding: str) → InstallationCompletionProof`

</details>

## samuel/core/configuration_session.py

Verwaltet den exklusiven Konfigurationsentwurf und die Zulassung neuer Aufträge während der Bearbeitung.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `ConfigurationConflict` · Basistypen `RuntimeError`
- Typ `ConfigurationArea` · Basistypen `Protocol`
- `ConfigurationArea.snapshot(self) → dict[str, Any]`
- `ConfigurationArea.validate(self, draft: dict[str, Any]) → dict[str, Any]`
- `ConfigurationArea.prepare(self, draft: dict[str, Any]) → Any`
- `ConfigurationArea.persist(self, draft: dict[str, Any]) → None`
- `ConfigurationArea.activate(self, prepared: Any) → None`
- `exclusive(method: Callable[..., Any]) → Callable[..., Any]`
- Typ `ConfigurationSession`
- `ConfigurationSession.__init__(self, store: IAuthorityStateStore) → None`
- `ConfigurationSession.state(self) → dict[str, Any]`
- `ConfigurationSession._save(self, state: dict[str, Any]) → dict[str, Any]`
- `ConfigurationSession._update(self, mutate: Callable[[dict[str, Any]], None]) → dict[str, Any]`
- `ConfigurationSession._audit(self, action: str, state: dict[str, Any], actor: str) → None`
- `ConfigurationSession.host_blockers(self, state: dict[str, Any], target: str) → list[str]`
- `ConfigurationSession.blockers(self, state: dict[str, Any], *, include_external: bool=True) → list[str]`
- `ConfigurationSession.enter(self, area: str, actor: str, *, expected_revision: int | None=None) → dict[str, Any]`
- `ConfigurationSession.owned(self, actor: str, version: int, *, recovery: bool=False) → dict[str, Any]`
- `ConfigurationSession.stage(self, actor: str, version: int, draft: dict[str, Any]) → dict[str, Any]`
- `ConfigurationSession.probe(self, actor: str, version: int, task: str, test: Callable[[dict[str, Any]], dict[str, Any]]) → dict[str, Any]`
- `ConfigurationSession.apply(self, actor: str, version: int, *, override_failed_probe: bool=False) → dict[str, Any]`
- `ConfigurationSession.cancel(self, actor: str, version: int, *, recovery: bool=False) → dict[str, Any]`
- `ConfigurationSession._finish(self, state: dict[str, Any], actor: str, action: str) → dict[str, Any]`
- `ConfigurationSession.reconcile_dispatch(self, actor: str) → dict[str, Any]`
- `ConfigurationSession.configuration_write(self, *, setup: bool=False) → Iterator[None]`
- Statische Methode `ConfigurationSession._maintenance_setup(state: dict[str, Any]) → bool`
- `ConfigurationSession.setup_writes_allowed(self) → bool`
- `ConfigurationSession._installation_context(self, state: dict[str, Any], target: str, binding: str, proof: InstallationCompletionProof, *, enroll: bool=False) → dict[str, Any]`
- `ConfigurationSession.host_transition(self, target: str, actor: str, reason: str, binding: str, *, before_transition: Callable[[], ManagedBackupRecord | None] | None=None, require_pending: bool=False, installation_proof: InstallationCompletionProof | None=None) → Iterator[Callable[[], dict[str, Any]]]`
- `ConfigurationSession.operator_action(self) → Iterator[None]`
- `ConfigurationSession.complete_issue(self, issue: int) → None`
- `ConfigurationSession.admission(self, name: str=…) → Iterator[None]`
- `ConfigurationSession._admission(self, name: str=…) → Iterator[None]`
- `ConfigurationSession.dispatch(self, msg: Event | Command, next_: Callable[[], Any]) → Any`

- `ConfigurationSession.discard_unapplied(self, actor: str, version: int) → None`

</details>

## samuel/core/health_projection.py

Leitet getrennte Ansichten für technische Gesundheit, Betriebsbereitschaft und Qualifikation ab.

**Übergaben im Code**

- `record_projection` ruft `RunProjectionRecord(projection_key=projection_key, issue_number=…, correlation_id=…, series=SERIES, status=status, payload=…, updated_at=at)` in [state.py](laufzeit.md#samuelcorestatepy) auf.
- `snapshot` ruft `doctor_configuration_stamp(config_dir)` in [configuration_mode.py](laufzeit.md#samuelcoreconfiguration_modepy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_now() → datetime`
- `_digest(value: dict[str, Any]) → str`
- `record_projection(store: IRunProjectionStore, *, kind: str, status: str, instance_uuid: str, summary: dict[str, Any], observed_at: datetime | None=None, preserve_current_failure: bool=False) → RunProjectionRecord`
- `snapshot(store: IRunProjectionStore | None, *, instance_uuid: str, now: datetime | None=None, config_dir: Path | None=None, max_age_seconds: int=…) → dict[str, Any]`
- `record_audit_writer(store: IRunProjectionStore, *, instance_uuid: str, writer_id: str, process_uuid: str, state: str, primary_error: str=…, fallback_error: str=…, observed_at: datetime | None=None) → RunProjectionRecord`
- `audit_writer_snapshot(rows: list[RunProjectionRecord], *, instance_uuid: str, now: datetime, max_age_seconds: int) → dict[str, Any]`

</details>

## samuel/core/llm_budget.py

Bildet die Identitäten, an die eine Tokenreservierung für einen Workflowversuch gebunden ist.

**Übergaben im Code**

- `workflow_budget_admission` ruft `WorkflowBudgetAdmissionRecord(admission_key=…, repository=repository, issue_number=issue_number, invocation_digest=invocation_digest, source_digest=source_digest, policy_digest=policy_digest, correlation_id=…, token_limit=token_limit)` in [state.py](laufzeit.md#samuelcorestatepy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `bound_digest(value: Any) → str`
- `command_invocation_digest(command: Command) → str`
- `workflow_budget_admission(*, repository: str, issue_number: int, command: Command, source_digest: str, policy_digest: str, token_limit: int) → WorkflowBudgetAdmissionRecord`

</details>

## samuel/core/project_binding.py

Prüft Voraussetzungen eines lokal gebundenen Projekts ohne dessen Bereitstellung auszulösen.

**Übergaben im Code**

- `validate_project_request` ruft `canonical_repository_url(repository)` in [git_remote.py](kern.md#samuelcoregit_remotepy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `configured_project_root(config_dir: Path, raw: str | None=None) → Path | None`
- `regular_path(path: Path) → bool`
- `paths_overlap(left: Path, right: Path) → bool`
- `project_overlay(source: str, target: str) → str`
- `_validate_project_paths(value: dict[str, Any]) → None`
- `validate_binding(value: Any) → dict[str, Any]`
- `validate_project_request(value: Any) → dict[str, Any]`
- `project_request_document(config_dir: Path) → tuple[dict[str, Any], str] | None`
- `read_project_request(config_dir: Path) → dict[str, Any] | None`
- `read_project_binding(config_dir: Path) → dict[str, Any] | None`
- `inspect_project(root: Path | None, *, repository: str | None=None, protected_roots: tuple[Path, ...]=…, binding: dict[str, Any] | None=None, expected_revision: str | None=None, required_binding: bool=False, check_runtime_identity: bool=True, check_mount_target: bool=True) → dict[str, Any]`
- `project_readiness(config_dir: Path, *, root: Path | None, repository: str | None, protected_roots: tuple[Path, ...]=…) → dict[str, Any]`

</details>

## samuel/core/replay.py

Liest Audit-Ereignisse für die nachträgliche Rekonstruktion eines Workflowverlaufs.

**Übergaben im Code**

- `replay_to_bus` ruft `Event(name=name, payload=…, correlation_id=…)` in [events.py](kern.md#samuelcoreeventspy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_event_name(record: dict) → str`
- `_issue_of(record: dict) → Any`
- `load_run_events(data_dir: str=…, issue: int | None=None, run_id: str | None=None) → list[dict]`
- `build_snapshot(events: list[dict], issue: int | None=None) → dict[str, Any]`
- `replay_to_bus(events: list[dict], bus: Any) → int`

</details>

## samuel/core/retention.py

Beschreibt Regeln und Pläne für die Aufbewahrung und den kontrollierten Abbau von Daten.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `RetentionError` · Basistypen `ValueError`
- `RetentionError.__init__(self, code: str, safe_message: str)`
- Typ `CalendarPeriod`
    - Deklarierte Felder: `years: int`, `months: int`, `days: int`.
- Klassenmethode `CalendarPeriod.parse(cls, value: str) → CalendarPeriod`
- `CalendarPeriod.subtract_from(self, value: datetime) → datetime`
- `_digest(value: Any) → str`
- `retention_approval_key(category_id: str, category_digest: str, profile_role_digest: str) → str`
- `retention_plan_digest(*, category_id: str, category_digest: str, profile_role_digest: str, cutoff_utc: datetime, anchor: str, object_ids: tuple[str, ...] | list[str]) → str`
- Typ `RetentionCategoryPolicy`
    - Deklarierte Felder: `category_id: str`, `storage: StorageKind`, `source: str`, `mode: RetentionMode`, `period: str | None`, `anchor: str`, `fields: dict[str, FieldClassification]`, `payload_paths: dict[str, FieldClassification]`, `protections: tuple[str, ...]`, `profile_minimum: str | None`.
- `RetentionCategoryPolicy.configured_period(self) → CalendarPeriod | None`
- `RetentionCategoryPolicy.effective_period(self, at: datetime) → tuple[str | None, CalendarPeriod | None]`
- `RetentionCategoryPolicy.policy_digest(self) → str`
- Typ `RetentionPolicyConfig`
    - Deklarierte Felder: `schema_version: str`, `active_profile: str`, `operator_role: str`, `managed_backup_dir: Path`, `categories: dict[str, RetentionCategoryPolicy]`, `profile_role_digest: str`.
- Klassenmethode `RetentionPolicyConfig.load(cls, path: Path, *, project_root: Path) → RetentionPolicyConfig`
- `_parse_category(category_id: str, raw: Any, profile_minimum: Any) → RetentionCategoryPolicy`
- `_classifications(value: Any, category_id: str, field_name: str, *, allow_empty: bool=False) → dict[str, FieldClassification]`

</details>

## samuel/core/schedule.py

Bestimmt aus Start, Ende und Uhrzeit, ob ein Zeitfenster gerade gilt.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `schedule_active(sched: dict | None, now: time | None=None) → bool`

</details>

## samuel/core/state.py

Definiert Datenübertragungsobjekte und Fehlerzustände der Laufzeitpersistenz.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `utc_now() → datetime`
- `authority_event_binding(authority_status: dict[str, Any], *, authority_epoch: int | None=None) → dict[str, Any]`
- Typ `StateStoreStatus`
    - Deklarierte Felder: `healthy: bool`, `path: Path`, `schema_version: int`, `supported_schema_version: int`, `journal_mode: str`, `auto_vacuum: str`, `foreign_keys: bool`, `filesystem_type: str`, `filesystem_mount: Path`, `tables: tuple[str, ...]`, `projection_healthy: bool`, `projection_error_code: str | None`, `authority_epoch: int`, `authority_instance: str`, `witness_epoch: int`, `reconcile_required: bool`, `reconcile_reason: str | None`, `active_restore_operation: str | None`, `restore_scan_status: str | None`, `restore_sentinel_present: bool`, `retention_emergency_stop: bool`, `retention_category_states: tuple[dict[str, Any], ...]`, `retention_last_execution: dict[str, Any] | None`, `identity_status: str`, `identity_principals: int`, `identity_active_sessions: int`, `identity_active_tokens: int`.
- `StateStoreStatus.as_dict(self) → dict[str, Any]`
- Typ `ObservationRecord`
    - Deklarierte Felder: `observation_key: str`, `subject_key: str`, `evidence_digest: str`, `observation_schema: str`, `payload: dict[str, Any]`, `issue_number: int`, `evidence_origin: str`, `observed_at: datetime`.
- Typ `ScoreDerivationRecord`
    - Deklarierte Felder: `score_key: str`, `observation_key: str`, `scoring_policy_version: str`, `formula_version: str`, `score: float | None`, `payload: dict[str, Any]`, `issue_number: int`, `scoring_policy_digest: str`, `evidence_origin: str`, `observation_schema: str`, `derived_at: datetime`.
- Typ `EvaluationTerminalRecord`
    - Deklarierte Felder: `terminal_key: str`, `issue_number: int`, `status: str`, `payload: dict[str, Any]`, `observed_at: datetime`.
- Typ `RunProjectionRecord`
    - Deklarierte Felder: `projection_key: str`, `issue_number: int`, `correlation_id: str`, `series: str`, `status: str`, `payload: dict[str, Any]`, `updated_at: datetime`.
- Typ `AuthorityRecord`
    - Deklarierte Felder: `record_key: str`, `kind: str`, `payload: dict[str, Any]`, `updated_at: datetime`.
- Typ `AuthorityWriteResult`
    - Deklarierte Felder: `changed: bool`, `authority_epoch: int`.
- Typ `HealingClaimRecord`
    - Deklarierte Felder: `observation_key: str`, `issue_number: int`, `correlation_id: str`, `status: HealingClaimStatus`, `outcome: str | None`, `reason: str | None`, `updated_at: datetime`.
- Typ `WorkflowCheckpointRecord`
    - Deklarierte Felder: `checkpoint_key: str`, `issue_number: int`, `correlation_id: str`, `workflow: str`, `boundary: str`, `repository: str`, `branch: str`, `base_ref: str`, `head_sha: str`, `workspace_id: str`, `evaluation_subject: dict[str, Any]`, `resume_eligible: bool`, `payload: dict[str, Any]`, `updated_at: datetime`.
- Typ `OperationIntentRecord`
    - Deklarierte Felder: `intent_key: str`, `operation: str`, `status: IntentStatus`, `issue_number: int`, `correlation_id: str`, `subject_key: str`, `payload: dict[str, Any]`, `postcondition: dict[str, Any]`, `updated_at: datetime`.
- Typ `WorkflowBudgetAdmissionRecord`
    - Deklarierte Felder: `admission_key: str`, `repository: str`, `issue_number: int`, `invocation_digest: str`, `source_digest: str`, `policy_digest: str`, `correlation_id: str`, `token_limit: int`, `plan_contract_hash: str`, `plan_comment_id: int`, `created_at: datetime`, `updated_at: datetime`.
- Typ `PlanningClarificationRecord`
    - Deklarierte Felder: `series_key: str`, `repository: str`, `issue_number: int`, `source_digest: str`, `admission_key: str`, `correlation_id: str`, `status: ClarificationStatus`, `round_number: int`, `deadline_at: datetime`, `rounds: tuple[dict[str, Any], ...]`, `version: int`, `created_at: datetime`, `updated_at: datetime`.
- Typ `LLMBudgetAttemptRecord`
    - Deklarierte Felder: `attempt_key: str`, `admission_key: str`, `logical_call_id: str`, `provider: str`, `model: str`, `task: str`, `input_upper_bound: int`, `output_upper_bound: int`, `reserved_tokens: int`, `status: BudgetAttemptStatus`, `actual_input_tokens: int | None`, `actual_output_tokens: int | None`, `outcome_code: str`, `created_at: datetime`, `updated_at: datetime`.
- Typ `AuthorityLeaseRecord`
    - Deklarierte Felder: `resource_key: str`, `owner_id: str`, `expires_at: datetime`, `version: int`, `updated_at: datetime`.
- Typ `RestoreOperationRecord`
    - Deklarierte Felder: `operation_id: str`, `status: RestoreOperationStatus`, `source_digest: str`, `restored_from_uuid: str`, `instance_uuid: str`, `pre_restore_epoch_highwater: int`, `supersedes_operation_id: str | None`, `reason: str | None`, `scan_status: ReconcileScanStatus`, `scan_error_code: str | None`, `created_at: datetime`, `completed_at: datetime | None`.
- Typ `ReconcileEntryRecord`
    - Deklarierte Felder: `operation_id: str`, `object_type: str`, `object_key: str`, `classification: ReconcileClassification`, `reason: str`, `evidence: dict[str, Any]`, `updated_at: datetime`.
- Typ `ManagedBackupRecord`
    - Deklarierte Felder: `backup_id: str`, `path: Path`, `digest: str`, `instance_uuid: str`, `authority_epoch: int`, `created_at: datetime`.
- Typ `RetentionCategoryStateRecord`
    - Deklarierte Felder: `category_id: str`, `category_digest: str`, `profile_role_digest: str`, `state: RetentionCategoryState`, `version: int`, `reason: str`, `evidence_digest: str | None`, `grant_cutoff_utc: datetime | None`, `activated_at: datetime | None`, `updated_at: datetime`.
- Typ `RetentionExecutionRecord`
    - Deklarierte Felder: `execution_id: str`, `category_id: str`, `plan_digest: str`, `category_digest: str`, `profile_role_digest: str`, `cutoff_utc: datetime`, `anchor: str`, `object_ids: tuple[str, ...]`, `candidate_count: int`, `deleted_count: int`, `status: RetentionExecutionStatus`, `reason: str`, `authority_epoch: int`, `executed_at: datetime`.
- Typ `RetentionTableSnapshot`
    - Deklarierte Felder: `table: str`, `columns: tuple[str, ...]`, `rows: tuple[dict[str, Any], ...]`.
- Typ `StateStoreError` · Basistypen `Exception`
- `StateStoreError.__init__(self, code: str, safe_message: str)`
- Typ `StateStoreConflict` · Basistypen `StateStoreError`
- `StateStoreConflict.__init__(self, kind: str, key: str)`

</details>

## samuel/core/test_runner.py

Löst Prüfprogramm und Selektor für TEST-Kriterien auf und beurteilt die Ausführbarkeit vor der Planung.

**Übergaben im Code**

- `check_test_readiness` ruft `parse_test_criterion_argument(arg)` in [acceptance.py](vertraege.md#samuelcoreacceptancepy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `VerifierRunnerPolicy`
    - Deklarierte Felder: `policy_version: str`, `test_cmd: str | None`, `test_timeout: int`, `source: str`, `verifier_toolchain: VerifierToolchainSchema | None`, `local_project_execution: bool`, `external_profile_digest: str`.
- Klassenmethode `VerifierRunnerPolicy.from_eval_config(cls, config: EvalSchema, *, external_profile_digest: str='') → VerifierRunnerPolicy`
- Eigenschaft `VerifierRunnerPolicy.digest → str`
- `VerifierRunnerPolicy.plan_failure(self, contract: AcceptanceContract) → str | None`
- `resolve_test_runner(project_root: Path, test_name: str, policy: VerifierRunnerPolicy=…) → tuple[list[str], int, str] | None`
- `_bind_toolchain(command: list[str], policy: VerifierRunnerPolicy) → list[str]`
- `_configured_unittest(command: list[str]) → list[str]`
- `runner_kind(command: list[str]) → str`
- `_runner_executable(command: list[str], project_root: Path) → Path | None`
- `_installation_readiness(command: list[str], project_root: Path, *, runner: str, kind: str, policy: VerifierRunnerPolicy) → dict[str, Any]`
- `_runner_metadata_probe(command: list[str], *, timeout: int=8) → bool`
- `check_test_runner_installation(project_root: Path | None, policy: VerifierRunnerPolicy=…) → dict[str, Any]`
- `pytest_selector_is_positional(command: list[str], selector: str) → bool`
- `_defines_test_method(path: Path, qualified: list[str]) → bool`
- `_unittest_method_module(project_root: Path, selector: str, command: list[str]) → str | None`
- `_pytest_method_node(path: Path, selector: str) → str | None`
- `check_test_readiness(arg: str, project_root: Path | None, policy: VerifierRunnerPolicy=…) → dict[str, Any]`
- `python_identity() → dict[str, Any]`
- `artifact_files(root: Path) → dict[str, str]`
- `_read_toolchain_manifest(binding: VerifierToolchainSchema) → dict[str, Any]`
- `_validate_toolchain_contents(path: Path, manifest: dict[str, Any]) → None`
- `validate_toolchain(binding: VerifierToolchainSchema) → dict[str, Any]`

</details>

## samuel/core/webhook_diagnostics.py

Bereitet passive Beobachtungen zur SCM-Zustellung für die Diagnose auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `timestamp() → str`
- `freshness(value: object, now: datetime) → str`
- Typ `WebhookObservations`
- `WebhookObservations.__init__(self) → None`
- `WebhookObservations.record(self, stage: str, fields: dict[str, object]) → None`
- `WebhookObservations.snapshot(self) → dict[str, dict[str, str]]`
- `target_summary(value: object) → dict[str, Any]`
- `summarize_hooks(value: object, provider: str) → list[dict[str, Any]] | None`
- `build_webhook_report(provider: str, signing_key_present: bool, *, hook_read: dict[str, Any] | None=None, observations: dict[str, dict[str, str]] | None=None, now: datetime | None=None) → dict[str, Any]`

</details>

## samuel/core/workflow.py

Löst Workflowübergänge aus den konfigurierten Regeln und den eingehenden Ereignissen auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_has_clarification(event: Event, _config: Any) → bool`
- `plan_approval_required(definition: dict[str, Any]) → bool | None`
- Typ `WorkflowEngine`
- `WorkflowEngine.__init__(self, bus: Any, definition: dict | None=None, config: Any | None=None) → None`
- `WorkflowEngine.load(self, definition: dict) → None`
- `WorkflowEngine._make_handler(self, step: dict) → Callable[[Event], None]`
- `WorkflowEngine._evaluate_condition(self, condition: str, event: Event) → bool`

</details>

## samuel/core/workflow_outcome.py

Verdichtet die Ereignisse eines Versuchs zu seinem maßgeblichen Ergebnis.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `WorkflowOutcome`
    - Deklarierte Felder: `status: WorkflowOutcomeStatus`, `terminal_event: str | None`.
- Eigenschaft `WorkflowOutcome.projection_status → str`
- `reduce_workflow_outcome(events: Iterable[tuple[str, Mapping[str, Any]]]) → WorkflowOutcome`

</details>

## samuel/core/workflow_recovery.py

Beendet einen Versuch ausdrücklich und bereitet einen neuen Planungslauf unter den bestehenden Bindungen vor.

**Übergaben im Code**

- `WorkflowRecovery.defer_terminal_detail` ruft `redact_secrets(detail)` in [security_policy.py](vertraege.md#samuelcoresecurity_policypy) auf.
- `WorkflowRecovery.resume_provider` ruft `ResumePendingCommand(payload=…, correlation_id=checkpoint.correlation_id)` in [commands.py](kern.md#samuelcorecommandspy) auf.
- `WorkflowRecovery._invoke` ruft `latest_active_plan(comments)` in [acceptance.py](vertraege.md#samuelcoreacceptancepy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `digest(value: Any) → str`
- Typ `WorkflowRecovery`
- `WorkflowRecovery.__init__(self, bus: Any, scm: IVersionControl) → None`
- `WorkflowRecovery._records(self, issue: int) → list[AuthorityRecord]`
- `WorkflowRecovery._write(self, kind: str, issue: int, key: str, **payload: Any) → AuthorityRecord`
- `WorkflowRecovery._current(self, records: list[AuthorityRecord]) → list[AuthorityRecord]`
- `WorkflowRecovery._ends(self, records: list[AuthorityRecord]) → dict[str, dict[str, Any]]`
- `WorkflowRecovery.has_stopped_attempt(self, issue: int) → bool`
- `WorkflowRecovery._fenced(self, records: list[AuthorityRecord]) → bool`
- `WorkflowRecovery.requires_human(self, issue: int, correlation: str) → bool`
- `WorkflowRecovery.plan_binding(self, issue: int) → dict[str, Any] | None`
- `WorkflowRecovery.active_issue(self, issue: int) → bool`
- `WorkflowRecovery.clarification_restart_digest(self, issue: int, correlation: str) → str | None`
- `WorkflowRecovery.projection_is_current(self, ended: AuthorityRecord) → bool`
- `WorkflowRecovery.defer_terminal_detail(self, issue: int, detail: str, *, draft: str | None=None, reason: str='') → bool`
- `WorkflowRecovery.automatic_entry_reason(self, issue: int, phase: str) → str | None`
- `WorkflowRecovery._plan_identity(self, issue: int) → dict[str, Any]`
- Statische Methode `WorkflowRecovery._projection_event(event: Event) → Event`
- `WorkflowRecovery.dispatch(self, msg: Event | Command, next_: Callable[[], Any]) → Any`
- `WorkflowRecovery.resume_provider(self, checkpoint: WorkflowCheckpointRecord, next_: Callable[[], Any]) → dict[str, Any]`
- `WorkflowRecovery._dispatch_entry(self, msg: Event | Command, issue: int, correlation: str, next_: Callable[[], Any], *, provider_resume: bool=False) → Any`
- `WorkflowRecovery._invoke(self, msg: Event | Command, issue: int, next_: Callable[[], Any]) → Any`
- `WorkflowRecovery.inspect(self, issue: int) → dict[str, Any]`
- `WorkflowRecovery.action(self, issue: int, action: str, version: str, reason: str, actor: str) → dict[str, Any]`
- `WorkflowRecovery.prompt_binding_allowed(self, issue: int, correlation: str) → bool`
- `WorkflowRecovery.authorized_restart(self, issue: int, correlation: str) → bool`
- `WorkflowRecovery._retire(self, issue: int, version: str, reason: str, actor: str) → None`

</details>

## samuel/core/workspaces.py

Beschreibt Identitäten, Profile und Fehler für verwaltete Arbeitsbereiche.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `WorkspaceError` · Basistypen `RuntimeError`
- `WorkspaceError.__init__(self, code: str, safe_message: str) → None`
- Typ `WorkspaceHandle`
    - Deklarierte Felder: `workspace_id: str`, `profile: WorkspaceProfile`, `repository_root: Path`, `path: Path`, `branch: str`, `head_sha: str`, `base_ref: str`, `created_at: str`.
- `WorkspaceHandle.as_dict(self) → dict[str, Any]`
- Typ `WorkspaceRecord`
    - Deklarierte Felder: `workspace_id: str`, `profile: WorkspaceProfile`, `repository_root: str`, `path: str`, `branch: str`, `head_sha: str`, `base_ref: str`, `status: WorkspaceStatus`, `reserved_bytes: int`, `owner_pid: int`, `created_at: str`, `updated_at: str`, `quarantine_until: str`, `reason: str`.
- `WorkspaceRecord.as_dict(self) → dict[str, Any]`

</details>

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#core-konfiguration-zustand-und-wiederaufnahme) |
