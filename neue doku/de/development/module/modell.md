# Modellanbieter und Antwortformate

<!-- Pfadanzeige -->
[Startseite](../../index.md) → [Integrieren und entwickeln](../index.md) → [Modulverzeichnis des Produktpakets](index.md) → **Modellanbieter und Antwortformate**
<!-- /Pfadanzeige -->

Anbieteradapter setzen den gemeinsamen Port in das jeweilige Übertragungsformat um. Die Factory verbindet die ausgewählten Implementierungen mit der Aufrufkette.

[Zur fachlichen Anleitung](../model-provider.md) · [Gesamtes Modulverzeichnis](index.md)

## samuel/adapters/llm/__init__.py

Kennzeichnet den Paketnamensraum `samuel.adapters.llm`.

## samuel/adapters/llm/claude.py

Übersetzt Modellanfragen und Antworten für das native Anthropic-Nachrichtenformat.

**Übergaben im Code**

- `ClaudeAdapter.complete` ruft `LLMResponse(text=text, input_tokens=…, output_tokens=…, cached_tokens=…, stop_reason=stop_reason, model_used=model_used, latency_ms=latency, usage_reported=usage_reported)` in [types.py](vertraege.md#samuelcoretypespy) auf.
- `ClaudeAdapter.validate` ruft `http_get(…, headers=…, timeout=…)` in [http.py](modell.md#samueladaptersllmhttppy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `ClaudeAdapter` · Basistypen `ILLMProvider`
- `ClaudeAdapter.__init__(self, api_key: str, model: str=…, max_tokens: int=4096, timeout: int=120)`
- Eigenschaft `ClaudeAdapter.context_window → int`
- Eigenschaft `ClaudeAdapter.capabilities → set[str]`
- `ClaudeAdapter.complete(self, messages: list[dict], **kwargs: Any) → LLMResponse`
- `ClaudeAdapter.validate(self) → dict`
- `ClaudeAdapter.estimate_tokens(self, text: str) → int`
- `ClaudeAdapter.list_models(self) → list[dict]`

</details>

## samuel/adapters/llm/deepseek.py

Bindet DeepSeek über den gemeinsamen kompatiblen Modellanschluss an.

**Übergaben im Code**

- `DeepSeekAdapter.validate` ruft `http_get(…, headers=…, timeout=…)` in [http.py](modell.md#samueladaptersllmhttppy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `DeepSeekAdapter` · Basistypen `OpenAICompatAdapter`
- `DeepSeekAdapter.__init__(self, api_key: str, model: str=…, max_tokens: int=4096, timeout: int=120)`
- `DeepSeekAdapter.validate(self) → dict`

</details>

## samuel/adapters/llm/factory.py

Wählt zur Konfiguration den Anbieteradapter und baut die wirksame Aufrufkette.

**Übergaben im Code**

- `create_llm_adapter` ruft `configure_catalog_endpoints(config)` in [costs.py](routing.md#samueladaptersllmcostspy) auf.
- `_build_inner` ruft `ClaudeAdapter(api_key=…, model=…, timeout=…)` in [claude.py](modell.md#samueladaptersllmclaudepy) auf.
- `_build_llm_readiness` ruft `schedule_active(schedule)` in [schedule.py](laufzeit.md#samuelcoreschedulepy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_load_llm_defaults(config_dir: str | Path=…) → dict`
- `_provider_readiness(provider: str, model: str, config: IConfig, secrets: ISecretsProvider) → dict[str, Any]`
- `_configured_fallbacks(config: IConfig) → list[str]`
- `inspect_llm_routes(config: IConfig, secrets: ISecretsProvider, config_dir: Path, provider_override: str | None) → dict[str, Any]`
- `_build_llm_readiness(*, config: IConfig, secrets: ISecretsProvider, default_provider: str, fallback_names: list[str], tasks_cfg: dict[str, Any]) → dict[str, Any]`
- `_build_inner(provider_name: str, config: IConfig, secrets: ISecretsProvider, *, model_override: str | None=None, base_url_override: str | None=None, timeout_override: int | None=None) → ILLMProvider`
- `_wrap_metered(inner: ILLMProvider, bus: Any | None, provider_name: str, quality_lookup: Any=None, *, model_name: str=…) → ILLMProvider`
- `_wrap_retry(inner: ILLMProvider, llm_defaults: dict) → ILLMProvider`
- `_wrap_system_prompt(inner: ILLMProvider, *, system_prompt_name: str | None, config_dir: str, provider: str | None, model: str | None, by_provider: dict | None=None, overrides: dict[str, str] | None=None, profiles: list[dict] | None=None, task: str=…, route: str=…) → ILLMProvider`
- `create_llm_adapter(config: IConfig, secrets: ISecretsProvider, bus: Any | None=None, quality_lookup: Any=None, authority_store: IAuthorityStateStore | None=None, defaults_override: dict[str, Any] | None=None, prompt_overrides: dict[str, str] | None=None) → ILLMProvider`

</details>

## samuel/adapters/llm/fixed.py

Liefert vorbestimmte Antworten für reproduzierbare Testläufe.

**Übergaben im Code**

- `FixedResponseAdapter.complete` ruft `LLMResponse(text=text, input_tokens=…, output_tokens=…, model_used=self._model)` in [types.py](vertraege.md#samuelcoretypespy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `FixedResponseAdapter` · Basistypen `ILLMProvider`
- `FixedResponseAdapter.__init__(self, responses: str | list[str] | list[LLMResponse], *, context_window: int=128000, model: str=…) → None`
- `FixedResponseAdapter.complete(self, messages: list[dict], **kwargs: Any) → LLMResponse`
- `FixedResponseAdapter.estimate_tokens(self, text: str) → int`
- Eigenschaft `FixedResponseAdapter.context_window → int`

</details>

## samuel/adapters/llm/gemini.py

Übersetzt Modellaufrufe in das native Gemini-Format und liest die gemeldeten Antwortdaten.

**Übergaben im Code**

- `GeminiAdapter.complete` ruft `ProviderUnavailable(…, category=…, code=…)` in [errors.py](kern.md#samuelcoreerrorspy) auf.
- `GeminiAdapter.validate` ruft `http_get(url, headers=…, timeout=…)` in [http.py](modell.md#samueladaptersllmhttppy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `GeminiAdapter` · Basistypen `ILLMProvider`
- `GeminiAdapter.__init__(self, api_key: str, model: str=…, max_tokens: int=4096, timeout: int=60)`
- `GeminiAdapter.complete(self, messages: list[dict], **kwargs: Any) → LLMResponse`
- `GeminiAdapter.validate(self) → dict`
- `GeminiAdapter.estimate_tokens(self, text: str) → int`
- `GeminiAdapter.list_models(self) → list[dict]`

</details>

## samuel/adapters/llm/http.py

Kapselt den HTTP-Transport für Modellanbieter.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `http_post(url: str, payload: dict, headers: dict, timeout: int=60) → dict`
- `http_get(url: str, headers: dict | None=None, timeout: int=10) → tuple[int, dict | None]`

</details>

## samuel/adapters/llm/lmstudio.py

Verbindet Modellaufgaben mit einem erreichbaren LM-Studio-Endpunkt.

**Übergaben im Code**

- `LMStudioAdapter.validate` ruft `http_get(…, timeout=…)` in [http.py](modell.md#samueladaptersllmhttppy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `LMStudioAdapter` · Basistypen `OpenAICompatAdapter`
- `LMStudioAdapter.__init__(self, model: str=…, base_url: str=…, max_tokens: int=4096, timeout: int=120)`
- `LMStudioAdapter.validate(self) → dict`
- `LMStudioAdapter.list_models(self) → list[dict]`

</details>

## samuel/adapters/llm/manual.py

Übergibt Anfragen und Antworten über Dateien für den manuell bedienten Modellweg.

**Übergaben im Code**

- `ManualAdapter.complete` ruft `LLMResponse(text=…, input_tokens=…, output_tokens=…, cached_tokens=…, stop_reason=…, model_used=…, latency_ms=latency, usage_reported=…)` in [types.py](vertraege.md#samuelcoretypespy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `ManualLLMTimeout` · Basistypen `Exception`
- `_publish_text_atomically(path: Path, content: str) → None`
- `_load_response_payload(path: Path) → dict[str, Any]`
- `_is_pid_alive(pid: int) → bool`
- Typ `ManualAdapter` · Basistypen `ILLMProvider`
- `ManualAdapter.__init__(self, data_dir: Path | str=…, poll_interval: float=1.0, timeout_seconds: float=3600.0, id_generator: Callable[[], str] | None=None, context_window_size: int=200000) → None`
- Eigenschaft `ManualAdapter.context_window → int`
- `ManualAdapter._cleanup_orphans(self) → None`
- `ManualAdapter.complete(self, messages: list[dict], **kwargs: Any) → LLMResponse`
- `ManualAdapter.validate(self) → dict`
- `ManualAdapter.estimate_tokens(self, text: str) → int`
- `ManualAdapter.list_models(self) → list[dict]`

</details>

## samuel/adapters/llm/ollama.py

Bindet einen lokalen Ollama-Endpunkt an den Modellvertrag an.

**Übergaben im Code**

- `OllamaAdapter.complete` ruft `LLMResponse(text=…, input_tokens=…, output_tokens=…, stop_reason=…, model_used=model_used, latency_ms=latency, usage_reported=…)` in [types.py](vertraege.md#samuelcoretypespy) auf.
- `OllamaAdapter.validate` ruft `http_get(…, timeout=…)` in [http.py](modell.md#samueladaptersllmhttppy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `OllamaAdapter` · Basistypen `ILLMProvider`
- `OllamaAdapter.__init__(self, model: str=…, base_url: str=…, max_tokens: int=4096, timeout: int=120)`
- Eigenschaft `OllamaAdapter.context_window → int`
- Eigenschaft `OllamaAdapter.capabilities → set[str]`
- `OllamaAdapter.complete(self, messages: list[dict], **kwargs: Any) → LLMResponse`
- `OllamaAdapter.validate(self) → dict`
- `OllamaAdapter.estimate_tokens(self, text: str) → int`
- `OllamaAdapter.list_models(self) → list[dict]`

</details>

## samuel/adapters/llm/openai.py

Konfiguriert und prüft den OpenAI-Anschluss auf Basis des gemeinsamen kompatiblen Adapters.

**Übergaben im Code**

- `OpenAIAdapter.validate` ruft `http_get(…, headers=…, timeout=…)` in [http.py](modell.md#samueladaptersllmhttppy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `OpenAIAdapter` · Basistypen `OpenAICompatAdapter`
- `OpenAIAdapter.__init__(self, api_key: str, model: str=…, max_tokens: int=4096, timeout: int=120)`
- `OpenAIAdapter.validate(self) → dict`

</details>

## samuel/adapters/llm/openai_compat.py

Übersetzt Nachrichten und Nutzungsdaten zwischen kompatiblen Anbieter-APIs und dem internen Antworttyp.

**Übergaben im Code**

- `OpenAICompatAdapter.complete` ruft `is_truncated_stop_reason(finish_reason)` in [types.py](vertraege.md#samuelcoretypespy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `OpenAICompatAdapter` · Basistypen `ILLMProvider`
- `OpenAICompatAdapter.__init__(self, api_key: str, base_url: str, model: str, context_window: int=128000, max_tokens: int=4096, timeout: int=120, provider_caps: set[str] | None=None)`
- Eigenschaft `OpenAICompatAdapter.context_window → int`
- Eigenschaft `OpenAICompatAdapter.capabilities → set[str]`
- `OpenAICompatAdapter.complete(self, messages: list[dict], **kwargs: Any) → LLMResponse`
- `OpenAICompatAdapter.estimate_tokens(self, text: str) → int`
- `OpenAICompatAdapter.list_models(self) → list[dict]`

</details>

## samuel/adapters/llm/openrouter.py

Verwendet OpenRouter als Modell-Gateway und erschließt die unterstützten Kontoinformationen.

**Übergaben im Code**

- `OpenRouterAdapter.validate` ruft `http_get(…, headers=…, timeout=…)` in [http.py](modell.md#samueladaptersllmhttppy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `OpenRouterAdapter` · Basistypen `OpenAICompatAdapter`
- `OpenRouterAdapter.__init__(self, api_key: str, model: str=…, max_tokens: int=4096, timeout: int=60, referer: str=…, title: str=…)`
- `OpenRouterAdapter.validate(self) → dict`
- `OpenRouterAdapter.list_models(self) → list[dict]`

</details>

## samuel/adapters/llm/provider_errors.py

Ordnet Transportfehler und fehlerhafte Anbieterantworten dem gemeinsamen Fehlervertrag zu.

**Übergaben im Code**

- `malformed` ruft `ProviderUnavailable(provider, category=…, code=code)` in [errors.py](kern.md#samuelcoreerrorspy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `status_code(value: Any) → int | None`
- `safe_error_code(value: Any, fallback: str) → str`
- `usage_count(value: Any) → int`
- `malformed(provider: str, code: str) → ProviderUnavailable`
- `payload_error(provider: str, result: dict[str, Any]) → ProviderUnavailable | None`
- `call_json(provider: str, operation: Callable[[], Any]) → dict[str, Any]`

</details>

## samuel/adapters/llm/tests/__init__.py

Kennzeichnet das Testpaket für llm.

## samuel/adapters/llm/tests/test_adapters.py

Regressionstests im Paket `samuel.adapters.llm`. Konkrete Prüffälle: `test_native_adapters_flow_typed_transient_failures_through_retry`, `test_implements_interface`, `test_capabilities`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/adapters/llm/tests/test_adapters.py`.

## samuel/adapters/llm/tests/test_factory.py

Regressionstests zu [factory.py](modell.md#samueladaptersllmfactorypy). Konkrete Prüffälle: `test_activity_uses_selected_task_chain_without_calling_unused_routes`, `test_metadata_endpoint_overrides_leave_completion_adapter_unchanged`, `test_creates_ollama_by_default`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/adapters/llm/tests/test_factory.py`.

## samuel/adapters/llm/tests/test_fixed.py

Regressionstests zu [fixed.py](modell.md#samueladaptersllmfixedpy). Konkrete Prüffälle: `test_single_string_response_repeats`, `test_sequence_in_order`, `test_deterministic_same_input_same_output`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/adapters/llm/tests/test_fixed.py`.

## samuel/adapters/llm/tests/test_manual.py

Regressionstests zu [manual.py](modell.md#samueladaptersllmmanualpy). Konkrete Prüffälle: `test_round_trip_returns_llm_response`, `test_writes_request_file_with_payload`, `test_request_is_invisible_until_complete_atomic_publish`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/adapters/llm/tests/test_manual.py`.

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#modellanbieter-und-antwortformate) |
