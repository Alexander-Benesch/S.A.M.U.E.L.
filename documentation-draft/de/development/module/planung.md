# Auftragsauswahl, Planung und Implementierung

<!-- Pfadanzeige -->
[Startseite](../../index.md) → [Integrieren und entwickeln](../index.md) → [Modulverzeichnis des Produktpakets](index.md) → **Auftragsauswahl, Planung und Implementierung**
<!-- /Pfadanzeige -->

Watch wählt geeignete Issues aus. Planung verbindet Anforderungen mit Akzeptanzkriterien. Die Implementierung bereitet Kontext auf, verarbeitet Modellantworten und schreibt Änderungen im Arbeitsbereich.

[Zur fachlichen Anleitung](../../overview/reference-worker.md) · [Gesamtes Modulverzeichnis](index.md)

## samuel/slices/context/__init__.py

Kennzeichnet den Paketnamensraum `samuel.slices.context`.

## samuel/slices/context/handler.py

Stellt auf Anforderung Kontextinformationen zum Projekt bereit.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `ContextHandler`
- `ContextHandler.__init__(self, bus: Bus, project_root: Path | None=None, skeleton_builders: list[ISkeletonBuilder] | None=None, hmac_key: str=…, config: IConfig | None=None) → None`
- `ContextHandler.handle(self, cmd: Command) → Any`
- `ContextHandler._is_excluded(self, path: Path) → bool`
- `ContextHandler._build_skeleton(self) → dict[str, Any]`
- `ContextHandler._get_slice(self, file: str, start: int, end: int) → dict[str, Any]`

</details>

## samuel/slices/context/tests/__init__.py

Kennzeichnet das Testpaket für context.

## samuel/slices/context/tests/test_handler.py

