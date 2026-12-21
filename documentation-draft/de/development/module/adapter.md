# Webzugriff, Audit und Ereignisausgabe

<!-- Pfadanzeige -->
[Startseite](../../index.md) → [Integrieren und entwickeln](../index.md) → [Modulverzeichnis des Produktpakets](index.md) → **Webzugriff, Audit und Ereignisausgabe**
<!-- /Pfadanzeige -->

HTTP-Adapter vermitteln Anfragen an den Fachpfad. Audit-Sinks und Benachrichtigungsadapter empfangen Ereignisse und liefern sie an die konfigurierten Ziele.

[Zur fachlichen Anleitung](../extensions.md) · [Gesamtes Modulverzeichnis](index.md)

## samuel/adapters/diagnostics.py

`Diagnostics` begrenzt die Daten auf technische Felder und erzeugt die Vorschau je Versuch.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `_Lane`
- `_Lane.__init__(self) → None`
- Typ `Diagnostics`
- `Diagnostics.__init__(self, data_dir: Path, level: str) → None`
- Eigenschaft `Diagnostics.write_failed → bool`
- `Diagnostics._call(self, key: str, kind: str) → None`
- `Diagnostics._record(self, key: str, kind: str, immediate: bool=False) → None`
- `Diagnostics.flush(self) → None`
- `Diagnostics.close(self) → None`
- `Diagnostics.emit(self, record: logging.LogRecord) → None`
- `Diagnostics.command(self, name: str) → Iterator[None]`
- `Diagnostics.gate(self, gate: int | str, status: str | None) → None`
- `Diagnostics.outcome(self, name: str) → None`
- `Diagnostics.snapshot(self, attempt: str | None, *, details: bool) → dict[str, Any]`

</details>

## samuel/adapters/function_trace.py

`FunctionTrace` registriert Python-Aufrufereignisse im DEBUG-Betrieb. `directory()` ordnet die Kennungen am jeweiligen Quellstand zu.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `function_id(code: CodeType) → str`
- `_identify(filename: str, qualname: str, code: CodeType) → str`
- `_functions(code: CodeType) → Iterator[CodeType]`
- `directory() → Iterator[tuple[str, str]]`
- Typ `FunctionTrace`
- `FunctionTrace.__init__(self, sink: Callable[[str, str], None]) → None`
- `FunctionTrace._callback(self, name: str) → Callable[..., Any]`
- `FunctionTrace.start(self) → None`
- `FunctionTrace.stop(self) → None`

</details>

## samuel/adapters/system_log.py

`Journal` verwaltet private Segmente, Rotation, Aufbewahrung und begrenztes Lesen.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `Journal`
- `Journal.__init__(self, directory: Path) → None`
- `Journal._locked(self) → Iterator[None]`
- `Journal._files(self, now_us: int) → list[Path]`
- `Journal._archive(self, path: Path) → Path`
- `Journal.append(self, block: bytes) → None`
- `Journal.recent(self) → tuple[list[str], int, bool]`

</details>

## samuel/adapters/api/__init__.py

Kennzeichnet den Paketnamensraum `samuel.adapters.api`.

## samuel/adapters/api/auth.py

Prüft die Identität und das für die angeforderte HTTP-Operation erforderliche Recht.

**Übergaben im Code**

