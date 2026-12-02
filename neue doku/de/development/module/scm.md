# Git, SCM und externe Prüfläufe

<!-- Pfadanzeige -->
[Startseite](../../index.md) → [Integrieren und entwickeln](../index.md) → [Modulverzeichnis des Produktpakets](index.md) → **Git, SCM und externe Prüfläufe**
<!-- /Pfadanzeige -->

Git-Transport, Plattform-API, Revisionsvergleich und externe Prüfnachweise haben unterschiedliche Eingänge. Ein lesbarer Status erhält seine Bedeutung durch die Zuordnung zum Auftragsstand.

[Zur fachlichen Anleitung](../integrations.md) · [Gesamtes Modulverzeichnis](index.md)

## samuel/adapters/git_compare.py

Überführt Git-Vergleichsdaten in den gemeinsamen Revisionsvergleich.

**Übergaben im Code**

- `compare_local_commits` ruft `RevisionComparison(repository=repository, base_sha=base_sha, head_sha=head_sha, changed_files=…, diff=diff, diff_bytes=…)` in [evaluation_subject.py](vertraege.md#samuelcoreevaluation_subjectpy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_run_bounded_git(project_root: Path, args: list[str], *, max_output_bytes: int, error_code: str) → bytes`
- `_require_local_commit(project_root: Path, sha: str) → None`
- `compare_local_commits(*, project_root: Path | None, repository: str, base_sha: str, head_sha: str, max_diff_bytes: int) → RevisionComparison`
- `read_local_file_at_revision(*, project_root: Path | None, head_sha: str, path: str, max_file_bytes: int) → str | None`

</details>

## samuel/adapters/git_publication.py

Veröffentlicht eine bereits validierte Dateiprojektion an einem gebundenen Git-Ziel.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `PublishError` · Basistypen `RuntimeError`
- `publication_digest(files: Mapping[str, bytes]) → str`
- `safe_remote(value: str) → str`
- `run_git(cwd: Path, *args: str, check: bool=True) → str`
- `_read_marker(root: Path) → dict[str, Any] | None`
- `_validate_projection(projected: Mapping[str, bytes]) → dict[str, bytes]`
- `publish_projection(*, projected: Mapping[str, bytes], source_head_sha: str, input_artifact_digest: str, remote: str, branch: str, receipt_path: Path, commit_subject: str, adopt_existing_head: str | None=None, author_name: str=…, author_email: str=…, git_runner: Callable[..., str]=…) → dict[str, Any]`

</details>

## samuel/adapters/git_transport/__init__.py

Stellt beim Import des Pakets folgende Namen aus den jeweiligen Implementierungsmodulen bereit: `HttpGitTransportAuth`.

## samuel/adapters/git_transport/askpass.py

Liefert Git auf Anfrage den vorgesehenen Authentisierungswert aus der Prozessumgebung.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `main() → int`

</details>

## samuel/adapters/git_transport/http.py

Bindet die HTTP-Git-Anmeldung an das konfigurierte Repository.

**Übergaben im Code**

- `HttpGitTransportAuth.__init__` ruft `parse_http_url(…, code=…)` in [git_remote.py](kern.md#samuelcoregit_remotepy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `HttpGitTransportAuth` · Basistypen `IGitTransportAuth`
- `HttpGitTransportAuth.__init__(self, repository_url: str, username: str, auth: IAuthProvider, *, askpass_path: str | Path | None=None) → None`
- `HttpGitTransportAuth._trusted_askpass(self) → Path`
- `HttpGitTransportAuth._validate_remote(self, remote_url: str) → None`
- `HttpGitTransportAuth.environment(self, remote_url: str, operation: Literal['fetch', 'push']) → Iterator[Mapping[str, str]]`

</details>

## samuel/adapters/gitea/__init__.py

Kennzeichnet den Paketnamensraum `samuel.adapters.gitea`.

## samuel/adapters/gitea/adapter.py

Übersetzt Issue-, Revisions-, PR- und Prüfstatusoperationen in Gitea-Aufrufe.

**Übergaben im Code**

- `GiteaAdapter.compare_commits` ruft `compare_local_commits(project_root=self._project_root, repository=self.repository_identity, base_sha=base_sha, head_sha=head_sha, max_diff_bytes=max_diff_bytes)` in [git_compare.py](scm.md#samueladaptersgit_comparepy) auf.
- `GiteaAdapter.get_label_events` ruft `SCMLabelEvent(source_id=…, label=label_name, actor=actor, actor_type=…, timestamp=…, operation=…)` in [types.py](vertraege.md#samuelcoretypespy) auf.
- `GiteaAdapter.get_pr_revision` ruft `PullRequestRevision(repository=self.repository_identity, base_sha=…, head_sha=…)` in [evaluation_subject.py](vertraege.md#samuelcoreevaluation_subjectpy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_response_dict(value: dict | list | None, operation: str) → dict[str, Any]`
- `_response_list(value: dict | list | None, operation: str) → list[dict[str, Any]]`
- `_positive_provider_int(value: object, field: str, *, optional: bool=False) → int | None`
- Typ `GiteaAdapter` · Basistypen `IVersionControl`, `ISCMCheckEvidenceReader`
- `GiteaAdapter.__init__(self, base_url: str, repo: str, auth: IAuthProvider, *, bot_user: str=…, project_root: Path | None=None, request_timeout: float=60.0)`
- Eigenschaft `GiteaAdapter.capabilities → set[str]`
- Eigenschaft `GiteaAdapter.repository_identity → str`
- `GiteaAdapter.workflow_files(self) → list[str] | None`
- `GiteaAdapter.propose_python_ci(self, runner: str, expected_preview: str) → dict`
- `GiteaAdapter.resolve_ref(self, ref: str) → str`
- `GiteaAdapter.resolve_ref_optional(self, ref: str) → str | None`
- `GiteaAdapter.compare_commits(self, base_sha: str, head_sha: str, *, max_diff_bytes: int) → RevisionComparison`
- `GiteaAdapter.read_file_at_revision(self, head_sha: str, path: str, *, max_file_bytes: int) → str | None`
- `GiteaAdapter.get_pr_revision(self, pr_id: int) → PullRequestRevision`
- `GiteaAdapter.get_pr(self, pr_id: int) → PR`
- `GiteaAdapter.read_check_evidence(self, reference: SCMCheckReference) → SCMCheckObservation`
- Statische Methode `GiteaAdapter._workflow_identity(value: object) → tuple[str | None, str | None]`
- `GiteaAdapter._workflow_blob_sha(self, path: str | None, head_sha: str) → str | None`
- `GiteaAdapter.find_pr_by_marker(self, marker: str, *, head: str, base: str) → PR | None`
- `GiteaAdapter.list_scm_activity(self, since: str, limit: int=250) → list[SCMActivity]`
- `GiteaAdapter._activity_pages(self, path: str, params: dict[str, object], limit: int) → list[dict]`
- `GiteaAdapter._append_open_close_activity(self, activities: list[SCMActivity], row: dict, since: str, *, pull_request: bool) → None`
- `GiteaAdapter._timeline_transition(self, number: int, transition_type: str, since: str) → tuple[str, str] | None`
- `GiteaAdapter._actor_type(self, actor: str) → str`
- Statische Methode `GiteaAdapter._login(value: Any) → str`
- Statische Methode `GiteaAdapter._number_from_url(url: str) → int`
- Statische Methode `GiteaAdapter._parse_timestamp(value: str) → datetime | None`
- Klassenmethode `GiteaAdapter._at_or_after(cls, value: str, since: str) → bool`
- `GiteaAdapter.get_branch_protection(self, branch: str) → dict | None`
- `GiteaAdapter.get_issue(self, number: int) → Issue`
- `GiteaAdapter.get_comments(self, number: int) → list[Comment]`
- `GiteaAdapter.get_label_events(self, number: int, label: str) → list[SCMLabelEvent]`
- `GiteaAdapter.post_comment(self, number: int, body: str) → Comment`
- `GiteaAdapter.create_pr(self, head: str, base: str, title: str, body: str) → PR`
- `GiteaAdapter.swap_label(self, number: int, remove: str, add: str) → None`
- `GiteaAdapter.list_labels(self) → list[dict]`
- `GiteaAdapter.create_label(self, name: str, color: str, description: str=…) → dict`
- `GiteaAdapter.list_issues(self, labels: list[str]) → list[Issue]`
- `GiteaAdapter.close_issue(self, number: int) → None`
- `GiteaAdapter.merge_pr(self, pr_id: int) → bool`
- `GiteaAdapter.merge_pr_expected(self, pr_id: int, *, expected_head_sha: str) → bool`
- `GiteaAdapter.issue_url(self, number: int) → str`
- `GiteaAdapter.pr_url(self, pr_id: int) → str`
- `GiteaAdapter.branch_url(self, branch: str) → str`
- `GiteaAdapter._get_all_labels(self) → dict[str, int]`
- Statische Methode `GiteaAdapter._to_issue(data: dict) → Issue`
- Statische Methode `GiteaAdapter._to_comment(data: dict) → Comment`
- Statische Methode `GiteaAdapter._to_pr(data: dict) → PR`

</details>

## samuel/adapters/gitea/api.py

Kapselt HTTP-Anfragen an die Gitea-API und die Dekodierung der Antworten.

**Übergaben im Code**

- `GiteaAPI.request` ruft `log_scm_permission(log, self._diagnostic_actor, method, path, PermissionOutcome.GUARD_BLOCKED)` in [permission_diagnostics.py](vertraege.md#samuelcorepermission_diagnosticspy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `GiteaAPIError` · Basistypen `Exception`
- `GiteaAPIError.__init__(self, status: int, method: str, path: str, body: str=…)`
- Typ `GiteaAPI`
- `GiteaAPI.__init__(self, base_url: str, auth: IAuthProvider, *, timeout: float=60.0, opener: urllib.request.OpenerDirector | None=None, diagnostic_actor: PermissionActor=…)`
- `GiteaAPI.request(self, method: str, path: str, data: dict | None=None, *, max_response_bytes: int=…) → dict | list | None`
- `GiteaAPI.request_once(self, method: str, path: str, data: dict | None=None, *, max_response_bytes: int=…) → dict | list | None`
- `GiteaAPI.request_bytes_once(self, method: str, path: str, data: dict | None=None, *, max_response_bytes: int=…, accept: str=…) → bytes`

</details>

## samuel/adapters/gitea/execution_provider.py

Übergibt einen gebundenen Prüfauftrag an Gitea Actions, gleicht den Lauf ab und liest seine Evidence.

**Übergaben im Code**

- `GiteaExecutionProvider.dispatch` ruft `ProviderDispatchResult(state=…, reason_code=…)` in [types.py](vertraege.md#samuelcoretypespy) auf.
- `GiteaExecutionProvider._reference` ruft `ProviderRunReference(provider=…, repository=self._profile.repository, run_id=…, attempt=attempt, request_key=request.request_key)` in [types.py](vertraege.md#samuelcoretypespy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_canonical_json(value: Any) → str`
- `_timestamp(value: str) → datetime`
- Typ `GiteaExecutionProfile`
    - Deklarierte Felder: `name: str`, `repository: str`, `workflow_id: str`, `workflow_path: str`, `workflow_ref: str`, `workflow_digest: str`, `tool_digest: str`, `environment_digest: str`, `issuer: str`, `integrity_key_id: str`, `artifact_name: str`, `evidence_filename: str`, `max_artifact_bytes: int`, `max_evidence_age_seconds: int`, `clock_skew_seconds: int`, `schema_version: int`.
- `GiteaExecutionProfile.__post_init__(self) → None`
- Eigenschaft `GiteaExecutionProfile.profile_digest → str`
- Klassenmethode `GiteaExecutionProfile.from_file(cls, path: str | Path) → GiteaExecutionProfile | None`
- Typ `GiteaExecutionProvider` · Basistypen `IExecutionProvider`
- `GiteaExecutionProvider.__init__(self, api: GiteaAPI, *, base_url: str, profile: GiteaExecutionProfile, integrity_key: bytes, clock: Callable[[], datetime]=…) → None`
- `GiteaExecutionProvider.dispatch(self, request: VerificationRequest) → ProviderDispatchResult`
- `GiteaExecutionProvider.reconcile(self, request: VerificationRequest, reference: ProviderRunReference | None) → ProviderDispatchResult`
- `GiteaExecutionProvider.read_evidence(self, request: VerificationRequest, reference: ProviderRunReference) → ProviderEvidence | None`
- `GiteaExecutionProvider._validate_request_profile(self, request: VerificationRequest) → None`
- `GiteaExecutionProvider._validate_reference(self, request: VerificationRequest, reference: ProviderRunReference) → None`
- `GiteaExecutionProvider._reference(self, request: VerificationRequest, run_id: int, *, attempt: int) → ProviderRunReference`
- `GiteaExecutionProvider._run(self, run_id: int) → dict[str, Any]`
- `GiteaExecutionProvider._validate_run_binding(self, request: VerificationRequest, run: dict[str, Any]) → None`
- `GiteaExecutionProvider._verify_workflow(self, run: dict[str, Any]) → None`
- `GiteaExecutionProvider._parse_evidence_archive(self, archive: bytes) → ProviderEvidence`
- `GiteaExecutionProvider._verify_evidence_integrity(self, evidence: ProviderEvidence) → None`

</details>

## samuel/adapters/gitea/tests/__init__.py

Kennzeichnet das Testpaket für gitea.

## samuel/adapters/gitea/tests/test_adapter.py

Regressionstests zu [adapter.py](scm.md#samueladaptersgiteaadapterpy). Konkrete Prüffälle: `test_implements_iversioncontrol`, `test_capabilities`, `test_reads_narrow_actions_evidence_without_logs`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/adapters/gitea/tests/test_adapter.py`.

## samuel/adapters/gitea/tests/test_api.py

Regressionstests zu [api.py](scm.md#samueladaptersgiteaapipy). Konkrete Prüffälle: `test_response_size_limit_blocks_before_json_parsing`, `test_request_once_does_not_retry_ambiguous_post`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/adapters/gitea/tests/test_api.py`.

## samuel/adapters/gitea/tests/test_execution_provider.py

Regressionstests zu [execution_provider.py](scm.md#samueladaptersgiteaexecution_providerpy). Konkrete Prüffälle: `test_shipped_execution_profile_is_disabled_and_unqualified`, `test_enabled_profile_requires_explicit_required_qualification`, `test_enabled_profile_rejects_placeholder_trust_digests`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/adapters/gitea/tests/test_execution_provider.py`.

## samuel/adapters/github/__init__.py

Kennzeichnet den Paketnamensraum `samuel.adapters.github`.

## samuel/adapters/github/adapter.py

Übersetzt die unterstützten Versionsverwaltungsoperationen in Aufrufe für GitHub.

**Übergaben im Code**

- `GitHubAdapter.compare_commits` ruft `compare_local_commits(project_root=self._project_root, repository=self.repository_identity, base_sha=base_sha, head_sha=head_sha, max_diff_bytes=max_diff_bytes)` in [git_compare.py](scm.md#samueladaptersgit_comparepy) auf.
- `GitHubAdapter.get_label_events` ruft `SCMLabelEvent(source_id=…, label=label, actor=actor, actor_type=…, timestamp=…)` in [types.py](vertraege.md#samuelcoretypespy) auf.
- `GitHubAdapter.get_pr_revision` ruft `PullRequestRevision(repository=self.repository_identity, base_sha=…, head_sha=…)` in [evaluation_subject.py](vertraege.md#samuelcoreevaluation_subjectpy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_response_dict(value: dict | list | None, operation: str) → dict[str, Any]`
- `_response_list(value: dict | list | None, operation: str) → list[dict[str, Any]]`
- `normalize_github_api_url(base_url: str) → str`
- Typ `GitHubAdapter` · Basistypen `IVersionControl`
- `GitHubAdapter.__init__(self, repo: str, auth: IAuthProvider, *, base_url: str=…, project_root: Path | None=None, request_timeout: float=60.0, bot_user: str=…)`
- Eigenschaft `GitHubAdapter.capabilities → set[str]`
- Eigenschaft `GitHubAdapter.repository_identity → str`
- `GitHubAdapter.workflow_files(self) → list[str] | None`
- `GitHubAdapter.propose_python_ci(self, runner: str, expected_preview: str) → dict`
- `GitHubAdapter.resolve_ref(self, ref: str) → str`
- `GitHubAdapter.resolve_ref_optional(self, ref: str) → str | None`
- `GitHubAdapter.compare_commits(self, base_sha: str, head_sha: str, *, max_diff_bytes: int) → RevisionComparison`
- `GitHubAdapter.read_file_at_revision(self, head_sha: str, path: str, *, max_file_bytes: int) → str | None`
- `GitHubAdapter.get_pr_revision(self, pr_id: int) → PullRequestRevision`
- `GitHubAdapter.get_pr(self, pr_id: int) → PR`
- `GitHubAdapter.find_pr_by_marker(self, marker: str, *, head: str, base: str) → PR | None`
- `GitHubAdapter.get_branch_protection(self, branch: str) → dict | None`
- `GitHubAdapter.get_issue(self, number: int) → Issue`
- `GitHubAdapter.get_comments(self, number: int) → list[Comment]`
- `GitHubAdapter.get_label_events(self, number: int, label: str) → list[SCMLabelEvent]`
- `GitHubAdapter.post_comment(self, number: int, body: str) → Comment`
- `GitHubAdapter.create_pr(self, head: str, base: str, title: str, body: str) → PR`
- `GitHubAdapter.swap_label(self, number: int, remove: str, add: str) → None`
- `GitHubAdapter.list_labels(self) → list[dict]`
- `GitHubAdapter.create_label(self, name: str, color: str, description: str=…) → dict`
- `GitHubAdapter.list_issues(self, labels: list[str]) → list[Issue]`
- `GitHubAdapter.close_issue(self, number: int) → None`
- `GitHubAdapter.merge_pr(self, pr_id: int) → bool`
- `GitHubAdapter.issue_url(self, number: int) → str`
- `GitHubAdapter.pr_url(self, pr_id: int) → str`
- `GitHubAdapter.branch_url(self, branch: str) → str`
- Statische Methode `GitHubAdapter._to_issue(data: dict) → Issue`
- Statische Methode `GitHubAdapter._to_comment(data: dict) → Comment`
- Statische Methode `GitHubAdapter._to_pr(data: dict) → PR`

</details>

## samuel/adapters/github/api.py

Führt HTTP-Anfragen gegen die GitHub-API aus und verarbeitet deren Rückgaben.

**Übergaben im Code**

- `GitHubAPI.request` ruft `log_scm_permission(log, self._diagnostic_actor, method, path, PermissionOutcome.SUCCEEDED)` in [permission_diagnostics.py](vertraege.md#samuelcorepermission_diagnosticspy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `GitHubAPIError` · Basistypen `Exception`
- `GitHubAPIError.__init__(self, status: int, method: str, path: str, body: str=…)`
- Typ `GitHubAPI`
- `GitHubAPI.__init__(self, auth: IAuthProvider, *, base_url: str=…, timeout: float=60.0, opener: urllib.request.OpenerDirector | None=None, diagnostic_actor: PermissionActor=…)`
- `GitHubAPI.request(self, method: str, path: str, data: dict | None=None) → dict | list | None`

</details>

## samuel/adapters/github/auth.py

Stellt Authentisierung für den GitHub-Anschluss bereit.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `GitHubTokenAuth` · Basistypen `IAuthProvider`
- `GitHubTokenAuth.__init__(self, token: str) → None`
- `GitHubTokenAuth.get_token(self) → str`
- `GitHubTokenAuth.is_valid(self) → bool`
- `GitHubTokenAuth.refresh(self) → None`
- Typ `GitHubAppAuth` · Basistypen `IAuthProvider`
- `GitHubAppAuth.__init__(self, app_id: str, private_key: str, installation_id: str, *, base_url: str=…) → None`
- `GitHubAppAuth.get_token(self) → str`
- `GitHubAppAuth.is_valid(self) → bool`
- `GitHubAppAuth.refresh(self) → None`
- `GitHubAppAuth._create_jwt(self) → str`

</details>

## samuel/adapters/github/tests/__init__.py

Kennzeichnet das Testpaket für github.

## samuel/adapters/github/tests/test_adapter.py

Regressionstests zu [adapter.py](scm.md#samueladaptersgithubadapterpy). Konkrete Prüffälle: `test_repository_identity_preserves_exact_enterprise_origin`, `test_normalizes_api_url`, `test_capabilities`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/adapters/github/tests/test_adapter.py`.

## samuel/adapters/actions_readiness.py

Liest Workflowdateien und sichtbare Actions-Runner und ordnet sie dem erwarteten CI-Status des Projekts zu.

**Übergaben im Code**

- `inspect_actions` ruft `StaticTokenAuth(token)` in [static_token.py](adapter.md#samueladaptersauthstatic_tokenpy) auf.
- `inspect_workflows` ruft `workflow_files(read, repo, directory)` in [scm_workflows.py](scm.md#samueladaptersscm_workflowspy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_finding(status: str, detail: str, fix: str=…) → dict[str, str]`
- `_runner_labels(value: Any) → list[str]`
- `_last_job(read: Read, api: str, file: str, job: str, provider: str) → tuple[str, str, int | None]`
- `_availability(read: Read, api: str, labels: list[str], provider: str, previous_runner: int | None) → dict[str, str]`
- `inspect_actions(provider: str, url: str, token: str, repo: str, context: str) → dict[str, Any]`
- `inspect_workflows(read: Read, repo: str, provider: str, context: str) → dict[str, Any]`

</details>

## samuel/adapters/git_transport/managed_checkout.py

Bereitet die verwaltete Git-Arbeitskopie für den Betriebsstart im Container vor.

**Übergaben im Code**

- `prepare_checkout` ruft `canonical_repository_url(repository)` in [git_remote.py](kern.md#samuelcoregit_remotepy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `prepare_checkout(host: str, repository: str, branch: str, username: str, token: str) → tuple[dict[str, Any], str]`

</details>

## samuel/adapters/scm_workflows.py

Erstellt für ein erkanntes Python-Projekt eine überprüfbare CI-Vorlage und schlägt sie als Pull Request vor.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `repository_labels(request: Callable[..., Any], repo: str, provider: str) → list[dict]`
- `workflow_files(request: Callable[..., Any], repo: str, provider: str) → list[str] | None`
- `has_python_sources(request: Callable[..., Any], api: str) → bool`
- `propose_python_ci(request: Callable[..., Any], repo: str, provider: str, repository_identity: str, find_pr: Callable[..., PR | None], create_pr: Callable[[str, str, str, str], PR], runner: str, expected_preview: str) → dict[str, Any]`

</details>

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#git-scm-und-externe-prüfläufe) |
