# Codeanalyse, Arbeitsbereiche und Speicherung

<!-- Pfadanzeige -->
[Startseite](../../index.md) → [Integrieren und entwickeln](../index.md) → [Modulverzeichnis des Produktpakets](index.md) → **Codeanalyse, Arbeitsbereiche und Speicherung**
<!-- /Pfadanzeige -->

Skeleton-Builder ermitteln Symbolbereiche. Qualitätsadapter untersuchen Inhalte. Zustands- und Workspace-Adapter halten gespeicherte Daten und Arbeitsbäume für ihre Verbraucher bereit.

[Zur fachlichen Anleitung](../../reference/adapter-ports.md) · [Gesamtes Modulverzeichnis](index.md)

## samuel/adapters/__init__.py

Kennzeichnet den Paketnamensraum `samuel.adapters`.

## samuel/adapters/quality/__init__.py

Kennzeichnet den Paketnamensraum `samuel.adapters.quality`.

## samuel/adapters/quality/checks.py

Implementiert die dateibezogenen Qualitätsprüfungen für Inhalt, Umfang und Struktur.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `PythonSyntaxCheck` · Basistypen `IQualityCheck`
- `PythonSyntaxCheck.run(self, file: Path, content: str, skeleton: dict[str, Any]) → dict[str, Any]`
- Typ `TreeSitterTypeScriptCheck` · Basistypen `IQualityCheck`
- `TreeSitterTypeScriptCheck.__init__(self) → None`
- `TreeSitterTypeScriptCheck._get_parser(self, extension: str) → Any`
- `TreeSitterTypeScriptCheck.run(self, file: Path, content: str, skeleton: dict[str, Any]) → dict[str, Any]`
- `TreeSitterTypeScriptCheck._collect_errors(self, node: Any, errors: list[dict[str, Any]]) → None`
- Typ `ScopeGuard` · Basistypen `IQualityCheck`
- `ScopeGuard.run(self, file: Path, content: str, skeleton: dict[str, Any]) → dict[str, Any]`
- Typ `DiffSizeCheck` · Basistypen `IQualityCheck`
- `DiffSizeCheck.run(self, file: Path, content: str, skeleton: dict[str, Any]) → dict[str, Any]`

</details>

## samuel/adapters/quality/metrics_registry.py

Speichert Qualitätsbeobachtungen getrennt nach Aufgabe, Anbieter und Modell.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_series(metadata: dict[str, Any] | None) → tuple[str, str, str]`
- `_key(provider: str, model: str, task: str, series: tuple[str, str, str]=…) → str`
- Typ `FileQualityMetricsRegistry` · Basistypen `IQualityMetricsRegistry`
- `FileQualityMetricsRegistry.__init__(self, data_dir: str | Path=…, alpha: float=…)`
- `FileQualityMetricsRegistry._load(self) → dict[str, Any]`
- `FileQualityMetricsRegistry._write(self, data: dict[str, Any]) → None`
- `FileQualityMetricsRegistry.record(self, provider: str, model: str, task: str, score: float, passed: bool | None, metadata: dict[str, Any] | None=None) → None`
- `FileQualityMetricsRegistry.score_for(self, provider: str, model: str, task: str) → float | None`
- `FileQualityMetricsRegistry.aggregates(self) → list[dict]`

</details>

## samuel/adapters/quality/registry.py

Ordnet konfigurierte Qualitätsprüfungen den unterstützten Dateitypen zu.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `register_check(check: IQualityCheck, *, extension: str | None=None) → None`
- `get_checks_for(extension: str) → list[IQualityCheck]`
- `get_all_unique_checks() → list[IQualityCheck]`
- `_validate_extension(value: Any) → str`
- `_load_check_names(config_path: Path | None) → dict[str, list[str]]`
- `load_registry_from_config(config_path: Path | None=None) → None`

</details>

## samuel/adapters/quality/tests/__init__.py

Kennzeichnet das Testpaket für quality.

## samuel/adapters/quality/tests/test_checks.py

Regressionstests zu [checks.py](werkzeuge.md#samueladaptersqualitycheckspy). Konkrete Prüffälle: `test_valid_python`, `test_invalid_python`, `test_supported_extensions`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/adapters/quality/tests/test_checks.py`.

## samuel/adapters/quality/tests/test_metrics_registry.py

