# Core, Nachrichtenbus und Verdrahtung

<!-- Pfadanzeige -->
[Startseite](../../index.md) → [Integrieren und entwickeln](../index.md) → [Modulverzeichnis des Produktpakets](index.md) → **Core, Nachrichtenbus und Verdrahtung**
<!-- /Pfadanzeige -->

Commands fordern eine Handlung an. Events melden einen Zustand. Der Bootstrap registriert die Empfänger; der Bus übergibt die jeweilige Nachricht.

[Zur fachlichen Anleitung](../architecture.md) · [Gesamtes Modulverzeichnis](index.md)

## samuel/core/__init__.py

Kennzeichnet den Paketnamensraum `samuel.core`.

## samuel/core/bootstrap.py

Verbindet Bus, Handler, Adapter und wirksame Konfiguration beim Prozessstart.

**Wo ein neuer Adapter wirksam wird.** `config_path` bezeichnet die Konfiguration, `project_root` das Zielprojekt. Hier werden die passenden Adapter aufgebaut, den Fachkomponenten übergeben und ihre Befehle und Ereignisse am Bus registriert. Der Rückgabewert `Bus` ist der Einstieg für die aufrufende CLI oder den Dienst. Ob gespeicherte Arbeit beim Start automatisch aufgenommen wird, hängt unter anderem vom Parameter `auto_resume` und der Resume-Konfiguration ab.

**Übergaben im Code**

