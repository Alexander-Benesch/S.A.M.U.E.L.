# Prozessstart, CLI und Release

<!-- Pfadanzeige -->
[Startseite](../../index.md) → [Integrieren und entwickeln](../index.md) → [Modulverzeichnis des Produktpakets](index.md) → **Prozessstart, CLI und Release**
<!-- /Pfadanzeige -->

Die CLI wählt Projekt und Modus, der Server stellt die HTTP-Oberfläche bereit. Releaseprüfung, Projektbindung und Toolchain-Vorbereitung sind eigenständige Einstiegspunkte.

[Zur fachlichen Anleitung](../../reference/cli.md) · [Gesamtes Modulverzeichnis](index.md)

## samuel/__init__.py

Ermittelt die Produkt- und Buildangaben beim Laden des Pakets.

## samuel/__main__.py

Leitet den Start aus dem Quellcheckout an den CLI-Einstieg weiter.

## samuel/build_info.py

Ermittelt Paketversion und Buildrevision für CLI, Dashboard und Prüfberichte.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `BuildInfo`
    - Deklarierte Felder: `product_version: str`, `revision: str | None`, `dirty: bool | None`, `revision_source: str`.
- `BuildInfo.as_dict(self) → dict[str, str | bool | None]`
- `product_version_from_tag(tag: str) → str | None`
- `product_tag(version_value: str) → str`
- `product_tag_sort_key(tag: str) → tuple[int, int, int, int, int] | None`
- `product_version() → str`
- `_git_output(project_root: Path, *args: str) → subprocess.CompletedProcess[str]`
- `resolve_build_info(*, project_root: Path | None=None, environ: Mapping[str, str] | None=None) → BuildInfo`

</details>

## samuel/cli.py

Verarbeitet Kommandozeilenargumente, wählt Projekt und Betriebsart und übergibt den Auftrag an den zuständigen Handler.

**Übergaben im Code**

