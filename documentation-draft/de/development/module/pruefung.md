# Prüflauf, Review und Heilung

<!-- Pfadanzeige -->
[Startseite](../../index.md) → [Integrieren und entwickeln](../index.md) → [Modulverzeichnis des Produktpakets](index.md) → **Prüflauf, Review und Heilung**
<!-- /Pfadanzeige -->

Die PR-Prüfung erhält den Kandidaten und das Profil. Gate-Ergebnisse fließen in die Entscheidung ein. Eine Reparatur benötigt ein geeignetes fehlgeschlagenes Kriterium.

[Zur fachlichen Anleitung](../../assurance/gates.md) · [Gesamtes Modulverzeichnis](index.md)

## samuel/slices/ac_verification/__init__.py

Kennzeichnet den Paketnamensraum `samuel.slices.ac_verification`.

## samuel/slices/ac_verification/handler.py

Verifiziert Akzeptanzkriterien und erzeugt kriteriumsbezogene Ergebnisse.

**Übergaben im Code**

- `ACVerificationHandler.handle` ruft `check_test_readiness(arg, self._root, self._test_runner_policy)` in [test_runner.py](laufzeit.md#samuelcoretest_runnerpy) auf.
- `ACVerificationHandler._handle_bound` ruft `parse_acceptance_contract(plan_text)` in [acceptance.py](vertraege.md#samuelcoreacceptancepy) auf.
- `_check_grep` ruft `iter_project_files(project_root, extensions=extensions)` in [project_files.py](kern.md#samuelcoreproject_filespy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `register_ac_handler(tag: str, handler: ACHandler) → None`
- `_sanitize_path(arg: str, project_root: Path) → Path | None`
- `_check_diff(arg: str, project_root: Path | None) → dict[str, Any]`
- `_check_exists(arg: str, project_root: Path | None) → dict[str, Any]`
- `_check_import(arg: str, project_root: Path | None) → dict[str, Any]`
- `_check_import_at_candidate(arg: str, project_root: Path | None) → dict[str, Any]`
- `_check_grep(arg: str, project_root: Path | None) → dict[str, Any]`
- `_check_grep_not(arg: str, project_root: Path | None) → dict[str, Any]`
- `_check_manual(arg: str, project_root: Path | None) → dict[str, Any]`
- `_check_test(arg: str, project_root: Path | None, policy: VerifierRunnerPolicy=…) → dict[str, Any]`
- `probe_local_execution() → bool`
- `_automatic_evidence(tag: str, arg: str, result: dict[str, Any]) → dict[str, Any] | None`
- `_extract_arg(tag: str, rest_raw: str) → str`
- Typ `ACVerificationHandler`
- `ACVerificationHandler.__init__(self, bus: Bus, project_root: Path | None=None, eval_config: EvalSchema | None=None, workspace_manager: IWorkspaceManager | None=None) → None`
- `ACVerificationHandler._candidate_root(self, head_sha: str, correlation_id: str=…) → Iterator[tuple[Path | None, str]]`
- Statische Methode `ACVerificationHandler._manual_result(criterion_id: str, tag: str, arg: str, receipt: Any, contract_hash: str, head_sha: str) → dict[str, Any]`
- `ACVerificationHandler._handle_bound(self, cmd: VerifyACCommand, plan_text: str) → dict[str, Any]`
- `ACVerificationHandler.handle(self, cmd: Command) → Any`

</details>

## samuel/slices/ac_verification/tests/__init__.py

Kennzeichnet das Testpaket für ac_verification.

## samuel/slices/ac_verification/tests/test_handler.py

Regressionstests zu [handler.py](pruefung.md#samuelslicesac_verificationhandlerpy). Konkrete Prüffälle: `test_candidate_import_receives_no_parent_credentials`, `test_pytest_pass_via_marker`, `test_test_output_excerpt_is_bounded_and_secret_redacted`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/ac_verification/tests/test_handler.py`.

## samuel/slices/architecture/__init__.py

Kennzeichnet den Paketnamensraum `samuel.slices.architecture`.

## samuel/slices/architecture/handler.py

Prüft Architekturvorgaben an der übergebenen Projektstruktur.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `ArchitectureHandler`
- `ArchitectureHandler.__init__(self, bus: Bus, project_root: Path | None=None, config_path: Path | None=None) → None`
- `ArchitectureHandler._load_arch(self) → dict[str, Any]`
- `ArchitectureHandler.get_constraints(self) → list[str]`
- `ArchitectureHandler.get_constraints_for_files(self, files: list[str]) → dict[str, Any]`
- `ArchitectureHandler.get_expansion_scope(self, files: list[str]) → dict[str, Any]`
- Statische Methode `ArchitectureHandler._path_matches(pattern: str, file_path: str) → bool`
- `ArchitectureHandler._matches_any(self, pattern: str, files: list[str]) → bool`
- `ArchitectureHandler.validate_architecture(self) → dict[str, Any]`
- `ArchitectureHandler._check_cross_slice_imports(self) → list[str]`
- `ArchitectureHandler._check_test_location(self) → list[str]`

</details>

## samuel/slices/architecture/tests/__init__.py

Kennzeichnet das Testpaket für architecture.

## samuel/slices/architecture/tests/test_handler.py

Regressionstests zu [handler.py](pruefung.md#samuelslicesarchitecturehandlerpy). Konkrete Prüffälle: `test_clean_architecture_is_valid`, `test_cross_slice_import_detected`, `test_same_slice_import_not_flagged`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/architecture/tests/test_handler.py`.

## samuel/slices/coverage_gate/__init__.py

Kennzeichnet den Paketnamensraum `samuel.slices.coverage_gate`.

## samuel/slices/coverage_gate/gate.py

Prüft den Dateibezug geänderter Dateien in einem vorhandenen Coverage-Bericht.

**Übergaben im Code**

- `CoverageDiffGate.run` ruft `GateResult(gate=self.name, passed=…, reason=…)` in [types.py](vertraege.md#samuelcoretypespy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `parse_coverage_xml(content: str) → dict[str, bool]`
- `_is_test_file(path: str) → bool`
- `_has_coverage(path: str, covered: dict[str, bool]) → bool`
- Typ `CoverageDiffGate` · Basistypen `IExternalGate`
- `CoverageDiffGate.__init__(self, coverage_path: str | Path=…)`
- `CoverageDiffGate.run(self, context: GateContext) → GateResult`

</details>

## samuel/slices/coverage_gate/tests/__init__.py

Kennzeichnet das Testpaket für coverage_gate.

## samuel/slices/coverage_gate/tests/test_gate.py

Regressionstests zu [gate.py](pruefung.md#samuelslicescoverage_gategatepy). Konkrete Prüffälle: `test_hit_and_miss`, `test_invalid_xml`, `test_noop_without_coverage_file`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/coverage_gate/tests/test_gate.py`.

## samuel/slices/healing/__init__.py

Kennzeichnet den Paketnamensraum `samuel.slices.healing`.

## samuel/slices/healing/bound.py

Koordiniert den begrenzten Reparaturversuch mit Bezug auf Kriterium und Kandidat.

**Übergaben im Code**

- `BoundHealingCoordinator.on_gate_evaluation` ruft `validate_completed_observation(payload)` in [evaluation_observation.py](vertraege.md#samuelcoreevaluation_observationpy) auf.
- `BoundHealingCoordinator._block` ruft `authority_event_binding(…, authority_epoch=authority_epoch)` in [state.py](laufzeit.md#samuelcorestatepy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `BoundHealingClassification`
    - Deklarierte Felder: `classification: Classification`, `reason: str`, `failed_criteria: tuple[dict[str, Any], ...]`.
- `BoundHealingClassification.as_dict(self) → dict[str, Any]`
- `classify_bound_healing(payload: dict[str, Any]) → BoundHealingClassification`
- `_has_actionable_automatic_evidence(result: dict[str, Any]) → bool`
- `_mutation_authority_reason(payload: dict[str, Any], correlation_id: str) → str | None`
- Typ `BoundHealingCoordinator`
- `BoundHealingCoordinator.__init__(self, bus: Bus, *, llm: ILLMProvider | None, config: IConfig | None, authority_store: IAuthorityStateStore | None=None, prompt_risk_analyzer: IPromptRiskAnalyzer | None=None) → None`
- `BoundHealingCoordinator.register(self) → None`
- `BoundHealingCoordinator.on_gate_evaluation(self, event: Event) → dict[str, Any]`
- `BoundHealingCoordinator._finish_and_block(self, issue: int, observation_key: str, outcome: str, correlation_id: str, *, total_tokens: int=0) → dict[str, Any]`
- `BoundHealingCoordinator._block(self, issue: int, observation_key: str, reason: str, correlation_id: str, authority_epoch: int | None=None, *, attempts_used: int=0, total_tokens: int=0) → dict[str, Any]`
- `_build_bound_heal_prompt(criterion: dict[str, Any]) → str`
- `_healing_hint(criterion: dict[str, Any], suggestion: str) → str`

</details>

## samuel/slices/healing/events.py

Definiert die Ereignistypen und Nutzdaten für den Fachbereich `healing`.

## samuel/slices/healing/handler.py

Bearbeitet Reparaturaufträge und meldet das Ergebnis an den Workflow.

**Übergaben im Code**

- `HealingHandler.handle` ruft `HealingAttemptStarted(payload=…, correlation_id=correlation_id)` in [events.py](kern.md#samuelcoreeventspy) auf.
- `HealingHandler._publish_aborted` ruft `HealingAborted(payload=…, correlation_id=correlation_id)` in [events.py](kern.md#samuelcoreeventspy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `HealingHandler`
- `HealingHandler.__init__(self, bus: Bus, llm: ILLMProvider | None=None, config: IConfig | None=None, prompt_risk_analyzer: IPromptRiskAnalyzer | None=None) → None`
- Eigenschaft `HealingHandler._enabled → bool`
- Eigenschaft `HealingHandler._max_attempts → int`
- Eigenschaft `HealingHandler._max_tokens → int`
- Eigenschaft `HealingHandler._max_iterations_per_issue → int`
- `HealingHandler._publish_aborted(self, issue_number: int, reason: str, attempts_used: int, total_tokens: int, correlation_id: str) → None`
- `HealingHandler.handle(self, cmd: Command) → Any`
- `_build_heal_prompt(failure_type: str, context: dict, attempt: int) → str`

</details>

## samuel/slices/healing/tests/__init__.py

Kennzeichnet das Testpaket für healing.

## samuel/slices/healing/tests/test_bound.py

Regressionstests zu [bound.py](pruefung.md#samuelsliceshealingboundpy). Konkrete Prüffälle: `test_classifier_only_accepts_one_automatic_failure_with_evidence`, `test_preflight_block_skips_healing_without_claim_or_llm`, `test_coordinator_dispatches_once_for_duplicate_delivery`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/healing/tests/test_bound.py`.

## samuel/slices/healing/tests/test_handler.py

Regressionstests zu [handler.py](pruefung.md#samuelsliceshealinghandlerpy). Konkrete Prüffälle: `test_truncated_healing_suggestion_is_aborted`, `test_disabled_by_default`, `test_heals_when_enabled`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/healing/tests/test_handler.py`.

## samuel/slices/path_risk/__init__.py

Kennzeichnet den Paketnamensraum `samuel.slices.path_risk`.

## samuel/slices/path_risk/gate.py

Bewertet geänderte Pfade anhand der konfigurierten Risikoregeln.

**Übergaben im Code**

- `PathRiskGate.run` ruft `GateResult(gate=self.name, passed=…, reason=…)` in [types.py](vertraege.md#samuelcoretypespy) auf.
- `classify_paths` ruft `path_matches_pattern(f, pat)` in [path_risk.py](vertraege.md#samuelcorepath_riskpy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `classify_paths(files: list[str], classes: list[dict[str, Any]]) → dict[str, list[str]]`
- `load_path_risk_classes(config_dir: str | Path) → list[dict[str, Any]]`
- Typ `PathRiskGate` · Basistypen `IExternalGate`
- `PathRiskGate.__init__(self, classes: list[dict[str, Any]])`
- Klassenmethode `PathRiskGate.from_config(cls, config_dir: str | Path) → PathRiskGate | None`
- `PathRiskGate.run(self, context: GateContext) → GateResult`

</details>

## samuel/slices/path_risk/tests/__init__.py

Kennzeichnet das Testpaket für path_risk.

## samuel/slices/path_risk/tests/test_gate.py

Regressionstests zu [gate.py](pruefung.md#samuelslicespath_riskgatepy). Konkrete Prüffälle: `test_matches_substring_and_glob`, `test_blocks_on_secret_class`, `test_pem_glob_blocks`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/path_risk/tests/test_gate.py`.

## samuel/slices/pr_gates/__init__.py

Kennzeichnet den Paketnamensraum `samuel.slices.pr_gates`.

## samuel/slices/pr_gates/events.py

Definiert die Ereignistypen und Nutzdaten für den Fachbereich `pr_gates`.

## samuel/slices/pr_gates/gates.py

Implementiert die Einzelprüfungen vom Branchschutz bis zur Prüfung des Änderungsumfangs und der Akzeptanznachweise.

Gate 6 vergleicht die ausdrücklich verlangten DIFF-Pfade mit dem Kandidaten. Gate 7b und Gate 11 prüfen auch Verträge mit gebundener Klärungsbasis. Die Sichtprüfung bezieht sich auf den freigegebenen Kandidaten.

**Übergaben im Code**

- `gate_1_branch_guard` ruft `GateResult(gate=…, passed=…, reason=…, owasp_risk=…)` in [types.py](vertraege.md#samuelcoretypespy) auf.
- `_architecture_scope_entries` ruft `AcceptanceScopeEntry(kind=…, value=item)` in [acceptance.py](vertraege.md#samuelcoreacceptancepy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `gate_1_branch_guard(ctx: GateContext) → GateResult`
- `gate_2_plan_comment(ctx: GateContext) → GateResult`
- `gate_3_metadata_block(ctx: GateContext) → GateResult`
- `gate_5_diff_not_empty(ctx: GateContext) → GateResult`
- `gate_6_self_consistency(ctx: GateContext) → GateResult`
- `gate_7_scope_guard(ctx: GateContext) → GateResult`
- `_architecture_scope_entries(values: Any) → tuple[AcceptanceScopeEntry, ...]`
- `_entry_intersects_module(entry: AcceptanceScopeEntry, module_path: str) → bool`
- `gate_7b_contract_scope(ctx: GateContext) → GateResult`
- `_slice_of_path(path: str) → str | None`
- `gate_8_slice_gate(ctx: GateContext) → GateResult`
- `_diff_marks_deleted(diff: str, path: str) → bool`
- `gate_9_python_syntax(ctx: GateContext) → GateResult`
- `gate_11_ac_verification(ctx: GateContext) → GateResult`
- `gate_12_ready_to_close(ctx: GateContext) → GateResult`
- `gate_13a_branch_freshness(ctx: GateContext) → GateResult`
- `gate_13b_destructive_diff(ctx: GateContext) → GateResult`

</details>

## samuel/slices/pr_gates/handler.py

Baut den Prüfkontext auf, wertet Profil und Ergebnisse aus und koordiniert die PR-Erstellung.

**Übergaben im Code**

- `PRGatesHandler.handle_candidate` ruft `latest_active_plan(comments)` in [acceptance.py](vertraege.md#samuelcoreacceptancepy) auf.
- `PRGatesHandler.handle_provider_candidate` ruft `SubmitCandidateCommand(issue_number=cmd.issue_number, head_sha=cmd.head_sha, payload=…, correlation_id=correlation_id)` in [commands.py](kern.md#samuelcorecommandspy) auf.
- `PRGatesHandler.__init__` ruft `load_gates_config(config_dir, profile=gates_profile)` in [config.py](laufzeit.md#samuelcoreconfigpy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `PRGatesHandler`
- `PRGatesHandler._bound_internal_gate(self, gate_id: int | str, ctx: GateContext, subject: EvaluationSubject) → GateResult`
- `PRGatesHandler.__init__(self, bus: Bus, scm: IVersionControl | None=None, config_dir: str | Path=…, project_root: Path | None=None, external_gates: list[IExternalGate] | None=None, ai_attribution_fn: Callable[[], str] | None=None, gates_profile: str | None=None, gates_config: GatesConfigSchema | None=None, eval_config: EvalSchema | None=None, authority_store: IAuthorityStateStore | None=None, observation_store: IObservationStore | None=None, scm_policy: Mapping[str, str] | None=None, provider_verification: IProviderVerificationCoordinator | None=None, review_required: bool=False) → None`
- Statische Methode `PRGatesHandler._pr_intent_key(correlation_id: str, subject: EvaluationSubject) → str`
- Statische Methode `PRGatesHandler._checkpoint_key(correlation_id: str, issue_number: int) → str`
- `PRGatesHandler._authority_event_binding(self, authority_epoch: int | None) → dict[str, Any]`
- Statische Methode `PRGatesHandler._valid_pr_result(pr_result: Any) → bool`
- `PRGatesHandler._pr_creation_failed(self, *, issue_number: int, branch: str, correlation_id: str, results: list[GateResult], error_code: str, error_type: str, subject: EvaluationSubject) → dict[str, Any]`
- `PRGatesHandler._subject_failure(self, *, issue_number: int, branch: str, correlation_id: str, error: SCMRevisionError, subject: EvaluationSubject | None=None) → dict[str, Any]`
- `PRGatesHandler._resolve_subject(self, cmd: CreatePRCommand, contract: AcceptanceContract | None) → tuple[EvaluationSubject, RevisionComparison]`
- `PRGatesHandler._bind_review_budget_admission(self, cmd: CreatePRCommand, *, contract: AcceptanceContract, plan_comment: Comment, subject: EvaluationSubject) → None`
- `PRGatesHandler._contract_approval(self, cmd: CreatePRCommand, contract: AcceptanceContract, plan_comment: Comment, comments: list[Comment], subject: EvaluationSubject | None=None) → AcceptanceApproval`
- `PRGatesHandler._provider_acceptance_evidence(self, *, contract: AcceptanceContract, comments: list[Comment], plan_comment: Comment, subject: EvaluationSubject, evidence: ProviderEvidence) → dict[str, Any]`
- Statische Methode `PRGatesHandler._pr_matches_subject(revision: PullRequestRevision, subject: EvaluationSubject) → bool`
- `PRGatesHandler._find_intended_pr(self, intent: OperationIntentRecord | None, *, marker: str, head: str, base: str, subject: EvaluationSubject) → PR | None`
- `PRGatesHandler._subject_invalidated(self, *, issue_number: int, branch: str, correlation_id: str, subject: EvaluationSubject, pr_number: int, pr_url: str, results: list[GateResult], observed: PullRequestRevision | None, reason_code: str) → dict[str, Any]`
- `PRGatesHandler._render_reviewer_briefing(self, results: list[GateResult], correlation_id: str, subject: EvaluationSubject, *, contract: AcceptanceContract | None=None, acceptance_evidence: dict[str, Any] | None=None) → str`
- `PRGatesHandler._post_manual_instructions(self, issue_number: int, subject: EvaluationSubject, contract: AcceptanceContract, acceptance_evidence: dict[str, Any] | None) → None`
- `PRGatesHandler._gate_evidence(self, results: list[GateResult], subject: EvaluationSubject) → list[dict]`
- `PRGatesHandler._authoritative_candidate_approval(self, *, issue_number: int, issue_labels: set[str], contract: AcceptanceContract, plan_comment: Comment, comments: list[Comment]) → AcceptanceApproval`
- Statische Methode `PRGatesHandler._candidate_submission_key(issue_number: int, plan_comment_id: int, subject: EvaluationSubject) → str`
- `PRGatesHandler._candidate_terminal(self, event_type: Callable[..., Event], *, issue_number: int, correlation_id: str, status: str, reason_code: str, reason: str, extra: dict[str, Any] | None=None) → dict[str, Any]`
- `PRGatesHandler.handle_candidate(self, cmd: Command, *, use_existing_observation: bool=True) → dict[str, Any]`
- `PRGatesHandler.handle_provider_candidate(self, cmd: Command) → dict[str, Any]`
- `PRGatesHandler._evaluate_provider_evidence(self, *, issue_number: int, correlation_id: str, plan_comment: Comment, contract: AcceptanceContract, comments: list[Comment], subject: EvaluationSubject, evidence: ProviderEvidence, provider_common: dict[str, Any]) → dict[str, Any]`
- `PRGatesHandler.handle(self, cmd: Command) → Any`

</details>

## samuel/slices/pr_gates/tests/__init__.py

Kennzeichnet das Testpaket für pr_gates.

## samuel/slices/pr_gates/tests/test_config.py

Regressionstests im Paket `samuel.slices.pr_gates`. Konkrete Prüffälle: `test_default_values`, `test_custom_values`, `test_retired_eval_score_threshold_is_rejected`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/pr_gates/tests/test_config.py`.

## samuel/slices/pr_gates/tests/test_gates.py

Regressionstests zu [gates.py](pruefung.md#samuelslicespr_gatesgatespy). Konkrete Prüffälle: `test_pass_feature_branch`, `test_fail_main`, `test_fail_master`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/pr_gates/tests/test_gates.py`.

## samuel/slices/pr_gates/tests/test_handler.py

Regressionstests zu [handler.py](pruefung.md#samuelslicespr_gateshandlerpy). Konkrete Prüffälle: `test_score_payload_has_no_gate_or_workflow_authority`, `test_explicit_authority_profile_never_falls_back_on_invalid_config`, `test_passive_candidate_waits_without_verifier_pr_or_mutation`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/pr_gates/tests/test_handler.py`.

## samuel/slices/provider_verification/__init__.py

Kennzeichnet den Paketnamensraum `samuel.slices.provider_verification`.

## samuel/slices/provider_verification/coordinator.py

Koordiniert Versand, Wiederabgleich und Nachweise eines gebundenen externen Prüfauftrags.

**Übergaben im Code**

- `ProviderVerificationCoordinator.advance` ruft `VerificationProgress(request=request, status=…, reason_code=…, reference=stored_evidence.reference, evidence=stored_evidence)` in [types.py](vertraege.md#samuelcoretypespy) auf.
- `ProviderVerificationCoordinator.request` ruft `AuthorityRecord(record_key=request.request_key, kind=REQUEST_RECORD_KIND, payload=…)` in [state.py](laufzeit.md#samuelcorestatepy) auf.
- `ProviderVerificationCoordinator._put_checkpoint` ruft `WorkflowCheckpointRecord(checkpoint_key=…, issue_number=request.authority.issue_number, correlation_id=correlation_id, workflow=…, boundary=boundary, repository=request.subject.repository, branch=request.subject.head_sha, base_ref=request.subject.base_sha, head_sha=request.subject.head_sha, workspace_id=…, evaluation_subject=…, resume_eligible=resume_eligible, payload=…)` in [state.py](laufzeit.md#samuelcorestatepy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_utc_now() → datetime`
- `_timestamp(value: datetime) → str`
- `_parse_timestamp(value: str) → datetime`
- `_validated_consumer_context(consumer_mode: str, value: dict[str, Any] | None) → dict[str, Any] | None`
- Typ `ProviderVerificationCoordinator`
- `ProviderVerificationCoordinator.__init__(self, *, provider: IExecutionProvider, authority_store: IAuthorityStateStore, provider_profile: str, provider_profile_digest: str, clock: Callable[[], datetime]=…, nonce_factory: Callable[[], str]=…) → None`
- Statische Methode `ProviderVerificationCoordinator._checkpoint_key(request_key: str) → str`
- Statische Methode `ProviderVerificationCoordinator._intent_key(request_key: str) → str`
- Statische Methode `ProviderVerificationCoordinator._same_authority(request: VerificationRequest, *, subject: EvaluationSubject, authority: VerificationAuthority, criteria: tuple[VerificationCriterion, ...], policy_binding: dict[str, Any], provider_profile: str, provider_profile_digest: str, consumer_mode: str) → bool`
- `ProviderVerificationCoordinator._matching_request(self, *, subject: EvaluationSubject, authority: VerificationAuthority, criteria: tuple[VerificationCriterion, ...], policy_binding: dict[str, Any], consumer_mode: str) → VerificationRequest | None`
- `ProviderVerificationCoordinator.request(self, *, subject: EvaluationSubject, authority: VerificationAuthority, criteria: tuple[VerificationCriterion, ...], policy_binding: dict[str, Any], correlation_id: str, new_request: bool=False, consumer_mode: Literal['passive_candidate', 'reference_worker']=…, consumer_context: dict[str, Any] | None=None) → VerificationProgress`
- `ProviderVerificationCoordinator.advance(self, request_key: str) → VerificationProgress`
- `ProviderVerificationCoordinator.acknowledge(self, request_key: str, *, outcome: str) → None`
- `ProviderVerificationCoordinator._apply_dispatch_result(self, request: VerificationRequest, result: ProviderDispatchResult, *, correlation_id: str, consumer_context: dict[str, Any] | None=None) → VerificationProgress`
- `ProviderVerificationCoordinator._terminal_block(self, request: VerificationRequest, correlation_id: str, reference: ProviderRunReference | None, *, reason_code: str, consumer_context: dict[str, Any] | None=None) → VerificationProgress`
- `ProviderVerificationCoordinator._put_checkpoint(self, request: VerificationRequest, *, correlation_id: str, boundary: str, reference: ProviderRunReference | None, reason_code: str, resume_eligible: bool, evidence: ProviderEvidence | None=None, consumer_context: dict[str, Any] | None=None) → None`
- Statische Methode `ProviderVerificationCoordinator._checkpoint_reference(checkpoint: WorkflowCheckpointRecord) → ProviderRunReference | None`
- `ProviderVerificationCoordinator._validate_evidence(self, request: VerificationRequest, evidence: ProviderEvidence) → None`

</details>

## samuel/slices/quality/__init__.py

Kennzeichnet den Paketnamensraum `samuel.slices.quality`.

## samuel/slices/quality/handler.py

Führt die konfigurierten dateibezogenen Qualitätsprüfungen aus.

**Übergaben im Code**

- `QualityHandler.handle` ruft `QualityPassed(payload=…, correlation_id=correlation_id)` in [events.py](kern.md#samuelcoreeventspy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `QualityHandler`
- `QualityHandler.__init__(self, bus: Bus, checks: list[IQualityCheck] | None=None, project_root: Path | None=None) → None`
- `QualityHandler.handle(self, cmd: Command) → Any`

</details>

## samuel/slices/quality/tests/__init__.py

Kennzeichnet das Testpaket für quality.

## samuel/slices/quality/tests/test_handler.py

Regressionstests zu [handler.py](pruefung.md#samuelslicesqualityhandlerpy). Konkrete Prüffälle: `test_pass_when_no_checks`, `test_pass_with_passing_check`, `test_fail_when_file_missing`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/quality/tests/test_handler.py`.

## samuel/slices/review/__init__.py

Kennzeichnet den Paketnamensraum `samuel.slices.review`.

## samuel/slices/review/handler.py

Bewertet den konkreten Kandidaten anhand des Diffs und verarbeitet das gebundene Reviewresultat.

**Übergaben im Code**

- `ReviewHandler.observe_merge` ruft `PRMerged(payload=…, correlation_id=intent.correlation_id)` in [events.py](kern.md#samuelcoreeventspy) auf.
- `ReviewHandler.__init__` ruft `GateParametersSchema(max_diff_bytes=max_diff_bytes)` in [config.py](laufzeit.md#samuelcoreconfigpy) auf.
- `ReviewHandler._auto_merge` ruft `OperationIntentRecord(intent_key=intent_key, operation=…, status=…, issue_number=issue_number, correlation_id=correlation_id, subject_key=subject.head_sha, payload=…)` in [state.py](laufzeit.md#samuelcorestatepy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `ReviewHandler`
- `ReviewHandler.__init__(self, bus: Bus, scm: IVersionControl | None=None, llm: ILLMProvider | None=None, prompt_risk_analyzer: IPromptRiskAnalyzer | None=None, prompt_sanitizer: Callable[[str], tuple[str, list[dict[str, Any]]]] | None=None, *, authority_store: IAuthorityStateStore | None=None, observation_store: IObservationStore | None=None, auto_merge_enabled: bool=False, expected_head_merge_qualified: bool=False, max_diff_bytes: int | None=None) → None`
- `ReviewHandler.observe_merge(self, event: Event) → None`
- `ReviewHandler._post_merge_summary(self, issue: int, pr: int, subject: EvaluationSubject) → None`
- `ReviewHandler._post_change_summary(self, issue: int, pr: int, subject: EvaluationSubject) → None`
- `ReviewHandler._reports(self, issue: int, pr: int, subject: EvaluationSubject, correlation: str, *, actor: str='', review: str='', kinds: tuple[str, ...]=('merged', 'change')) → None`
- `ReviewHandler._merge_summary(self, issue_number: int, pr_number: int, subject: EvaluationSubject, actor: str, review: str, comments: list[Any]) → str`
- `ReviewHandler._merge_acceptance_statuses(self, issue_number: int, subject: EvaluationSubject, contract: AcceptanceContract, plan_comment_id: int) → dict[str, str]`
- `ReviewHandler._change_summary(self, issue_number: int, pr_number: int, subject: EvaluationSubject, comments: list[Any]) → str`
- Statische Methode `ReviewHandler._bound_prompt(*, diff: str, subject: EvaluationSubject, acceptance_contract: AcceptanceContract, acceptance_evidence: object, gate_results: object, diff_digest: str, prompt_sanitizer: Callable[[str], tuple[str, list[dict[str, Any]]]] | None=None) → tuple[str, str]`
- Statische Methode `ReviewHandler._acceptance_status(acceptance_evidence: object, contract: AcceptanceContract, subject: EvaluationSubject) → str`
- Statische Methode `ReviewHandler._required_gate_status(gate_results: object, subject: EvaluationSubject) → str`
- `ReviewHandler._blocked(self, *, issue_number: int, correlation_id: str, reason_code: str, pr_number: int=0, subject: EvaluationSubject | None=None, decision: str=…, validation_error_class: str | None=None, schema_error: ReviewSchemaError | None=None, provider_error: dict[str, Any] | None=None, input_identity: dict[str, str] | None=None) → dict[str, Any]`
- `ReviewHandler._original_diff(self, cmd: ReviewCommand, subject: EvaluationSubject, supplied: str) → tuple[str | None, str, dict[str, str]]`
- Statische Methode `ReviewHandler._revision_matches(revision: PullRequestRevision, subject: EvaluationSubject) → bool`
- `ReviewHandler._fresh_human_approval(self, *, issue_number: int, subject: EvaluationSubject, supplied_contract: AcceptanceContract) → bool`
- Statische Methode `ReviewHandler._required_gates_passed(gate_results: object, subject: EvaluationSubject) → bool`
- Statische Methode `ReviewHandler._merge_intent_key(*, issue_number: int, pr_number: int, subject: EvaluationSubject) → str`
- `ReviewHandler._reconcile_merge(self, *, intent_key: str, issue_number: int, pr_number: int, correlation_id: str, subject: EvaluationSubject, existing: OperationIntentRecord) → dict[str, Any]`
- `ReviewHandler._auto_merge(self, *, cmd: ReviewCommand, issue_number: int, pr_number: int, subject: EvaluationSubject, supplied_contract: AcceptanceContract, decision: ReviewDecision) → dict[str, Any]`
- `ReviewHandler.handle(self, cmd: Command) → Any`

</details>

## samuel/slices/review/tests/__init__.py

Kennzeichnet das Testpaket für review.

## samuel/slices/review/tests/test_handler.py

Regressionstests zu [handler.py](pruefung.md#samuelslicesreviewhandlerpy). Konkrete Prüffälle: `test_review_template_matches_parser_and_errors_do_not_echo_provider_keys`, `test_privacy_sanitized_prompt_keeps_exact_subject_digest_binding`, `test_llm_call_inherits_review_run_correlation`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/review/tests/test_handler.py`.

## samuel/slices/review/tests/test_original_input.py

Regressionstests im Paket `samuel.slices.review`. Konkrete Prüffälle: `test_replacement_cannot_be_reviewed_or_forwarded`, `test_missing_original_does_not_fall_back_to_supplied_report`, `test_review_without_original_source_never_calls_provider`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/review/tests/test_original_input.py`.

## samuel/slices/security/__init__.py

Kennzeichnet den Paketnamensraum `samuel.slices.security`.

## samuel/slices/security/gate.py

Bewertet definierte Geheimnismuster in hinzugefügten Diffzeilen und gibt das Ergebnis an den Gatelauf zurück.

**Übergaben im Code**

- `DiffSecretGate.run` ruft `GateResult(gate=self.name, passed=…, reason=…, owasp_risk=…)` in [types.py](vertraege.md#samuelcoretypespy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `DiffSecretGate` · Basistypen `IExternalGate`
- `DiffSecretGate.__init__(self, security: SecurityHandler) → None`
- `DiffSecretGate.run(self, context: GateContext) → GateResult`

</details>

## samuel/slices/security/handler.py

Erkennt definierte Secret- und Promptrisikomuster und ordnet die Signale ihrer Wirkung zu.

**Übergaben im Code**

- `SecurityHandler.check_prompt_injection` ruft `normalize_prompt_signal_text(text)` in [security_policy.py](vertraege.md#samuelcoresecurity_policypy) auf.
- `SecurityHandler.inspect_text` ruft `PromptInjectionRiskDetected(payload=…, correlation_id=correlation_id)` in [events.py](kern.md#samuelcoreeventspy) auf.
- `SecurityHandler.publish_advisory_secret_findings` ruft `SecretRiskDetected(payload=payload, correlation_id=context.correlation_id)` in [events.py](kern.md#samuelcoreeventspy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `SecurityHandler` · Basistypen `IPromptRiskAnalyzer`
- `SecurityHandler.__init__(self, bus: Bus, config: IConfig | None=None) → None`
- `SecurityHandler.scan_for_secrets(self, content: str) → list[dict[str, Any]]`
- `SecurityHandler.scan_diff_for_secrets(self, diff: str) → list[dict[str, Any]]`
- Statische Methode `SecurityHandler._scan_lines(lines: Any) → list[dict[str, Any]]`
- `SecurityHandler.check_prompt_injection(self, text: str) → dict[str, Any]`
- `SecurityHandler.publish_advisory_secret_findings(self, context: GateContext, findings: list[dict[str, Any]]) → None`
- `SecurityHandler.inspect_issue_text(self, *, issue_number: int, title: str, body: str, correlation_id: str) → dict[str, Any]`
- `SecurityHandler.inspect_text(self, *, issue_number: int, source: str, text: str, correlation_id: str) → dict[str, Any]`
- `SecurityHandler.validate_command_safety(self, command_text: str) → dict[str, Any]`

</details>

## samuel/slices/security/tests/__init__.py

Kennzeichnet das Testpaket für security.

## samuel/slices/security/tests/test_handler.py

Regressionstests zu [handler.py](pruefung.md#samuelslicessecurityhandlerpy). Konkrete Prüffälle: `test_detects_password`, `test_detects_api_token`, `test_detects_bearer_token`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/security/tests/test_handler.py`.

## samuel/slices/symbol_resolution/__init__.py

Kennzeichnet den Paketnamensraum `samuel.slices.symbol_resolution`.

## samuel/slices/symbol_resolution/gate.py

Prüft die Auflösbarkeit von Python-Imports im vorgesehenen Kontext.

**Übergaben im Code**

- `SymbolResolutionGate.run` ruft `added_removed_from_diff(diff)` in [lockfiles.py](kern.md#samuelcorelockfilespy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_normalize(name: str) → str`
- `extract_added_imports(diff_text: str) → set[str]`
- `local_modules_in_diff(changed_files: list[str]) → set[str]`
- `load_code_generators(config_dir: str | Path) → list[str]`
- `_generator_module_names(generators: list[str]) → set[str]`
- Typ `SymbolResolutionGate` · Basistypen `IExternalGate`
- `SymbolResolutionGate.__init__(self, bus: Any=None, project_root: Path | str=…, config_dir: str | Path=…) → None`
- `SymbolResolutionGate._publish(self, event: Any) → None`
- `SymbolResolutionGate.run(self, context: GateContext) → GateResult`
- `SymbolResolutionGate._is_first_party(self, mod: str) → bool`

</details>

## samuel/slices/symbol_resolution/tests/__init__.py

Kennzeichnet das Testpaket für symbol_resolution.

## samuel/slices/symbol_resolution/tests/test_gate.py

Regressionstests zu [gate.py](pruefung.md#samuelslicessymbol_resolutiongatepy). Konkrete Prüffälle: `test_extract_imports_py_only`, `test_local_modules`, `test_stdlib_import_resolved`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/slices/symbol_resolution/tests/test_gate.py`.

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#prüflauf-review-und-heilung) |
