# Core-Verträge, Daten und Prüfungen

<!-- Pfadanzeige -->
[Startseite](../../index.md) → [Integrieren und entwickeln](../index.md) → [Modulverzeichnis des Produktpakets](index.md) → **Core-Verträge, Daten und Prüfungen**
<!-- /Pfadanzeige -->

Plan, Prüfkandidat, Kriterien, Review und Beobachtung besitzen unterschiedliche Bindungen. Die Typen und Resolver halten diese Beziehungen beim Übergang zwischen Fachkomponenten fest.

[Zur fachlichen Anleitung](../../reference/contracts.md) · [Gesamtes Modulverzeichnis](index.md)

## samuel/core/acceptance.py

Verknüpft Plan, Kriterien, Freigaben und Prüfnachweise mit Vertrag und konkretem Änderungsstand.

**Übergaben im Code**

- `persist_plan_approval_with_status` ruft `AuthorityRecord(record_key=…, kind=PLAN_APPROVAL_AUTHORITY_KIND, payload=…)` in [state.py](laufzeit.md#samuelcorestatepy) auf.
- `verify_clarification_basis` ruft `scm_timestamp_at_or_after(answer.created_at, …)` in [types.py](vertraege.md#samuelcoretypespy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_canonical_text(value: str) → str`
- `canonical_acceptance_source(plan_text: str) → str`
- `first_criterion_argument(value: str) → str`
- `parse_grep_criterion_argument(value: str) → str`
- `parse_test_criterion_argument(value: str) → str`
- `_digest(value: Any) → str`
- `issue_revision_digest(*, number: int, title: str, body: str) → str`
- Typ `PlanningSourceSnapshot`
    - Deklarierte Felder: `schema_version: int`, `repository: str`, `base_ref: str`, `base_sha: str`, `issue_digest: str`, `verification_policy_digest: str`.
- `PlanningSourceSnapshot.__post_init__(self) → None`
- `PlanningSourceSnapshot.as_dict(self) → dict[str, Any]`
- Eigenschaft `PlanningSourceSnapshot.digest → str`
- Klassenmethode `PlanningSourceSnapshot.from_dict(cls, value: dict[str, Any]) → PlanningSourceSnapshot`
- `render_planning_source(snapshot: PlanningSourceSnapshot) → str`
- `parse_planning_source(text: str) → PlanningSourceSnapshot | None`
- Typ `PlanRevocation`
    - Deklarierte Felder: `schema_version: int`, `plan_comment_id: int`, `contract_hash: str`, `reason_digest: str`, `revoked_at: str`, `actor: str`, `method: str`.
- `PlanRevocation.__post_init__(self) → None`
- `PlanRevocation.as_dict(self) → dict[str, Any]`
- Klassenmethode `PlanRevocation.from_dict(cls, value: dict[str, Any]) → PlanRevocation`
- `text_digest(value: str) → str`
- `render_plan_revocation(revocation: PlanRevocation) → str`
- `parse_plan_revocations(text: str) → tuple[PlanRevocation, ...]`
- `_canonical_scope_path(value: str, *, kind: Literal['file', 'path']) → str`
- Typ `AcceptanceScopeEntry`
    - Deklarierte Felder: `kind: Literal['file', 'path']`, `value: str`.
- `AcceptanceScopeEntry.__post_init__(self) → None`
- `AcceptanceScopeEntry.as_dict(self) → dict[str, str]`
- Klassenmethode `AcceptanceScopeEntry.from_dict(cls, value: dict[str, Any]) → AcceptanceScopeEntry`
- `AcceptanceScopeEntry.matches(self, candidate: str) → bool`
- Typ `AcceptanceScope`
    - Deklarierte Felder: `schema_version: int`, `entries: tuple[AcceptanceScopeEntry, ...]`, `architecture_expansion: Literal['disabled', 'allowed']`.
- `AcceptanceScope.__post_init__(self) → None`
- `AcceptanceScope.as_dict(self) → dict[str, Any]`
- Klassenmethode `AcceptanceScope.from_dict(cls, value: dict[str, Any]) → AcceptanceScope`
- `parse_acceptance_scope(plan_text: str) → AcceptanceScope | None`
- `comment_body_digest(comment: Comment) → str`
- `comment_revision(comment: Comment) → str`
- Typ `ReadinessDecision`
    - Deklarierte Felder: `state: Literal['ready', 'needs_clarification', 'blocked']`, `reasons: tuple[str, ...]`, `questions: tuple[str, ...]`.
- `assess_issue_readiness(issue: Issue) → ReadinessDecision`
- Typ `ClarificationRequest`
    - Deklarierte Felder: `schema_version: int`, `series_key: str`, `round_number: int`, `source_digest: str`, `deadline_at: str`, `questions: tuple[str, ...]`.
- `ClarificationRequest.__post_init__(self) → None`
- Eigenschaft `ClarificationRequest.digest → str`
- `ClarificationRequest.as_dict(self) → dict[str, Any]`
- `render_clarification_request(request: ClarificationRequest) → str`
- `parse_clarification_answer(comment: Comment, request: ClarificationRequest) → tuple[str, ...] | None`
- Typ `ClarificationBasis`
    - Deklarierte Felder: `schema_version: int`, `series_key: str`, `source_digest: str`, `rounds: tuple[dict[str, Any], ...]`.
- `ClarificationBasis.__post_init__(self) → None`
- Eigenschaft `ClarificationBasis.digest → str`
- `ClarificationBasis.as_dict(self) → dict[str, Any]`
- Klassenmethode `ClarificationBasis.from_dict(cls, value: dict[str, Any]) → ClarificationBasis`
- `render_clarification_basis(basis: ClarificationBasis) → str`
- `parse_clarification_basis(text: str) → ClarificationBasis | None`
- `parse_clarification_request(text: str) → ClarificationRequest | None`
- `verify_clarification_basis(basis: ClarificationBasis, comments: list[Comment], *, source_digest: str | None=None) → tuple[bool, str]`
- Typ `AcceptanceCriterion`
    - Deklarierte Felder: `criterion_id: str`, `tag: str`, `text: str`, `mode: Literal['automatic', 'manual']`, `required: bool`.
- `AcceptanceCriterion.as_dict(self) → dict[str, Any]`
- Klassenmethode `AcceptanceCriterion.from_dict(cls, value: dict[str, Any]) → AcceptanceCriterion`
- Typ `AcceptanceApproval`
    - Deklarierte Felder: `state: Literal['approved', 'unapproved']`, `actor: str`, `method: str`, `source_id: str`, `approved_at: str`, `contract_hash: str`, `plan_comment_id: int`.
- `AcceptanceApproval.__post_init__(self) → None`
- `AcceptanceApproval.as_dict(self) → dict[str, Any]`
- Klassenmethode `AcceptanceApproval.from_dict(cls, value: dict[str, Any]) → AcceptanceApproval`
- Typ `AcceptanceContract`
    - Deklarierte Felder: `schema_version: int`, `revision: str`, `contract_hash: str`, `criteria: tuple[AcceptanceCriterion, ...]`, `scope: AcceptanceScope | None`, `source_snapshot: PlanningSourceSnapshot | None`, `clarification_basis: ClarificationBasis | None`, `approval: AcceptanceApproval`, `inferred_scope: bool`.
- `AcceptanceContract.as_dict(self) → dict[str, Any]`
- `AcceptanceContract.with_approval(self, approval: AcceptanceApproval) → AcceptanceContract`
- Klassenmethode `AcceptanceContract.from_dict(cls, value: dict[str, Any]) → AcceptanceContract`
- `parse_acceptance_contract(plan_text: str, *, source_snapshot: PlanningSourceSnapshot | None=None, allow_embedded_source: bool=True) → AcceptanceContract`
- `_trusted_plan_revocations(comments: list[Any]) → list[tuple[Any, PlanRevocation]]`
- `latest_plan_revocation(comments: list[Any]) → tuple[Any, PlanRevocation] | None`
- `latest_active_plan(comments: list[Any], *, verification_policy: VerifierRunnerPolicy | None=None) → tuple[Any, AcceptanceContract] | None`
- `clarification_evidence_failure(contract: AcceptanceContract, issue: Any, comments: list[Any]) → str | None`
- Typ `AcceptanceResult`
    - Deklarierte Felder: `criterion_id: str`, `status: AcceptanceStatus`, `reason: str`, `tag: str`, `evidence: dict[str, Any] | None`.
- Eigenschaft `AcceptanceResult.passed → bool`
- `AcceptanceResult.as_dict(self) → dict[str, Any]`
- Typ `AcceptanceEvidence`
    - Deklarierte Felder: `schema_version: int`, `subject: EvaluationSubject`, `contract: AcceptanceContract`, `results: tuple[AcceptanceResult, ...]`.
- `AcceptanceEvidence.as_dict(self) → dict[str, Any]`
- `manual_receipts_for_subject(comments: list[Comment], plan_comment: Comment, contract: AcceptanceContract, subject: EvaluationSubject, *, after: str=…) → dict[str, dict[str, str]]`
- `only_manual_acceptance_pending(gate_results: list[dict[str, Any]], acceptance_evidence: dict[str, Any] | None) → bool`
- Typ `PlanApprovalAuthorityError` · Basistypen `StateStoreError`
- `plan_approval_authority_key(*, repository: str, issue_number: int, plan_comment_id: int, contract_hash: str) → str`
- `_transport_for(approval: AcceptanceApproval, transport: str | None) → str`
- `persist_plan_approval(store: IAuthorityStateStore, *, repository: str, issue_number: int, contract: AcceptanceContract, approval: AcceptanceApproval, transport: str | None=None) → AuthorityRecord`
- `persist_plan_approval_with_status(store: IAuthorityStateStore, *, repository: str, issue_number: int, contract: AcceptanceContract, approval: AcceptanceApproval, transport: str | None=None) → tuple[AuthorityRecord, bool]`
- `_resolve_approval_replay(existing: AuthorityRecord, proposed: AuthorityRecord) → AuthorityRecord`
- `_approval_comment_is_unchanged(comments: list[Comment], *, plan_comment_id: int, approval: AcceptanceApproval) → bool`
- `_polling_label_event_exists(scm: IVersionControl, *, issue_number: int, plan_comment_id: int, approval: AcceptanceApproval) → bool`
- `_signed_webhook_label_event_exists(scm: IVersionControl, *, issue_number: int, plan_comment_id: int, approval: AcceptanceApproval) → bool`
- `resolve_plan_approval(store: IAuthorityStateStore, *, scm: IVersionControl, repository: str, issue_number: int, plan_comment: Comment, contract: AcceptanceContract, comments: list[Comment], supplied: dict[str, Any] | None=None, expected_base_sha: str | None=None, verification_policy: VerifierRunnerPolicy | None=None) → AcceptanceApproval`

</details>

## samuel/core/ai_act.py

Ordnet Ereignisse, Risikoklasse und einschlägige Artikel anhand der ausgelieferten Produktdaten zu.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_load() → dict[str, Any]`
- `classify(cat: str, evt: str) → str | None`
- `resolve_risk_class(persisted: str | None=None) → tuple[str, str]`
- `deployment_risk_class(persisted: str | None=None) → str`
- `obligation_for(article_id: str, risk_class: str | None=None) → str`
- `ai_act_articles(risk_class: str | None=None) → list[dict[str, str]]`

</details>

## samuel/core/approval_diagnostics.py

Erzeugt verständliche Rückmeldungen zur Planfreigabe aus dem beobachteten Entscheidungsstand.

**Übergaben im Code**

- `record_delivery` ruft `scm_timestamp_at_or_after(delivery_timestamp, plan.created_at)` in [types.py](vertraege.md#samuelcoretypespy) auf.
- `_post_feedback` ruft `latest_active_plan(comments)` in [acceptance.py](vertraege.md#samuelcoreacceptancepy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `delivery_diagnostic(reason: str) → dict[str, str] | None`
- `_key(repository: str, issue: int, plan: int, contract_hash: str) → str`
- `record_delivery(store: IRunProjectionStore, *, scm: IVersionControl, issue: int, diagnostic: dict[str, str], delivery_timestamp: str, expected_plan: tuple[int, str] | None=None) → bool`
- `_post_feedback(store: IRunProjectionStore, *, scm: IVersionControl, issue: int, plan_id: int, contract_hash: str, code: str, message: str, next_action: str) → str`
- `issue_feedback(store: IRunProjectionStore | None, *, scm: IVersionControl, authority: IAuthorityStateStore | None, issue: int, diagnostic: dict[str, str] | None, delivery_timestamp: str, accepted: bool=False, expected_plan: tuple[int, str] | None=None) → str`
- `log_entries(store: IRunProjectionStore | None) → list[dict[str, Any]]`
- `snapshot(*, scm: IVersionControl | None, authority: IAuthorityStateStore | None, projections: IRunProjectionStore | None, issue: int, verification_policy: VerifierRunnerPolicy | None=None) → dict[str, Any]`

</details>

## samuel/core/attribution.py

Erzeugt Herkunftsangaben zur Modellbeteiligung für die erzeugte Änderung.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `inline_attribution_enabled(config: IConfig | None) → bool`
- `ai_attribution_trailer(model: str, version: str=…) → str`
- `comment_prefix(file_ext: str) → str | None`
- `marker_text(model: str, *, date: str, verbosity: str=…, version: str=…, issue: int | str | None=None) → str`
- `_leading_ws(line: str) → str`
- `mark_content(content: str, *, prefix: str, text: str) → str`
- `decorate_patch(patch: dict[str, Any], *, model: str, date: str, verbosity: str=…, version: str=…, issue: int | str | None=None) → dict[str, Any]`
- `commit_trailers(*, model: str=…, system_id: str=…, system_version: str=…, build_revision: str=…, build_dirty: bool=False, external_visible: bool=True, co_author_email: str=…) → str`

</details>

## samuel/core/command_safety.py

Prüft Git-Befehle an der geschützten Ausführungsgrenze auf unzulässige Operationen.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_git_subcommand(args: list[str] | tuple[str, ...]) → tuple[str, list[str]]`
- `blocked_git_patterns(args: list[str] | tuple[str, ...]) → list[str]`
- `validate_command_args(args: list[str] | tuple[str, ...]) → dict[str, Any]`
- `validate_command_text(command_text: str) → dict[str, Any]`

</details>

## samuel/core/compliance/ai_act.json

Liefert Zuordnungen und Anzeigedaten zum AI Act.

## samuel/core/compliance/cra.json

Liefert Referenzzuordnungen zum Cyber Resilience Act.

## samuel/core/compliance/gdpr.json

Liefert Referenzzuordnungen zur Datenschutz-Grundverordnung.

## samuel/core/compliance/owasp.json

Liefert Risikokategorien, Zuordnungen von Ereignissen, Rückfallwerte und frühere Schlüssel.

## samuel/core/compliance_mapping.py

Liest versionierte Framework-Zuordnungen für die informative Einordnung von Nachweisen.

**Übergaben im Code**

- `load_mapping` ruft `canonical_digest(data)` in [evaluation_observation.py](vertraege.md#samuelcoreevaluation_observationpy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `load_definition(path: Path, required: tuple[str, ...]) → dict[str, Any]`
- Typ `MappingDefinition`
    - Deklarierte Felder: `framework: str`, `version: str`, `mapping_version: str`, `source: str`, `digest: str`, `controls_json: str`, `mappings: tuple[tuple[str, str, str], ...]`, `fallbacks: tuple[tuple[str, str], ...]`.
- `MappingDefinition.reference(self, category: str, event: str) → str | None`
- `MappingDefinition.identity(self) → dict[str, str]`
- `MappingDefinition.legend(self) → dict[str, Any]`
- `MappingDefinition.annotate(self, *, scope: str, selected_scopes: tuple[str, ...], evidence_id: str, category: str, event: str) → dict[str, str] | None`
- `load_mapping(path: Path, *, controls_key: str=…, reference_key: str=…, control_key: str=…) → MappingDefinition`

</details>

## samuel/core/evaluation_observation.py

Bildet stabile Identitäten für erzeugte Gate-Beobachtungen und daraus abgeleitete Scores.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `canonical_digest(value: Any) → str`
- `_require_digest(value: str, field_name: str) → None`
- `_require_text(value: str, field_name: str) → None`
- Typ `EvaluationObservationIdentity`
    - Deklarierte Felder: `schema_version: int`, `subject: EvaluationSubject`, `evidence_digest: str`, `observation_key: str`.
- `EvaluationObservationIdentity.__post_init__(self) → None`
- `EvaluationObservationIdentity.as_dict(self) → dict[str, Any]`
- Klassenmethode `EvaluationObservationIdentity.build(cls, *, subject: EvaluationSubject, gate_results: list[dict[str, Any]], acceptance_evidence: dict[str, Any] | None, schema_version: int=…, gate_result_schema_version: int | None=None) → EvaluationObservationIdentity`
- Typ `ScoreDerivationIdentity`
    - Deklarierte Felder: `schema_version: int`, `observation_key: str`, `scoring_policy_version: str`, `scoring_policy_digest: str`, `formula_version: str`, `score_key: str`.
- `ScoreDerivationIdentity.__post_init__(self) → None`
- `ScoreDerivationIdentity.as_dict(self) → dict[str, Any]`
- Klassenmethode `ScoreDerivationIdentity.build(cls, *, observation_key: str, scoring_policy_version: str, scoring_policy_digest: str, formula_version: str) → ScoreDerivationIdentity`
- `validate_completed_observation(payload: dict[str, Any]) → tuple[EvaluationSubject, EvaluationObservationIdentity]`
- `_validate_gate_result_v2(result: dict[str, Any]) → None`
- `unavailable_evaluation_key(*, issue_number: int, branch: str, correlation_id: str, error_code: str, subject: EvaluationSubject | None) → str`
- Typ `ScoreAttribution`
- `ScoreAttribution.__init__(self, limit: int=512) → None`
- `ScoreAttribution.track(self, name: str, data: dict[str, Any], correlation: str, call: Call | None=None) → Call | None`

</details>

## samuel/core/evaluation_subject.py

Beschreibt den geprüften Kandidaten und bindet die Git-Revisionen an die Auswertung.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_require_text(value: str, field_name: str) → None`
- `_require_sha(value: str, field_name: str) → None`
- `_require_digest(value: str, field_name: str) → None`
- `canonical_contract_text(value: str) → str`
- `contract_hash(value: str) → str`
- `policy_digest(value: Any) → str`
- `gate_policy_binding(gates: GatesConfigSchema, evaluation: EvalSchema, architecture: dict[str, Any] | None, *, candidate_process: dict[str, Any] | None=None, scm_policy: Mapping[str, str] | None=None) → dict[str, Any]`
- Typ `EvaluationSubject`
    - Deklarierte Felder: `repository: str`, `base_sha: str`, `head_sha: str`, `contract_hash: str`, `policy_version: str`, `policy_digest: str`.
- `EvaluationSubject.__post_init__(self) → None`
- `EvaluationSubject.as_dict(self) → dict[str, str]`
- Klassenmethode `EvaluationSubject.from_dict(cls, value: dict[str, Any]) → EvaluationSubject`
- Typ `RevisionComparison`
    - Deklarierte Felder: `repository: str`, `base_sha: str`, `head_sha: str`, `changed_files: tuple[str, ...]`, `diff: str`, `diff_bytes: int`.
- `RevisionComparison.__post_init__(self) → None`
- Typ `PullRequestRevision`
    - Deklarierte Felder: `repository: str`, `base_sha: str`, `head_sha: str`.
- `PullRequestRevision.__post_init__(self) → None`

</details>

## samuel/core/external_evidence.py

Ordnet lesbare Fakten eines externen CI-Laufs einem Prüfgegenstand zu und beschreibt deren Aussagegrenze.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_canonical_text(value: str, field: str) → str`
- `_optional_text(value: str | None, field: str) → str | None`
- `_full_sha(value: str, field: str) → str`
- Typ `SCMCheckReference`
    - Deklarierte Felder: `provider: str`, `repository: str`, `run_id: int`, `attempt: int`.
- `SCMCheckReference.__post_init__(self) → None`
- `SCMCheckReference.as_dict(self) → dict[str, Any]`
- Typ `SCMCheckJob`
    - Deklarierte Felder: `job_id: int`, `name: str`, `status: str`, `conclusion: str | None`, `runner_id: int | None`, `runner_name: str | None`, `runner_labels: tuple[str, ...]`, `started_at: str | None`, `completed_at: str | None`, `url: str | None`.
- `SCMCheckJob.__post_init__(self) → None`
- `SCMCheckJob.as_dict(self) → dict[str, Any]`
- Typ `SCMCommitStatus`
    - Deklarierte Felder: `status_id: int`, `context: str`, `state: str`, `target_url: str | None`, `creator: str | None`, `created_at: str | None`, `updated_at: str | None`.
- `SCMCommitStatus.__post_init__(self) → None`
- `SCMCommitStatus.as_dict(self) → dict[str, Any]`
- Typ `SCMCheckObservation`
    - Deklarierte Felder: `provider: str`, `provider_instance: str`, `repository: str`, `run_id: int`, `requested_attempt: int`, `reported_attempt: int | None`, `event: str`, `head_sha: str`, `pull_request_number: int | None`, `pull_request_base_sha: str | None`, `pull_request_head_sha: str | None`, `head_branch: str | None`, `status: str`, `conclusion: str | None`, `started_at: str | None`, `completed_at: str | None`, `workflow_path: str | None`, `workflow_ref: str | None`, `workflow_blob_sha: str | None`, `run_url: str | None`, `jobs: tuple[SCMCheckJob, ...]`, `commit_statuses: tuple[SCMCommitStatus, ...]`, `missing_facts: tuple[str, ...]`, `unknown_fields: tuple[str, ...]`, `schema: str`.
- `SCMCheckObservation.__post_init__(self) → None`
- Eigenschaft `SCMCheckObservation.repository_identity → str`
- `SCMCheckObservation.as_dict(self) → dict[str, Any]`
- Eigenschaft `SCMCheckObservation.evidence_digest → str`
- Typ `SCMCheckExpectations`
    - Deklarierte Felder: `status_context: str`, `workflow_path: str | None`, `event: str | None`, `max_age_seconds: int`.
- `SCMCheckExpectations.__post_init__(self) → None`
- `SCMCheckExpectations.as_dict(self) → dict[str, Any]`
- Typ `EvidenceFinding`
    - Deklarierte Felder: `code: str`, `severity: Literal['info', 'warning', 'error']`, `origin: Literal['provider', 'assessment']`.
- `EvidenceFinding.as_dict(self) → dict[str, str]`
- Typ `EvidenceAssessment`
    - Deklarierte Felder: `subject: EvaluationSubject`, `reference: SCMCheckReference`, `provider_observation: SCMCheckObservation`, `expectations: SCMCheckExpectations`, `verdict: Literal['advisory_qualified', 'advisory_rejected']`, `findings: tuple[EvidenceFinding, ...]`, `schema: str`, `role: Literal['advisory']`, `required_effect: Literal[False]`, `dispatch_effect: Literal[False]`, `mutation_effect: Literal[False]`.
- `EvidenceAssessment.__post_init__(self) → None`
- Eigenschaft `EvidenceAssessment.assessment_key → str`
- `EvidenceAssessment.as_dict(self) → dict[str, Any]`
- `EvidenceAssessment.as_in_toto_statement(self) → dict[str, Any]`
- `_timestamp(value: str | None) → datetime | None`
- `assess_scm_check_evidence(observation: SCMCheckObservation, *, reference: SCMCheckReference, subject: EvaluationSubject, expectations: SCMCheckExpectations, now: datetime | None=None) → EvidenceAssessment`

</details>

## samuel/core/gate_metadata.py

Enthält Namen, Kennungen, Ergebniszustände und die Reihenfolge der statischen Vorprüfungen.

## samuel/core/identity.py

Definiert Identitäten, Rollen, Rechte und Sitzungsverträge für Dashboard und API.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `permissions_for_roles(roles: tuple[Role, ...]) → frozenset[str]`
- Typ `PrincipalRecord`
    - Deklarierte Felder: `principal_id: str`, `username: str`, `kind: PrincipalKind`, `password_hash: str | None`, `disabled: bool`, `credential_version: int`, `roles: tuple[Role, ...]`, `created_at: datetime`, `updated_at: datetime`.
- Typ `SessionRecord`
    - Deklarierte Felder: `session_id: str`, `session_hash: str`, `principal_id: str`, `instance_uuid: str`, `csrf_hash: str`, `credential_version: int`, `created_at: datetime`, `authenticated_at: datetime`, `last_seen_at: datetime`, `expires_at: datetime | None`, `revoked_at: datetime | None`, `revoked_by: str | None`.
- Typ `AutomationTokenRecord`
    - Deklarierte Felder: `token_id: str`, `token_hash: str`, `principal_id: str`, `permissions: tuple[str, ...]`, `created_at: datetime`, `expires_at: datetime`, `revoked_at: datetime | None`, `revoked_by: str | None`.
- Typ `AuthenticatedActor`
    - Deklarierte Felder: `principal_id: str`, `username: str`, `kind: PrincipalKind | Literal['legacy']`, `roles: tuple[Role, ...]`, `permissions: frozenset[str]`, `authentication: Literal['session', 'automation_token', 'legacy_api_key']`, `session_hash: str | None`, `csrf_hash: str | None`, `authenticated_at: datetime | None`, `expires_at: datetime | None`.
- `AuthenticatedActor.permits(self, permission: str) → bool`
- Typ `IdentityError` · Basistypen `RuntimeError`
- `IdentityError.__init__(self, code: str, message: str) → None`

</details>

## samuel/core/owasp.py

Ordnet Kategorie und Ereignis einer OWASP-Risikoklasse zu und löst frühere Schlüssel auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_load() → dict[str, Any]`
- `classify(cat: str, evt: str) → str | None`
- `resolve_legacy_key(risk_key: str) → str`

</details>

## samuel/core/path_risk.py

Bewertet Dateipfade anhand der vom Prüfpfad verwendeten Muster.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `path_matches_pattern(path: str, pattern: str) → bool`

</details>

## samuel/core/permission_diagnostics.py

Ordnet einen SCM-Fehler der konkreten Operation und ihrer Rechtevoraussetzung zu.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `PermissionActor` · Basistypen `StrEnum`
- Typ `PermissionOperation` · Basistypen `StrEnum`
- Typ `PermissionOutcome` · Basistypen `StrEnum`
- `scm_endpoint(path: str) → str`
- Typ `PermissionDiagnostic`
    - Deklarierte Felder: `actor: PermissionActor`, `operation: PermissionOperation`, `outcome: PermissionOutcome`, `http_status: int | None`, `method: str`, `endpoint: str`.
- `PermissionDiagnostic.to_dict(self) → dict[str, Any]`
- `PermissionDiagnostic.describe(self) → dict[str, Any]`
- `PermissionDiagnostic.summary(self) → str`
- `read_permission_diagnostic(value: object) → PermissionDiagnostic | None`
- `scm_operation(method: str, path: str) → PermissionOperation`
- `log_scm_permission(logger: logging.Logger, actor: PermissionActor, method: str, path: str, outcome: PermissionOutcome, http_status: int | None=None) → PermissionDiagnostic`

</details>

## samuel/core/ports.py

`ISystemDiagnostics` verbindet Laufzeit, Befehle, Ergebnisse, Gatezustände und Bericht mit der lokalen Aufzeichnung.

Definiert die Schnittstellen zwischen Core und Adaptern. Der Bootstrap wählt die konkrete Implementierung.

**Einen Port auswählen.** Für Modellaufrufe nimmt `ILLMProvider.complete` die Nachrichtenliste entgegen. Die gemeldete Antwort und die Nutzungsdaten fließen über `LLMResponse` zurück. Für einen Prüfadapter ist dagegen `IExternalGate.run(context)` maßgeblich. Der Prüfkontext bezeichnet den zu bewertenden Kandidaten, `GateResult` meldet den Prüfbefund. [Parameter und Bedeutung der Adapterverträge](../../reference/adapter-ports.md)

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `IVersionControl` · Basistypen `ABC`
- `IVersionControl.get_issue(self, number: int) → Issue`
- `IVersionControl.get_comments(self, number: int) → list[Comment]`
- `IVersionControl.post_comment(self, number: int, body: str) → Comment`
- `IVersionControl.create_pr(self, head: str, base: str, title: str, body: str) → PR`
- `IVersionControl.swap_label(self, number: int, remove: str, add: str) → None`
- `IVersionControl.list_labels(self) → list[dict]`
- `IVersionControl.create_label(self, name: str, color: str, description: str=…) → dict`
- `IVersionControl.list_issues(self, labels: list[str]) → list[Issue]`
- `IVersionControl.close_issue(self, number: int) → None`
- `IVersionControl.merge_pr(self, pr_id: int) → bool`
- `IVersionControl.merge_pr_expected(self, pr_id: int, *, expected_head_sha: str) → bool`
- `IVersionControl.issue_url(self, number: int) → str`
- `IVersionControl.pr_url(self, pr_id: int) → str`
- `IVersionControl.branch_url(self, branch: str) → str`
- `IVersionControl.get_branch_protection(self, branch: str) → dict | None`
- Eigenschaft `IVersionControl.repository_identity → str`
- `IVersionControl.resolve_ref(self, ref: str) → str`
- `IVersionControl.compare_commits(self, base_sha: str, head_sha: str, *, max_diff_bytes: int) → RevisionComparison`
- `IVersionControl.read_file_at_revision(self, head_sha: str, path: str, *, max_file_bytes: int) → str | None`
- `IVersionControl.get_pr_revision(self, pr_id: int) → PullRequestRevision`
- `IVersionControl.get_pr(self, pr_id: int) → PR`
- `IVersionControl.find_pr_by_marker(self, marker: str, *, head: str, base: str) → PR | None`
- `IVersionControl.resolve_ref_optional(self, ref: str) → str | None`
- Eigenschaft `IVersionControl.capabilities → set[str]`
- `IVersionControl.list_scm_activity(self, since: str, limit: int=250) → list[SCMActivity]`
- `IVersionControl.get_label_events(self, number: int, label: str) → list[SCMLabelEvent]`
- Typ `ILLMProvider` · Basistypen `ABC`
- `ILLMProvider.complete(self, messages: list[dict], **kwargs: Any) → LLMResponse`
- `ILLMProvider.estimate_tokens(self, text: str) → int`
- Eigenschaft `ILLMProvider.context_window → int`
- Eigenschaft `ILLMProvider.capabilities → set[str]`
- Typ `IAuthProvider` · Basistypen `ABC`
- `IAuthProvider.get_token(self) → str`
- `IAuthProvider.is_valid(self) → bool`
- `IAuthProvider.refresh(self) → None`
- Typ `IIdentityStateStore` · Basistypen `ABC`
- `IIdentityStateStore.status(self) → IdentityStatus`
- `IIdentityStateStore.bootstrap_administrator(self, username: str, password_hash: str) → PrincipalRecord`
- `IIdentityStateStore.recover_administrator(self, username: str, password_hash: str, *, reason: str) → PrincipalRecord`
- `IIdentityStateStore.get_principal_by_username(self, username: str) → PrincipalRecord | None`
- `IIdentityStateStore.get_principal(self, principal_id: str) → PrincipalRecord | None`
- `IIdentityStateStore.list_principals(self) → list[PrincipalRecord]`
- `IIdentityStateStore.create_user(self, username: str, password_hash: str, roles: tuple[Role, ...]) → PrincipalRecord`
- `IIdentityStateStore.update_user(self, principal_id: str, *, roles: tuple[Role, ...] | None=None, disabled: bool | None=None, password_hash: str | None=None) → PrincipalRecord`
- `IIdentityStateStore.create_session(self, record: SessionRecord) → None`
- `IIdentityStateStore.get_session(self, session_hash: str) → SessionRecord | None`
- `IIdentityStateStore.touch_session(self, session_hash: str, seen_at: datetime) → None`
- `IIdentityStateStore.list_sessions(self, principal_id: str | None=None) → list[SessionRecord]`
- `IIdentityStateStore.revoke_session(self, session_hash: str, *, actor: str, revoked_at: datetime) → bool`
- `IIdentityStateStore.revoke_session_id(self, session_id: str, *, actor: str, revoked_at: datetime) → bool`
- `IIdentityStateStore.revoke_sessions(self, *, principal_id: str | None, actor: str, revoked_at: datetime) → int`
- `IIdentityStateStore.create_automation_token(self, principal: PrincipalRecord, token: AutomationTokenRecord) → None`
- `IIdentityStateStore.get_automation_token(self, token_hash: str) → AutomationTokenRecord | None`
- `IIdentityStateStore.list_automation_tokens(self) → list[AutomationTokenRecord]`
- `IIdentityStateStore.revoke_automation_token(self, token_id: str, *, actor: str, revoked_at: datetime) → bool`
- Typ `IGitTransportAuth` · Basistypen `ABC`
- `IGitTransportAuth.environment(self, remote_url: str, operation: Literal['fetch', 'push']) → AbstractContextManager[Mapping[str, str]]`
- Typ `IAuditLog` · Basistypen `ABC`
- `IAuditLog.log(self, event: Any) → str`
- `IAuditLog.read(self, **filters: Any) → list[Any]`
- `IAuditLog.start_run(self, mode: str) → str`
- Typ `IConfig` · Basistypen `ABC`
- `IConfig.get(self, key: str, default: Any=None) → Any`
- `IConfig.feature_flag(self, name: str) → bool`
- `IConfig.reload(self) → None`
- Typ `IAuditSink` · Basistypen `ABC`
- `IAuditSink.write(self, event: Any) → None`
- `IAuditSink.query(self, query: AuditQuery) → list[Any]`
- Typ `IQualityMetricsRegistry` · Basistypen `ABC`
- `IQualityMetricsRegistry.record(self, provider: str, model: str, task: str, score: float, passed: bool | None, metadata: dict[str, Any] | None=None) → None`
- `IQualityMetricsRegistry.score_for(self, provider: str, model: str, task: str) → float | None`
- `IQualityMetricsRegistry.aggregates(self) → list[dict]`
- Typ `ISecretsProvider` · Basistypen `ABC`
- `ISecretsProvider.get(self, key: str) → str`
- Typ `ISkeletonBuilder` · Basistypen `ABC`
    - Deklarierte Felder: `supported_extensions: set[str]`.
- `ISkeletonBuilder.extract(self, file: Path) → list[SkeletonEntry]`
- Typ `IPatchApplier` · Basistypen `ABC`
    - Deklarierte Felder: `supported_extensions: set[str]`.
- `IPatchApplier.apply(self, file: Path, patches: list[Any]) → Any`
- `IPatchApplier.validate(self, file: Path, content: str) → bool`
- Typ `INotificationSink` · Basistypen `ABC`
- `INotificationSink.notify(self, event: Any) → None`
- Typ `IQualityCheck` · Basistypen `ABC`
    - Deklarierte Felder: `supported_extensions: set[str]`.
- `IQualityCheck.run(self, file: Path, content: str, skeleton: dict[str, Any]) → Any`
- Typ `IExternalGate` · Basistypen `ABC`
    - Deklarierte Felder: `name: str`.
- `IExternalGate.run(self, context: GateContext) → GateResult`
- Typ `ISCMCheckEvidenceReader` · Basistypen `ABC`
- `ISCMCheckEvidenceReader.read_check_evidence(self, reference: SCMCheckReference) → SCMCheckObservation`
- Typ `IExecutionProvider` · Basistypen `ABC`
- `IExecutionProvider.dispatch(self, request: VerificationRequest) → ProviderDispatchResult`
- `IExecutionProvider.reconcile(self, request: VerificationRequest, reference: ProviderRunReference | None) → ProviderDispatchResult`
- `IExecutionProvider.read_evidence(self, request: VerificationRequest, reference: ProviderRunReference) → ProviderEvidence | None`
- Typ `IProviderVerificationRecovery` · Basistypen `Protocol`
- `IProviderVerificationRecovery.advance(self, request_key: str) → Any`
- Typ `IProviderVerificationCoordinator` · Basistypen `IProviderVerificationRecovery`, `Protocol`
- `IProviderVerificationCoordinator.request(self, *, subject: EvaluationSubject, authority: VerificationAuthority, criteria: tuple[VerificationCriterion, ...], policy_binding: dict[str, Any], correlation_id: str, new_request: bool=False, consumer_mode: Literal['passive_candidate', 'reference_worker']=…, consumer_context: dict[str, Any] | None=None) → VerificationProgress`
- `IProviderVerificationCoordinator.acknowledge(self, request_key: str, *, outcome: str) → None`
- Typ `IWorkspaceManager` · Basistypen `ABC`
- `IWorkspaceManager.acquire_run(self, *, repository_root: Path, workspace_id: str, branch: str, base_ref: str, expected_head: str=…, expected_base_sha: str=…) → WorkspaceHandle`
- `IWorkspaceManager.acquire_verification(self, *, repository_root: Path, workspace_id: str, head_sha: str, base_ref: str=…) → WorkspaceHandle`
- `IWorkspaceManager.acquire_existing_run(self, *, repository_root: Path, workspace_id: str, branch: str) → WorkspaceHandle`
- `IWorkspaceManager.detach(self, workspace_id: str) → None`
- `IWorkspaceManager.release(self, workspace_id: str) → None`
- `IWorkspaceManager.quarantine(self, workspace_id: str, *, reason: str) → None`
- `IWorkspaceManager.discard_quarantine(self, workspace_id: str, *, reason: str) → None`
- `IWorkspaceManager.list_workspaces(self) → list[WorkspaceRecord]`
- `IWorkspaceManager.inspect(self, workspace_id: str) → WorkspaceRecord | None`
- `IWorkspaceManager.prune(self) → dict[str, int]`
- Typ `IObservationStore` · Basistypen `ABC`
- `IObservationStore.put_observation(self, record: ObservationRecord) → bool`
- `IObservationStore.get_observation(self, observation_key: str) → ObservationRecord | None`
- `IObservationStore.list_observations(self, issue_number: int | None=None) → list[ObservationRecord]`
- `IObservationStore.put_derivation(self, record: ScoreDerivationRecord) → bool`
- `IObservationStore.get_derivation(self, score_key: str) → ScoreDerivationRecord | None`
- `IObservationStore.list_derivations(self, issue_number: int | None=None) → list[ScoreDerivationRecord]`
- `IObservationStore.put_terminal(self, record: EvaluationTerminalRecord) → bool`
- `IObservationStore.get_terminal(self, terminal_key: str) → EvaluationTerminalRecord | None`
- `IObservationStore.list_terminals(self, issue_number: int | None=None) → list[EvaluationTerminalRecord]`
- Typ `IRunProjectionStore` · Basistypen `ABC`
- `IRunProjectionStore.upsert_projection(self, record: RunProjectionRecord) → None`
- `IRunProjectionStore.compare_and_swap_projection(self, record: RunProjectionRecord, previous: RunProjectionRecord | None) → bool`
- `IRunProjectionStore.get_projection(self, projection_key: str) → RunProjectionRecord | None`
- `IRunProjectionStore.list_projections(self, issue_number: int | None=None, *, series: str | None=None) → list[RunProjectionRecord]`
- Typ `IAuthorityStateStore` · Basistypen `ABC`
- `IAuthorityStateStore.put_authority_record(self, record: AuthorityRecord) → bool`
- `IAuthorityStateStore.get_authority_record(self, record_key: str) → AuthorityRecord | None`
- `IAuthorityStateStore.workflow_lock(self, key: str) → AbstractContextManager[None]`
- `IAuthorityStateStore.configuration_state(self) → dict[str, Any] | None`
- `IAuthorityStateStore.configuration_lock(self, *, work: bool=False, shared: bool=False) → AbstractContextManager[None]`
- `IAuthorityStateStore.compare_configuration_state(self, state: dict[str, Any], *, version: int) → None`
- `IAuthorityStateStore.list_authority_records(self) → list[AuthorityRecord]`
- `IAuthorityStateStore.claim_healing(self, record: HealingClaimRecord) → AuthorityWriteResult`
- `IAuthorityStateStore.finish_healing(self, observation_key: str, *, status: str, outcome: str | None=None, reason: str | None=None) → AuthorityWriteResult`
- `IAuthorityStateStore.get_healing_claim(self, observation_key: str) → HealingClaimRecord | None`
- `IAuthorityStateStore.list_healing_claims(self) → list[HealingClaimRecord]`
- `IAuthorityStateStore.put_checkpoint(self, record: WorkflowCheckpointRecord) → AuthorityWriteResult`
- `IAuthorityStateStore.get_checkpoint(self, checkpoint_key: str) → WorkflowCheckpointRecord | None`
- `IAuthorityStateStore.list_checkpoints(self, *, resume_eligible: bool | None=None) → list[WorkflowCheckpointRecord]`
- `IAuthorityStateStore.clear_checkpoint(self, checkpoint_key: str) → AuthorityWriteResult`
- `IAuthorityStateStore.put_intent(self, record: OperationIntentRecord) → AuthorityWriteResult`
- `IAuthorityStateStore.finish_intent(self, intent_key: str, *, status: str, postcondition: dict[str, Any]) → AuthorityWriteResult`
- `IAuthorityStateStore.get_intent(self, intent_key: str) → OperationIntentRecord | None`
- `IAuthorityStateStore.list_intents(self, *, correlation_id: str | None=None, status: str | None=None) → list[OperationIntentRecord]`
- `IAuthorityStateStore.put_budget_admission(self, record: WorkflowBudgetAdmissionRecord) → AuthorityWriteResult`
- `IAuthorityStateStore.bind_budget_plan(self, admission_key: str, *, plan_contract_hash: str, plan_comment_id: int) → AuthorityWriteResult`
- `IAuthorityStateStore.get_budget_admission(self, admission_key: str) → WorkflowBudgetAdmissionRecord | None`
- `IAuthorityStateStore.find_budget_admission(self, *, repository: str, issue_number: int, plan_contract_hash: str, plan_comment_id: int) → WorkflowBudgetAdmissionRecord | None`
- `IAuthorityStateStore.list_budget_admissions(self) → list[WorkflowBudgetAdmissionRecord]`
- `IAuthorityStateStore.reserve_budget_attempt(self, record: LLMBudgetAttemptRecord) → AuthorityWriteResult`
- `IAuthorityStateStore.settle_budget_attempt(self, attempt_key: str, *, status: str, actual_input_tokens: int | None, actual_output_tokens: int | None, outcome_code: str) → AuthorityWriteResult`
- `IAuthorityStateStore.get_budget_attempt(self, attempt_key: str) → LLMBudgetAttemptRecord | None`
- `IAuthorityStateStore.list_budget_attempts(self, *, admission_key: str | None=None) → list[LLMBudgetAttemptRecord]`
- `IAuthorityStateStore.put_planning_clarification(self, record: PlanningClarificationRecord, *, expected_version: int | None=None) → AuthorityWriteResult`
- `IAuthorityStateStore.get_planning_clarification(self, series_key: str) → PlanningClarificationRecord | None`
- `IAuthorityStateStore.find_active_planning_clarification(self, *, repository: str, issue_number: int) → PlanningClarificationRecord | None`
- `IAuthorityStateStore.find_latest_planning_clarification(self, *, repository: str, issue_number: int) → PlanningClarificationRecord | None`
- `IAuthorityStateStore.list_planning_clarifications(self) → list[PlanningClarificationRecord]`
- `IAuthorityStateStore.acquire_lease(self, record: AuthorityLeaseRecord, *, expected_version: int | None=None) → AuthorityWriteResult`
- `IAuthorityStateStore.get_lease(self, resource_key: str) → AuthorityLeaseRecord | None`
- `IAuthorityStateStore.list_leases(self) → list[AuthorityLeaseRecord]`
- `IAuthorityStateStore.release_lease(self, resource_key: str, *, owner_id: str, expected_version: int) → AuthorityWriteResult`
- `IAuthorityStateStore.authority_status(self) → dict[str, Any]`
- `IAuthorityStateStore.replace_reconcile_scan(self, operation_id: str, entries: list[ReconcileEntryRecord], *, scan_error_code: str | None=None) → AuthorityWriteResult`
- `IAuthorityStateStore.list_reconcile_entries(self, operation_id: str) → list[ReconcileEntryRecord]`
- `IAuthorityStateStore.classify_reconcile_entry(self, operation_id: str, object_type: str, object_key: str, *, classification: str, reason: str) → AuthorityWriteResult`
- `IAuthorityStateStore.complete_reconcile(self, operation_id: str, *, audit_epoch: int=0) → AuthorityWriteResult`
- Typ `IStateDiagnostics` · Basistypen `ABC`
- `IStateDiagnostics.status(self) → StateStoreStatus`
- `IStateDiagnostics.dump(self) → dict[str, Any]`
- `IStateDiagnostics.backup(self, destination: Path) → Path`
- `IStateDiagnostics.restore(self, source: Path, *, audit_epoch: int=0, supersede_operation_id: str | None=None, reason: str | None=None) → RestoreOperationRecord`
- `IStateDiagnostics.list_restore_operations(self) → list[RestoreOperationRecord]`
- Typ `IRetentionStateStore` · Basistypen `ABC`
- `IRetentionStateStore.catalog(self) → dict[str, tuple[str, ...]]`
- `IRetentionStateStore.snapshot(self, table: str) → RetentionTableSnapshot`
- `IRetentionStateStore.register_managed_backup(self, record: ManagedBackupRecord) → bool`
- `IRetentionStateStore.list_managed_backups(self) → list[ManagedBackupRecord]`
- `IRetentionStateStore.emergency_stop(self) → bool`
- Typ `IRetentionExecutionStore` · Basistypen `ABC`
- `IRetentionExecutionStore.get_category_state(self, category_id: str) → RetentionCategoryStateRecord | None`
- `IRetentionExecutionStore.list_category_states(self) → list[RetentionCategoryStateRecord]`
- `IRetentionExecutionStore.transition_category(self, *, category_id: str, category_digest: str, profile_role_digest: str, state: str, reason: str, evidence_digest: str | None=None, grant_cutoff_utc: datetime | None=None, activated_at: datetime | None=None) → AuthorityWriteResult`
- `IRetentionExecutionStore.set_emergency_stop(self, enabled: bool, *, reason: str) → AuthorityWriteResult`
- `IRetentionExecutionStore.execute_score_derivations(self, *, plan_digest: str, category_digest: str, profile_role_digest: str, cutoff_utc: datetime, anchor: str, object_ids: tuple[str, ...], field_classification: Mapping[str, str], payload_classification: Mapping[str, str], reason: str) → RetentionExecutionRecord`
- `IRetentionExecutionStore.get_execution(self, plan_digest: str) → RetentionExecutionRecord | None`
- `IRetentionExecutionStore.list_executions(self, category_id: str | None=None) → list[RetentionExecutionRecord]`
- Typ `IPromptRiskAnalyzer` · Basistypen `ABC`
- `IPromptRiskAnalyzer.inspect_issue_text(self, *, issue_number: int, title: str, body: str, correlation_id: str) → dict[str, Any]`
- `IPromptRiskAnalyzer.inspect_text(self, *, issue_number: int, source: str, text: str, correlation_id: str) → dict[str, Any]`
- Typ `IExternalEventSink` · Basistypen `ABC`
- `IExternalEventSink.on_event(self, event: Any) → None`
- Typ `IExternalTrigger` · Basistypen `ABC`
- `IExternalTrigger.register(self, bus: Any) → None`
- Typ `IDashboardRenderer` · Basistypen `ABC`
- `IDashboardRenderer.render_page(self, page: str, data: dict[str, Any]) → str`
- `IDashboardRenderer.get_api_data(self, endpoint: str, **params: Any) → dict[str, Any]`
- Typ `IProjectRegistry` · Basistypen `ABC`
- `IProjectRegistry.list_projects(self) → list[Any]`
- `IProjectRegistry.get_config(self, project_id: str) → Any`
- Typ `ISystemDiagnostics`
- `ISystemDiagnostics.command(self, name: str) → AbstractContextManager[None]`
- `ISystemDiagnostics.outcome(self, name: str) → None`
- `ISystemDiagnostics.gate(self, gate: int | str, status: str | None) → None`
- `ISystemDiagnostics.snapshot(self, attempt: str | None, *, details: bool) → dict[str, Any]`
- `ISystemDiagnostics.close(self) → None`

</details>

## samuel/core/review.py

Validiert das gebundene strukturierte Reviewresultat für den bewerteten Kandidaten.

**Übergaben im Code**

- `render_change_context` ruft `scrub_secrets(context)` in [bus.py](kern.md#samuelcorebuspy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `classify_review_contract_error(error: ValueError) → str`
- `text_digest(value: str) → str`
- `_canonical_text(value: object, field: str, *, limit: int=4096) → str`
- `_digest(value: object, field: str) → str`
- Typ `ReviewSchemaError` · Basistypen `ValueError`
- `ReviewSchemaError.__init__(self, location: str, expected: frozenset[str], value: object) → None`
- `_closed_object(value: object, fields: frozenset[str], name: str) → dict[str, Any]`
- `_reject_duplicate_pairs(pairs: list[tuple[str, Any]]) → dict[str, Any]`
- Typ `ReviewFinding`
    - Deklarierte Felder: `severity: ReviewFindingSeverity`, `code: str`, `summary: str`.
- `ReviewFinding.__post_init__(self) → None`
- `ReviewFinding.as_dict(self) → dict[str, str]`
- Klassenmethode `ReviewFinding.from_dict(cls, value: object) → ReviewFinding`
- Typ `ReviewDecision`
    - Deklarierte Felder: `schema_version: int`, `decision: ReviewDecisionValue`, `subject: EvaluationSubject`, `diff_sha256: str`, `policy_version: str`, `policy_digest: str`, `tool_kind: str`, `tool_name: str`, `prompt_sha256: str`, `findings: tuple[ReviewFinding, ...]`, `producer_model: str`.
- `ReviewDecision.__post_init__(self) → None`
- `ReviewDecision.as_dict(self) → dict[str, Any]`
- `parse_review_decision(raw: str, *, expected_subject: EvaluationSubject, expected_diff_sha256: str, expected_prompt_sha256: str, expected_tool_kind: str, expected_tool_name: str, producer_model: str=…) → ReviewDecision`
- `render_change_context(*, title: str, context: str, comparison: RevisionComparison, subject: EvaluationSubject) → str`

</details>

## samuel/core/security_policy.py

Enthält die gemeinsam verwendeten Muster und Einstufungen für begrenzte Sicherheitssignale.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `SecretRule`
    - Deklarierte Felder: `rule_id: str`, `detector: Pattern[str]`, `disposition: SecretDisposition`, `severity: str`, `scan: bool`, `redactor: Pattern[str] | None`.
- `redact_secrets(text: str, replacement: str=…) → str`
- `normalize_prompt_signal_text(text: str) → str`

</details>

## samuel/core/types.py

Stellt gemeinsame Datentypen für Modellantworten, Prüfergebnisse, Codekontext und weitere Übergaben bereit.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `Label`
    - Deklarierte Felder: `id: int`, `name: str`.
- Typ `Issue`
    - Deklarierte Felder: `number: int`, `title: str`, `body: str`, `state: str`, `labels: list[Label]`.
- Typ `Comment`
    - Deklarierte Felder: `id: int`, `body: str`, `user: str`, `created_at: str`, `updated_at: str`.
- Typ `SCMLabelEvent`
    - Deklarierte Felder: `source_id: str`, `label: str`, `actor: str`, `actor_type: str`, `timestamp: str`, `operation: str`.
- `SCMLabelEvent.__post_init__(self) → None`
- Typ `PR`
    - Deklarierte Felder: `id: int`, `number: int`, `title: str`, `html_url: str`, `state: str`, `merged: bool`.
- Typ `SCMActivity`
    - Deklarierte Felder: `event: str`, `number: int`, `timestamp: str`, `title: str`, `url: str`, `actor: str`, `actor_type: str`, `object_id: int | str | None`.
- `SCMActivity.__post_init__(self) → None`
- Eigenschaft `SCMActivity.activity_id → str`
- `canonical_scm_timestamp(value: str) → str`
- `scm_timestamp_at_or_after(value: str, boundary: str) → bool`
- Typ `LLMResponse`
    - Deklarierte Felder: `text: str`, `input_tokens: int`, `output_tokens: int`, `cached_tokens: int`, `reasoning_tokens: int`, `stop_reason: str`, `model_used: str`, `latency_ms: int`, `usage_reported: bool`, `structured: dict | None`.
- `is_truncated_stop_reason(reason: str | None) → bool`
- Typ `GateContext`
    - Deklarierte Felder: `issue_number: int`, `branch: str`, `changed_files: list[str]`, `diff: str`, `plan_comment: str | None`, `pr_url: str | None`, `project_root: Path | None`, `path_risk_configured: bool`, `subject: EvaluationSubject | None`, `correlation_id: str`, `max_quality_file_bytes: int`, `read_candidate_file: Callable[[str], str | None] | None`, `acceptance_evidence: dict | None`, `acceptance_contract: dict | None`, `architecture_policy: dict | None`.
- Typ `GateResult`
    - Deklarierte Felder: `gate: int | str`, `passed: bool | None`, `reason: str`, `owasp_risk: str | None`, `subject: EvaluationSubject | None`, `executed: bool`, `status: GateStatus | None`, `reason_code: str | None`, `authority: GateAuthority | None`, `tool: dict[str, Any] | None`.
- `GateResult.__post_init__(self) → None`
- Typ `AuditQuery`
    - Deklarierte Felder: `issue: int | None`, `correlation_id: str | None`, `owasp_risk: str | None`, `event_name: str | None`, `since: datetime | None`, `until: datetime | None`, `limit: int`.
- Typ `SkeletonEntry`
    - Deklarierte Felder: `name: str`, `kind: str`, `file: str`, `line_start: int`, `line_end: int`, `calls: list[str]`, `called_by: list[str]`, `language: str`.
- Typ `HealCommand`
    - Deklarierte Felder: `issue: int`, `failure_type: str`, `context: dict`, `attempt: int`.
- Typ `WorkflowCheckpoint`
    - Deklarierte Felder: `issue: int`, `phase: str`, `step: str`, `state: dict`.
- `safe_int(value: object, default: int=0) → int`
- `safe_float(value: object, default: float=0.0) → float`
- `strip_html(text: str) → str`
- `validate_comment(body: str, comment_type: str, *, required_fields: dict[str, list[str]] | None=None) → list[str]`
- `canonical_digest(value: Any) → str`
- `_text(value: object, field: str, *, limit: int=4096) → str`
- `_digest(value: object, field: str) → str`
- `_positive_int(value: object, field: str) → int`
- Typ `VerificationAuthority`
    - Deklarierte Felder: `issue_number: int`, `plan_comment_id: int`, `contract_hash: str`, `approval_source_id: str`, `approval_actor: str`, `approval_method: str`.
- `VerificationAuthority.__post_init__(self) → None`
- `VerificationAuthority.as_dict(self) → dict[str, Any]`
- Klassenmethode `VerificationAuthority.from_dict(cls, value: dict[str, Any]) → VerificationAuthority`
- Typ `VerificationCriterion`
    - Deklarierte Felder: `criterion_id: str`, `tag: str`, `text: str`.
- `VerificationCriterion.__post_init__(self) → None`
- `VerificationCriterion.as_dict(self) → dict[str, str]`
- Klassenmethode `VerificationCriterion.from_dict(cls, value: dict[str, Any]) → VerificationCriterion`
- Typ `VerificationRequest`
    - Deklarierte Felder: `request_key: str`, `request_nonce: str`, `authorized_at: str`, `subject: EvaluationSubject`, `authority: VerificationAuthority`, `criteria: tuple[VerificationCriterion, ...]`, `policy_binding: dict[str, Any]`, `provider_profile: str`, `provider_profile_digest: str`, `consumer_mode: Literal['passive_candidate', 'reference_worker']`, `schema: str`, `purpose: Literal['acceptance_verification']`, `mutation_authority: Literal['none']`.
- `VerificationRequest.__post_init__(self) → None`
- Statische Methode `VerificationRequest.derive_key(*, request_nonce: str, authorized_at: str, subject: EvaluationSubject, authority: VerificationAuthority, criteria: tuple[VerificationCriterion, ...], policy_binding: dict[str, Any], provider_profile: str, provider_profile_digest: str, consumer_mode: Literal['passive_candidate', 'reference_worker']) → str`
- Klassenmethode `VerificationRequest.build(cls, *, request_nonce: str, authorized_at: str, subject: EvaluationSubject, authority: VerificationAuthority, criteria: tuple[VerificationCriterion, ...], policy_binding: dict[str, Any], provider_profile: str, provider_profile_digest: str, consumer_mode: Literal['passive_candidate', 'reference_worker']) → VerificationRequest`
- `VerificationRequest.as_dict(self) → dict[str, Any]`
- Klassenmethode `VerificationRequest.from_dict(cls, value: dict[str, Any]) → VerificationRequest`
- Typ `ProviderRunReference`
    - Deklarierte Felder: `provider: str`, `repository: str`, `run_id: str`, `attempt: int`, `request_key: str`, `schema: str`.
- `ProviderRunReference.__post_init__(self) → None`
- `ProviderRunReference.as_dict(self) → dict[str, Any]`
- Klassenmethode `ProviderRunReference.from_dict(cls, value: dict[str, Any]) → ProviderRunReference`
- Typ `ProviderDispatchResult`
    - Deklarierte Felder: `state: DispatchState`, `reference: ProviderRunReference | None`, `reason_code: str`.
- `ProviderDispatchResult.__post_init__(self) → None`
- Typ `ProviderCriterionEvidence`
    - Deklarierte Felder: `criterion_id: str`, `tag: str`, `status: Literal['passed', 'failed', 'missing_evidence', 'error']`, `reason: str`, `evidence_digest: str`.
- `ProviderCriterionEvidence.__post_init__(self) → None`
- `ProviderCriterionEvidence.as_dict(self) → dict[str, str]`
- Klassenmethode `ProviderCriterionEvidence.from_dict(cls, value: dict[str, Any]) → ProviderCriterionEvidence`
- Typ `ProviderEvidence`
    - Deklarierte Felder: `request_key: str`, `subject: EvaluationSubject`, `reference: ProviderRunReference`, `provider_profile_digest: str`, `workflow_digest: str`, `tool_digest: str`, `environment_digest: str`, `issuer: str`, `issued_at: str`, `expires_at: str`, `nonce: str`, `criteria: tuple[ProviderCriterionEvidence, ...]`, `integrity: dict[str, Any]`, `schema: str`, `mutation_authority: Literal['none']`.
- `ProviderEvidence.__post_init__(self) → None`
- `ProviderEvidence.unsigned_dict(self) → dict[str, Any]`
- `ProviderEvidence.as_dict(self) → dict[str, Any]`
- Klassenmethode `ProviderEvidence.from_dict(cls, value: dict[str, Any]) → ProviderEvidence`
- Eigenschaft `ProviderEvidence.evidence_digest → str`
- Typ `VerificationProgress`
    - Deklarierte Felder: `request: VerificationRequest`, `status: Literal['dispatch_unknown', 'running', 'evidence_ready', 'blocked']`, `reason_code: str`, `reference: ProviderRunReference | None`, `evidence: ProviderEvidence | None`.
- Eigenschaft `VerificationProgress.pending → bool`
- Typ `ExecutionProviderError` · Basistypen `RuntimeError`
- `ExecutionProviderError.__init__(self, code: str, message: str)`

</details>

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#core-verträge-daten-und-prüfungen) |
