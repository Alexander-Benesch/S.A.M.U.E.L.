# Modellrouting, Prompts, Verbrauch und Kosten

<!-- Pfadanzeige -->
[Startseite](../../index.md) → [Integrieren und entwickeln](../index.md) → [Modulverzeichnis des Produktpakets](index.md) → **Modellrouting, Prompts, Verbrauch und Kosten**
<!-- /Pfadanzeige -->

Für einen Aufruf bestimmen Aufgabe und Zeitfenster die Route. Budget, Wiederholungen, Ersatzrouten und Herkunftserfassung wirken an eigenen Stellen dieser Kette.

[Zur fachlichen Anleitung](../../operations/modellbetrieb.md) · [Gesamtes Modulverzeichnis](index.md)

## samuel/adapters/llm/circuit_breaker.py

Sperrt wiederholt fehlerhafte Anbieterrouten vorübergehend.

**Übergaben im Code**

- `CircuitBreakerAdapter._record_failure` ruft `ProviderCircuitOpen(payload=…, source=…)` in [events.py](kern.md#samuelcoreeventspy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `CircuitBreakerAdapter` · Basistypen `ILLMProvider`
- `CircuitBreakerAdapter.__init__(self, inner: ILLMProvider, on_event: Callable[[ProviderCircuitOpen], None] | None=None, *, failure_threshold: int | None=None, cooldown_seconds: int | None=None)`
- Eigenschaft `CircuitBreakerAdapter.context_window → int`
- Eigenschaft `CircuitBreakerAdapter.capabilities → set[str]`
- Eigenschaft `CircuitBreakerAdapter.state → str`
- `CircuitBreakerAdapter.complete(self, messages: list[dict], **kwargs: Any) → LLMResponse`
- `CircuitBreakerAdapter.estimate_tokens(self, text: str) → int`
- `CircuitBreakerAdapter._record_failure(self) → None`

</details>

## samuel/adapters/llm/costs.py

Verknüpft Verbrauch und Modellpreise für Kostenschätzungen und verarbeitet die Modelldaten des Katalogs.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `configure_catalog_endpoints(config: IConfig) → None`
- `_safe_fetch_error(exc: Exception) → str`
- `_catalog_rows(raw: object) → list[dict]`
- `configure_cache_ttl(hours: int) → None`
- `_default_cache_path() → Path`
- `_load_or_cache(cache_path: Path | None=None) → dict[str, dict]`
- `_fetch_models() → dict[str, dict]`
- `_fetch_benchmarks(models_dict: dict[str, dict], effective_key: str) → None`
- `refresh_pricing(cache_path: Path | None=None, api_key: str | None=None, *, config: IConfig | None=None, scope: str=…) → dict`
- `_refresh_locked(cp: Path, scope: str, api_key: str | None) → dict`
- `get_models_for_provider(provider: str) → list[dict]`
- `get_pricing_info(cache_path: Path | None=None) → dict`
- `get_openrouter_model_status(model: str, cache_path: Path | None=None) → dict[str, object]`
- `_find_model_metadata(model: str) → dict | None`
- `get_model_reasoning_info(model: str) → dict[str, object]`
- `get_model_suitability(model: str, task: str, *, threshold: float=50.0, overqualification_margin_ratio: float | None=None) → dict[str, object]`
- `_comparable_price(metadata: dict | None) → tuple[float, float] | None`
- `get_model_cost_advisory(model: str, task: str, *, threshold: float, overqualification_margin_ratio: float, enabled: bool) → dict[str, object]`
- `_find_or_price(provider: str, model: str) → tuple[float, float] | None`
- `estimate_cost(provider: str, model: str, input_tokens: int=0, output_tokens: int=0, cached_tokens: int=0) → float`

</details>

## samuel/adapters/llm/fallback.py

Versucht bei geeigneten Anbieterfehlern die konfigurierten Ersatzrouten in der festgelegten Reihenfolge.

**Übergaben im Code**

- `FallbackLLMAdapter.complete` ruft `ProviderFallbackUsed(payload=…, source=…)` in [events.py](kern.md#samuelcoreeventspy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `FallbackLLMAdapter` · Basistypen `ILLMProvider`
- `FallbackLLMAdapter.__init__(self, providers: list[tuple[str, ILLMProvider]], *, on_fallback: Callable[[ProviderFallbackUsed], None] | None=None) → None`
- Eigenschaft `FallbackLLMAdapter.context_window → int`
- Eigenschaft `FallbackLLMAdapter.capabilities → set[str]`
- `FallbackLLMAdapter.complete(self, messages: list[dict], **kwargs: Any) → LLMResponse`
- `FallbackLLMAdapter.estimate_tokens(self, text: str) → int`

</details>

## samuel/adapters/llm/metering.py

Erfasst den vom Modellaufruf gemeldeten Verbrauch.

**Übergaben im Code**

- `MeteringLLMAdapter.complete` ruft `prompt_digest(messages)` in [profiles.py](routing.md#samueladaptersllmprofilespy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `MeteringLLMAdapter` · Basistypen `ILLMProvider`
- `MeteringLLMAdapter.__init__(self, inner: ILLMProvider, bus: Any, provider_name: str, quality_lookup: Any=None, *, model_name: str=…) → None`
- Eigenschaft `MeteringLLMAdapter.context_window → int`
- Eigenschaft `MeteringLLMAdapter.capabilities → set[str]`
- `MeteringLLMAdapter.call_activity_status(self) → dict[str, Any]`
- `MeteringLLMAdapter._finish_call(self, call_id: str, *, outcome: str, model: str=…, error_class: str=…, prompt_binding: dict[str, Any] | None=None) → None`
- `MeteringLLMAdapter.complete(self, messages: list[dict], **kwargs: Any) → LLMResponse`
- `MeteringLLMAdapter.estimate_tokens(self, text: str) → int`

</details>

## samuel/adapters/llm/profiles.py

Ermittelt die Herkunft der wirksamen Promptkonfiguration für die Nachweisführung.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `prompt_digest(value: Any) → str`
- `prompt_profile(resolved: dict, *, task: str, provider: str, model: str, route: str=…, custom_binding: bool=False) → dict[str, Any]`

</details>

## samuel/adapters/llm/prompts.py

Löst die zur Aufgabe passende Promptdatei und die geltenden Überschreibungen auf.

**Übergaben im Code**

- `_checked_prompt_name` ruft `prompt_filename_error(name)` in [config.py](laufzeit.md#samuelcoreconfigpy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `_prompt_directory(path: Path, *, root: Path, create: bool=False) → Iterator[int]`
- `_checked_prompt_name(path: Path, *, root: Path) → str`
- `_read_prompt(path: Path, root: Path) → tuple[str, os.stat_result]`
- `_candidate_root(path: Path, config_dir: str | Path) → Path`
- `_list_prompts(path: Path, root: Path, source: str) → list[dict]`
- `_sanitize_segment(value: str | None) → str`
- `_resolve_effective_filename(name: str | None, by_provider: dict | None, provider: str | None) → str`
- `load_system_prompt(name: str | None, config_dir: str | Path=…, *, provider: str | None=None, model: str | None=None, by_provider: dict | None=None) → str`
- `resolve_prompt(name: str | None, config_dir: str | Path=…, *, provider: str | None=None, model: str | None=None, by_provider: dict | None=None, scope: str | None=None, overrides: dict[str, str] | None=None, warn: bool=True) → dict`
- `prompt_file_key(name: str, scope: str | None=None) → str`
- `split_prompt_key(key: str) → tuple[str, str]`
- `snapshot_prompts(config_dir: Path) → dict[str, str]`
- `load_prompt_at_scope(name: str | None, config_dir: str | Path=…, scope: str | None=None) → str`
- `_scope_to_subdir(scope: str | None) → tuple[str | None, str]`
- `list_available_prompts(config_dir: str | Path=…, scope: str | None=None) → list[dict]`
- `write_prompt(name: str, content: str, config_dir: str | Path=…, scope: str | None=None) → dict`
- `delete_prompt(name: str, config_dir: str | Path=…, scope: str | None=None) → dict`
- `resolve_prompt_source(name: str | None, config_dir: str | Path=…, *, provider: str | None=None, model: str | None=None, by_provider: dict | None=None, scope: str | None=None) → dict`

</details>

## samuel/adapters/llm/retry.py

Wiederholt einen Modellaufruf begrenzt bei den unterstützten Fehlerklassen.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `is_retryable(exc: BaseException) → bool`
- Typ `RetryLLMAdapter` · Basistypen `ILLMProvider`
- `RetryLLMAdapter.__init__(self, inner: ILLMProvider, *, max_attempts: int=…, base_delay_s: float=…, sleep_fn: Callable[[float], None] | None=None)`
- Eigenschaft `RetryLLMAdapter.context_window → int`
- Eigenschaft `RetryLLMAdapter.capabilities → set[str]`
- `RetryLLMAdapter.complete(self, messages: list[dict], **kwargs: Any) → LLMResponse`
- `RetryLLMAdapter.estimate_tokens(self, text: str) → int`

</details>

## samuel/adapters/llm/sanitizer.py

Bereinigt konfigurierte sensible Muster vor der Übergabe an den Anbieter.

Bei Implementierungspatches erhält der Adapter HTML-Tags und Entities als Quelltext. Für Prosa gelten die üblichen Ausgabegrenzen.

**Übergaben im Code**

- `SanitizingLLMAdapter.complete` ruft `strip_html(response.text)` in [types.py](vertraege.md#samuelcoretypespy) auf.
- `SanitizingLLMAdapter.__init__` ruft `PromptSanitizer(pii_config)` in [handler.py](beobachtung.md#samuelslicesprivacyhandlerpy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `SanitizingLLMAdapter` · Basistypen `ILLMProvider`
- `SanitizingLLMAdapter.__init__(self, inner: ILLMProvider, *, pii_config: dict[str, Any] | None=None)`
- Eigenschaft `SanitizingLLMAdapter.context_window → int`
- Eigenschaft `SanitizingLLMAdapter.capabilities → set[str]`
- `SanitizingLLMAdapter.complete(self, messages: list[dict], **kwargs: Any) → LLMResponse`
- `SanitizingLLMAdapter._sanitize_messages(self, messages: list[dict]) → list[dict]`
- `SanitizingLLMAdapter.estimate_tokens(self, text: str) → int`

</details>

## samuel/adapters/llm/scheduled_routing.py

Wählt beim Aufruf anhand Aufgabe und Uhrzeit den Nacht-, Tages- oder Standardadapter.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `ScheduledTaskRoutingAdapter` · Basistypen `ILLMProvider`
- `ScheduledTaskRoutingAdapter.__init__(self, default: ILLMProvider, by_task_day: dict[str, ILLMProvider], by_task_night: dict[str, ILLMProvider], schedules: dict[str, dict]) → None`
- `ScheduledTaskRoutingAdapter.complete(self, messages: list[dict], *, task: str | None=None, **kwargs: Any) → LLMResponse`
- `ScheduledTaskRoutingAdapter.estimate_tokens(self, text: str) → int`
- Eigenschaft `ScheduledTaskRoutingAdapter.context_window → int`
- Eigenschaft `ScheduledTaskRoutingAdapter.capabilities → set[str]`

</details>

## samuel/adapters/llm/system_prompt.py

Ergänzt aus der wirksamen Konfiguration den Aufgabenprompt vor dem Modellaufruf.

**Übergaben im Code**

- `SystemPromptInjectorAdapter.complete` ruft `prompt_digest(effective)` in [profiles.py](routing.md#samueladaptersllmprofilespy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `SystemPromptInjectorAdapter` · Basistypen `ILLMProvider`
- `SystemPromptInjectorAdapter.__init__(self, inner: ILLMProvider, *, system_prompt: str, profile: dict[str, Any] | None=None) → None`
- Eigenschaft `SystemPromptInjectorAdapter.context_window → int`
- Eigenschaft `SystemPromptInjectorAdapter.capabilities → set[str]`
- `SystemPromptInjectorAdapter.estimate_tokens(self, text: str) → int`
- `SystemPromptInjectorAdapter.complete(self, messages: list[dict], **kwargs: Any) → LLMResponse`

</details>

## samuel/adapters/llm/task_routing.py

Wählt den Anbieteranschluss anhand der übergebenen Modellaufgabe.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `TaskRoutingLLMAdapter` · Basistypen `ILLMProvider`
- `TaskRoutingLLMAdapter.__init__(self, default: ILLMProvider, by_task: dict[str, ILLMProvider]) → None`
- `TaskRoutingLLMAdapter.complete(self, messages: list[dict], *, task: str | None=None, **kwargs: Any) → LLMResponse`
- `TaskRoutingLLMAdapter.estimate_tokens(self, text: str) → int`
- Eigenschaft `TaskRoutingLLMAdapter.context_window → int`
- Eigenschaft `TaskRoutingLLMAdapter.capabilities → set[str]`

</details>

## samuel/adapters/llm/tests/test_circuit_breaker.py

Regressionstests zu [circuit_breaker.py](routing.md#samueladaptersllmcircuit_breakerpy). Konkrete Prüffälle: `test_passes_through`, `test_delegates_properties`, `test_opens_after_threshold`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/adapters/llm/tests/test_circuit_breaker.py`.

## samuel/adapters/llm/tests/test_costs.py

Regressionstests zu [costs.py](routing.md#samueladaptersllmcostspy). Konkrete Prüffälle: `test_refresh_pricing_merges_authenticated_benchmarks`, `test_refresh_pricing_keeps_models_and_reports_benchmark_failure`, `test_old_cache_schema_requires_visible_refresh`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/adapters/llm/tests/test_costs.py`.

## samuel/adapters/llm/tests/test_fallback.py

Regressionstests zu [fallback.py](routing.md#samueladaptersllmfallbackpy). Konkrete Prüffälle: `test_primary_success_does_not_call_fallback`, `test_provider_error_uses_next_provider`, `test_fallback_publishes_existing_audit_event`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/adapters/llm/tests/test_fallback.py`.

## samuel/adapters/llm/tests/test_metering.py

Regressionstests zu [metering.py](routing.md#samueladaptersllmmeteringpy). Konkrete Prüffälle: `test_activity_lifetime_is_bound_to_real_call_and_response`, `test_activity_failure_is_redacted_and_does_not_leave_running_call`, `test_parallel_call_lifetimes_do_not_clear_each_other`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/adapters/llm/tests/test_metering.py`.

## samuel/adapters/llm/tests/test_prompts.py

Regressionstests zu [prompts.py](routing.md#samueladaptersllmpromptspy). Konkrete Prüffälle: `test_load_system_prompt_from_package`, `test_package_planner_prompt_matches_canonical_scope_layout`, `test_package_reviewer_prompt_matches_closed_review_contract`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/adapters/llm/tests/test_prompts.py`.

## samuel/adapters/llm/tests/test_retry.py

Regressionstests zu [retry.py](routing.md#samueladaptersllmretrypy). Konkrete Prüffälle: `test_rate_limit_and_5xx_retryable`, `test_4xx_not_retryable`, `test_timeout_retryable`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/adapters/llm/tests/test_retry.py`.

## samuel/adapters/llm/tests/test_sanitizer.py

Regressionstests zu [sanitizer.py](routing.md#samueladaptersllmsanitizerpy). Konkrete Prüffälle: `test_local_curl_context_survives_provider_roundtrip`, `test_strips_html`, `test_truncates_excessive`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/adapters/llm/tests/test_sanitizer.py`.

## samuel/adapters/llm/tests/test_scheduled_routing.py

Regressionstests zu [scheduled_routing.py](routing.md#samueladaptersllmscheduled_routingpy). Konkrete Prüffälle: `test_schedule_active_within_window`, `test_schedule_active_midnight_crossing`, `test_schedule_inactive_flag_false`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/adapters/llm/tests/test_scheduled_routing.py`.

## samuel/adapters/llm/tests/test_system_prompt.py

Regressionstests zu [system_prompt.py](routing.md#samueladaptersllmsystem_promptpy). Konkrete Prüffälle: `test_prepends_system_message_when_caller_has_none`, `test_does_not_override_caller_system_message`, `test_empty_prompt_is_passthrough`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/adapters/llm/tests/test_system_prompt.py`.

## samuel/adapters/llm/tests/test_token_budget.py

Regressionstests zu [token_budget.py](routing.md#samueladaptersllmtoken_budgetpy). Konkrete Prüffälle: `test_applies_content_budget_and_temperature`, `test_openrouter_reasoning_reserve_is_added_to_content_budget`, `test_metadata_is_authoritative_over_name_heuristic`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/adapters/llm/tests/test_token_budget.py`.

## samuel/adapters/llm/tests/test_workflow_budget.py

Regressionstests zu [workflow_budget.py](routing.md#samueladaptersllmworkflow_budgetpy). Konkrete Prüffälle: `test_success_reserves_before_call_and_settles_reported_usage`, `test_unreported_usage_keeps_complete_reservation`, `test_retry_reserves_each_physical_attempt_and_holds_unknown_usage`.

Einzeln ausführen: `.venv/bin/python -m pytest -q samuel/adapters/llm/tests/test_workflow_budget.py`.

## samuel/adapters/llm/token_budget.py

Begrenzt die zulässige Größe der Antwort einer Modellaufgabe.

**Übergaben im Code**

- `TokenBudgetLLMAdapter.complete` ruft `get_model_reasoning_info(self._model)` in [costs.py](routing.md#samueladaptersllmcostspy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- Typ `TokenBudgetLLMAdapter` · Basistypen `ILLMProvider`
- `TokenBudgetLLMAdapter.__init__(self, inner: ILLMProvider, *, provider: str, model: str | None, content_max_tokens: int | None, temperature: float | None, reasoning_reserve: int=0) → None`
- Eigenschaft `TokenBudgetLLMAdapter.context_window → int`
- Eigenschaft `TokenBudgetLLMAdapter.capabilities → set[str]`
- `TokenBudgetLLMAdapter.complete(self, messages: list[dict], **kwargs: Any) → LLMResponse`
- `TokenBudgetLLMAdapter.estimate_tokens(self, text: str) → int`

</details>

## samuel/adapters/llm/workflow_budget.py

Reserviert vor dem Versuch Tokens aus dem gemeinsamen Workflowbudget und verrechnet den Rücklauf.

**Übergaben im Code**

- `WorkflowTokenBudgetLLMAdapter.complete` ruft `LLMBudgetAttemptRecord(attempt_key=…, admission_key=admission_key, logical_call_id=logical_call_id, provider=self._provider, model=self._model, task=task, input_upper_bound=input_bound, output_upper_bound=output_bound, reserved_tokens=…)` in [state.py](laufzeit.md#samuelcorestatepy) auf.
- `WorkflowTokenBudgetLLMAdapter._binding` ruft `authority_event_binding(…, authority_epoch=authority_epoch)` in [state.py](laufzeit.md#samuelcorestatepy) auf.
- `WorkflowTokenBudgetLLMAdapter._blocked` ruft `LLMBudgetBlocked(correlation_id=…, payload=…)` in [events.py](kern.md#samuelcoreeventspy) auf.

<details>
<summary>Signaturen und deklarierte Felder</summary>

- `logical_call_scope() → Iterator[str]`
- Typ `LogicalCallLLMAdapter` · Basistypen `ILLMProvider`
- `LogicalCallLLMAdapter.__init__(self, inner: ILLMProvider) → None`
- Eigenschaft `LogicalCallLLMAdapter.context_window → int`
- Eigenschaft `LogicalCallLLMAdapter.capabilities → set[str]`
- `LogicalCallLLMAdapter.complete(self, messages: list[dict], **kwargs: Any) → LLMResponse`
- `LogicalCallLLMAdapter.estimate_tokens(self, text: str) → int`
- `_input_token_upper_bound(messages: list[dict]) → int`
- Typ `WorkflowTokenBudgetLLMAdapter` · Basistypen `ILLMProvider`
- `WorkflowTokenBudgetLLMAdapter.__init__(self, inner: ILLMProvider, *, authority_store: IAuthorityStateStore, provider: str, model: str, bus: Any | None=None) → None`
- Eigenschaft `WorkflowTokenBudgetLLMAdapter.context_window → int`
- Eigenschaft `WorkflowTokenBudgetLLMAdapter.capabilities → set[str]`
- `WorkflowTokenBudgetLLMAdapter._publish(self, event: Any) → None`
- `WorkflowTokenBudgetLLMAdapter._binding(self, authority_epoch: int) → dict[str, Any]`
- `WorkflowTokenBudgetLLMAdapter._blocked(self, issue: int, code: str, task: str) → ProviderUnavailable`
- `WorkflowTokenBudgetLLMAdapter.complete(self, messages: list[dict], **kwargs: Any) → LLMResponse`
- `WorkflowTokenBudgetLLMAdapter.estimate_tokens(self, text: str) → int`

</details>

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#modellrouting-prompts-verbrauch-und-kosten) |