Regressionstests zu [metrics_registry.py](werkzeuge.md#samueladaptersqualitymetrics_registrypy). Konkrete Prüffälle: `test_first_record_sets_ewma_to_score`, `test_ewma_weights_recent_score`, `test_aggregates_counts_pass_fail`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/adapters/quality/tests/test_metrics_registry.py`.

## samuel/adapters/skeleton/__init__.py

Kennzeichnet den Paketnamensraum `samuel.adapters.skeleton`.

## samuel/adapters/skeleton/config_builder.py

Extrahiert Struktureinträge für unterstützte Konfigurationsdateien.

**Übergaben im Code**

- `StructuredConfigBuilder._extract_json` ruft `SkeletonEntry(name=key, kind=…, file=…, line_start=i, line_end=i, language=…)` in [types.py](vertraege.md#samuelcoretypespy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `StructuredConfigBuilder` · Basistypen `ISkeletonBuilder`
- `StructuredConfigBuilder.extract(self, file: Path) → list[SkeletonEntry]`
- `StructuredConfigBuilder._extract_json(self, file: Path) → list[SkeletonEntry]`
- `StructuredConfigBuilder._extract_yaml(self, file: Path) → list[SkeletonEntry]`
- `StructuredConfigBuilder._extract_yaml_regex(self, file: Path) → list[SkeletonEntry]`
- `StructuredConfigBuilder._extract_toml(self, file: Path) → list[SkeletonEntry]`

</details>

## samuel/adapters/skeleton/grammars.py

Lädt die installierte Tree-sitter-Grammatik anhand der Dateiendung. Jeder Aufruf von `parser_for` erhält einen eigenen Parser. Fehlt die passende Grammatik, gibt die Funktion `None` zurück.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `grammar(ext: str) → tuple[Any, str]`
- `parser_for(ext: str) → Any`
- `_text(node: Any) → str`
- `_symbol(node: Any) → tuple[str, str]`
- Typ `GrammarBuilder`
- `GrammarBuilder.tool_version(self, extension: str) → str`
- `GrammarBuilder.extract(self, file: Path) → list[SkeletonEntry]`

</details>

## samuel/adapters/skeleton/python_ast.py

Ermittelt Python-Symbole und Zeilenbereiche anhand des Syntaxbaums.

**Übergaben im Code**

- `PythonASTBuilder.extract` ruft `SkeletonEntry(name=target.id, kind=…, file=…, line_start=node.lineno, line_end=…, language=…)` in [types.py](vertraege.md#samuelcoretypespy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `PythonASTBuilder` · Basistypen `ISkeletonBuilder`
- `PythonASTBuilder.extract(self, file: Path) → list[SkeletonEntry]`
- `PythonASTBuilder._extract_calls(self, node: ast.AST) → list[str]`

</details>

## samuel/adapters/skeleton/registry.py

Ordnet Dateiendungen dem passenden Skeleton-Builder zu.

## samuel/adapters/skeleton/sql_builder.py

Erkennt unterstützte SQL-Deklarationen und erzeugt Struktureinträge.

**Übergaben im Code**

- `SQLBuilder.extract` ruft `SkeletonEntry(name=…, kind=kind, file=…, line_start=line, line_end=line, language=…)` in [types.py](vertraege.md#samuelcoretypespy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `SQLBuilder` · Basistypen `ISkeletonBuilder`
- `SQLBuilder.extract(self, file: Path) → list[SkeletonEntry]`

</details>

## samuel/adapters/skeleton/tree_sitter_go.py

Erschließt die unterstützten Go-Symbole für den Codekontext.

**Übergaben im Code**

- `GoRegexBuilder.extract` ruft `SkeletonEntry(name=display_name, kind=kind, file=…, line_start=line, line_end=end_line, language=…)` in [types.py](vertraege.md#samuelcoretypespy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `GoRegexBuilder` · Basistypen `ISkeletonBuilder`
- `GoRegexBuilder.extract(self, file: Path) → list[SkeletonEntry]`
- Statische Methode `GoRegexBuilder._find_block_end(lines: list[str], start: int) → int`

</details>

## samuel/adapters/skeleton/tree_sitter_ts.py

Ermittelt die verfügbaren Strukturinformationen für TypeScript und JavaScript.

**Übergaben im Code**

- `TreeSitterTSBuilder._walk` ruft `SkeletonEntry(name=name, kind=…, file=…, line_start=…, line_end=…, language=…)` in [types.py](vertraege.md#samuelcoretypespy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `TreeSitterTSBuilder` · Basistypen `ISkeletonBuilder`
- `TreeSitterTSBuilder._get_parser(self, extension: str) → Any`
- `TreeSitterTSBuilder.tool_version(self, extension: str) → str`
- `TreeSitterTSBuilder.extract(self, file: Path) → list[SkeletonEntry]`
- `TreeSitterTSBuilder._walk(self, node: Any, file: Path, entries: list[SkeletonEntry], source: bytes) → None`
- `TreeSitterTSBuilder._extract_class_methods(self, class_node: Any, class_name: str, file: Path, entries: list[SkeletonEntry], source: bytes) → None`
- Statische Methode `TreeSitterTSBuilder._get_child_text(node: Any, child_type: str, source: bytes) → str`

</details>

## samuel/adapters/state/__init__.py

Stellt beim Import des Pakets folgende Namen aus den jeweiligen Implementierungsmodulen bereit: `SQLiteStateStore`.

## samuel/adapters/state/identity.py

Verwaltet lokale Dashboard-Identitäten und Sitzungszustände im SQLite-Bestand.

**Übergaben im Code**

- `SQLiteIdentityStateStore._principal` ruft `PrincipalRecord(principal_id=…, username=…, kind=…, password_hash=…, disabled=…, credential_version=…, roles=…, created_at=…, updated_at=…)` in [identity.py](vertraege.md#samuelcoreidentitypy) auf.
- `SQLiteIdentityStateStore._session` ruft `SessionRecord(session_id=…, session_hash=…, principal_id=…, instance_uuid=…, csrf_hash=…, credential_version=…, created_at=…, authenticated_at=…, last_seen_at=…, expires_at=…, revoked_at=…, revoked_by=…)` in [identity.py](vertraege.md#samuelcoreidentitypy) auf.
- `SQLiteIdentityStateStore._token` ruft `AutomationTokenRecord(token_id=…, token_hash=…, principal_id=…, permissions=…, created_at=…, expires_at=…, revoked_at=…, revoked_by=…)` in [identity.py](vertraege.md#samuelcoreidentitypy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_timestamp(value: datetime) → str`
- `_datetime(value: str) → datetime`
- Typ `SQLiteIdentityStateStore` · Basistypen `IIdentityStateStore`
- `SQLiteIdentityStateStore.__init__(self, store: SQLiteStateStore) → None`
- Statische Methode `SQLiteIdentityStateStore._roles(connection: sqlite3.Connection, principal_id: str) → tuple[Role, ...]`
- Klassenmethode `SQLiteIdentityStateStore._principal(cls, connection: sqlite3.Connection, row: sqlite3.Row) → PrincipalRecord`
- Statische Methode `SQLiteIdentityStateStore._session(row: sqlite3.Row) → SessionRecord`
- Statische Methode `SQLiteIdentityStateStore._token(row: sqlite3.Row) → AutomationTokenRecord`
- Statische Methode `SQLiteIdentityStateStore._advance_authority(connection: sqlite3.Connection, now: datetime) → None`
- `SQLiteIdentityStateStore.status(self) → IdentityStatus`
- `SQLiteIdentityStateStore.bootstrap_administrator(self, username: str, password_hash: str) → PrincipalRecord`
- `SQLiteIdentityStateStore.recover_administrator(self, username: str, password_hash: str, *, reason: str) → PrincipalRecord`
- `SQLiteIdentityStateStore.get_principal_by_username(self, username: str) → PrincipalRecord | None`
- `SQLiteIdentityStateStore.get_principal(self, principal_id: str) → PrincipalRecord | None`
- `SQLiteIdentityStateStore.list_principals(self) → list[PrincipalRecord]`
- `SQLiteIdentityStateStore.create_user(self, username: str, password_hash: str, roles: tuple[Role, ...]) → PrincipalRecord`
- `SQLiteIdentityStateStore.update_user(self, principal_id: str, *, roles: tuple[Role, ...] | None=None, disabled: bool | None=None, password_hash: str | None=None) → PrincipalRecord`
- `SQLiteIdentityStateStore.create_session(self, record: SessionRecord) → None`
- `SQLiteIdentityStateStore.get_session(self, session_hash: str) → SessionRecord | None`
- `SQLiteIdentityStateStore.touch_session(self, session_hash: str, seen_at: datetime) → None`
- `SQLiteIdentityStateStore.list_sessions(self, principal_id: str | None=None) → list[SessionRecord]`
- `SQLiteIdentityStateStore.revoke_session(self, session_hash: str, *, actor: str, revoked_at: datetime) → bool`
- `SQLiteIdentityStateStore.revoke_session_id(self, session_id: str, *, actor: str, revoked_at: datetime) → bool`
- `SQLiteIdentityStateStore.revoke_sessions(self, *, principal_id: str | None, actor: str, revoked_at: datetime) → int`
- `SQLiteIdentityStateStore.create_automation_token(self, principal: PrincipalRecord, token: AutomationTokenRecord) → None`
- `SQLiteIdentityStateStore.get_automation_token(self, token_hash: str) → AutomationTokenRecord | None`
- `SQLiteIdentityStateStore.list_automation_tokens(self) → list[AutomationTokenRecord]`
- `SQLiteIdentityStateStore.revoke_automation_token(self, token_id: str, *, actor: str, revoked_at: datetime) → bool`

</details>

## samuel/adapters/state/legacy.py

Übernimmt unterstützten früheren Laufzeitbestand unter Prüfung der Herkunft in den Zustandsspeicher.

**Übergaben im Code**

- `LegacyStateMigrator._import_observations` ruft `ObservationRecord(observation_key=…, subject_key=…, evidence_digest=…, observation_schema=…, issue_number=…, evidence_origin=…, payload=…, observed_at=fallback)` in [state.py](laufzeit.md#samuelcorestatepy) auf.
- `LegacyStateMigrator._import_score_history` ruft `RunProjectionRecord(projection_key=identity, issue_number=issue, correlation_id=identity, series=…, status=…, payload=…, updated_at=timestamp)` in [state.py](laufzeit.md#samuelcorestatepy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_canonical_digest(value: Any) → str`
- `_read_json(path: Path) → tuple[bytes, Any]`
- `_parse_time(value: Any, fallback: datetime) → datetime`
- Typ `LegacyStateMigrator`
- `LegacyStateMigrator.__init__(self, store: SQLiteStateStore) → None`
- `LegacyStateMigrator.migrate(self) → dict[str, Any]`
- `LegacyStateMigrator.migrate_authority(self) → dict[str, Any]`
- Statische Methode `LegacyStateMigrator._validate_healing_claims(document: Any) → dict[str, dict[str, Any]]`
- `LegacyStateMigrator._migrate_path(self, path: Path) → dict[str, Any]`
- `LegacyStateMigrator._marker(self, path: Path) → Any`
- Statische Methode `LegacyStateMigrator._archive(path: Path, archive: Path, raw: bytes) → None`
- `LegacyStateMigrator._import_observations(self, document: Any, fallback: datetime) → dict[str, int]`
- `LegacyStateMigrator._import_quality(self, document: Any) → dict[str, int]`
- `LegacyStateMigrator._import_score_history(self, document: Any, fallback: datetime) → dict[str, int]`
- `LegacyStateMigrator._import_baselines(self, document: Any, fallback: datetime) → dict[str, int]`

</details>

## samuel/adapters/state/sqlite.py

Implementiert den versionierten Laufzeit-, Beobachtungs- und Autoritätsspeicher in SQLite.

**Übergaben im Code**

- `SQLiteAuthorityStateStore.get_authority_record` ruft `AuthorityRecord(record_key=…, kind=…, payload=…, updated_at=…)` in [state.py](laufzeit.md#samuelcorestatepy) auf.
- `SQLiteAuthorityStateStore.get_checkpoint` ruft `WorkflowCheckpointRecord(checkpoint_key=…, issue_number=…, correlation_id=…, workflow=…, boundary=…, repository=…, branch=…, base_ref=…, head_sha=…, workspace_id=…, evaluation_subject=…, resume_eligible=…, payload=…, updated_at=…)` in [state.py](laufzeit.md#samuelcorestatepy) auf.
- `SQLiteAuthorityStateStore.get_healing_claim` ruft `HealingClaimRecord(observation_key=…, issue_number=…, correlation_id=…, status=…, outcome=…, reason=…, updated_at=…)` in [state.py](laufzeit.md#samuelcorestatepy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_unescape_mountinfo(value: str) → str`
- `_filesystem_for(path: Path, *, mountinfo_path: Path=…) → tuple[str, Path]`
- `resolve_data_dir(raw: str | Path, *, config_dir: str | Path | None=None) → Path`
- `_json(value: dict[str, Any] | list[Any]) → str`
- `_timestamp(value: datetime) → str`
- `_from_timestamp(value: str) → datetime`
- `audit_authority_high_watermark(paths: list[Path]) → int`
- `_translate_sqlite_error(exc: BaseException) → StateStoreError`
- Typ `SQLiteStateStore` · Basistypen `IStateDiagnostics`
- `SQLiteStateStore.__init__(self, data_dir: str | Path, *, config_dir: str | Path | None=None, mountinfo_path: Path=…, timeout: float=1.0, read_only: bool=False) → None`
- `SQLiteStateStore._lifecycle_lock(self, *, exclusive: bool=False) → Iterator[None]`
- `SQLiteStateStore.lifecycle_lock(self, *, exclusive: bool=False) → Iterator[None]`
- `SQLiteStateStore._connection(self, *, lifecycle: bool=True) → Iterator[sqlite3.Connection]`
- `SQLiteStateStore._witnessed_transaction(self) → Iterator[sqlite3.Connection]`
- `SQLiteStateStore._ensure_writable(self) → None`
- `SQLiteStateStore._initialize(self) → None`
- `SQLiteStateStore._initialize_locked(self) → None`
- `SQLiteStateStore._authority_metadata(self, *, lifecycle: bool=True) → sqlite3.Row`
- `SQLiteStateStore._read_authority_witness(self) → dict[str, Any]`
- `SQLiteStateStore._write_authority_witness(self, instance_uuid: str, authority_epoch: int) → None`
- `SQLiteStateStore._sync_authority_witness(self, *, lifecycle: bool=True) → None`
- `SQLiteStateStore._mark_reconcile(self, reason: str, *, lifecycle: bool=True) → None`
- `SQLiteStateStore._initialize_authority_witness(self, *, controlled: bool) → None`
- Statische Methode `SQLiteStateStore._authority_witness_mismatch(metadata: sqlite3.Row, witness: dict[str, Any]) → str | None`
- `SQLiteStateStore.compare_audit_authority_epoch(self, audit_epoch: int) → None`
- Statische Methode `SQLiteStateStore._create_schema(connection: sqlite3.Connection) → None`
- Statische Methode `SQLiteStateStore._migrate_v1_to_v2(connection: sqlite3.Connection) → None`
- Statische Methode `SQLiteStateStore._migrate_v2_to_v3(connection: sqlite3.Connection) → None`
- Statische Methode `SQLiteStateStore._migrate_v3_to_v4(connection: sqlite3.Connection) → None`
- Statische Methode `SQLiteStateStore._migrate_v4_to_v5(connection: sqlite3.Connection) → None`
- Statische Methode `SQLiteStateStore._migrate_v5_to_v6(connection: sqlite3.Connection) → None`
- Statische Methode `SQLiteStateStore._migrate_v6_to_v7(connection: sqlite3.Connection) → None`
- Statische Methode `SQLiteStateStore._migrate_v7_to_v8(connection: sqlite3.Connection) → None`
- Statische Methode `SQLiteStateStore._migrate_v8_to_v9(connection: sqlite3.Connection) → None`
- Statische Methode `SQLiteStateStore._migrate_v9_to_v10(connection: sqlite3.Connection) → None`
- Statische Methode `SQLiteStateStore._table_names(connection: sqlite3.Connection) → tuple[str, ...]`
- `SQLiteStateStore._verify_schema(self, connection: sqlite3.Connection) → None`
- `SQLiteStateStore._status(self, *, lifecycle: bool) → StateStoreStatus`
- `SQLiteStateStore.status(self) → StateStoreStatus`
- `SQLiteStateStore.dump(self) → dict[str, Any]`
- `SQLiteStateStore.backup(self, destination: Path) → Path`
- Statische Methode `SQLiteStateStore._file_digest(path: Path) → str`
- `SQLiteStateStore._write_restore_sentinel(self, payload: dict[str, Any]) → None`
- `SQLiteStateStore._assert_restore_complete(self) → None`
- Statische Methode `SQLiteStateStore._restore_operation_from_row(row: sqlite3.Row) → RestoreOperationRecord`
- `SQLiteStateStore.list_restore_operations(self) → list[RestoreOperationRecord]`
- `SQLiteStateStore.restore(self, source: Path, *, audit_epoch: int=0, supersede_operation_id: str | None=None, reason: str | None=None) → RestoreOperationRecord`
- Typ `SQLiteRetentionStateStore` · Basistypen `IRetentionStateStore`
- `SQLiteRetentionStateStore.__init__(self, database: SQLiteStateStore) → None`
- `SQLiteRetentionStateStore.catalog(self) → dict[str, tuple[str, ...]]`
- `SQLiteRetentionStateStore.snapshot(self, table: str) → RetentionTableSnapshot`
- `SQLiteRetentionStateStore.register_managed_backup(self, record: ManagedBackupRecord) → bool`
- `SQLiteRetentionStateStore.list_managed_backups(self) → list[ManagedBackupRecord]`
- `SQLiteRetentionStateStore.emergency_stop(self) → bool`
- Typ `SQLiteRetentionExecutionStore` · Basistypen `IRetentionExecutionStore`
- `SQLiteRetentionExecutionStore.__init__(self, database: SQLiteStateStore) → None`
- Statische Methode `SQLiteRetentionExecutionStore._category_state_from_row(row: sqlite3.Row) → RetentionCategoryStateRecord`
- Statische Methode `SQLiteRetentionExecutionStore._execution_from_row(row: sqlite3.Row) → RetentionExecutionRecord`
- `SQLiteRetentionExecutionStore.get_category_state(self, category_id: str) → RetentionCategoryStateRecord | None`
- `SQLiteRetentionExecutionStore.list_category_states(self) → list[RetentionCategoryStateRecord]`
- `SQLiteRetentionExecutionStore.transition_category(self, *, category_id: str, category_digest: str, profile_role_digest: str, state: str, reason: str, evidence_digest: str | None=None, grant_cutoff_utc: datetime | None=None, activated_at: datetime | None=None) → AuthorityWriteResult`
- `SQLiteRetentionExecutionStore.set_emergency_stop(self, enabled: bool, *, reason: str) → AuthorityWriteResult`
- `SQLiteRetentionExecutionStore.execute_score_derivations(self, *, plan_digest: str, category_digest: str, profile_role_digest: str, cutoff_utc: datetime, anchor: str, object_ids: tuple[str, ...], field_classification: Mapping[str, str], payload_classification: Mapping[str, str], reason: str) → RetentionExecutionRecord`
- `SQLiteRetentionExecutionStore.get_execution(self, plan_digest: str) → RetentionExecutionRecord | None`
- `SQLiteRetentionExecutionStore.list_executions(self, category_id: str | None=None) → list[RetentionExecutionRecord]`
- Typ `SQLiteObservationStore` · Basistypen `IObservationStore`
- `SQLiteObservationStore.__init__(self, database: SQLiteStateStore) → None`
- `SQLiteObservationStore.put_observation(self, record: ObservationRecord) → bool`
- `SQLiteObservationStore.get_observation(self, observation_key: str) → ObservationRecord | None`
- `SQLiteObservationStore.list_observations(self, issue_number: int | None=None) → list[ObservationRecord]`
- Statische Methode `SQLiteObservationStore._observation_from_row(row: sqlite3.Row) → ObservationRecord`
- `SQLiteObservationStore.put_derivation(self, record: ScoreDerivationRecord) → bool`
- `SQLiteObservationStore.get_derivation(self, score_key: str) → ScoreDerivationRecord | None`
- `SQLiteObservationStore.list_derivations(self, issue_number: int | None=None) → list[ScoreDerivationRecord]`
- Statische Methode `SQLiteObservationStore._derivation_from_row(row: sqlite3.Row) → ScoreDerivationRecord`
- `SQLiteObservationStore.put_terminal(self, record: EvaluationTerminalRecord) → bool`
- `SQLiteObservationStore.get_terminal(self, terminal_key: str) → EvaluationTerminalRecord | None`
- `SQLiteObservationStore.list_terminals(self, issue_number: int | None=None) → list[EvaluationTerminalRecord]`
- Statische Methode `SQLiteObservationStore._terminal_from_row(row: sqlite3.Row) → EvaluationTerminalRecord`
- Typ `SQLiteRunProjectionStore` · Basistypen `IRunProjectionStore`
- `SQLiteRunProjectionStore.__init__(self, database: SQLiteStateStore) → None`
- `SQLiteRunProjectionStore.upsert_projection(self, record: RunProjectionRecord) → None`
- `SQLiteRunProjectionStore.compare_and_swap_projection(self, record: RunProjectionRecord, previous: RunProjectionRecord | None) → bool`
- `SQLiteRunProjectionStore.get_projection(self, projection_key: str) → RunProjectionRecord | None`
- `SQLiteRunProjectionStore.list_projections(self, issue_number: int | None=None, *, series: str | None=None) → list[RunProjectionRecord]`
- Typ `SQLiteQualityMetricsRegistry` · Basistypen `IQualityMetricsRegistry`
- `SQLiteQualityMetricsRegistry.__init__(self, database: SQLiteStateStore, alpha: float=0.3) → None`
- Statische Methode `SQLiteQualityMetricsRegistry._series(metadata: dict[str, Any] | None) → tuple[str, str, str, str]`
- Statische Methode `SQLiteQualityMetricsRegistry._key(provider: str, model: str, task: str, series: tuple[str, str, str, str]) → str`
- `SQLiteQualityMetricsRegistry.record(self, provider: str, model: str, task: str, score: float, passed: bool | None, metadata: dict[str, Any] | None=None) → None`
- `SQLiteQualityMetricsRegistry.import_aggregate(self, entry: dict[str, Any]) → bool`
- `SQLiteQualityMetricsRegistry.score_for(self, provider: str, model: str, task: str) → float | None`
- `SQLiteQualityMetricsRegistry.aggregates(self) → list[dict]`
- Typ `SQLiteAuthorityStateStore` · Basistypen `IAuthorityStateStore`
- `SQLiteAuthorityStateStore.__init__(self, database: SQLiteStateStore) → None`
- `SQLiteAuthorityStateStore.workflow_lock(self, key: str) → Iterator[None]`
- `SQLiteAuthorityStateStore.configuration_state(self) → dict[str, Any] | None`
- `SQLiteAuthorityStateStore.configuration_lock(self, *, work: bool=False, shared: bool=False) → Iterator[None]`
- `SQLiteAuthorityStateStore.compare_configuration_state(self, state: dict[str, Any], *, version: int) → None`
- `SQLiteAuthorityStateStore._transition(self, mutate: Any) → AuthorityWriteResult`
- `SQLiteAuthorityStateStore.put_authority_record(self, record: AuthorityRecord) → bool`
- `SQLiteAuthorityStateStore.get_authority_record(self, record_key: str) → AuthorityRecord | None`
- `SQLiteAuthorityStateStore.list_authority_records(self) → list[AuthorityRecord]`
- `SQLiteAuthorityStateStore.claim_healing(self, record: HealingClaimRecord) → AuthorityWriteResult`
- `SQLiteAuthorityStateStore.finish_healing(self, observation_key: str, *, status: str, outcome: str | None=None, reason: str | None=None) → AuthorityWriteResult`
- `SQLiteAuthorityStateStore.get_healing_claim(self, observation_key: str) → HealingClaimRecord | None`
- `SQLiteAuthorityStateStore.list_healing_claims(self) → list[HealingClaimRecord]`
- `SQLiteAuthorityStateStore.put_checkpoint(self, record: WorkflowCheckpointRecord) → AuthorityWriteResult`
- `SQLiteAuthorityStateStore.get_checkpoint(self, checkpoint_key: str) → WorkflowCheckpointRecord | None`
- `SQLiteAuthorityStateStore.list_checkpoints(self, *, resume_eligible: bool | None=None) → list[WorkflowCheckpointRecord]`
- `SQLiteAuthorityStateStore.clear_checkpoint(self, checkpoint_key: str) → AuthorityWriteResult`
- `SQLiteAuthorityStateStore.put_intent(self, record: OperationIntentRecord) → AuthorityWriteResult`
- `SQLiteAuthorityStateStore.finish_intent(self, intent_key: str, *, status: str, postcondition: dict[str, Any]) → AuthorityWriteResult`
- `SQLiteAuthorityStateStore.get_intent(self, intent_key: str) → OperationIntentRecord | None`
- `SQLiteAuthorityStateStore.list_intents(self, *, correlation_id: str | None=None, status: str | None=None) → list[OperationIntentRecord]`
- `SQLiteAuthorityStateStore.put_budget_admission(self, record: WorkflowBudgetAdmissionRecord) → AuthorityWriteResult`
- `SQLiteAuthorityStateStore.bind_budget_plan(self, admission_key: str, *, plan_contract_hash: str, plan_comment_id: int) → AuthorityWriteResult`
- `SQLiteAuthorityStateStore.get_budget_admission(self, admission_key: str) → WorkflowBudgetAdmissionRecord | None`
- `SQLiteAuthorityStateStore.find_budget_admission(self, *, repository: str, issue_number: int, plan_contract_hash: str, plan_comment_id: int) → WorkflowBudgetAdmissionRecord | None`
- Statische Methode `SQLiteAuthorityStateStore._budget_admission_from_row(row: sqlite3.Row) → WorkflowBudgetAdmissionRecord`
- `SQLiteAuthorityStateStore.list_budget_admissions(self) → list[WorkflowBudgetAdmissionRecord]`
- `SQLiteAuthorityStateStore.reserve_budget_attempt(self, record: LLMBudgetAttemptRecord) → AuthorityWriteResult`
- `SQLiteAuthorityStateStore.settle_budget_attempt(self, attempt_key: str, *, status: str, actual_input_tokens: int | None, actual_output_tokens: int | None, outcome_code: str) → AuthorityWriteResult`
- `SQLiteAuthorityStateStore.get_budget_attempt(self, attempt_key: str) → LLMBudgetAttemptRecord | None`
- Statische Methode `SQLiteAuthorityStateStore._budget_attempt_from_row(row: sqlite3.Row) → LLMBudgetAttemptRecord`
- `SQLiteAuthorityStateStore.list_budget_attempts(self, *, admission_key: str | None=None) → list[LLMBudgetAttemptRecord]`
- `SQLiteAuthorityStateStore.put_planning_clarification(self, record: PlanningClarificationRecord, *, expected_version: int | None=None) → AuthorityWriteResult`
- Statische Methode `SQLiteAuthorityStateStore._planning_clarification_from_row(row: sqlite3.Row) → PlanningClarificationRecord`
- `SQLiteAuthorityStateStore.get_planning_clarification(self, series_key: str) → PlanningClarificationRecord | None`
- `SQLiteAuthorityStateStore.find_active_planning_clarification(self, *, repository: str, issue_number: int) → PlanningClarificationRecord | None`
- `SQLiteAuthorityStateStore.find_latest_planning_clarification(self, *, repository: str, issue_number: int) → PlanningClarificationRecord | None`
- `SQLiteAuthorityStateStore.list_planning_clarifications(self) → list[PlanningClarificationRecord]`
- `SQLiteAuthorityStateStore.acquire_lease(self, record: AuthorityLeaseRecord, *, expected_version: int | None=None) → AuthorityWriteResult`
- `SQLiteAuthorityStateStore.get_lease(self, resource_key: str) → AuthorityLeaseRecord | None`
- `SQLiteAuthorityStateStore.list_leases(self) → list[AuthorityLeaseRecord]`
- `SQLiteAuthorityStateStore.release_lease(self, resource_key: str, *, owner_id: str, expected_version: int) → AuthorityWriteResult`
- `SQLiteAuthorityStateStore.authority_status(self) → dict[str, Any]`
- `SQLiteAuthorityStateStore.replace_reconcile_scan(self, operation_id: str, entries: list[ReconcileEntryRecord], *, scan_error_code: str | None=None) → AuthorityWriteResult`
- `SQLiteAuthorityStateStore.list_reconcile_entries(self, operation_id: str) → list[ReconcileEntryRecord]`
- `SQLiteAuthorityStateStore.classify_reconcile_entry(self, operation_id: str, object_type: str, object_key: str, *, classification: str, reason: str) → AuthorityWriteResult`
- `SQLiteAuthorityStateStore.complete_reconcile(self, operation_id: str, *, audit_epoch: int=0) → AuthorityWriteResult`

</details>

## samuel/adapters/state/tests/test_sqlite.py

Regressionstests zu [sqlite.py](werkzeuge.md#samueladaptersstatesqlitepy). Konkrete Prüffälle: `test_fresh_schema_is_local_versioned_wal_and_idempotent`, `test_relative_data_dir_is_resolved_next_to_config`, `test_observation_and_derivation_are_immutable_and_replayable`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/adapters/state/tests/test_sqlite.py`.

## samuel/adapters/workspace/__init__.py

Stellt beim Import des Pakets folgende Namen aus den jeweiligen Implementierungsmodulen bereit: `GitWorktreeManager`.

## samuel/adapters/workspace/git.py

Legt verwaltete Git-Arbeitsbäume für Bearbeitungs- und Verifikationsaufträge an und kontrolliert deren Lebenszyklus.

**Übergaben im Code**

- `GitWorktreeManager.acquire_run` ruft `WorkspaceHandle(workspace_id=workspace_id, profile=…, repository_root=root, path=path, branch=branch, head_sha=observed_head, base_ref=…, created_at=…)` in [workspaces.py](laufzeit.md#samuelcoreworkspacespy) auf.
- `read_workspace_registry` ruft `WorkspaceRecord(**…)` in [workspaces.py](laufzeit.md#samuelcoreworkspacespy) auf.
- `GitWorktreeManager._environment` ruft `git_process_environment(overrides, strip_path_overrides=…)` in [git.py](kern.md#samuelcoregitpy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `resolve_work_dir(raw: str | Path, *, config_dir: str | Path | None=None) → Path`
- `read_workspace_registry(work_dir: str | Path) → list[WorkspaceRecord]`
- `require_workspace_space(work: Path, minimum: int, reserve: int, connection: sqlite3.Connection | None) → None`
- `inspect_workspace_space(work: Path, minimum: int, reserve: int) → None`
- `_utc_now() → str`
- `_slug(value: str) → str`
- `_mount_type(path: Path) → str`
- Typ `GitWorktreeManager` · Basistypen `IWorkspaceManager`
- `GitWorktreeManager.__init__(self, work_dir: str | Path, *, data_dir: str | Path | None=None, reserve_bytes: int=…, minimum_free_bytes: int=…, quarantine_max_count: int=8, quarantine_max_bytes: int=…, quarantine_retention_hours: int=168, git_timeout: int=60, transport_auth: IGitTransportAuth | None=None, project_validator: Callable[[Path], None] | None=None) → None`
- Statische Methode `GitWorktreeManager._environment(overrides: Mapping[str, str] | None=None) → dict[str, str]`
- `GitWorktreeManager._git(self, args: list[str], cwd: Path, *, timeout: int | None=None, environment: Mapping[str, str] | None=None) → str`
- `GitWorktreeManager._remote_git(self, args: list[str], cwd: Path, *, operation: Literal['fetch', 'push']) → str`
- `GitWorktreeManager._create_branch_ref(self, repository_root: Path, branch: str, head_sha: str) → None`
- `GitWorktreeManager._connect(self) → sqlite3.Connection`
- `GitWorktreeManager._initialize_registry(self) → None`
- `GitWorktreeManager._manager_lock(self) → Iterator[None]`
- `GitWorktreeManager._resource_lock(self, key: str, workspace_id: str) → None`
- `GitWorktreeManager._unlock(self, workspace_id: str) → None`
- `GitWorktreeManager._row(self, workspace_id: str) → sqlite3.Row | None`
- Statische Methode `GitWorktreeManager._record(row: sqlite3.Row) → WorkspaceRecord`
- `GitWorktreeManager._capacity_preflight(self, connection: sqlite3.Connection) → None`
- `GitWorktreeManager._prepare_row(self, *, workspace_id: str, profile: str, repository_root: Path, path: Path, branch: str, head_sha: str, base_ref: str) → str`
- `GitWorktreeManager._activate(self, workspace_id: str, head_sha: str) → None`
- `GitWorktreeManager._drop_failed(self, workspace_id: str, repository_root: Path, path: Path) → None`
- `GitWorktreeManager._validate_repository_boundary(self, repository_root: Path) → Path`
- `GitWorktreeManager.acquire_run(self, *, repository_root: Path, workspace_id: str, branch: str, base_ref: str, expected_head: str=…, expected_base_sha: str=…) → WorkspaceHandle`
- `GitWorktreeManager.acquire_verification(self, *, repository_root: Path, workspace_id: str, head_sha: str, base_ref: str=…) → WorkspaceHandle`
- `GitWorktreeManager.acquire_existing_run(self, *, repository_root: Path, workspace_id: str, branch: str) → WorkspaceHandle`
- `GitWorktreeManager.detach(self, workspace_id: str) → None`
- `GitWorktreeManager.release(self, workspace_id: str) → None`
- `GitWorktreeManager.quarantine(self, workspace_id: str, *, reason: str) → None`
- `GitWorktreeManager.discard_quarantine(self, workspace_id: str, *, reason: str) → None`
- `GitWorktreeManager.list_workspaces(self) → list[WorkspaceRecord]`
- `GitWorktreeManager.inspect(self, workspace_id: str) → WorkspaceRecord | None`
- `GitWorktreeManager.prune(self) → dict[str, int]`

</details>

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#codeanalyse-arbeitsbereiche-und-speicherung) |
