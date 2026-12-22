# Öffentliche Erweiterungen und Dokumentinventar

<!-- Pfadanzeige -->
[Startseite](../../index.md) → [Integrieren und entwickeln](../index.md) → [Modulverzeichnis des Produktpakets](index.md) → **Öffentliche Erweiterungen und Dokumentinventar**
<!-- /Pfadanzeige -->

Die externe Vertragsgrenze verarbeitet versionierte Daten. Vorbereitung, Validierung und Projektion sind getrennt von einem Eingriff in den laufenden Workflow.

[Zur fachlichen Anleitung](../quellen/extension-contract.md) · [Gesamtes Modulverzeichnis](index.md)

## samuel/documentation_capability.py

Verbindet die Inventaranfrage mit dem konkreten Git-Stand und prüft die zurückgemeldeten Dokumentbytes.

**Übergaben im Code**

- `prepare_documentation_exchange` ruft `canonical_contract_bytes(policy)` in [__init__.py](extern.md#samuelextensions__init__py) auf.
- `verify_documentation_exchange` ruft `load_extension_request(request_path)` in [__init__.py](extern.md#samuelextensions__init__py) auf.
- `_artifact` ruft `ArtifactReference(path=path, digest=…, size_bytes=…, media_type=…)` in [__init__.py](extern.md#samuelextensions__init__py) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `DocumentationVerification`
    - Deklarierte Felder: `request: ExtensionRequest`, `result: ExtensionResult`, `policy: DocumentationPolicy`, `claims: DocumentationClaims`.
- `_digest(data: bytes) → str`
- `_safe_repository_path(value: str) → str`
- `_git(root: Path, *args: str, binary: bool=False) → str | bytes`
- `_head(root: Path) → str`
- `_git_blob(root: Path, head_sha: str, path: str) → bytes`
- `_model_from_bytes(data: bytes, model: type[DocumentationPolicy]) → DocumentationPolicy`
- `_atomic_write(path: Path, data: bytes) → None`
- `_artifact(path: str, data: bytes) → ArtifactReference`
- `prepare_documentation_exchange(*, repository_root: Path, repository: str, policy_path: str, exchange_root: Path, request_id: str) → tuple[ExtensionRequest, Path]`
- `_sensitive_findings(path: str, content: str) → list[dict[str, Any]]`
- `verify_documentation_exchange(*, repository_root: Path, exchange_root: Path, request_path: Path, result_path: Path) → DocumentationVerification`
- `build_documentation_projection(verification: DocumentationVerification, *, source_url_template: str) → dict[str, bytes]`

</details>

## samuel/documentation_cli.py

Übersetzt die Befehle für das Dokumentinventar in Vorbereitung, Validierung und Projektion.

**Übergaben im Code**

- `main` ruft `prepare_documentation_exchange(repository_root=args.repository_root, repository=args.repository, policy_path=args.policy, exchange_root=args.exchange_root, request_id=args.request_id)` in [documentation_capability.py](extern.md#samueldocumentation_capabilitypy) auf.
- `_verification` ruft `verify_documentation_exchange(repository_root=args.repository_root, exchange_root=args.exchange_root, request_path=args.request, result_path=args.result)` in [documentation_capability.py](extern.md#samueldocumentation_capabilitypy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_print(value: object) → None`
- `_verification(args: argparse.Namespace) → DocumentationVerification`
- `main(argv: list[str] | None=None) → int`

</details>

## samuel/extensions/__init__.py

Stellt beim Import des Pakets folgende Namen aus den jeweiligen Implementierungsmodulen bereit: `CAPABILITY_ID`, `CLAIM_FAMILY`, `CONTRACT_VERSION`, `ArtifactReference`, `CapabilityManifest`, `CapabilityPolicy`, `CapabilityResolution`, `ContractError`, `ExtensionConfiguration`, `ExtensionRequest`, `ExtensionResult`, `ExtensionSubject`, `canonical_contract_bytes`, `contract_digest`, `load_capability_manifest`, `load_extension_policy`, `load_extension_request`, `load_extension_result`, `resolve_capability`, `validate_result_binding`, `verify_artifact_reference`, `DOCUMENTATION_CLAIMS_SCHEMA`, `DOCUMENTATION_POLICY_SCHEMA`, `DocumentationClaim`, `DocumentationClaims`, `DocumentationConsumer`, `DocumentationPolicy`, `load_documentation_claims`, `load_documentation_policy`.

## samuel/extensions/cli.py

Stellt die CLI für Validierung und Status des externen Datenvertrags bereit.

**Übergaben im Code**

- `main` ruft `load_extension_policy(args.config)` in [contract.py](extern.md#samuelextensionscontractpy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_print(value: object) → None`
- `main(argv: list[str] | None=None) → int`

</details>

## samuel/extensions/contract.py

Liest und prüft Manifest, Richtlinie, Anfrage und Ergebnis eines externen Consumers.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `ContractError` · Basistypen `ValueError`
- Typ `_ClosedModel` · Basistypen `BaseModel`
- `_validate_digest(value: str) → str`
- `_validate_relative_path(value: str) → str`
- Typ `ArtifactReference` · Basistypen `_ClosedModel`
    - Deklarierte Felder: `path: str`, `digest: str`, `size_bytes: int`, `media_type: Literal['application/json']`.
- Typ `CapabilityManifest` · Basistypen `_ClosedModel`
    - Deklarierte Felder: `schema_id: Literal['samuel-extension-capability.v1']`, `capability_id: Literal['documentation.static_claims']`, `contract_version: Literal['1.0']`, `transport: Literal['filesystem-json']`, `effect: Literal['advisory']`, `claim_families: list[Literal['documentation.inventory.v1']]`, `permissions: list[Literal['repository:read']]`, `credentials: list[Literal['unsupported']]`.
- Klassenmethode `CapabilityManifest.validate_claim_families(cls, value: list[Literal['documentation.inventory.v1']]) → list[Literal['documentation.inventory.v1']]`
- Klassenmethode `CapabilityManifest.validate_permissions(cls, value: list[Literal['repository:read']]) → list[Literal['repository:read']]`
- Typ `CapabilityPolicy` · Basistypen `_ClosedModel`
    - Deklarierte Felder: `enabled: StrictBool`, `required: StrictBool`, `contract_version: Literal['1.0']`, `manifest_path: str | None`.
- Klassenmethode `CapabilityPolicy.validate_manifest_path(cls, value: str | None) → str | None`
- Typ `ExtensionConfiguration` · Basistypen `_ClosedModel`
    - Deklarierte Felder: `schema_version: Literal['1.0']`, `capabilities: dict[Literal['documentation.static_claims'], CapabilityPolicy]`.
- Klassenmethode `ExtensionConfiguration.validate_capabilities(cls, value: dict[Literal['documentation.static_claims'], CapabilityPolicy]) → dict[Literal['documentation.static_claims'], CapabilityPolicy]`
- Typ `ExtensionSubject` · Basistypen `_ClosedModel`
    - Deklarierte Felder: `repository: str`, `head_sha: str`.
- Klassenmethode `ExtensionSubject.validate_repository(cls, value: str) → str`
- Klassenmethode `ExtensionSubject.validate_head(cls, value: str) → str`
- Typ `ExtensionRequest` · Basistypen `_ClosedModel`
    - Deklarierte Felder: `schema_id: Literal['samuel-extension-request.v1']`, `capability_id: Literal['documentation.static_claims']`, `contract_version: Literal['1.0']`, `request_id: str`, `subject: ExtensionSubject`, `claim_family: Literal['documentation.inventory.v1']`, `effect: Literal['advisory']`, `policy_digest: str`, `input_artifact: ArtifactReference`.
- Typ `ExtensionResult` · Basistypen `_ClosedModel`
    - Deklarierte Felder: `schema_id: Literal['samuel-extension-result.v1']`, `capability_id: Literal['documentation.static_claims']`, `contract_version: Literal['1.0']`, `request_id: str`, `request_digest: str`, `subject: ExtensionSubject`, `claim_family: Literal['documentation.inventory.v1']`, `effect: Literal['advisory']`, `status: Literal['passed', 'failed', 'indeterminate']`, `output_artifact: ArtifactReference`.
- Typ `CapabilityResolution` · Basistypen `_ClosedModel`
    - Deklarierte Felder: `capability_id: Literal['documentation.static_claims']`, `enabled: bool`, `required: bool`, `available: bool`, `blocked: bool`, `status: Literal['disabled', 'available', 'absent', 'incompatible']`, `reason: str`, `manifest: CapabilityManifest | None`.
- `_reject_duplicate_keys(pairs: list[tuple[str, Any]]) → dict[str, Any]`
- `_read_json(path: Path) → Any`
- `_load_model(path: Path, model: type[_ClosedModel]) → _ClosedModel`
- `load_capability_manifest(path: Path | str) → CapabilityManifest`
- `load_extension_policy(config_path: Path | str) → CapabilityPolicy`
- `load_extension_request(path: Path | str) → ExtensionRequest`
- `load_extension_result(path: Path | str) → ExtensionResult`
- `contract_digest(value: BaseModel) → str`
- `canonical_contract_bytes(value: BaseModel) → bytes`
- `verify_artifact_reference(root: Path | str, reference: ArtifactReference) → Path`
- `resolve_capability(policy: CapabilityPolicy, *, manifest_path: Path | str | None=None) → CapabilityResolution`
- `validate_result_binding(request: ExtensionRequest, result: ExtensionResult) → None`

</details>

## samuel/extensions/documentation.py

Prüft die Nutzdaten des Dokumentinventars gegen das geschlossene Format der Claimfamilie.

**Übergaben im Code**

- `DocumentationPolicy.validate_repository` ruft `ExtensionSubject(repository=value, head_sha=…)` in [contract.py](extern.md#samuelextensionscontractpy) auf.
- `load_documentation_policy` ruft `_load_model(…, DocumentationPolicy)` in [contract.py](extern.md#samuelextensionscontractpy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_validate_repository_path(value: str) → str`
- `_validate_document_path(value: str) → str`
- Typ `DocumentationConsumer` · Basistypen `_ClosedModel`
    - Deklarierte Felder: `consumer_id: str`, `path: str`, `tool_digest: str`.
- Klassenmethode `DocumentationConsumer.validate_consumer_id(cls, value: str) → str`
- Typ `DocumentationPolicy` · Basistypen `_ClosedModel`
    - Deklarierte Felder: `schema_id: Literal['samuel-documentation-inventory-policy.v1']`, `repository: str`, `consumer: DocumentationConsumer`, `documents: list[str]`.
- Klassenmethode `DocumentationPolicy.validate_repository(cls, value: str) → str`
- Klassenmethode `DocumentationPolicy.validate_documents(cls, value: list[str]) → list[str]`
- Typ `DocumentationClaim` · Basistypen `_ClosedModel`
    - Deklarierte Felder: `path: str`, `digest: str`, `size_bytes: int`, `media_type: Literal['text/markdown']`.
- Typ `DocumentationClaims` · Basistypen `_ClosedModel`
    - Deklarierte Felder: `schema_id: Literal['samuel-documentation-inventory-claims.v1']`, `subject: ExtensionSubject`, `policy_digest: str`, `consumer_id: str`, `tool_digest: str`, `documents: list[DocumentationClaim]`.
- Klassenmethode `DocumentationClaims.validate_consumer_id(cls, value: str) → str`
- Klassenmethode `DocumentationClaims.validate_documents(cls, value: list[DocumentationClaim]) → list[DocumentationClaim]`
- `load_documentation_policy(path: Path | str) → DocumentationPolicy`
- `load_documentation_claims(path: Path | str) → DocumentationClaims`

</details>

## samuel/extensions/schemas/capability-manifest.v1.json

Beschreibt die deklarierten Fähigkeiten und Versionen eines externen Consumers.

## samuel/extensions/schemas/documentation-claims.v1.json

Bestimmt die Felder für die berichteten Dokumentbefunde.

## samuel/extensions/schemas/documentation-policy.v1.json

Beschreibt die zulässigen Ziele und Bedingungen einer Inventuranfrage.

## samuel/extensions/schemas/request.v1.json

Legt die Felder für den gebundenen Auftrag an einen externen Consumer fest.

## samuel/extensions/schemas/result.v1.json

Beschreibt das Rückgabeformat des Consumers und dessen Bezug auf die Anfrage.

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#öffentliche-erweiterungen-und-dokumentinventar) |