- `bootstrap` ruft `FileConfig(config_path)` in [config.py](laufzeit.md#samuelcoreconfigpy) auf.
- `_build_git_transport_auth` ruft `HttpGitTransportAuth(scm.repository_identity, username, auth)` in [__init__.py](scm.md#samueladaptersgit_transport__init__py) auf.
- `_build_scm_adapter` ruft `StaticTokenAuth(scm_config.token)` in [static_token.py](adapter.md#samueladaptersauthstatic_tokenpy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_decode_dotenv_value(raw: str) → str`
- `_load_dotenv(path: Path) → None`
- `_resolve_project_root(config_path: str | Path, project_root: str | Path | None) → Path`
- `_build_scm_adapter(scm_config: SCMConfig, project_root: Path | None=None, *, request_timeout: float=60.0, auth_provider: IAuthProvider | None=None) → IVersionControl`
- `_build_git_transport_auth(scm_config: SCMConfig, scm: IVersionControl, auth: IAuthProvider) → IGitTransportAuth`
- `bootstrap(config_path: str | Path='config', project_root: str | Path | None=None, *, auto_resume: bool=True, maintenance_only: bool=False, log_level_override: str | None=None) → Bus`

</details>

## samuel/core/bus.py

Stellt Commands dem registrierten Handler zu und verteilt Events an ihre Abonnenten. Middleware verarbeitet Aufrufe auf dem Zustellweg.

**Vom Sender zum Empfänger.** `send(command)` sucht anhand von `command.name` den registrierten Handler, übergibt ihm das Command und reicht dessen Ergebnis zurück. Fehlt der Handler, wird `UnhandledCommand` veröffentlicht. Bei `publish(event)` erhalten alle Abonnenten des Ereignisnamens und die allgemeinen Abonnenten das Ereignis. Schlägt ein Empfänger fehl, können weitere Empfänger weiterarbeiten. Die konfigurierte Dead-Letter-Queue hält die fehlgeschlagene Zustellung für die Diagnose fest.

**Übergaben im Code**

- `Bus.close` ruft `detach_audit_diagnostics(self.audit_diagnostic_handler)` in [logging.py](kern.md#samuelcoreloggingpy) auf.
- `audit_record` ruft `AuditEvent(payload=…)` in [events.py](kern.md#samuelcoreeventspy) auf.
- `scrub_secrets` ruft `redact_secrets(text)` in [security_policy.py](vertraege.md#samuelcoresecurity_policypy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `HandledCommandFailure`
    - Deklarierte Felder: `error_class: HandledCommandErrorClass`, `reason_code: str`, `correlation_id: str`, `command_name: str`, `issue: int | None`.
- `HandledCommandFailure.__bool__(self) → bool`
- Typ `DeadLetterQueue`
- `DeadLetterQueue.__init__(self, path: Path | None=None)`
- `DeadLetterQueue.record(self, *, event_name: str, payload: dict, error: str, stack: str=…, handler: str=…, correlation_id: str | None=None) → str`
- `DeadLetterQueue.list(self, limit: int | None=None) → list[dict]`
- `DeadLetterQueue.get(self, entry_id: str) → dict | None`
- Typ `Bus`
- `Bus.__init__(self) → None`
- `Bus.close(self) → None`
- `Bus.add_middleware(self, mw: Middleware) → None`
- `Bus.subscribe(self, event_name: str, handler: Handler) → None`
- `Bus.register_command(self, command_name: str, handler: Handler) → None`
- `Bus.has_handler(self, command_name: str) → bool`
- `Bus.publish(self, event: Event) → Any`
- `Bus._dead_letter(self, msg: Event | Command, handler: Handler, exc: Exception, *, wildcard: bool=False) → None`
- `Bus.send(self, command: Command) → Any`
- `Bus._run_through_middlewares(self, msg: Event | Command, final: Callable[[Event | Command], Any]) → Any`
- Typ `IdempotencyStore`
- `IdempotencyStore.__init__(self, path: Path | None=None, ttl_hours: int=24)`
- `IdempotencyStore.has_key(self, key: str) → bool`
- `IdempotencyStore.set_key(self, key: str) → None`
- `IdempotencyStore.processing_key(self, key: str) → Iterator[bool]`
- `IdempotencyStore._evict(self) → None`
- `IdempotencyStore._persist(self) → None`
- Typ `IdempotencyMiddleware`
- `IdempotencyMiddleware.__init__(self, store: IdempotencyStore | None=None)`
- `IdempotencyMiddleware.__call__(self, msg: Event | Command, next_: Callable) → Any`
- `scrub_secrets(text: str) → str`
- `_scrub_payload(payload: dict[str, Any]) → dict[str, Any]`
- `audit_record(msg: Event | Command, duration_ms: float, error: str | None=None) → AuditEvent`
- Typ `AuditMiddleware`
- `AuditMiddleware.__init__(self, sink: Any | None=None)`
- `AuditMiddleware.__call__(self, msg: Event | Command, next_: Callable) → Any`
- `AuditMiddleware._write_audit(self, msg: Event | Command, duration_ms: float, error: str | None) → None`
- Typ `ErrorMiddleware`
- `ErrorMiddleware.__init__(self, bus: Any | None=None)`
- `ErrorMiddleware.__call__(self, msg: Event | Command, next_: Callable) → Any`
- Klassenmethode `ErrorMiddleware._command_failure(cls, msg: Command, exc: Exception) → HandledCommandFailure`
- Statische Methode `ErrorMiddleware._command_issue(msg: Command) → int | None`
- `ErrorMiddleware._publish_command_diagnostic(self, msg: Command, exc: Exception, failure: HandledCommandFailure) → None`
- `ErrorMiddleware._publish_command_abort(self, msg: Command, exc: Exception, failure: HandledCommandFailure) → None`
- Typ `MetricsMiddleware`
- `MetricsMiddleware.__init__(self) → None`
- `MetricsMiddleware.__call__(self, msg: Event | Command, next_: Callable) → Any`

</details>

## samuel/core/commands.py

Definiert die Nachrichtenfelder für angeforderte Handlungen. Die Zustellung erfolgt über den Command-Bus.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_uuid() → str`
- Typ `Command`
    - Deklarierte Felder: `name: str`, `payload: dict`, `idempotency_key: str | None`, `correlation_id: str | None`.
- Typ `ScanIssuesCommand` · Basistypen `Command`
    - Deklarierte Felder: `name: str`.
- Typ `PlanIssueCommand` · Basistypen `Command`
    - Deklarierte Felder: `name: str`, `issue_number: int`, `clarification_continuation_authorized: bool`.
- Typ `ReplanIssueCommand` · Basistypen `Command`
    - Deklarierte Felder: `name: str`, `issue_number: int`, `reason: str`.
- Typ `ImplementCommand` · Basistypen `Command`
    - Deklarierte Felder: `name: str`, `issue_number: int`.
- Typ `CreatePRCommand` · Basistypen `Command`
    - Deklarierte Felder: `name: str`, `issue_number: int`, `branch: str`, `base: str`, `subject: EvaluationSubject | None`.
- Typ `SubmitCandidateCommand` · Basistypen `Command`
    - Deklarierte Felder: `name: str`, `issue_number: int`, `head_sha: str`.
- Typ `RequestCandidateVerificationCommand` · Basistypen `Command`
    - Deklarierte Felder: `name: str`, `issue_number: int`, `head_sha: str`, `new_request: bool`.
- Typ `ScoreCommand` · Basistypen `Command`
    - Deklarierte Felder: `name: str`, `issue_number: int`.
- Typ `EvaluateCommand` · Basistypen `Command`
    - Deklarierte Felder: `name: str`, `issue_number: int`.
- Typ `HealCommand` · Basistypen `Command`
    - Deklarierte Felder: `name: str`.
- Typ `ReviewCommand` · Basistypen `Command`
    - Deklarierte Felder: `name: str`.
- Typ `HealthCheckCommand` · Basistypen `Command`
    - Deklarierte Felder: `name: str`.
- Typ `ReloadConfigCommand` · Basistypen `Command`
    - Deklarierte Felder: `name: str`.
- Typ `ShutdownCommand` · Basistypen `Command`
    - Deklarierte Felder: `name: str`.
- Typ `BuildContextCommand` · Basistypen `Command`
    - Deklarierte Felder: `name: str`.
- Typ `RunQualityCommand` · Basistypen `Command`
    - Deklarierte Felder: `name: str`.
- Typ `VerifyACCommand` · Basistypen `Command`
    - Deklarierte Felder: `name: str`, `subject: EvaluationSubject | None`.
- Typ `ChangelogCommand` · Basistypen `Command`
    - Deklarierte Felder: `name: str`.
- Typ `CheckRetentionCommand` · Basistypen `Command`
    - Deklarierte Felder: `name: str`.
- Typ `ResumePendingCommand` · Basistypen `Command`
    - Deklarierte Felder: `name: str`.
- `create_command(name: str, payload: dict | None=None, **kwargs: Any) → Command`

</details>

## samuel/core/errors.py

Definiert gemeinsame Fehlerklassen, damit Aufrufer Fehlerursachen gezielt behandeln können.

Die Gate-Diagnose ordnet den gemeldeten Fehler einer Ursache und einem nächsten Schritt zu. Sie unterscheidet beispielsweise einen veralteten Branch von fehlender Git-Historie.

**Übergaben im Code**

- `describe_diagnostic` ruft `read_permission_diagnostic(permission)` in [permission_diagnostics.py](vertraege.md#samuelcorepermission_diagnosticspy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `AgentAbort` · Basistypen `Exception`
- `AgentAbort.__init__(self, message: str, gate: int | str | None=None, issue: int | None=None)`
- Typ `SecurityViolation` · Basistypen `Exception`
- Typ `GitTransportAuthError` · Basistypen `Exception`
- `GitTransportAuthError.__init__(self, code: str, message: str)`
- Typ `GateFailed` · Basistypen `Exception`
- `GateFailed.__init__(self, gate: int | str, reason: str, owasp_risk: str | None=None)`
- Typ `ProposalError` · Basistypen `ValueError`
- Typ `SCMRevisionError` · Basistypen `Exception`
- `SCMRevisionError.__init__(self, code: str, message: str, *, subject: EvaluationSubject | None=None)`
- Typ `SubjectTooLargeError` · Basistypen `SCMRevisionError`
- `SubjectTooLargeError.__init__(self, limit_bytes: int)`
- Typ `CandidateFileTooLargeError` · Basistypen `SCMRevisionError`
- `CandidateFileTooLargeError.__init__(self, limit_bytes: int)`
- Typ `ProviderUnavailable` · Basistypen `Exception`
- `ProviderUnavailable.__init__(self, provider: str, reason: str=…, *, category: str=…, code: str=…, status: int | None=None, retryable: bool=False)`
- `gate_diagnostic_code(gate: str, reason: object) → str`
- `describe_diagnostic(*, logger: str, reason: str, category: str, event_name: str=…, gate: str=…, permission: object=None) → dict[str, Any]`
- `_diagnostic_description(problem_type: str, title: str, cause: str, impact: str, next_steps: list[str]) → dict[str, Any]`

</details>

## samuel/core/events.py

Definiert Nachrichten für eingetretene Ereignisse einschließlich ihrer Nutzdaten.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_now() → datetime`
- `_uuid() → str`
- Typ `Event`
    - Deklarierte Felder: `name: str`, `payload: dict`, `ts: datetime`, `source: str`, `event_version: int`, `correlation_id: str`, `causation_id: str | None`.
- Typ `IssueReady` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `PlanCreated` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `PlanValidated` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `PlanBlocked` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `ClarificationRequested` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `ClarificationWaiting` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `ClarificationAccepted` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `ClarificationSuperseded` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `PlanPosted` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `PlanReplanRejected` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `PlanRevoked` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `PlanApproved` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `PlanFeedbackReceived` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `PlanRetry` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `PlanRetryEvaluated` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `PlanRevised` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `CodeGenerated` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `QualityPassed` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `QualityFailed` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `GatesPassed` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `GateEvaluationCompleted` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `GateEvaluationUnavailable` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `CandidateVerificationPending` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `CandidateEvaluationCompleted` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `CandidateEvaluationFailed` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `CandidateSubmissionRejected` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `ProviderVerificationRequested` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `ProviderVerificationPending` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `ProviderVerificationBlocked` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `ProviderGateEvaluationCompleted` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `AuthorityReconcileRequired` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `ResumeAttempted` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `ResumeCompleted` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `ResumeBlocked` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `ScoreObserved` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `PRCreated` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `PRCreationFailed` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `EvaluationSubjectInvalidated` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `PRMerged` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `ReviewCompleted` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `ReviewBlocked` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `MergeOutcomeUnknown` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `IssueOpened` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `IssueClosed` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `IssueCommented` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `PullRequestOpened` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `PullRequestMerged` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `PullRequestClosed` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `TestRunCompleted` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `PlanContextLoaded` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `ACVerified` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `ACFailed` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `ACManualPending` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `PlanPreCheckCompleted` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `ScopeCreepDetected` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `PromptInjectionRiskDetected` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `SecretRiskDetected` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `OutOfScopeDiff` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `PlanComplexityWarn` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `GateFailedEvent` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `Scored` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `EvalCompleted` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `EvalFailed` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `WorkflowBlocked` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `WorkflowAborted` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `LLMUnavailable` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `TokenLimitHit` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `WorkflowBudgetAdmitted` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `LLMBudgetAttemptReserved` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `LLMBudgetAttemptSettled` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `LLMBudgetBlocked` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `ConfigReloaded` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `DiagnosticRaised` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `TamperDetected` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `UnauthorizedChange` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `IntegrityViolation` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `ConfigChanged` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `CommandDeduplicated` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `UnhandledCommand` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `AuditEvent` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `SecurityTripwireTriggered` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `PreCommitCheckCompleted` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `StartupBlocked` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `ProviderCircuitOpen` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `CheckpointSaved` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `LLMCallCompleted` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `LockfileChanged` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `UnresolvedSymbol` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `QualityCheckCompleted` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `HealingFailed` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `HealingClassified` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `HealingSuggested` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `HealingAttemptStarted` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `HealingAttemptCompleted` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `HealingAborted` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `ImplementationFailed` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `ConfigValidationFailed` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `ProviderFallbackUsed` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `BranchCreated` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `BranchDeleted` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `SkeletonRebuilt` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `QualityRetry` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `IssueSkipped` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.
- Typ `HookIntegrityFailed` · Basistypen `Event`
    - Deklarierte Felder: `name: str`.

</details>

## samuel/core/git.py

Führt Git-Operationen für Arbeitszweig, Änderungskandidat und Remote-Übertragung aus.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `git_process_environment(overrides: Mapping[str, str] | None=None, *, strip_path_overrides: bool=False) → dict[str, str]`
- `git_configuration_safe(cwd: Path | None, environment: Mapping[str, str]) → bool`
- `_run(args: list[str], cwd: Path | None=None, *, log_failure: bool=True, environment: Mapping[str, str] | None=None, strip_path_overrides: bool=False) → tuple[bool, str]`
- `_remote_run(args: list[str], cwd: Path | None, transport_auth: IGitTransportAuth | None, operation: Literal['fetch', 'push']) → tuple[bool, str]`
- `current_branch(cwd: Path | None=None) → str`
- `head_sha(cwd: Path | None=None) → str`
- `index_tree(cwd: Path | None=None) → str`
- `revision_tree(revision: str=…, cwd: Path | None=None) → str`
- `revision_parent(revision: str=…, cwd: Path | None=None) → str`
- `worktree_clean(cwd: Path | None=None) → bool`
- `status_porcelain(cwd: Path | None=None) → str | None`
- `staged_candidate_clean(cwd: Path | None=None) → bool`
- `git_control_plane_paths(cwd: Path) → tuple[Path, ...]`
- `prepare_branch_at_head(name: str, expected_head: str, cwd: Path | None=None, *, transport_auth: IGitTransportAuth | None=None) → bool`
- `create_branch(name: str, base: str=…, cwd: Path | None=None, *, transport_auth: IGitTransportAuth | None=None) → bool`
- `stage_files(files: list[str], cwd: Path | None=None) → bool`
- `commit(message: str, cwd: Path | None=None, author_name: str | None=None, author_email: str | None=None) → bool`
- `_resolve_commit_identity(author_name: str | None=None, author_email: str | None=None) → tuple[str, str] | None`
- `commit_tree_transaction(message: str, *, expected_parent: str, expected_tree: str, cwd: Path, author_name: str | None=None, author_email: str | None=None, signing_required: bool=False, signing_key: str | None=None) → str`
- `push(branch: str, cwd: Path | None=None, *, transport_auth: IGitTransportAuth | None=None) → bool`
- `checkout(branch: str, cwd: Path | None=None) → bool`
- `changed_files(base: str=…, cwd: Path | None=None) → list[str]`
- `diff_text(base: str=…, cwd: Path | None=None) → str`

</details>

## samuel/core/git_remote.py

Prüft und normalisiert die Repositoryidentität für HTTP-Git ohne Zugangsdaten in der Adresse.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `parse_http_url(value: str, *, code: str) → SplitResult`
- `endpoint(parsed: SplitResult) → tuple[str, str, int]`
- `canonical_repository_url(value: str) → str`

</details>

## samuel/core/http_client.py

Kapselt HTTP-Aufrufe und ihre Fehlerbehandlung für Produktkomponenten.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `HttpClientConfig`
- `HttpClientConfig.__init__(self, config: dict[str, Any] | None=None) → None`
- `HttpClientConfig.build_ssl_context(self) → ssl.SSLContext | None`
- `HttpClientConfig.build_opener(self) → urllib.request.OpenerDirector`
- `http_request(method: str, url: str, data: dict | None=None, headers: dict[str, str] | None=None, *, config: HttpClientConfig | None=None, retries: int | None=None, timeout: int | None=None) → dict | list | None`

</details>

## samuel/core/issue_context.py

Bereitet Informationen zum Issue als Kontext für nachfolgende Arbeitsschritte auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `WorkflowContext`
    - Deklarierte Felder: `issue_number: int`, `correlation_id: str | None`, `budget_admission_key: str | None`.
- `issue_scope(issue_number: int, correlation_id: str | None=None, budget_admission_key: str | None=None) → Iterator[None]`
- `current_issue() → int | None`
- `current_workflow_correlation() → str | None`
- `current_budget_admission() → str | None`

</details>

## samuel/core/lockfiles.py

Liest Abhängigkeitsdateien und ermittelt Änderungen im Vergleich der Stände.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `is_lockfile(name: str) → bool`
- `_names_from_lines(lockfile_name: str, lines: list[str]) → set[str]`
- `parse_lockfile(name: str, content: str) → set[str]`
- `added_removed_from_diff(diff_text: str) → dict[str, set[str]]`
- `read_current_lockfile_packages(project_root: Path) → set[str]`

</details>

## samuel/core/logging.py

Richtet die Protokollierung des Produktprozesses ein.

**Übergaben im Code**

- `AuditDiagnosticHandler.emit` ruft `describe_diagnostic(logger=record.name, reason=reason, category=category, event_name=…, permission=…)` in [errors.py](kern.md#samuelcoreerrorspy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `AuditDiagnosticHandler` · Basistypen `logging.Handler`
- `AuditDiagnosticHandler.__init__(self, bus: Any) → None`
- Statische Methode `AuditDiagnosticHandler._category(logger_name: str) → str`
- Statische Methode `AuditDiagnosticHandler._source_file(pathname: str) → str`
- `AuditDiagnosticHandler.emit(self, record: logging.LogRecord) → None`
- `attach_audit_diagnostics(bus: Any) → AuditDiagnosticHandler`
- `detach_audit_diagnostics(handler: AuditDiagnosticHandler | None=None) → None`
- `setup_logging(level: str=…, log_file: str | None=None, max_log_size_mb: int=10) → None`

</details>

## samuel/core/process_environment.py

Baut eingeschränkte Prozessumgebungen für die Ausführung von Kandidatencode auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `verifier_executable_path(executable: str | None) → str`
- `_private_directory(path: Path) → str`
- `verifier_process_environment(executable: str | None=None) → Iterator[Mapping[str, str]]`

</details>

## samuel/core/project_files.py

Iteriert die vom jeweiligen Arbeitsgang unterstützten Projektdateien.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `iter_project_files(root: Path | str, *, extensions: Iterable[str] | None=None, max_size_kb: int | None=None, exclude_dirs: Iterable[str] | None=None, exclude_files: Iterable[str] | None=None, follow_symlinks: bool=False, strict: bool=False) → Iterator[Path]`
- `list_project_files(root: Path | str, **kwargs: Any) → list[Path]`
- `allowed_path(root: Path, rel: str, exclude: Iterable[str] | None=None) → bool`
- `source_text(root: Path, rel: str, exclude: Iterable[str] | None=None) → str | None`
- `excerpt_line(line: str) → str`
- `text_overview(lines: list[str], keywords: Iterable[str]=()) → str`

</details>

## samuel/core/prompts/analyst.md

Aufgabenvorlage für Issue-Analyse in der Promptbibliothek.

## samuel/core/prompts/docs_writer.md

Vorlage für Dokumentationsaufgaben in der Promptbibliothek.

## samuel/core/prompts/healer.md

Anweisungsvorlage für den begrenzten Reparaturversuch.

## samuel/core/prompts/log_analyst.md

Vorlage für Auswertungsaufgaben; die passive Evaluation löst allein keinen Modellaufruf aus.

## samuel/core/prompts/planner.md

Ausgelieferte Planungsvorlage für Umfang, Vorgehen und Akzeptanzkriterien.

## samuel/core/prompts/reviewer.md

Vorlage für das strukturierte Review des Änderungskandidaten.

## samuel/core/prompts/senior_python.md

Ausgelieferte Implementierungsvorlage für strukturierte Codeänderungen.

## samuel/core/quality_params.py

Ordnet Größenangaben lokaler Modelle für die Qualitätsdiagnose ein.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `parse_param_size_b(model_name: str) → float | None`
- `check_local_model_size(provider: str, model: str, min_b: float=…, local_providers: frozenset[str]=…) → dict | None`

</details>

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#core-nachrichtenbus-und-verdrahtung) |