- `main` ruft `configured_project_status(…, root=project_root)` in [project_binding.py](einstieg.md#samuelproject_bindingpy) auf.
- `_cmd_audit` ruft `verify_chain(fp, key)` in [jsonl.py](adapter.md#samueladaptersauditjsonlpy) auf.
- `_cmd_candidate` ruft `RequestCandidateVerificationCommand(issue_number=args.issue, head_sha=args.head, new_request=…, payload=…)` in [commands.py](kern.md#samuelcorecommandspy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `_SamuelHelpFormatter` · Basistypen `argparse.RawDescriptionHelpFormatter`
- `_SamuelHelpFormatter.__init__(self, prog: str) → None`
- `_SamuelHelpFormatter._split_lines(self, text: str, width: int) → list[str]`
- `_command_help(summary: str, syntax: str, *examples: str) → dict[str, Any]`
- `_load_env_file(path: Path, *, override: bool) → None`
- `_resolve_runtime_config_dir(explicit: str | None, *, environ: Mapping[str, str] | None=None) → str`
- `_check_self_run_branch(project_root: Path, allow_non_main: bool) → bool`
- `_activate_self_mode(project_root: Path) → Path | None`
- `_configured_target_project(config_path: str | Path) → Path | None`
- `_validate_target_project(project_root: Path | None) → tuple[bool, str]`
- `_build_parser() → argparse.ArgumentParser`
- `_cmd_watch(bus: Bus, args: argparse.Namespace) → int`
- `_cmd_run(bus: Bus, args: argparse.Namespace) → int`
- `_cmd_recovery(bus: Bus, args: argparse.Namespace) → int`
- `_cmd_replan(bus: Bus, args: argparse.Namespace) → int`
- `_cmd_candidate(bus: Bus, args: argparse.Namespace) → int`
- `_cmd_replay(bus: Bus, args: argparse.Namespace) → int`
- `_cmd_audit(bus: Bus, args: argparse.Namespace) → int`
- `_record_bus_qualification(bus: Bus, *, kind: str, status: str, summary: dict[str, Any], preserve_current_failure: bool=False) → None`
- `_cmd_dlq(bus: Bus, args: argparse.Namespace) → int`
- `_cmd_health(bus: Bus, _args: argparse.Namespace) → int`
- `_cmd_evidence(args: argparse.Namespace) → int`
- `_read_identity_password(path_value: str, *, prompt: bool=False) → str`
- `_read_protected_secret_file(path_value: str, purpose: str) → str`
- `_cmd_identity(args: argparse.Namespace) → int`
- `_cmd_state(args: argparse.Namespace) → int`
- `_cmd_workspace(args: argparse.Namespace) → int`
- `_cmd_retention(args: argparse.Namespace) → int`
- `_cmd_resume_readonly(args: argparse.Namespace) → int`
- `_cmd_resume(bus: Bus | None, args: argparse.Namespace, *, diagnostics: Any=None) → int`
- `_render_resume_result(args: argparse.Namespace, result: dict[str, Any], exit_code: int) → int`
- `_maintenance_busy_reason(exc: ConfigurationConflict) → str`
- `_installation_diagnostic(code: str, reason: str) → None`
- `_maintenance_failure_diagnostic(exc: Exception, *, invalid_code: str='maintenance_invalid', invalid_reason: str='Invalid maintenance arguments or context.') → None`
- `_cmd_maintenance(bus: Bus, args: argparse.Namespace) → int`
- `_cmd_setup_labels(bus: Bus, args: argparse.Namespace) → int`
- `_cmd_refresh_pricing(bus: Bus, _args: argparse.Namespace) → int`
- `_cmd_changelog(bus: Bus, args: argparse.Namespace) → int`
- `_resolve_dashboard_bind(arg_host: str | None, arg_port: int | None) → tuple[str, int]`
- `_dashboard_display_host(bind_host: str) → str`
- `_cmd_dashboard(bus: Bus, args: argparse.Namespace) → int`
- `_make_signal_handler(hard_exit: Callable[[int], NoReturn] | None=None) → Callable[[int, FrameType | None], None]`
- `_box(title: str, lines: list[str], w: int=66) → None`
- `_normalize_url(url: str) → str`
- `_detect_timezone() → str`
- `_write_agent_timezone(config_dir: Path, tz: str) → None`
- `_cmd_doctor(args: argparse.Namespace) → int`
- `_cmd_setup(args: argparse.Namespace) → int`
- `_render_systemd_unit(*, user: str, workdir: str, executable: str, mode: str) → str`
- `_resolve_console_entrypoint() → Path | None`
- `_cmd_install_service(args: argparse.Namespace) → int`
- `main(argv: list[str] | None=None) → None`
- `_main(parser: argparse.ArgumentParser, args: argparse.Namespace) → None`
- `_shutdown_audit_sinks(bus: Any) → None`


- `_watch_loop(bus: Bus, args: argparse.Namespace) → int`

</details>

## samuel/llm_configuration.py

Verdrahtet Modellkonfiguration und Laufzeitadapter bei Änderung der Einstellungen.

**Übergaben im Code**

- `LLMConfigurationArea.edit_prompt` ruft `prompt_file_key(name, scope)` in [prompts.py](routing.md#samueladaptersllmpromptspy) auf.
- `LLMConfigurationArea.validate` ruft `split_prompt_key(key)` in [prompts.py](routing.md#samueladaptersllmpromptspy) auf.
- `LLMRuntime.complete` ruft `ProviderUnavailable(…, category=…, code=…)` in [errors.py](kern.md#samuelcoreerrorspy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `LLMConfigView` · Basistypen `IConfig`
- `LLMConfigView.__init__(self, base: IConfig, document: dict[str, Any]) → None`
- `LLMConfigView.get(self, key: str, default: Any=None) → Any`
- `LLMConfigView.feature_flag(self, name: str) → bool`
- `LLMConfigView.reload(self) → None`
- Typ `LLMRuntime` · Basistypen `ILLMProvider`
- `LLMRuntime.__init__(self, inner: ILLMProvider | None, config: IConfig, bus: Bus) → None`
- `LLMRuntime.__getattr__(self, name: str) → Any`
- Eigenschaft `LLMRuntime.context_window → int`
- Eigenschaft `LLMRuntime.capabilities → set[str]`
- `LLMRuntime.estimate_tokens(self, text: str) → int`
- `LLMRuntime.complete(self, messages: list[dict], **kwargs: Any) → LLMResponse`
- `LLMRuntime.manifest(self) → dict[str, Any]`
- `LLMRuntime.prepare(self, draft: dict[str, Any]) → ILLMProvider`
- `LLMRuntime.activate(self, prepared: ILLMProvider) → None`
- `LLMRuntime.refresh(self, revision: int) → None`
- `read_documents(root: Path, *, include_prompts: bool=True) → dict[str, Any]`
- Typ `LLMConfigurationArea`
- `LLMConfigurationArea.__init__(self, root: Path, runtime: LLMRuntime, dashboard: Any) → None`
- `LLMConfigurationArea.snapshot(self) → dict[str, Any]`
- `LLMConfigurationArea.validate(self, draft: dict[str, Any]) → dict[str, Any]`
- `LLMConfigurationArea.edit_prompt(self, draft: dict[str, Any], action: dict) → None`
- `LLMConfigurationArea.restore_reference(self, draft: dict[str, Any], task: str) → None`
- `LLMConfigurationArea.prepare(self, draft: dict[str, Any]) → ILLMProvider`
- `LLMConfigurationArea.persist(self, draft: dict[str, Any]) → None`
- `LLMConfigurationArea.activate(self, prepared: ILLMProvider) → None`

</details>

## samuel/local_release.py

Bereitet lokale, manifestgebundene Releases vor und schaltet den aktiven Stand kontrolliert um.

**Übergaben im Code**

- `OCIUpdatePreview.prepare` ruft `release_manifest_target(…, version)` in [release_trust.py](einstieg.md#samuelrelease_trustpy) auf.
- `prepare_oci_update` ruft `read_release_source(source_path, expected_owner=source_owner)` in [release_trust.py](einstieg.md#samuelrelease_trustpy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `LocalReleaseError` · Basistypen `RuntimeError`
- Typ `ReleaseLayout`
    - Deklarierte Felder: `install_root: Path`, `config_root: Path`, `data_root: Path`, `log_root: Path`, `service_root: Path`.
- Eigenschaft `ReleaseLayout.releases_root → Path`
- Eigenschaft `ReleaseLayout.current → Path`
- Eigenschaft `ReleaseLayout.config_dir → Path`
- Eigenschaft `ReleaseLayout.workspaces_root → Path`
- Eigenschaft `ReleaseLayout.extensions_root → Path`
- Eigenschaft `ReleaseLayout.backups_root → Path`
- `ReleaseLayout.validated(self) → ReleaseLayout`
- `_sha256(path: Path) → str`
- `_read_json(path: Path, description: str) → dict[str, Any]`
- `verify_manifest_artifact(manifest: Mapping[str, Any], path: Path) → dict[str, Any]`
- `_wheel_identity(path: Path) → tuple[str, str]`
- `validate_release_inputs(*, manifest_path: Path, wheel_path: Path, runtime_lock_path: Path) → dict[str, str]`
- `oci_update_contract() → dict[str, Any]`
- `validate_oci_update_contract(manifest: Mapping[str, Any], *, source_version: str, source_state_schema: int, target_state_schema: int) → dict[str, Any]`
- `prepare_oci_update(*, source_path: Path, cache_dir: Path, target_version: str, source_version: str, source_state_schema: int, target_state_schema: int, fetcher: Any=None, source_owner: tuple[int, int] | None=None) → dict[str, Any]`
- Typ `OCIUpdatePreview`
- `OCIUpdatePreview.__init__(self, source_path: Path, cache_dir: Path, snapshot: Callable[[bool], dict[str, Any]], target_state_schema: int) → None`
- `OCIUpdatePreview._source(self) → tuple[dict[str, Any], str]`
- `OCIUpdatePreview.status(self) → dict[str, Any]`
- `OCIUpdatePreview.prepare(self, version: str) → dict[str, Any]`
- `initialize_layout(layout: ReleaseLayout, defaults_dir: Path) → None`
- `_child_environment(revision: str | None=None) → dict[str, str]`
- `_run(command: Sequence[str], *, cwd: Path, env: Mapping[str, str]) → subprocess.CompletedProcess[str]`
- `_write_launcher(path: Path, *, revision: str) → None`
- `_probe_release(release_dir: Path, *, version: str, revision: str) → dict[str, str]`
- `stage_release(*, layout: ReleaseLayout, manifest_path: Path, wheel_path: Path, runtime_lock_path: Path, python_executable: Path=…) → Path`
- `verify_release(layout: ReleaseLayout, version: str) → dict[str, Any]`
- `_activation_lock(layout: ReleaseLayout) → Iterator[None]`
- `_current_version(layout: ReleaseLayout) → str | None`
- `_verify_install_root(layout: ReleaseLayout) → None`
- `activate_release(layout: ReleaseLayout, *, version: str, expected_current: str | None) → str | None`
- `_layout_from_args(args: argparse.Namespace) → ReleaseLayout`
- `_add_layout_arguments(parser: argparse.ArgumentParser) → None`
- `_build_parser() → argparse.ArgumentParser`
- `main(argv: Sequence[str] | None=None) → int`

</details>

## samuel/project_binding.py

Registriert eine vorbereitete OCI-Projektbindung bei gestoppter Installation.

**Übergaben im Code**

- `configured_project_status` ruft `configured_project_root(config_dir, …)` in [project_binding.py](laufzeit.md#samuelcoreproject_bindingpy) auf.
- `verify_project_registration` ruft `regular_path(overlay)` in [project_binding.py](laufzeit.md#samuelcoreproject_bindingpy) auf.
- `_check_local_storage` ruft `_mount_type(path)` in [git.py](werkzeuge.md#samueladaptersworkspacegitpy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `verify_project_registration(config_root: Path) → dict[str, Any] | None`
- `prepare_project_for_release(config_root: Path, target_installation: bytes) → dict[str, Any] | None`
- `register_project(config_root: Path, *, source: Path, host_source: str, container_target: str, repository: str, revision: str) → dict[str, Any]`
- `_check_local_storage(root: Path, work: Path | None=None) → str | None`
- `configured_project_status(config_dir: Path, *, root: Path | None=None, repository: str | None=None, check_new_workspace: bool=True) → dict[str, Any]`

</details>

## samuel/py.typed

Markiert das installierte Python-Paket für die Nutzung seiner Typannotationen durch Typprüfer.

## samuel/release_trust.py

Prüft signierte Metadaten und bezieht daran gebundene Releaseartefakte.

**Übergaben im Code**

- `fetch_release_inputs` ruft `verify_manifest_artifact(manifest, …)` in [local_release.py](einstieg.md#samuellocal_releasepy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `ReleaseTrustError` · Basistypen `RuntimeError`
- `_base_url(value: str) → str`
- `_private_directory(path: Path) → None`
- `validate_release_profile(value: Any) → dict[str, Any]`
- `_validate_target(target: str) → None`
- `release_manifest_target(profile: dict[str, Any], version: str | None=None) → str`
- `release_source_document(profile: dict[str, Any], root: bytes, manifest_sha256: str) → bytes`
- `read_release_input(path: Path, *, expected_owner: tuple[int, int] | None, max_length: int, label: str) → bytes`
- `read_release_source(path: Path, *, expected_owner: tuple[int, int] | None=None) → dict[str, Any]`
- `fetch_release_target(*, root_path: Path, root_sha256: str, metadata_url: str, targets_url: str, cache_dir: Path, target: str, fetcher: FetcherInterface | None=None) → dict[str, Any]`
- `fetch_release_inputs(*, root_path: Path, root_sha256: str, metadata_url: str, targets_url: str, cache_dir: Path, target: str, fetcher: FetcherInterface | None=None) → dict[str, Any]`

</details>

## samuel/server.py

Bedient HTTP-Anfragen des Dashboards und der API. Verknüpft Routen, Identität, Berechtigungen und fachliche Handler.

**Übergaben im Code**

- `SAMUELRequestHandler.do_GET` ruft `get_llm_routing_schedule(cfg, config_dir=cdir)` in [data.py](bedienung.md#samuelslicesdashboarddatapy) auf.
- `SAMUELRequestHandler.do_POST` ruft `refresh_pricing(scope=…, api_key=…, config=…)` in [costs.py](routing.md#samueladaptersllmcostspy) auf.
- `create_server` ruft `LocalIdentityService(identity_store, instance_uuid=_instance_uuid, login_attempts=auth_config.login_attempts, login_window_seconds=auth_config.login_window_seconds, audit=_identity_audit)` in [local.py](adapter.md#samueladaptersauthlocalpy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `render_dashboard_html(product_version: str | None=None, *, timezone: str=…) → str`
- Typ `SAMUELRequestHandler` · Basistypen `BaseHTTPRequestHandler`
    - Deklarierte Felder: `rest_api: RestAPI`, `webhook_adapter: WebhookIngressAdapter`, `dashboard: DashboardHandler`, `setup_handler: SetupHandler`, `doctor_check: Callable[..., dict[str, Any]]`, `webhook_diagnostic: Callable[[bool], dict[str, Any]]`, `update_preview: Any`, `auth_middleware: DashboardAuth | None`, `auth_actor: AuthenticatedActor | None`, `host_handoff: DashboardHandoff`, `_AUTH_EXEMPT_ROUTES: set[tuple[str, str]]`.
- `SAMUELRequestHandler.log_message(self, format: str, *args: Any) → None`
- `SAMUELRequestHandler._send_json(self, status: int, data: Any, *, headers: list[tuple[str, str]] | None=None) → None`
- `SAMUELRequestHandler._send_html(self, html: str) → None`
- `SAMUELRequestHandler._read_body(self) → dict`
- `SAMUELRequestHandler._authorize_current(self) → bool`
- Statische Methode `SAMUELRequestHandler._principal_payload(principal: Any) → dict[str, Any]`
- `SAMUELRequestHandler._local_auth(self) → LocalIdentityService | None`
- `SAMUELRequestHandler._local_identity_active(self) → bool`
- `SAMUELRequestHandler._session_cookie_headers(self, session_token: str, csrf_token: str) → list[tuple[str, str]]`
- `SAMUELRequestHandler._clear_session_cookie_headers(self) → list[tuple[str, str]]`
- `SAMUELRequestHandler._admin_host_control(self) → bool` prüft die lokale Admin-Sitzung und die Verfügbarkeit der Hostübergabe.
- `SAMUELRequestHandler._interactive_session_required(self) → bool`
- `SAMUELRequestHandler._send_identity_error(self, exc: IdentityError) → None`
- `SAMUELRequestHandler._actor_payload(self) → dict[str, Any]`
- Statische Methode `SAMUELRequestHandler._session_payload(session: Any) → dict[str, Any]`
- `SAMUELRequestHandler._setup_access_allowed(self) → bool`
- `SAMUELRequestHandler.do_GET(self) → None`
- `SAMUELRequestHandler.do_HEAD(self) → None`
- `SAMUELRequestHandler.do_POST(self) → None`
- `SAMUELRequestHandler._write_prompt_configuration(self, operation: Any) → dict`
- `SAMUELRequestHandler.do_DELETE(self) → None`
- `create_server(bus: Bus, host: str=…, port: int=7777, scm: Any=None, config: Any=None, setup_scm_tester: Any=None, setup_llm_tester: Any=None, configuration_mode: str | None=None, authentication: DashboardAuth | Literal[False] | None=None) → ThreadingHTTPServer`

</details>

## samuel/verifier_toolchain.py

Prüft und bereitet die separat bediente Verifier-Umgebung für Kandidatentests vor.

**Übergaben im Code**

- `prepare_toolchain` ruft `verifier_process_environment(sys.executable)` in [process_environment.py](kern.md#samuelcoreprocess_environmentpy) auf.
- `prepare_toolchain_for_release` ruft `_read_toolchain_manifest(previous)` in [test_runner.py](laufzeit.md#samuelcoretest_runnerpy) auf.
- `verify_registration` ruft `regular_path(receipt)` in [project_binding.py](laufzeit.md#samuelcoreproject_bindingpy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `prepare_toolchain_for_release(*, root: Path, previous: VerifierToolchainSchema, source_version: str, source_revision: str, source_image: str, target_image: str) → dict[str, Any]`
- `_seal_toolchain(root: Path) → None`
- `prepare_toolchain(*, root: Path, lock: Path, lock_sha256: str, wheelhouse: Path, runtime_image: str | None=None) → dict[str, Any]`
- `toolchain_overlay(host_root: str) → str`
- `register_toolchain(config_root: Path, host_root: str, binding: dict[str, Any]) → None`
- `verify_registration(config_root: Path) → dict[str, Any] | None`

</details>

## samuel/webhook_probe.py

Liest konfigurierte SCM-Metadaten zur Webhookdiagnose; löst dabei keine Webhook-Zustellung aus.

**Übergaben im Code**

- `read_webhook_configuration` ruft `StaticTokenAuth(token)` in [static_token.py](adapter.md#samueladaptersauthstatic_tokenpy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `_NoRedirect` · Basistypen `urllib.request.HTTPRedirectHandler`
- `_NoRedirect.redirect_request(self, req, fp, code, msg, headers, newurl)`
- `read_webhook_configuration(provider: str, url: str, token: str, repo: str) → dict[str, Any]`

</details>

## samuel/doctor.py

Führt die Projektprüfung für CLI und Dashboard aus und liefert die gemeinsamen Einzelbefunde.

**Übergaben im Code**

- `inspect_installation` ruft `doctor_configuration_stamp(config_dir)` in [configuration_mode.py](laufzeit.md#samuelcoreconfiguration_modepy) auf.
- `_branch_protection_probe` ruft `StaticTokenAuth(token)` in [static_token.py](adapter.md#samueladaptersauthstatic_tokenpy) auf.
- `_record_doctor_qualification` ruft `FileConfig(config_dir)` in [config.py](laufzeit.md#samuelcoreconfigpy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_scm_probe(provider: str, url: str, token: str, repo: str=…, *, branch_protection_token: str | None=None) → dict`
- `_gitea_branch_protection_probe(url: str, token: str, repo: str, branch: str) → dict[str, Any]`
- `_branch_protection_probe(provider: str, url: str, token: str, repo: str, branch: str, *, protected: bool=False) → dict[str, Any]`
- `doctor_environment(config_dir: Path, *, setup: bool = False) → Callable[[str], str | None]`
- `inspect_installation(config_dir: Path, get: Callable[[str], str | None], branch_token: str | None=None) → tuple[list[dict], dict[str, Any]]`
- `_record_doctor_qualification(config_dir: Path, *, status: str, summary: dict[str, Any]) → None`

- `_operator_branch_evidence(config_dir: Path, get: Callable[[str], str | None], probe: dict, checks: list[dict], separate: bool) → dict[str, str] | None`

</details>

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#prozessstart-cli-und-release) |