Regressionstests zu [handler.py](planung.md#samuelslicescontexthandlerpy). Konkrete Prüffälle: `test_build_skeleton_returns_files`, `test_build_skeleton_empty_directory`, `test_get_slice_returns_content`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/context/tests/test_handler.py`.

## samuel/slices/implementation/__init__.py

Kennzeichnet den Paketnamensraum `samuel.slices.implementation`.

## samuel/slices/implementation/context_builder.py

Wählt relevante Dateien, Symbole und Ausschnitte für den Implementierungsauftrag aus.

**Übergaben im Code**

- `_build_symbol_index` ruft `iter_project_files(project_root, extensions=builder.supported_extensions, max_size_kb=…, exclude_dirs=exclude_dirs)` in [project_files.py](kern.md#samuelcoreproject_filespy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `extract_keywords(*texts: str, limit: int=…) → list[str]`
- `extract_plan_files(text: str, project_root: Path) → list[str]`
- `_build_symbol_index(builders: list[ISkeletonBuilder], project_root: Path, *, exclude_dirs: set[str] | None=None, min_symbol_len: int=4) → dict[str, list[str]]`
- `_in_any_scope(path: str, scopes: set[str]) → bool`
- `expand_via_symbol_references(files: list[str], project_root: Path, *, builders: list[ISkeletonBuilder] | None=None, exclude_dirs: set[str] | None=None, max_added: int=…, allowed_scopes: set[str] | None=None, blocked_scopes: set[str] | None=None) → list[str]`
- `_symbols_in_text(text: str) → tuple[set[str], set[str]]`
- `filter_skeleton(builders: list[ISkeletonBuilder], project_root: Path, *, issue_text: str=…, plan_files: list[str] | None=None, exclude_dirs: set[str] | None=None, max_file_size_kb: int=20, max_entries: int=60) → list[tuple[str, SkeletonEntry]]`
- `grep_keywords(project_root: Path, keywords: list[str], *, extensions: set[str] | None=None, exclude_dirs: set[str] | None=None, max_hits_per_keyword: int=…, allowed_scopes: set[str] | None=None, blocked_scopes: set[str] | None=None) → dict[str, list[tuple[str, int, str]]]`
- `load_file_excerpt(project_root: Path, rel_path: str, *, start: int=0, end: int=0, max_lines: int=…) → str`
- `extract_file_skeleton(project_root: Path, rel: str, builders: list[ISkeletonBuilder] | None) → list[SkeletonEntry]`
- `resolve_slice_request(project_root: Path, rel: str, start: int, end: int, *, builders: list[ISkeletonBuilder] | None=None) → str | None`
- `render_skeleton_section(matches: list[tuple[str, SkeletonEntry]]) → str`
- `render_grep_section(hits: dict[str, list[tuple[str, int, str]]]) → str`
- `_merge_ranges(ranges: list[tuple[int, int]]) → list[tuple[int, int]]`
- `render_files_section(project_root: Path, files: list[str], *, max_lines: int=…, skeleton_matches: list[tuple[str, SkeletonEntry]] | None=None, grep_hits: dict[str, list[tuple[str, int, str]]] | None=None, file_skeletons: dict[str, list[SkeletonEntry]] | None=None) → str`
- `render_constraints_section(constraints: list[str]) → str`
- `_path_matches_module(pattern: str, file_path: str) → bool`
- `_resolve_module_info(files: list[str], modules: list[dict]) → list[dict]`
- `_resolve_expansion_scope(files: list[str], modules: list[dict], policy: dict) → dict[str, Any]`
- `render_module_context_section(module_info: list[dict]) → str`
- `_new_file_context(contract: AcceptanceContract | None, project_root: Path) → list[str]`
- `build_full_context(*, issue_number: int, issue_title: str, issue_body: str, plan_text: str, project_root: Path, contract: AcceptanceContract | None=None, skeleton_builders: list[ISkeletonBuilder] | None=None, architecture_constraints: list[str] | None=None, architecture_config_path: Path | None=None, exclude_dirs: set[str] | None=None, keyword_extensions: set[str] | None=None, used_methods: set[str] | None=None) → dict[str, str]`

</details>

## samuel/slices/implementation/context_validator.py

Prüft Vorhandensein und Umfang des vorbereiteten Kontexts vor dem Modellaufruf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `ContextValidation`
    - Deklarierte Felder: `ok: bool`, `issues: list[str]`, `warnings: list[str]`, `prompt_tokens_est: int`, `breakdown: dict[str, int]`.
- `validate_context(*, issue_title: str, issue_body: str, plan_text: str, context: dict[str, str], prompt: str) → ContextValidation`

</details>

## samuel/slices/implementation/events.py

Definiert die Ereignistypen und Nutzdaten für den Fachbereich `implementation`.

## samuel/slices/implementation/handler.py

Verarbeitet den Implementierungsauftrag und koordiniert Arbeitsbereich, Modellrunde und Kandidat.

**Übergaben im Code**

- `ImplementationHandler.handle` ruft `issue_scope(issue_number, cmd.correlation_id, …)` in [issue_context.py](kern.md#samuelcoreissue_contextpy) auf.
- `ImplementationHandler._authority_event_binding` ruft `authority_event_binding(…, authority_epoch=authority_epoch)` in [state.py](laufzeit.md#samuelcorestatepy) auf.
- `ImplementationHandler._block_planning_source` ruft `WorkflowBlocked(payload=…, correlation_id=correlation_id)` in [events.py](kern.md#samuelcoreeventspy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_build_implement_prompt(issue_number: int, issue_title: str, issue_body: str, plan_text: str, context: dict[str, str] | None=None) → str`
- Typ `ImplementationHandler`
- `ImplementationHandler.__init__(self, bus: Bus, scm: IVersionControl | None=None, llm: ILLMProvider | None=None, project_root: Path | None=None, checkpoint_store: dict[int, WorkflowCheckpoint] | None=None, skeleton_builders: list[ISkeletonBuilder] | None=None, architecture_constraints: list[str] | None=None, exclude_dirs: set[str] | None=None, keyword_extensions: set[str] | None=None, enforce_context_quality: bool=True, config: IConfig | None=None, prompt_risk_analyzer: IPromptRiskAnalyzer | None=None, authority_store: IAuthorityStateStore | None=None, workspace_manager: IWorkspaceManager | None=None, git_transport_auth: IGitTransportAuth | None=None, resume_policy_binding: dict[str, Any] | None=None, resume_owner_id: str | None=None, resume_lease_seconds: int=60) → None`
- Statische Methode `ImplementationHandler._authority_key(kind: str, *parts: str) → str`
- `ImplementationHandler._repository_identity(self) → str`
- `ImplementationHandler._authority_event_binding(self, authority_epoch: int | None) → dict[str, Any]`
- `ImplementationHandler._checkpoint_key(self, correlation_id: str, issue_number: int) → str`
- `ImplementationHandler._resume_binding(self, plan_text: str) → dict[str, Any]`
- `ImplementationHandler._planning_source(self, issue_number: int, cmd: ImplementCommand) → PlanningSourceSnapshot`
- `ImplementationHandler._block_planning_source(self, issue_number: int, correlation_id: str, reason: str) → dict[str, Any]`
- `ImplementationHandler._claim_resume_lease(self, workspace_id: str, *, takeover: bool) → AuthorityLeaseRecord`
- `ImplementationHandler._persist_finalization_checkpoint(self, *, issue_number: int, correlation_id: str, boundary: str, branch: str, base_ref: str, head_sha: str, workspace_id: str, evaluation_subject: dict[str, Any], payload: dict[str, Any]) → int | None`
- `ImplementationHandler._put_intent(self, *, operation: str, issue_number: int, correlation_id: str, subject_key: str, payload: dict[str, Any]) → tuple[str, int] | None`
- `ImplementationHandler._finish_intent(self, intent: tuple[str, int] | None, *, status: str, postcondition: dict[str, Any]) → int | None`
- `ImplementationHandler.handle(self, cmd: Command) → Any`
- `ImplementationHandler._append_self_mode_metrics(self, *, issue_number: int, duration_seconds: float, result: dict[str, Any]) → None`
- `ImplementationHandler._build_attribution_cfg(self, issue_number: int) → dict[str, Any] | None`
- `ImplementationHandler._handle_inner(self, cmd: ImplementCommand, issue_number: int) → Any`
- `ImplementationHandler._handle_in_project(self, cmd: ImplementCommand, issue_number: int, *, project: Path, branch_ready: bool, workspace_id: str) → Any`
- `ImplementationHandler._legacy_finalize_candidate(self, *, cmd: ImplementCommand, issue_number: int, project: Path, workspace_id: str, branch_name: str, expected_parent: str, expected_tree: str, commit_message: str, result: dict[str, Any]) → dict[str, Any]`
- `ImplementationHandler._resume_finalization(self, cmd: ImplementCommand, issue_number: int, *, project: Path, workspace_id: str) → dict[str, Any]`
- Statische Methode `ImplementationHandler._resume_git_state_reason(project: Path, payload: dict[str, Any]) → str`
- `ImplementationHandler._signing_required(self) → bool`
- `ImplementationHandler._signing_key(self) → str`
- `ImplementationHandler._finalize_candidate(self, *, cmd: ImplementCommand, issue_number: int, project: Path, workspace_id: str, branch_name: str, base_ref: str, expected_parent: str, expected_tree: str, commit_message: str, resume_binding: dict[str, Any], result: dict[str, Any], resumed: bool, persisted_payload: dict[str, Any] | None=None) → dict[str, Any]`
- `ImplementationHandler._has_confirmed_push(self, *, issue_number: int, correlation_id: str, branch: str, head: str) → bool`
- `ImplementationHandler._quarantine_resume(self, checkpoint: WorkflowCheckpointRecord | None, *, workspace_id: str, reason: str, result: dict[str, Any] | None=None, issue_number: int=0, correlation_id: str=…) → dict[str, Any]`
- `ImplementationHandler._block_git_finalization(self, issue_number: int, branch: str, reason: str, result: dict[str, Any], correlation_id: str) → dict[str, Any]`

</details>

## samuel/slices/implementation/llm_loop.py

Führt die Modellrunden für den ausgewählten Implementierungskontext aus.

**Übergaben im Code**

- `_load_file_excerpt_for_patch` ruft `resolve_patch_target(project_root, …, git_control_paths=git_control_paths)` in [patch_targets.py](planung.md#samuelslicesimplementationpatch_targetspy) auf.
- `_run_llm_loop` ruft `is_truncated_stop_reason(response.stop_reason)` in [types.py](vertraege.md#samuelcoretypespy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_apply_failure_diagnostic(message: str, target: str) → dict[str, str]`
- `_apply_failure_summary(*, round_num: int, patch_count: int, applied_patch_count: int, failures: list[dict[str, str]]) → dict[str, Any]`
- `_build_slice_prompt(base_prompt: str, served_blocks: list[str]) → str`
- `_load_file_excerpt_for_patch(project_root: Path, patch: dict[str, Any], *, git_control_paths: tuple[Path, ...]=…) → str`
- `_build_retry_prompt(base_prompt: str, round_num: int, failures_with_patches: list[tuple[str, dict[str, Any]]], project_root: Path, *, git_control_paths: tuple[Path, ...]=(), exclude_dirs: set[str] | None=None) → str`
- `_finalize_result(result: dict[str, Any], transaction: WorkspaceTransaction) → dict[str, Any]`
- `run_llm_loop(llm: ILLMProvider, prompt: str, project_root: Path, *, on_round: Any=None, on_token_limit: Any=None, llm_kwargs: dict[str, Any] | None=None, attribution: dict[str, Any] | None=None, slice_resolver: Any=None, exclude_dirs: set[str] | None=None, on_prompt: Any=None) → dict[str, Any]`
- `_run_llm_loop(llm: ILLMProvider, prompt: str, project_root: Path, *, on_round: Any=None, llm_kwargs: dict[str, Any] | None=None, attribution: dict[str, Any] | None=None, slice_resolver: Any=None, exclude_dirs: set[str] | None=None, on_prompt: Any=None, transaction: WorkspaceTransaction) → dict[str, Any]`

</details>

## samuel/slices/implementation/patch_parser.py

Liest strukturierte Änderungen aus der Modellantwort für die Weiterverarbeitung.

SEARCH/REPLACE braucht genau eine passende Stelle. Bei mehreren Treffern erhält der Worker die Fundstellen und kann den Suchkontext im bestehenden Korrekturversuch präzisieren.

**Zwei Arten von Modellantworten.** `parse_slice_requests(text)` liefert gewünschte Codeausschnitte als Tupel aus Datei, Start- und Endzeile. Wiederholte Anforderungen werden zusammengefasst. Für eine tatsächliche Bearbeitung lesen die Patchparser die Änderungen, anschließend wählt `get_applier(file_path)` die passende Bearbeitungsform für den Zielpfad. Vor einem Schreibzugriff ist die im [Nachbarmodul](#samuelslicesimplementationpatch_targetspy) beschriebene Pfadprüfung relevant.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `normalize_patch_text(text: str) → str`
- `search_offsets(source: str, search: str, limit: int) → list[int]`
- `parse_slice_requests(text: str) → list[tuple[str, int, int]]`
- `parse_patches_structured(data: Any) → list[dict[str, Any]]`
- `parse_patches(text: str) → list[dict[str, Any]]`
- Typ `LinePatchApplier` · Basistypen `IPatchApplier`
- `LinePatchApplier.apply(self, file: Path, patches: list[Any]) → Any`
- `LinePatchApplier._apply_one(self, file: Path, patch: dict) → tuple[bool, str]`
- `LinePatchApplier._candidate_content(self, file: Path, patch: dict[str, Any]) → tuple[str | None, str | None]`
- `LinePatchApplier.validate(self, file: Path, content: str) → bool`
- Typ `JSONPatchApplier` · Basistypen `IPatchApplier`
- `JSONPatchApplier.apply(self, file: Path, patches: list[Any]) → Any`
- `JSONPatchApplier.validate(self, file: Path, content: str) → bool`
- Typ `YAMLPatchApplier` · Basistypen `IPatchApplier`
- `YAMLPatchApplier.apply(self, file: Path, patches: list[Any]) → Any`
- `YAMLPatchApplier.validate(self, file: Path, content: str) → bool`
- `get_applier(file_path: Path) → IPatchApplier`

</details>

## samuel/slices/implementation/patch_targets.py

Prüft Zielpfade und Projektgrenzen vor der Patchanwendung.

**Eingabe und Rückgabe.** `raw_target` kommt aus der Modellantwort. `project_root` begrenzt den Arbeitsbereich, `git_control_paths` bezeichnet zusätzlich geschützte Git-Pfade. Bei Erfolg enthält das erste Element des Rückgabepaars den aufgelösten Pfad und die relative Form. Bei Ablehnung bleibt es leer und das zweite Element nennt den Grund. Die anschließende Prüfung des tatsächlich geänderten Umfangs erfolgt im PR-Prüfpfad.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `ResolvedPatchTarget`
    - Deklarierte Felder: `path: Path`, `relative: str`.
- `resolve_patch_target(project_root: Path, raw_target: Any, *, git_control_paths: Iterable[Path]=…) → tuple[ResolvedPatchTarget | None, str | None]`

</details>

## samuel/slices/implementation/tests/__init__.py

Kennzeichnet das Testpaket für implementation.

## samuel/slices/implementation/tests/conftest.py

Stellt gemeinsame Fixtures für die Tests der Implementierungsrunde bereit.

Die Fixtures werden beim Lauf des Verzeichnisses geladen: `.venv/bin/python -m pytest -q samuel/slices/implementation/tests`.

## samuel/slices/implementation/tests/test_attribution_loop.py

Regressionstests im Paket `samuel.slices.implementation`. Konkrete Prüffälle: `test_write_patch_gets_inline_marker`, `test_no_marker_when_attribution_disabled`, `test_no_marker_without_attribution_arg`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/implementation/tests/test_attribution_loop.py`.

## samuel/slices/implementation/tests/test_context_builder.py

Regressionstests zu [context_builder.py](planung.md#samuelslicesimplementationcontext_builderpy). Konkrete Prüffälle: `test_filters_stop_words`, `test_orders_by_frequency`, `test_ignores_short_tokens`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/implementation/tests/test_context_builder.py`.

## samuel/slices/implementation/tests/test_context_validator.py

Regressionstests zu [context_validator.py](planung.md#samuelslicesimplementationcontext_validatorpy). Konkrete Prüffälle: `test_empty_issue_title_fails`, `test_too_short_body_fails`, `test_no_code_context_fails`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/implementation/tests/test_context_validator.py`.

## samuel/slices/implementation/tests/test_handler.py

Regressionstests zu [handler.py](planung.md#samuelslicesimplementationhandlerpy). Konkrete Prüffälle: `test_no_progress_publishes_concrete_redacted_apply_diagnostic`, `test_authority_intent_failure_blocks_before_commit_effect`, `test_authority_intents_are_written_before_commit_and_push_effects`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/implementation/tests/test_handler.py`.

## samuel/slices/implementation/tests/test_integration.py

Regressionstests im Paket `samuel.slices.implementation`. Konkrete Prüffälle: `test_implement_command_to_code_generated`, `test_correlation_id_consistent`, `test_token_limit_rollback`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/implementation/tests/test_integration.py`.

## samuel/slices/implementation/tests/test_patch_parser.py

Regressionstests zu [patch_parser.py](planung.md#samuelslicesimplementationpatch_parserpy). Konkrete Prüffälle: `test_other_applier_failures_do_not_mutate`, `test_structured_search_replace`, `test_structured_replace_lines_and_write`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/implementation/tests/test_patch_parser.py`.

## samuel/slices/implementation/tests/test_patch_targets.py

Regressionstests zu [patch_targets.py](planung.md#samuelslicesimplementationpatch_targetspy). Konkrete Prüffälle: `test_loop_validates_every_target_before_first_write`, `test_unsafe_later_round_rolls_back_previous_progress`, `test_loop_allows_nested_non_python_file`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/implementation/tests/test_patch_targets.py`.

## samuel/slices/implementation/tests/test_retry_with_code.py

Regressionstests im Paket `samuel.slices.implementation`. Konkrete Prüffälle: `test_replace_lines_loads_context`, `test_search_anchors_to_hit`, `test_missing_file_returns_note`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/implementation/tests/test_retry_with_code.py`.

## samuel/slices/implementation/tests/test_slice_loop.py

Regressionstests im Paket `samuel.slices.implementation`. Konkrete Prüffälle: `test_slice_request_served_then_patch_applies`, `test_prompt_observer_runs_before_every_llm_round`, `test_no_resolver_means_no_slice_loop`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/implementation/tests/test_slice_loop.py`.

## samuel/slices/implementation/tests/test_structured_loop.py

Regressionstests im Paket `samuel.slices.implementation`. Konkrete Prüffälle: `test_loop_applies_structured_write_patch`, `test_loop_falls_back_to_text_when_no_structured`, `test_structured_invalid_python_write_is_rejected_without_mutation`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/implementation/tests/test_structured_loop.py`.

## samuel/slices/implementation/tests/test_workspace_transaction.py

Regressionstests zu [workspace_transaction.py](planung.md#samuelslicesimplementationworkspace_transactionpy). Konkrete Prüffälle: `test_rollback_restores_existing_content_and_mode`, `test_repeated_capture_keeps_first_touch_baseline`, `test_rollback_removes_new_file_and_directories`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/implementation/tests/test_workspace_transaction.py`.

## samuel/slices/implementation/workspace_transaction.py

Sichert den Arbeitsbereich für die Bearbeitungsrunde und stellt ihn bei einem Fehlschlag wieder her.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `WorkspaceRollbackError` · Basistypen `RuntimeError`
- `WorkspaceRollbackError.__init__(self, *, trigger_reason: str, rollback: dict[str, str | int]) → None`
- Typ `_FileSnapshot`
    - Deklarierte Felder: `path: Path`, `existed: bool`, `content: bytes | None`, `mode: int | None`, `missing_directories: tuple[Path, ...]`.
- Typ `WorkspaceTransaction`
- `WorkspaceTransaction.__init__(self) → None`
- `WorkspaceTransaction.capture(self, path: Path) → None`
- `WorkspaceTransaction.release_if_unchanged(self, path: Path) → bool`
- `WorkspaceTransaction.commit(self) → None`
- `WorkspaceTransaction.rollback(self) → dict[str, str | int]`

</details>

## samuel/slices/planning/__init__.py

Kennzeichnet den Paketnamensraum `samuel.slices.planning`.

## samuel/slices/planning/clarification.py

Verknüpft Rückfragen und bestätigte Antworten mit der Planungsgrundlage.

**Übergaben im Code**

- `ClarificationCoordinator.process` ruft `assess_issue_readiness(issue)` in [acceptance.py](vertraege.md#samuelcoreacceptancepy) auf.
- `ClarificationCoordinator._basis` ruft `ClarificationBasis(schema_version=…, series_key=record.series_key, source_digest=record.source_digest, rounds=record.rounds)` in [acceptance.py](vertraege.md#samuelcoreacceptancepy) auf.
- `ClarificationCoordinator._publish_requested` ruft `ClarificationRequested(payload=…, correlation_id=correlation_id)` in [events.py](kern.md#samuelcoreeventspy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_series_key(repository: str, issue_number: int, source_digest: str, admission_key: str) → str`
- `_parse_time(value: str) → datetime | None`
- Typ `ClarificationCoordinator`
- `ClarificationCoordinator.__init__(self, *, bus: Any, scm: IVersionControl, store: IAuthorityStateStore, wait_seconds: int | None, now: Callable[[], datetime] | None=None) → None`
- `ClarificationCoordinator._publish_terminal(self, issue_number: int, correlation_id: str, reason: str, *, series_key: str=…) → None`
- `ClarificationCoordinator._write(self, record: PlanningClarificationRecord, *, expected_version: int | None) → PlanningClarificationRecord`
- `ClarificationCoordinator._publish_requested(self, record: PlanningClarificationRecord, *, comment_id: int, question_count: int, correlation_id: str) → None`
- `ClarificationCoordinator._finish_record(self, record: PlanningClarificationRecord, *, status: ClarificationStatus=…) → PlanningClarificationRecord`
- `ClarificationCoordinator._question_round(self, record: PlanningClarificationRecord, questions: tuple[str, ...], *, correlation_id: str) → PlanningClarificationRecord`
- `ClarificationCoordinator._ensure_question_comment(self, record: PlanningClarificationRecord, comments: list[Comment], *, correlation_id: str) → PlanningClarificationRecord`
- `ClarificationCoordinator._basis(self, record: PlanningClarificationRecord) → ClarificationBasis`
- `ClarificationCoordinator.mark_planned(self, series_key: str) → None`
- `ClarificationCoordinator.process(self, *, issue: Issue, source_snapshot: PlanningSourceSnapshot, admission_key: str, correlation_id: str) → tuple[bool, ClarificationBasis | None]`

</details>

## samuel/slices/planning/events.py

Definiert die Ereignistypen und Nutzdaten für den Fachbereich `planning`.

## samuel/slices/planning/handler.py

Erstellt und prüft den Plan für das Issue und verarbeitet die Freigabe seiner konkreten Fassung.

Für einen Auftrag ohne Dateipfade ermittelt der Planer Fundstellen im gebundenen Projekt. Er erhält die zum Runner passenden Testnamen, bei pytest auch die Testklasse. Der Korrekturversuch bekommt den abgelehnten Ausdruck. Ein gültiger Ersatzplan benötigt die vorgesehene Freigabe.

**Übergaben im Code**

- `PlanningHandler.handle` ruft `issue_scope(issue_number, cmd.correlation_id)` in [issue_context.py](kern.md#samuelcoreissue_contextpy) auf.
- `validate_plan` ruft `parse_acceptance_scope(plan_text)` in [acceptance.py](vertraege.md#samuelcoreacceptancepy) auf.
- `PlanningHandler._block_provider_error` ruft `LLMUnavailable(payload=payload, correlation_id=correlation_id)` in [events.py](kern.md#samuelcoreeventspy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_extract_plan_keywords(text: str, limit: int=20) → list[str]`
- `_issue_literals(body: str) → list[str]`
- `_paired_locations(source_path: str, source: str, target_path: str, target: str, terms: set[str]) → tuple[str, str] | None`
- `_filter_relevant_files_for_plan(project_root: Path, keywords: list[str], extensions: frozenset[str], exclude_dirs: list[str] | None, limit: int=_PLAN_MAX_RELEVANT_FILES, *, literals: tuple[str, ...]=(), occurrences: dict[str, set[str]] | None=None, evidence: dict[str, str] | None=None) → list[str]`
- `_collect_plan_skeleton(skeleton_builders: list[ISkeletonBuilder], project_root: Path, *, exclude_dirs: list[str] | None=None, max_file_size_kb: int=_PLAN_MAX_SKELETON_FILE_SIZE_KB, methods: dict[str, str] | None=None) → dict[str, list[SkeletonEntry]]`
- `_plan_test_symbols(entries: list[SkeletonEntry]) → list[str]`
- `_render_plan_skeleton(skeleton: dict[str, list[SkeletonEntry]], keywords: list[str]) → str`
- `_serialize_plan_skeleton(skeleton: dict[str, list[SkeletonEntry]]) → dict[str, list[dict[str, Any]]] | None`
- `_render_plan_files(project_root: Path, files: list[str], keywords: tuple[str, ...]=()) → str`
- `_render_plan_grep(project_root: Path, keywords: list[str], extensions: frozenset[str], exclude_dirs: list[str] | None, limit_per_kw: int=3) → str`
- `_render_plan_constraints(constraints: list[str]) → str`
- `_test_selector_prompt_guidance(project_root: Path | None, policy: VerifierRunnerPolicy) → str`
- `_build_plan_prompt(issue: Issue, context_sections: dict[str, str] | None=None, *, test_selector_guidance: str | None=None, replan_feedback: str | None=None) → str`
- `_build_retry_prompt(original_prompt: str, failures: list[str], warnings: list[str], pre_check_hints: list[str] | None=None) → str`
- `_plan_file_references(plan_text: str, pattern: str) → list[str]`
- `validate_plan(plan_text: str, project_root: Path | None=None, issue_body: str=…) → dict[str, Any]`
- `validate_plan_against_skeleton(plan_text: str, skeleton: dict[str, Any] | None=None, project_root: Path | None=None) → dict[str, Any]`
- `_compute_plan_complexity(plan_text: str, thresholds: dict[str, int] | None=None) → dict[str, Any]`
- `_normalize_scope_heading(heading: str) → str`
- `_strip_out_of_scope_sections(body: str) → str`
- `_extract_issue_anchors(body: str) → list[tuple[str, str]]`
- `_path_distinctive_tokens(path: str) → set[str]`
- `_issue_paths(body: str, targets: set[str]) → set[str]`
- `_excluded_goal(line: str) → bool`
- `_goal_sentences(text: str) → list[str]`
- `_limited_paths(text: str, paths: set[str]) → set[str]`
- `_assignment_paths(text: str, targets: set[str]) → tuple[set[str], set[str]]`
- `_target_evidence(plan: str, root: Path | None, evidence: dict[str, str], exclude: list[str] | None) → dict[str, str]`
- `detect_scope_creep(plan_text: str, issue_body: str, *, grounded_files: frozenset[str]=frozenset()) → list[str]`
- `_check_issue_coverage(issue_body: str, plan_text: str) → tuple[int, list[str]]`
- `_issue_lines(issue_body: str) → Iterator[tuple[str, bool]]`
- `_issue_test_selectors(issue_body: str) → set[str]`
- `_required_issue_execution(issue_body: str) → list[tuple[str, str]]`
- `_manual_requires_pr_ci(check: str) → bool`
- `_acceptance_semantic_failures(issue_body: str, plan_text: str) → list[str]`
- `_scope_may_allow_base_file(scope: AcceptanceScope, path: str, architecture_policy: dict[str, Any] | None) → bool`
- `_unachievable_grep_failures(plan_text: str, project_root: Path | None) → list[str]`
- `_unachievable_grep_not_failures(plan_text: str, project_root: Path | None, architecture_policy: dict[str, Any] | None) → list[str]`
- `_run_plan_pre_check(bus: Bus, plan_text: str, issue_number: int, correlation_id: str, skeleton: dict[str, Any] | None, project_root: Path | None, issue_body: str, retry_attempt: int=0, complexity_thresholds: dict[str, int] | None=None, architecture_policy: dict[str, Any] | None=None) → dict[str, Any]`
- `_plan_retry_failures(result: dict[str, Any], pre_check: dict[str, Any]) → list[str]`
- `_plan_retry_score_evidence(pre_check: dict[str, Any]) → dict[str, Any]`
- `_select_plan_retry(*, initial_result: dict[str, Any], initial_pre_check: dict[str, Any], initial_contract: AcceptanceContract, retry_result: dict[str, Any], retry_pre_check: dict[str, Any], retry_contract: AcceptanceContract | None) → tuple[bool, str]`
- Typ `PlanningHandler`
- `PlanningHandler.__init__(self, bus: Bus, scm: IVersionControl | None=None, llm: ILLMProvider | None=None, project_root: Path | None=None, skeleton_builders: list[ISkeletonBuilder] | None=None, architecture_constraints: list[str] | None=None, keyword_extensions: set[str] | None=None, exclude_dirs: set[str] | None=None, complexity_thresholds: dict[str, int] | None=None, max_skeleton_file_size_kb: int=_PLAN_MAX_SKELETON_FILE_SIZE_KB, prompt_risk_analyzer: IPromptRiskAnalyzer | None=None, plan_approval_required: bool | None=True, workspace_manager: IWorkspaceManager | None=None, base_ref: str='main', test_runner_policy: VerifierRunnerPolicy | None=None, authority_store: IAuthorityStateStore | None=None, workflow_budget_policy: dict[str, Any] | None=None, workflow_policy_digest: str='', clarification_wait_seconds: int | None=None, architecture_policy: dict[str, Any] | None=None) → None`
- `PlanningHandler._inspect_prompt_risk(self, issue_number: int, source: str, text: str, correlation_id: str) → None`
- `PlanningHandler.handle(self, cmd: Command) → Any`
- `PlanningHandler._reject_replan_request(self, cmd: Command, issue_number: int, reason: str, **evidence: Any) → dict[str, Any]`
- `PlanningHandler._handle_replan(self, cmd: ReplanIssueCommand, issue_number: int) → Any`
- `PlanningHandler._post_blocked_comment(self, issue_number: int, reason: str, failures: list[str] | None=None, score: float | None=None, operator_detail: str='') → None`
- `PlanningHandler._block_missing_prerequisite(self, issue_number: int, response: LLMResponse, correlation_id: str) → bool`
- `PlanningHandler._block_truncated_response(self, issue_number: int, response: LLMResponse, correlation_id: str, task: str) → None`
- `PlanningHandler._block_provider_error(self, issue_number: int, error: ProviderUnavailable, correlation_id: str, task: str) → None`
- `PlanningHandler._post_plan_candidate(self, issue_number: int, plan_text: str, result: dict[str, Any], correlation_id: str, acceptance_contract: AcceptanceContract, *, awaiting_approval: bool, policy_approved: bool=False) → Comment | None`
- `PlanningHandler._post_rejected_plan_candidate(self, issue_number: int, plan_text: str, reason: str, *, failures: list[str] | None=None, score: float | None=None) → None`
- `PlanningHandler._parse_contract_or_block(self, issue_number: int, plan_text: str, result: dict[str, Any], correlation_id: str, source_snapshot: PlanningSourceSnapshot | None) → AcceptanceContract | None`
- Statische Methode `PlanningHandler._parse_contract_candidate(plan_text: str, source_snapshot: PlanningSourceSnapshot | None) → AcceptanceContract`
- `PlanningHandler._request_plan_retry(self, *, issue_number: int, correlation_id: str, original_prompt: str, score: float, failures: list[str], warnings: list[str], overall_pass: bool, pre_check_hints: list[str] | None=None, event_failures: list[str] | None=None) → LLMResponse | None`
- `PlanningHandler._handle_inner(self, cmd: PlanIssueCommand, issue_number: int, *, replan_authorized: bool=False) → Any`
- `PlanningHandler._handle_budgeted(self, cmd: PlanIssueCommand, issue_number: int, *, issue: Issue, project_root: Path | None, source_snapshot: PlanningSourceSnapshot | None, replan_feedback: str | None=None) → Any`
- `PlanningHandler._handle_bound(self, cmd: PlanIssueCommand, issue_number: int, *, issue: Issue, project_root: Path | None, source_snapshot: PlanningSourceSnapshot | None, replan_feedback: str | None=None) → Any`
- `_build_metadata_block(issue_number: int, score: float | None=None, checks_passed: int | None=None, checks_total: int | None=None) → str`
- `_classify_block_reason(reason: str, failures: list[str]) → str`
- `_blocked_files(failures: list[str]) → list[str]`
- `_build_blocked_comment(issue_number: int, reason: str, failures: list[str] | None=None, score: float | None=None) → str`

</details>

## samuel/slices/planning/http_evidence.py

Prüft, was der im Plan ausgewählte HTTP-Test tatsächlich belegt. Fragt der Test ausschließlich Status oder JSON ab und verspricht der Plan eine sichtbare Darstellung, erhält der Planer den Widerspruch zur Korrektur. Ein gesonderter Auftrag zur Sichtprüfung bleibt möglich.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_asserts_only_http_result(function: ast.FunctionDef | ast.AsyncFunctionDef) → bool`
- `_source_target(selector: str, root: Path) → tuple[str, list[str]] | None`
- `http_test_claim_failures(criteria: list[AcceptanceCriterion], project_root: Path | None, planned_test_files: set[str]) → list[str]`

</details>

## samuel/slices/planning/stylesheets.py

Ordnet sichtbare Texte im Template ihren HTML-Elementen und den lokal eingebundenen Stylesheets zu. Bei einem Wortlaut über mehrere Kind-Elemente erhält der Planer die gemeinsame Fundstelle mit HTML-Zeile und passenden Stilregeln.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `_Element`
    - Deklarierte Felder: `tag: str`, `selectors: list[str]`, `line: int`, `text: str`.
- Typ `_TemplateStyles` · Basistypen `HTMLParser`
- `_TemplateStyles.__init__(self, phrases: set[str]) → None`
- `_TemplateStyles.handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) → None`
- `_TemplateStyles.handle_data(self, data: str) → None`
- `_TemplateStyles.handle_endtag(self, tag: str) → None`
- `_local_link(template: str, href: str) → str`
- `linked_element(template: str, markup: str, path: str, css: str, terms: set[str]) → tuple[int, int] | None`
- `linked_stylesheets(root: Path, unique_hits: dict[str, str], exclude_dirs: list[str] | None, max_size_kb: int, *, phrases: tuple[str, ...]=(), background: bool=False, text_locations: list[str] | None=None) → tuple[list[str], dict[str, list[str]]]`

</details>

## samuel/slices/planning/tests/__init__.py

Kennzeichnet das Testpaket für planning.

## samuel/slices/planning/tests/test_handler.py

Regressionstests zu [handler.py](planung.md#samuelslicesplanninghandlerpy). Konkrete Prüffälle: `test_document_only_scope_cannot_add_unsearchable_grep_marker`, `test_document_grep_uses_existing_retry_without_publishing_impossible_plan`, `test_pre_check_blocks_when_issue_path_not_in_acs`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/planning/tests/test_handler.py`.

## samuel/slices/planning/tests/test_integration.py

Regressionstests im Paket `samuel.slices.planning`. Konkrete Prüffälle: `test_full_plan_flow`, `test_posted_plan_with_terminal_separator_preserves_contract_hash`, `test_correlation_id_flows_through_all_events`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/planning/tests/test_integration.py`.

## samuel/slices/planning/tests/test_quality.py

Regressionstests im Paket `samuel.slices.planning`. Konkrete Prüffälle: `test_score_below_50_is_blocked`, `test_score_50_to_79_triggers_retry`, `test_score_80_plus_is_valid`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/planning/tests/test_quality.py`.

## samuel/slices/watch/__init__.py

Kennzeichnet den Paketnamensraum `samuel.slices.watch`.

## samuel/slices/watch/activity.py

Liest SCM-Aktivitäten für die Beobachtung von Aufträgen.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `SCMActivityPoller`
- `SCMActivityPoller.__init__(self, bus: Bus, scm: IVersionControl, state_path: Path, *, initial_days: int=7, overlap_seconds: int=60, interval_seconds: int=60, limit: int=250, now_fn: Callable[[], datetime] | None=None) → None`
- `SCMActivityPoller.poll(self, correlation_id: str=…) → dict[str, Any]`
- `SCMActivityPoller._legacy_activity_keys(self, since: datetime) → set[str]`
- `SCMActivityPoller._load_state(self) → dict[str, Any]`
- `SCMActivityPoller._save_state(self, state: dict[str, Any]) → bool`
- Statische Methode `SCMActivityPoller._parse_timestamp(value: Any) → datetime | None`
- Statische Methode `SCMActivityPoller._normalize(value: datetime) → datetime`
- Statische Methode `SCMActivityPoller._format_timestamp(value: datetime) → str`

</details>

## samuel/slices/watch/events.py

Definiert die Ereignistypen und Nutzdaten für den Fachbereich `watch`.

## samuel/slices/watch/handler.py

Wählt geeignete Issues zur seriellen Bearbeitung aus und beachtet die konfigurierten Risikogrenzen.

**Übergaben im Code**

- `WatchHandler.handle` ruft `ResumePendingCommand(payload=…, correlation_id=correlation_id)` in [commands.py](kern.md#samuelcorecommandspy) auf.
- `WatchHandler._finish_dispatch` ruft `reduce_workflow_outcome(facts)` in [workflow_outcome.py](laufzeit.md#samuelcoreworkflow_outcomepy) auf.
- `WatchHandler._poll_scm_activity` ruft `SCMActivityPoller(self._bus, scm, …, initial_days=…, overlap_seconds=…, interval_seconds=…, limit=…)` in [activity.py](planung.md#samuelsliceswatchactivitypy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_status_labels(issue: Issue) → list[str]`
- `_issue_risk(issue: Issue) → tuple[int, str]`
- Typ `WatchHandler`
- `WatchHandler.__init__(self, bus: Bus, scm: IVersionControl | None=None, config: IConfig | None=None, max_parallel: int=1, max_risk: int=3, workflow_name: str=…, authority_store: IAuthorityStateStore | None=None) → None`
- `WatchHandler.handle(self, cmd: Command) → Any`
- `WatchHandler._on_issue_comment(self, event: Any) → None`
- `WatchHandler._reevaluate_manual_pending(self, *, only_issue: int | None=None) → list[dict[str, Any]]`
- `WatchHandler._begin_dispatch(self, correlation_id: str, issue_number: int) → tuple[str, int]`
- `WatchHandler._discard_dispatch(self, correlation_id: str, issue_number: int) → None`
- `WatchHandler._record_dispatch_event(self, event: Any) → None`
- `WatchHandler._finish_dispatch(self, key: tuple[str, int], *, phase: str) → dict[str, Any]`
- `WatchHandler._poll_scm_activity(self, correlation_id: str) → dict[str, Any]`
- `WatchHandler._try_acquire(self, issue_number: int) → bool`
- `WatchHandler._release(self, issue_number: int) → None`
- `WatchHandler._check_label_consistency(self) → int`

</details>

## samuel/slices/watch/service.py

Der Dienst merkt sich die im Dashboard gewählte Automatik. Er verwendet dieselbe Scan-Funktion und dieselbe Sperre wie der Konsolenbefehl. Beim Ausschalten beendet er die laufende Bearbeitung.
- `watch_lock(bus: Bus) → AbstractContextManager[None]`
- `scan_once(bus: Bus, *, managed: bool=False) → bool`
- `DashboardWatch.__init__(self, bus: Bus)`
- `DashboardWatch.accepting(self) → bool`
- `DashboardWatch.status(self) → dict[str, object]`
- `DashboardWatch.configure(self, enabled: bool) → None`
- `DashboardWatch.close(self) → None`
- `DashboardWatch._serve(self) → None`



## samuel/slices/watch/tests/__init__.py

Kennzeichnet das Testpaket für watch.

## samuel/slices/watch/tests/test_activity.py

Regressionstests zu [activity.py](planung.md#samuelsliceswatchactivitypy). Konkrete Prüffälle: `test_initial_sync_uses_bounded_window_and_persists_cursor`, `test_cursor_overlap_and_interval_skip`, `test_poll_failure_does_not_advance_cursor`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/watch/tests/test_activity.py`.

## samuel/slices/watch/tests/test_handler.py

Regressionstests zu [handler.py](planung.md#samuelsliceswatchhandlerpy). Konkrete Prüffälle: `test_dispatches_ready_issues_to_planning`, `test_dispatches_approved_issues_to_implementation`, `test_approved_label_without_authority_store_blocks`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/watch/tests/test_handler.py`.

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#auftragsauswahl-planung-und-implementierung) |