- `APIKeyAuth.actor` ruft `AuthenticatedActor(principal_id=…, username=…, kind=…, roles=…, permissions=ALL_PERMISSIONS, authentication=…)` in [identity.py](vertraege.md#samuelcoreidentitypy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `AuthRuntimeConfig`
    - Deklarierte Felder: `access_mode: AccessMode`, `secure_cookies: bool`, `login_attempts: int`, `login_window_seconds: int`.
- Klassenmethode `AuthRuntimeConfig.load(cls, config_dir: Path | str) → AuthRuntimeConfig`
- Typ `AuthDecision`
    - Deklarierte Felder: `actor: AuthenticatedActor | None`, `status: int`, `code: str`.
- Eigenschaft `AuthDecision.allowed → bool`
- `_headers(headers: dict[str, str]) → dict[str, str]`
- `_cookie_value(headers: dict[str, str], name: str) → str`
- `permission_for_request(method: str, raw_path: str) → str | None`
- Typ `APIKeyAuth`
- `APIKeyAuth.__init__(self, valid_keys: list[str] | None=None) → None`
- `APIKeyAuth.authenticate(self, headers: dict[str, str]) → bool`
- `APIKeyAuth.actor(self, headers: dict[str, str]) → AuthenticatedActor | None`
- Typ `DashboardAuth`
- `DashboardAuth.__init__(self, config: AuthRuntimeConfig, *, legacy: APIKeyAuth | None=None, local: LocalIdentityService | None=None) → None`
- `DashboardAuth.authenticate(self, headers: dict[str, str]) → bool`
- `DashboardAuth.authenticate_actor(self, headers: dict[str, str]) → AuthenticatedActor | None`
- `DashboardAuth.authorize(self, method: str, path: str, headers: dict[str, str]) → AuthDecision`
- `DashboardAuth.status(self) → dict[str, Any]`

</details>

## samuel/adapters/api/dashboard_handoff.py

Übergibt die vom Admin bestätigten Aktionen zum Einrichten und Starten an den verwalteten Docker-Host. Der Host prüft die einmalige Bestätigung, bevor er den Dienst wechselt.

<details>
<summary>Signaturen</summary>

- Typ `DashboardHandoff`
- `DashboardHandoff.__init__(self, directory: Path=Path('/run/samuel-dashboard-control')) → None`
- `DashboardHandoff.available(self) → bool`
- `DashboardHandoff.result(self) → str`
- `DashboardHandoff.installation_result(self, request: str, *, previous: bool=False) → dict[str, str] | None`
- `DashboardHandoff.request(self, operation: str) → str`
- `DashboardHandoff.claim(self, operation: str, request_id: str, proof: str) → bool`

</details>

## samuel/adapters/api/rest.py

Ordnet REST-Anfragen der Verarbeitung im Produkt zu und formt die HTTP-Antwort.

**Übergaben im Code**

- `RestAPI._handle_request` ruft `PlanIssueCommand(issue_number=issue_id)` in [commands.py](kern.md#samuelcorecommandspy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_configuration_result_status(result: dict[str, Any]) → int`
- Typ `RestAPI`
- `RestAPI.__init__(self, bus: Bus, auth_middleware: Any | None=None, setup_handler: Any | None=None, dashboard_handler: Any | None=None) → None`
- `RestAPI.handle_request(self, method: str, path: str, body: dict | None=None, headers: dict | None=None) → dict[str, Any]`
- `RestAPI._handle_request(self, method: str, path: str, body: dict | None=None, headers: dict | None=None) → dict[str, Any]`
- Statische Methode `RestAPI._command_response(result: Any, *, success_status: int) → dict[str, Any]`
- `RestAPI._extract_issue_id(self, path: str) → int | None`
- `RestAPI._get_metrics(self) → dict[str, Any]`

</details>

## samuel/adapters/api/tests/__init__.py

Kennzeichnet das Testpaket für api.

## samuel/adapters/api/tests/fixtures/gitea-1.27.2-issue-label-approved.json

Versioniertes Beispiel einer nativen Labelzustellung. Die Adaptertests verwenden es als Eingabe für den Freigabepfad.

## samuel/adapters/api/tests/test_rest.py

Regressionstests zu [rest.py](adapter.md#samueladaptersapirestpy). Konkrete Prüffälle: `test_signature_observation_requires_a_configured_key`, `test_post_plan_dispatches_plan_issue_command`, `test_post_implement_dispatches_implement_command`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/adapters/api/tests/test_rest.py`.

## samuel/adapters/api/webhooks.py

Prüft eingehende SCM-Zustellungen und übergibt unterstützte Ereignisse an den Produktpfad.

**Übergaben im Code**

- `WebhookIngressAdapter._acceptance_approval` ruft `latest_active_plan(comments)` in [acceptance.py](vertraege.md#samuelcoreacceptancepy) auf.
- `WebhookIngressAdapter._approval_feedback` ruft `snapshot(scm=self._bus.scm, authority=authority, projections=store, issue=…)` in [approval_diagnostics.py](vertraege.md#samuelcoreapproval_diagnosticspy) auf.
- `WebhookIngressAdapter._budget_admission_key` ruft `WorkflowBlocked(payload=…)` in [events.py](kern.md#samuelcoreeventspy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `WebhookIngressAdapter`
- `WebhookIngressAdapter.__init__(self, bus: Bus, secret: str=…, bot_user: str=…) → None`
- Statische Methode `WebhookIngressAdapter._mapping(value: Any) → dict[str, Any]`
- Statische Methode `WebhookIngressAdapter._mapping_list(value: Any) → list[dict[str, Any]]`
- `WebhookIngressAdapter.handle_webhook(self, *args: Any, **kwargs: Any) → dict[str, Any]`
- `WebhookIngressAdapter._handle_webhook(self, event_type: str, payload: dict[str, Any], signature: str=…, *, raw_body: bytes | None=None, provider: str=…, event_subtype: str=…, delivery_id: str=…) → dict[str, Any]`
- `WebhookIngressAdapter._observe(self, stage: str, **fields: object) → None`
- `WebhookIngressAdapter._mapping_result(self, result: dict[str, Any], *, provider: str, event_type: str, event_subtype: str, delivery_id: str) → dict[str, Any]`
- `WebhookIngressAdapter._approval_feedback(self, payload: dict[str, Any], result: dict[str, Any], *, expected_plan: tuple[int, str] | None=None) → dict[str, Any]`
- `WebhookIngressAdapter._native_gitea_approval_event(self, payload: dict[str, Any], *, delivery_id: str) → tuple[tuple[SCMLabelEvent, int, str] | None, str]`
- Statische Methode `WebhookIngressAdapter._repository_slug(identity: str) → str`
- `WebhookIngressAdapter._native_gitea_subject_matches(self, payload: dict[str, Any]) → bool`
- `WebhookIngressAdapter._actor(self, payload: dict[str, Any]) → tuple[str, str]`
- `WebhookIngressAdapter._acceptance_approval(self, issue_number: int, *, actor: str, method: str, source_id: str, approved_at: str=…, expected_plan_comment_id: int=0, expected_contract_hash: str=…) → dict[str, Any] | None`
- `WebhookIngressAdapter._budget_admission_key(self, issue_number: int, approval: dict[str, Any]) → str | None`
- `WebhookIngressAdapter._persist_plan_approval_authority(self, issue_number: int, approval: dict[str, Any], acceptance_contract: object) → tuple[AuthorityRecord, bool] | None`
- `WebhookIngressAdapter._on_scm_activity(self, event_type: str, payload: dict[str, Any]) → dict[str, Any] | None`
- `WebhookIngressAdapter._publish_activity(self, event_cls: Callable[..., Event], kind: str, number: Any, obj: dict[str, Any], payload: dict[str, Any]) → dict[str, Any]`
- Statische Methode `WebhookIngressAdapter._activity_timestamp(kind: str, obj: dict[str, Any], payload: dict[str, Any]) → str`
- `WebhookIngressAdapter._on_issue_created(self, payload: dict[str, Any]) → dict[str, Any]`
- `WebhookIngressAdapter._on_issue_labeled(self, payload: dict[str, Any], *, label: dict[str, Any] | None=None, native_gitea: bool=False, delivery_id: str=…, approval_source_id: str=…, approved_at: str=…, expected_plan_comment_id: int=0, expected_contract_hash: str=…) → dict[str, Any]`
- `WebhookIngressAdapter._on_issue_comment_approval(self, payload: dict[str, Any]) → dict[str, Any] | None`
- `WebhookIngressAdapter._on_push(self, payload: dict[str, Any]) → dict[str, Any]`
- `WebhookIngressAdapter._verify_signature(self, raw_body: bytes | None, signature: str, *, provider: str) → bool`

</details>

## samuel/adapters/audit/__init__.py

Kennzeichnet den Paketnamensraum `samuel.adapters.audit`.

## samuel/adapters/audit/async_sink.py

Entkoppelt die Ausgabe erfasster Audit-Ereignisse von der Verarbeitung im Aufrufer.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `AsyncAuditSink` · Basistypen `IAuditSink`
- `AsyncAuditSink.__init__(self, inner: IAuditSink, fallback: IAuditSink, buffer_size: int=100, *, diagnostic: Callable[[str, str, str], None] | None=None)`
- Statische Methode `AsyncAuditSink._error_code(exc: Exception) → str`
- `AsyncAuditSink._report(self, state: str, primary: str=…, fallback: str=…) → None`
- `AsyncAuditSink._report_locked(self, state: str, primary: str, fallback: str, *, flush: bool=False) → None`
- `AsyncAuditSink._flush_primary_report(self) → None`
- `AsyncAuditSink._write_fallback(self, event: Any, primary_error: str) → None`
- `AsyncAuditSink.write(self, event: Any) → None`
- `AsyncAuditSink.query(self, query: Any) → list[Any]`
- `AsyncAuditSink._drain(self) → None`
- `AsyncAuditSink.stop(self) → None`

</details>

## samuel/adapters/audit/fanout.py

Verteilt ein Audit-Ereignis an die konfigurierten Ausgabekanäle.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `FanOutAuditSink` · Basistypen `IAuditSink`
- `FanOutAuditSink.__init__(self, sinks: list[IAuditSink])`
- `FanOutAuditSink.write(self, event: Any) → None`
- `FanOutAuditSink.query(self, query: AuditQuery) → list[Any]`
- `FanOutAuditSink.stop(self) → None`

</details>

## samuel/adapters/audit/jsonl.py

Schreibt und liest Audit-Einträge im zeilenweisen JSON-Format und verarbeitet die Integritätsbindung.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `AuditWriteError` · Basistypen `RuntimeError`
- `_canonical(record: dict) → str`
- `compute_hmac(key: str, prev_hash: str, record: dict) → str`
- `verify_chain(path: Path | str, key: str) → dict[str, Any]`
- Typ `JSONLAuditSink` · Basistypen `IAuditSink`
- `JSONLAuditSink.__init__(self, path: Path | str, rotation: str=…, hmac_key: str=…, *, durable: bool=False)`
- `JSONLAuditSink._current_path(self) → Path`
- `JSONLAuditSink.write(self, event: Any) → None`
- `JSONLAuditSink._flush(self, handle: BinaryIO) → None`
- `JSONLAuditSink._write_unsigned(self, path: Path, record: dict) → None`
- Statische Methode `JSONLAuditSink._has_signed_chain(handle: BinaryIO) → bool`
- `JSONLAuditSink._write_chained(self, path: Path, record: dict) → None`
- `JSONLAuditSink._read_chain_head(self, handle: BinaryIO) → str`
- Statische Methode `JSONLAuditSink._read_last_nonempty_line(handle: BinaryIO, chunk_size: int=4096) → bytes | None`
- `JSONLAuditSink.query(self, query: AuditQuery) → list[Any]`
- `JSONLAuditSink._matches(self, record: dict, query: AuditQuery) → bool`

</details>

## samuel/adapters/audit/sarif.py

Überführt unterstützte Sicherheitsbefunde in das SARIF-Ausgabeformat.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_as_record(event: Any) → dict`
- `is_finding(payload: dict) → bool`
- Typ `SARIFAuditSink` · Basistypen `IAuditSink`
- `SARIFAuditSink.__init__(self, path: Path | str)`
- `SARIFAuditSink._load(self) → dict`
- `SARIFAuditSink._result_for(self, payload: dict) → dict`
- `SARIFAuditSink.write(self, event: Any) → None`
- `SARIFAuditSink.query(self, query: AuditQuery) → list[Any]`

</details>

## samuel/adapters/audit/tests/__init__.py

Kennzeichnet das Testpaket für audit.

## samuel/adapters/audit/tests/test_fanout.py

Regressionstests zu [fanout.py](adapter.md#samueladaptersauditfanoutpy). Konkrete Prüffälle: `test_writes_to_all_sinks`, `test_one_failing_sink_does_not_stop_others`, `test_query_uses_first_nonempty`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/adapters/audit/tests/test_fanout.py`.

## samuel/adapters/audit/tests/test_sarif.py

Regressionstests zu [sarif.py](adapter.md#samueladaptersauditsarifpy). Konkrete Prüffälle: `test_owasp_risk_is_finding`, `test_finding_event_name`, `test_plain_event_not_finding`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/adapters/audit/tests/test_sarif.py`.

## samuel/adapters/audit/upcasters.py

Hebt ältere Audit-Ereignisformate beim Lesen auf das unterstützte Schema.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `upcast(event: dict) → dict`

</details>

## samuel/adapters/auth/__init__.py

Kennzeichnet den Paketnamensraum `samuel.adapters.auth`.

## samuel/adapters/auth/local.py

Prüft lokale Dashboard-Identitäten und verwaltet serverseitige Sitzungen.

**Übergaben im Code**

- `LocalIdentityService.authenticate_session` ruft `AuthenticatedActor(principal_id=principal.principal_id, username=principal.username, kind=principal.kind, roles=principal.roles, permissions=…, authentication=…, session_hash=session.session_hash, csrf_hash=session.csrf_hash, authenticated_at=session.authenticated_at)` in [identity.py](vertraege.md#samuelcoreidentitypy) auf.
- `LocalIdentityService.create_automation_token` ruft `PrincipalRecord(principal_id=principal_id, username=username, kind=…, password_hash=…, disabled=…, credential_version=…, roles=…, created_at=now, updated_at=now)` in [identity.py](vertraege.md#samuelcoreidentitypy) auf.
- `LocalIdentityService._issue_session` ruft `SessionRecord(session_id=…, session_hash=…, principal_id=principal.principal_id, instance_uuid=…, csrf_hash=…, credential_version=principal.credential_version, created_at=now, authenticated_at=now, last_seen_at=now, expires_at=…, revoked_at=…, revoked_by=…)` in [identity.py](vertraege.md#samuelcoreidentitypy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_utc_now() → datetime`
- `_digest(value: str) → str`
- `_validate_username(username: str) → str`
- `validate_password(password: str) → None`
- `_validate_roles(roles: tuple[str, ...]) → tuple[Role, ...]`
- Typ `IssuedSession`
    - Deklarierte Felder: `session_token: str`, `csrf_token: str`, `record: SessionRecord`, `actor: AuthenticatedActor`.
- Typ `IssuedAutomationToken`
    - Deklarierte Felder: `token: str`, `token_id: str`, `principal_id: str`, `username: str`, `permissions: tuple[str, ...]`, `expires_at: datetime`.
- Typ `LoginRateLimiter`
- `LoginRateLimiter.__init__(self, attempts: int=5, window_seconds: int=300, *, clock: Clock=…)`
- `LoginRateLimiter._active(self, key: str) → deque[datetime]`
- `LoginRateLimiter.allowed(self, key: str) → bool`
- `LoginRateLimiter.failed(self, key: str) → None`
- `LoginRateLimiter.succeeded(self, key: str) → None`
- Typ `LocalIdentityService`
- `LocalIdentityService.__init__(self, state: IIdentityStateStore, *, instance_uuid: Callable[[], str], login_attempts: int=5, login_window_seconds: int=5 * 60, clock: Clock=_utc_now, audit: AuditCallback | None=None) → None`
- `LocalIdentityService.status(self) → str`
- `LocalIdentityService.list_principals(self) → list[PrincipalRecord]`
- `LocalIdentityService.list_sessions(self, principal_id: str | None=None) → list[SessionRecord]`
- `LocalIdentityService.list_automation_tokens(self) → list[AutomationTokenRecord]`
- Statische Methode `LocalIdentityService.password_is_argon2(value: str) → bool`
- `LocalIdentityService.hash_password(self, password: str) → str`
- `LocalIdentityService._verify_password(self, principal: PrincipalRecord, password: str) → bool`
- `LocalIdentityService.bootstrap(self, username: str, password: str, *, reason: str=…) → PrincipalRecord`
- `LocalIdentityService.recover(self, username: str, password: str, *, reason: str) → PrincipalRecord`
- `LocalIdentityService._issue_session(self, principal: PrincipalRecord) → IssuedSession`
- `LocalIdentityService.login(self, username: str, password: str, *, client_key: str) → IssuedSession`
- `LocalIdentityService.authenticate_session(self, session_token: str) → AuthenticatedActor | None`
- `LocalIdentityService.authenticate_token(self, raw_token: str) → AuthenticatedActor | None`
- `LocalIdentityService.csrf_valid(self, actor: AuthenticatedActor, token: str) → bool`
- `LocalIdentityService.logout(self, actor: AuthenticatedActor) → bool`
- `LocalIdentityService.create_user(self, actor: AuthenticatedActor, username: str, password: str, roles: tuple[str, ...]) → PrincipalRecord`
- `LocalIdentityService.update_user(self, actor: AuthenticatedActor, principal_id: str, *, roles: tuple[str, ...] | None=None, disabled: bool | None=None, password: str | None=None) → PrincipalRecord`
- `LocalIdentityService.revoke_session(self, actor: AuthenticatedActor, session_id: str) → bool`
- `LocalIdentityService.revoke_all_sessions(self, actor: AuthenticatedActor) → int`
- `LocalIdentityService.create_automation_token(self, actor: AuthenticatedActor, name: str, permissions: tuple[str, ...], *, lifetime_seconds: int) → IssuedAutomationToken`
- `LocalIdentityService.revoke_automation_token(self, actor: AuthenticatedActor, token_id: str) → bool`

</details>

## samuel/adapters/auth/static_token.py

Stellt die statische Tokenauthentisierung für den vorgesehenen Anschluss bereit.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `StaticTokenAuth` · Basistypen `IAuthProvider`
- `StaticTokenAuth.__init__(self, token: str)`
- `StaticTokenAuth.get_token(self) → str`
- `StaticTokenAuth.is_valid(self) → bool`
- `StaticTokenAuth.refresh(self) → None`

</details>

## samuel/adapters/auth/tests/__init__.py

Kennzeichnet das Testpaket für auth.

## samuel/adapters/auth/tests/test_static_token.py

Regressionstests zu [static_token.py](adapter.md#samueladaptersauthstatic_tokenpy). Konkrete Prüffälle: `test_implements_interface`, `test_get_token`, `test_is_valid_with_token`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/adapters/auth/tests/test_static_token.py`.

## samuel/adapters/notifications/__init__.py

Kennzeichnet den Paketnamensraum `samuel.adapters.notifications`.

## samuel/adapters/notifications/generic_webhook.py

Sendet Ereignisname, Nutzdaten und Korrelationsbezug an einen konfigurierten HTTP-Empfänger.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `GenericWebhookNotifier` · Basistypen `INotificationSink`
- `GenericWebhookNotifier.__init__(self, url: str, headers: dict[str, str] | None=None) → None`
- `GenericWebhookNotifier.notify(self, event: Any) → None`
- `GenericWebhookNotifier._send(self, body: dict[str, Any]) → None`

</details>

## samuel/adapters/notifications/slack.py

Formatiert Workflowereignisse für den konfigurierten Slack-Webhook.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `SlackNotifier` · Basistypen `INotificationSink`
- `SlackNotifier.__init__(self, webhook_url: str, channel: str=…) → None`
- `SlackNotifier.notify(self, event: Any) → None`
- `SlackNotifier._send(self, body: dict[str, Any]) → None`

</details>

## samuel/adapters/notifications/teams.py

Formatiert Workflowereignisse für den konfigurierten Teams-Webhook.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `TeamsNotifier` · Basistypen `INotificationSink`
- `TeamsNotifier.__init__(self, webhook_url: str) → None`
- `TeamsNotifier.notify(self, event: Any) → None`
- `TeamsNotifier._send(self, body: dict[str, Any]) → None`

</details>

## samuel/adapters/notifications/tests/__init__.py

Kennzeichnet das Testpaket für notifications.

## samuel/adapters/notifications/tests/test_notifiers.py

Regressionstests im Paket `samuel.adapters.notifications`. Konkrete Prüffälle: `test_implements_interface`, `test_formats_blocks_correctly`, `test_success_event_gets_green_color`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/adapters/notifications/tests/test_notifiers.py`.

## samuel/adapters/secrets/__init__.py

Kennzeichnet den Paketnamensraum `samuel.adapters.secrets`.

## samuel/adapters/secrets/env_secrets.py

Löst eine Zugangsdatenkennung über die Prozessumgebung auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `EnvSecretsProvider` · Basistypen `ISecretsProvider`
- `EnvSecretsProvider.get(self, key: str) → str`

</details>

## samuel/adapters/secrets/tests/__init__.py

Kennzeichnet das Testpaket für secrets.

## samuel/adapters/secrets/tests/test_env_secrets.py

Regressionstests zu [env_secrets.py](adapter.md#samueladapterssecretsenv_secretspy). Konkrete Prüffälle: `test_implements_interface`, `test_reads_env_var`, `test_missing_var_returns_empty`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/adapters/secrets/tests/test_env_secrets.py`.

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#webzugriff-audit-und-ereignisausgabe) |
