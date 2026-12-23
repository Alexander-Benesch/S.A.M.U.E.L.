"""#301: Tests for the system-prompt loader."""

from __future__ import annotations

from pathlib import Path

import pytest

from samuel.adapters.llm.prompts import load_system_prompt
from samuel.core.acceptance import parse_acceptance_scope


def test_load_system_prompt_from_package():
    text = load_system_prompt("senior_python.md")
    assert "Rolle" in text or "Python" in text
    assert len(text) > 100


def test_package_planner_prompt_matches_canonical_scope_layout():
    """#860: numbered prose must not be drawn into the strict scope section."""
    text = load_system_prompt("planner.md")
    headings = (
        "### Betroffene Funktionen/Zeilen",
        "### Schritt-fuer-Schritt Vorgehen",
        "### Seiteneffekte / Regressionsrisiko",
        "### Änderungsscope",
        "### Akzeptanzkriterien",
    )

    assert all(text.count(heading) == 1 for heading in headings)
    assert [text.index(heading) for heading in headings] == sorted(
        text.index(heading) for heading in headings
    )
    assert "1. **Betroffene Funktionen/Zeilen**" not in text
    assert "4. **Akzeptanzkriterien**" not in text

    scope_start = text.index("### Änderungsscope")
    acceptance_start = text.index("### Akzeptanzkriterien")
    scope_example = text[scope_start:acceptance_start]
    parsed = parse_acceptance_scope(
        scope_example + "### Akzeptanzkriterien\n- [ ] [DIFF] pfad/datei.py"
    )

    assert parsed is not None
    assert [entry.value for entry in parsed.entries] == ["pfad/datei.py", "pfad/verzeichnis/"]
    assert "`[MANUAL]" in text
    assert "relevanten Dateiauszuegen" in text
    assert "Erfinde keine\neigenen Schwellenwerte" in text


def test_package_reviewer_prompt_matches_closed_review_contract():
    """#874: the system prompt must not contradict the runtime JSON contract."""
    text = load_system_prompt("reviewer.md")

    assert "exakt ein JSON-Objekt" in text
    assert "keinen Markdown-Text" in text
    assert "`pass`, `block` oder `indeterminate`" in text
    assert "Suggestions" in text and "`decision=pass`" in text
    assert "Fehlender unveränderter Kontext" in text
    assert "kein Grund für `indeterminate`" in text
    assert "llm: <modell> <datum>" in text
    assert "erwartete Attributionsmetadaten" in text
    assert "Transportsyntax" in text
    assert "Fazit" not in text
    assert "needs-discussion" not in text


def test_package_planner_manual_guidance_preserves_human_judgment_and_automatic_checks():
    text = " ".join(load_system_prompt("planner.md").split())

    assert "fachlicher Notwendigkeit, Projektvorgabe oder ausdrücklichem Auftrag" in text
    assert "Fehlende Tests, Toolchain oder Ausführungszugänge allein" in text
    assert "kein [MANUAL]" in text
    assert "fachliche Sichtprüfung" in text
    assert "was der Mensch beurteilen soll" in text
    assert "warum automatische Evidence nicht genügt" in text
    assert "Prüfe jeden gewählten Prüftyp und jede MANUAL-Begründung" in text
    assert "ersetzt weder Planfreigabe noch spätere gebundene MANUAL-Acceptance" in text
    assert "Jede AC muss maschinell pruefbar sein" not in text


def test_package_implementation_prompt_defers_wire_contract_to_runtime():
    text = load_system_prompt("senior_python.md")

    assert "Patch- und Slice-Contract der gebundenen Runtime-Nutzernachricht" in text
    assert "ausschließlich Python-Code" not in text
    assert "Maximal 3 SLICE-Anfragen" not in text


def test_package_healer_prompt_matches_bound_advisory_consumer():
    text = load_system_prompt("healer.md")

    assert "Korrekturrichtung" in text
    assert "Implementierungsagent" in text
    assert "SEARCH-Block" not in text
    assert "Auto-sicher" not in text


def test_load_system_prompt_operator_override(tmp_path):
    prompts_dir = tmp_path / "llm" / "prompts"
    prompts_dir.mkdir(parents=True)
    (prompts_dir / "custom.md").write_text(
        "# CUSTOM PROMPT\nFor operator override test.", encoding="utf-8"
    )

    text = load_system_prompt("custom.md", config_dir=str(tmp_path))
    assert "CUSTOM PROMPT" in text


def test_load_system_prompt_operator_overrides_package(tmp_path):
    """Operator file with same name as package file wins."""
    prompts_dir = tmp_path / "llm" / "prompts"
    prompts_dir.mkdir(parents=True)
    (prompts_dir / "planner.md").write_text("OPERATOR PLANNER", encoding="utf-8")

    text = load_system_prompt("planner.md", config_dir=str(tmp_path))
    assert text == "OPERATOR PLANNER"


def test_load_system_prompt_missing_returns_empty():
    text = load_system_prompt("nonexistent_xyz.md")
    assert text == ""


def test_load_system_prompt_empty_name_returns_empty():
    assert load_system_prompt("") == ""
    assert load_system_prompt(None) == ""


# #315: list_available_prompts + write_prompt
class TestListAvailablePrompts:
    def test_list_available_prompts_includes_package_and_operator(self, tmp_path):
        """#315-AC: name matches issue-body anchor for AC-Verifier."""
        from samuel.adapters.llm.prompts import list_available_prompts

        prompts_dir = tmp_path / "llm" / "prompts"
        prompts_dir.mkdir(parents=True)
        (prompts_dir / "custom_op.md").write_text("OP PROMPT", encoding="utf-8")
        (prompts_dir / "planner.md").write_text("OVERRIDE PLANNER", encoding="utf-8")

        rows = list_available_prompts(config_dir=str(tmp_path))
        names = {r["name"]: r for r in rows}
        # Package defaults present
        assert "senior_python.md" in names
        assert names["senior_python.md"]["source"] == "package"
        # Operator-only file present
        assert "custom_op.md" in names
        assert names["custom_op.md"]["source"] == "operator"
        # Override wins for shared name
        assert names["planner.md"]["source"] == "operator"
        # Sorted by name
        sorted_names = sorted(r["name"] for r in rows)
        assert [r["name"] for r in rows] == sorted_names

    def test_list_available_prompts_no_operator_dir(self, tmp_path):
        """Without operator dir: only package defaults."""
        from samuel.adapters.llm.prompts import list_available_prompts

        rows = list_available_prompts(config_dir=str(tmp_path))
        names = {r["name"] for r in rows}
        assert "senior_python.md" in names
        for r in rows:
            assert r["source"] == "package"

    def test_list_available_prompts_size_field(self, tmp_path):
        from samuel.adapters.llm.prompts import list_available_prompts

        rows = list_available_prompts(config_dir=str(tmp_path))
        for r in rows:
            assert isinstance(r["size"], int) and r["size"] > 0


class TestWritePrompt:
    def test_legacy_license_data_does_not_change_prompt_write(self, tmp_path, monkeypatch):
        """#477: stale entitlement inputs neither block nor unlock features."""
        from samuel.adapters.llm.prompts import write_prompt

        monkeypatch.setenv("SAMUEL_LICENSE_KEY", "legacy-invalid-value")
        (tmp_path / "license.json").write_text("legacy-invalid-value", encoding="utf-8")
        res = write_prompt("planner.md", "x", config_dir=str(tmp_path))

        assert res["saved"] is True
        assert (tmp_path / "llm" / "prompts" / "planner.md").read_text() == "x"

    def test_write_prompt_atomic(self, tmp_path, monkeypatch):
        """#315-AC: atomic write via tmp+rename."""
        from samuel.adapters.llm.prompts import write_prompt

        res = write_prompt("planner.md", "OVERRIDE CONTENT", config_dir=str(tmp_path))
        assert res["saved"] is True
        fp = tmp_path / "llm" / "prompts" / "planner.md"
        assert fp.exists()
        assert fp.read_text(encoding="utf-8") == "OVERRIDE CONTENT"
        # No leftover .tmp file
        assert not fp.with_suffix(".tmp").exists()

    def test_write_prompt_rejects_non_md_name(self, tmp_path, monkeypatch):
        from samuel.adapters.llm.prompts import write_prompt

        res = write_prompt("script.py", "x", config_dir=str(tmp_path))
        assert res["saved"] is False
        assert ".md" in res["error"]

    def test_write_prompt_rejects_path_traversal(self, tmp_path, monkeypatch):
        from samuel.adapters.llm.prompts import write_prompt

        for bad in ("../escape.md", "sub/dir.md", "..\\win.md"):
            res = write_prompt(bad, "x", config_dir=str(tmp_path))
            assert res["saved"] is False
            assert "invalid characters" in res["error"]

    def test_write_prompt_rejects_empty_content(self, tmp_path, monkeypatch):
        from samuel.adapters.llm.prompts import write_prompt

        res = write_prompt("planner.md", "", config_dir=str(tmp_path))
        assert res["saved"] is False
        assert "non-empty" in res["error"]
        res = write_prompt("planner.md", "   ", config_dir=str(tmp_path))
        assert res["saved"] is False

    def test_write_prompt_creates_dir_if_missing(self, tmp_path, monkeypatch):
        from samuel.adapters.llm.prompts import write_prompt

        assert not (tmp_path / "llm" / "prompts").exists()
        res = write_prompt("planner.md", "x", config_dir=str(tmp_path))
        assert res["saved"] is True
        assert (tmp_path / "llm" / "prompts" / "planner.md").exists()

    def test_modal_save_without_scope_writes_to_generic(self, tmp_path, monkeypatch):
        """#357-AC: Modal-Save POSTet seit der Konsolidierung immer ohne
        ``scope``-Parameter. Erwartung: Datei landet ausschliesslich im
        Library-Pfad ``config/llm/prompts/<name>``; es wird KEINE Datei in
        ``provider/<X>/`` oder ``model/<Y>/`` angelegt. Per-Provider-
        Zuweisung erfolgt seit #357 nur noch ueber ``system_prompt_by_provider``
        im Task-Editor (#351).
        """
        from samuel.adapters.llm.prompts import write_prompt

        res = write_prompt("planner.md", "MODAL CONTENT", config_dir=str(tmp_path))
        assert res["saved"] is True
        generic = tmp_path / "llm" / "prompts" / "planner.md"
        assert generic.exists()
        assert generic.read_text(encoding="utf-8") == "MODAL CONTENT"
        # Keine Scope-Verzeichnisse durch Modal-Save anlegen lassen.
        assert not (tmp_path / "llm" / "prompts" / "provider").exists()
        assert not (tmp_path / "llm" / "prompts" / "model").exists()


class TestPerModelLookup:
    """#338 Schicht B: 4-stage lookup (model > provider > generic > package)."""

    def _seed(self, tmp_path: Path, layout: dict[str, str]) -> None:
        for rel, content in layout.items():
            fp = tmp_path / rel
            fp.parent.mkdir(parents=True, exist_ok=True)
            fp.write_text(content, encoding="utf-8")

    def test_load_system_prompt_model_override_wins(self, tmp_path):
        """Model-override has highest precedence among operator levels."""
        self._seed(
            tmp_path,
            {
                "llm/prompts/model/qwen2.5-coder-7b/planner.md": "MODEL",
                "llm/prompts/provider/lmstudio/planner.md": "PROVIDER",
                "llm/prompts/planner.md": "GENERIC",
            },
        )
        text = load_system_prompt(
            "planner.md",
            config_dir=str(tmp_path),
            provider="lmstudio",
            model="qwen2.5-coder-7b",
        )
        assert text == "MODEL"

    def test_load_system_prompt_falls_through_provider_to_generic(self, tmp_path):
        """When no model-override exists but a provider-override does, the
        provider one is used. When neither, generic is used."""
        # First: provider falls through (no model-override)
        self._seed(
            tmp_path,
            {
                "llm/prompts/provider/lmstudio/planner.md": "PROVIDER",
                "llm/prompts/planner.md": "GENERIC",
            },
        )
        text = load_system_prompt(
            "planner.md",
            config_dir=str(tmp_path),
            provider="lmstudio",
            model="qwen2.5-coder-7b",
        )
        assert text == "PROVIDER"
        # Second: only generic exists -> generic wins regardless of provider/model
        for stale in (tmp_path / "llm" / "prompts" / "provider").glob("**/*"):
            if stale.is_file():
                stale.unlink()
        text = load_system_prompt(
            "planner.md",
            config_dir=str(tmp_path),
            provider="lmstudio",
            model="qwen2.5-coder-7b",
        )
        assert text == "GENERIC"

    def test_load_system_prompt_no_override_uses_package_default(self, tmp_path):
        """No operator-overrides at any level -> package default returned."""
        text = load_system_prompt(
            "senior_python.md",
            config_dir=str(tmp_path),
            provider="lmstudio",
            model="qwen2.5-coder-7b",
        )
        assert "Rolle" in text or "Python" in text
        assert len(text) > 100

    def test_legacy_call_without_provider_or_model_still_works(self, tmp_path):
        """Backward-compat: callers from before #338 don't pass provider/model."""
        self._seed(tmp_path, {"llm/prompts/planner.md": "GENERIC"})
        text = load_system_prompt("planner.md", config_dir=str(tmp_path))
        assert text == "GENERIC"

    def test_provider_only_call_still_falls_back_to_generic(self, tmp_path):
        self._seed(tmp_path, {"llm/prompts/planner.md": "GENERIC"})
        text = load_system_prompt(
            "planner.md",
            config_dir=str(tmp_path),
            provider="lmstudio",
        )
        assert text == "GENERIC"

    def test_model_segment_with_slash_is_sanitized(self, tmp_path):
        """Model IDs like ``openai/gpt-4o`` must not punch out of the
        prompts root via path traversal."""
        # The dir has `_` (the sanitized form of `openai/gpt-4o`)
        self._seed(
            tmp_path,
            {
                "llm/prompts/model/openai_gpt-4o/planner.md": "MODEL",
            },
        )
        text = load_system_prompt(
            "planner.md",
            config_dir=str(tmp_path),
            provider="openrouter",
            model="openai/gpt-4o",
        )
        assert text == "MODEL"

    def test_model_traversal_attempt_rejected(self, tmp_path):
        """Even with .. tricks the lookup must not escape the prompts root."""
        self._seed(
            tmp_path,
            {
                "llm/prompts/planner.md": "GENERIC",
            },
        )
        # Place a file outside the expected dir to confirm we don't reach it.
        (tmp_path / "secret.md").write_text("LEAKED", encoding="utf-8")
        text = load_system_prompt(
            "planner.md",
            config_dir=str(tmp_path),
            model="../../../secret",
        )
        # Falls through to generic — the model-segment was sanitized away
        # from any traversal ability.
        assert text == "GENERIC"

    def test_empty_model_skips_model_level(self, tmp_path):
        """An empty / whitespace-only model is treated as 'no model layer'."""
        self._seed(
            tmp_path,
            {
                "llm/prompts/provider/lmstudio/planner.md": "PROVIDER",
            },
        )
        text = load_system_prompt(
            "planner.md",
            config_dir=str(tmp_path),
            provider="lmstudio",
            model="   ",
        )
        assert text == "PROVIDER"


class TestDeletePrompt:
    """#338 Schicht C: delete_prompt removes operator-overrides at any scope."""

    def _seed_override(self, tmp_path: Path, rel: str, content: str) -> Path:
        fp = tmp_path / rel
        fp.parent.mkdir(parents=True, exist_ok=True)
        fp.write_text(content, encoding="utf-8")
        return fp

    def test_delete_prompt_removes_override(self, tmp_path, monkeypatch):
        """#338-AC: name matches issue-body anchor."""
        from samuel.adapters.llm.prompts import delete_prompt

        fp = self._seed_override(tmp_path, "llm/prompts/planner.md", "OVERRIDE")

        res = delete_prompt("planner.md", config_dir=str(tmp_path))

        assert res["deleted"] is True
        assert res["scope"] == "generic"
        assert not fp.exists()

    def test_delete_prompt_rejects_path_traversal(self, tmp_path, monkeypatch):
        """#338-AC: name matches issue-body anchor."""
        from samuel.adapters.llm.prompts import delete_prompt

        for bad in ("../escape.md", "sub/dir.md", "..\\win.md"):
            res = delete_prompt(bad, config_dir=str(tmp_path))
            assert res["deleted"] is False
            assert "invalid characters" in res["error"]

    def test_delete_prompt_at_provider_scope(self, tmp_path, monkeypatch):
        from samuel.adapters.llm.prompts import delete_prompt

        fp = self._seed_override(
            tmp_path,
            "llm/prompts/provider/lmstudio/planner.md",
            "PROVIDER",
        )

        res = delete_prompt(
            "planner.md",
            config_dir=str(tmp_path),
            scope="provider:lmstudio",
        )

        assert res["deleted"] is True
        assert res["scope"] == "provider:lmstudio"
        assert not fp.exists()

    def test_delete_prompt_at_model_scope(self, tmp_path, monkeypatch):
        from samuel.adapters.llm.prompts import delete_prompt

        fp = self._seed_override(
            tmp_path,
            "llm/prompts/model/qwen2.5-coder-7b/planner.md",
            "MODEL",
        )

        res = delete_prompt(
            "planner.md",
            config_dir=str(tmp_path),
            scope="model:qwen2.5-coder-7b",
        )

        assert res["deleted"] is True
        assert not fp.exists()

    def test_delete_prompt_idempotent_when_missing(self, tmp_path, monkeypatch):
        from samuel.adapters.llm.prompts import delete_prompt

        res = delete_prompt("nonexistent.md", config_dir=str(tmp_path))

        assert res["deleted"] is False
        assert "no override" in res["reason"]

    def test_delete_prompt_rejects_non_md_name(self, tmp_path, monkeypatch):
        from samuel.adapters.llm.prompts import delete_prompt

        res = delete_prompt("script.py", config_dir=str(tmp_path))
        assert res["deleted"] is False
        assert ".md" in res["error"]

    def test_delete_prompt_rejects_invalid_scope(self, tmp_path, monkeypatch):
        from samuel.adapters.llm.prompts import delete_prompt

        for bad in ("garbage", "provider", "model:"):
            res = delete_prompt(
                "planner.md",
                config_dir=str(tmp_path),
                scope=bad,
            )
            assert res["deleted"] is False
            assert "invalid" in res["error"]


class TestWritePromptScoped:
    """#338 Schicht C: write_prompt with scope writes to scope-specific dir."""

    def test_write_to_provider_scope(self, tmp_path, monkeypatch):
        from samuel.adapters.llm.prompts import write_prompt

        res = write_prompt(
            "planner.md",
            "PROVIDER OVERRIDE",
            config_dir=str(tmp_path),
            scope="provider:lmstudio",
        )
        assert res["saved"] is True
        assert res["source"] == "operator-provider"
        fp = tmp_path / "llm" / "prompts" / "provider" / "lmstudio" / "planner.md"
        assert fp.exists()
        assert fp.read_text() == "PROVIDER OVERRIDE"

    def test_write_to_model_scope_with_safe_path(self, tmp_path, monkeypatch):
        from samuel.adapters.llm.prompts import write_prompt

        res = write_prompt(
            "planner.md",
            "MODEL OVERRIDE",
            config_dir=str(tmp_path),
            scope="model:openai/gpt-4o",
        )
        assert res["saved"] is True
        # Slashes in model id get sanitized to single safe segment
        fp = tmp_path / "llm" / "prompts" / "model" / "openai_gpt-4o" / "planner.md"
        assert fp.exists()

    def test_write_rejects_invalid_scope(self, tmp_path, monkeypatch):
        from samuel.adapters.llm.prompts import write_prompt

        res = write_prompt(
            "planner.md",
            "X",
            config_dir=str(tmp_path),
            scope="garbage",
        )
        assert res["saved"] is False
        assert "invalid" in res["error"]


class TestResolvePromptSource:
    """#338 Schicht C: resolve_prompt_source returns the active layer."""

    def test_returns_package_when_no_overrides(self, tmp_path):
        from samuel.adapters.llm.prompts import resolve_prompt_source

        info = resolve_prompt_source(
            "senior_python.md",
            config_dir=str(tmp_path),
        )
        assert info["source"] == "package"
        assert "core/prompts/senior_python.md" in info["path"]
        assert info["mtime"] > 0

    def test_returns_operator_generic_when_present(self, tmp_path):
        from samuel.adapters.llm.prompts import resolve_prompt_source

        d = tmp_path / "llm" / "prompts"
        d.mkdir(parents=True)
        (d / "planner.md").write_text("X", encoding="utf-8")
        info = resolve_prompt_source(
            "planner.md",
            config_dir=str(tmp_path),
        )
        assert info["source"] == "operator-generic"

    def test_model_overrides_provider_overrides_generic(self, tmp_path):
        from samuel.adapters.llm.prompts import resolve_prompt_source

        # Seed all 3 levels
        for rel in [
            "llm/prompts/planner.md",
            "llm/prompts/provider/lmstudio/planner.md",
            "llm/prompts/model/qwen2.5-coder-7b/planner.md",
        ]:
            fp = tmp_path / rel
            fp.parent.mkdir(parents=True, exist_ok=True)
            fp.write_text("X", encoding="utf-8")

        # Model wins
        info = resolve_prompt_source(
            "planner.md",
            config_dir=str(tmp_path),
            provider="lmstudio",
            model="qwen2.5-coder-7b",
        )
        assert info["source"] == "operator-model:qwen2.5-coder-7b"

        # Without model -> provider wins
        info = resolve_prompt_source(
            "planner.md",
            config_dir=str(tmp_path),
            provider="lmstudio",
        )
        assert info["source"] == "operator-provider:lmstudio"

        # Without provider/model -> generic wins
        info = resolve_prompt_source(
            "planner.md",
            config_dir=str(tmp_path),
        )
        assert info["source"] == "operator-generic"


class TestListAvailablePromptsScoped:
    """#338 Schicht C: list_available_prompts(scope=...) lists scope-specific dir."""

    def test_lists_only_provider_dir(self, tmp_path):
        from samuel.adapters.llm.prompts import list_available_prompts

        # Mix of generic + provider files — only provider should be returned
        (tmp_path / "llm" / "prompts").mkdir(parents=True)
        (tmp_path / "llm" / "prompts" / "generic.md").write_text("G", encoding="utf-8")
        d = tmp_path / "llm" / "prompts" / "provider" / "lmstudio"
        d.mkdir(parents=True)
        (d / "planner.md").write_text("P", encoding="utf-8")

        rows = list_available_prompts(
            str(tmp_path),
            scope="provider:lmstudio",
        )

        names = [r["name"] for r in rows]
        assert names == ["planner.md"]
        assert rows[0]["source"] == "operator-provider"

    def test_returns_empty_when_scope_dir_missing(self, tmp_path):
        from samuel.adapters.llm.prompts import list_available_prompts

        rows = list_available_prompts(
            str(tmp_path),
            scope="model:does-not-exist",
        )
        assert rows == []


class TestLoadPromptAtScope:
    """#338 Schicht C: load_prompt_at_scope loads exactly one scope (no cascade)."""

    def test_returns_empty_when_scope_has_no_override(self, tmp_path):
        from samuel.adapters.llm.prompts import load_prompt_at_scope

        # Seed generic but query model -> should NOT cascade to generic
        d = tmp_path / "llm" / "prompts"
        d.mkdir(parents=True)
        (d / "planner.md").write_text("GENERIC", encoding="utf-8")

        text = load_prompt_at_scope(
            "planner.md",
            config_dir=str(tmp_path),
            scope="model:qwen2.5",
        )
        assert text == ""

    def test_returns_content_at_scope(self, tmp_path):
        from samuel.adapters.llm.prompts import load_prompt_at_scope

        d = tmp_path / "llm" / "prompts" / "model" / "qwen2.5-coder-7b"
        d.mkdir(parents=True)
        (d / "planner.md").write_text("MODEL", encoding="utf-8")

        text = load_prompt_at_scope(
            "planner.md",
            config_dir=str(tmp_path),
            scope="model:qwen2.5-coder-7b",
        )
        assert text == "MODEL"


# #351 Hybrid: per-provider override map.
class TestLoadSystemPromptByProvider:
    def test_uses_by_provider_when_provider_matches(self, tmp_path):
        """When ``provider`` has an entry in ``by_provider``, that filename
        wins over ``name`` and the cascade then runs against it."""
        prompts_dir = tmp_path / "llm" / "prompts"
        prompts_dir.mkdir(parents=True)
        (prompts_dir / "planner_local.md").write_text(
            "LOCAL PLANNER",
            encoding="utf-8",
        )

        text = load_system_prompt(
            "planner.md",
            config_dir=str(tmp_path),
            provider="deepseek",
            by_provider={"deepseek": "planner_local.md"},
        )
        assert text == "LOCAL PLANNER"

    def test_falls_back_to_name_when_provider_not_in_map(self, tmp_path):
        """When the active provider has no entry in the map, the default
        ``name`` is used (legacy behaviour)."""
        prompts_dir = tmp_path / "llm" / "prompts"
        prompts_dir.mkdir(parents=True)
        (prompts_dir / "planner.md").write_text(
            "DEFAULT PLANNER",
            encoding="utf-8",
        )

        text = load_system_prompt(
            "planner.md",
            config_dir=str(tmp_path),
            provider="ollama",  # not in map
            by_provider={"deepseek": "planner_local.md"},
        )
        assert text == "DEFAULT PLANNER"

    def test_by_provider_value_traversal_falls_back(self, tmp_path):
        """Defence in depth: if a malicious value somehow reaches the
        loader (handler validation should already block it), we ignore it
        and use ``name`` instead of crashing or escaping the prompts dir."""
        (tmp_path / "llm" / "prompts").mkdir(parents=True)
        (tmp_path / "llm" / "prompts" / "planner.md").write_text(
            "DEFAULT",
            encoding="utf-8",
        )

        text = load_system_prompt(
            "planner.md",
            config_dir=str(tmp_path),
            provider="deepseek",
            by_provider={"deepseek": "../etc/passwd.md"},
        )
        assert text == "DEFAULT"

    def test_by_provider_empty_value_falls_back(self, tmp_path):
        (tmp_path / "llm" / "prompts").mkdir(parents=True)
        (tmp_path / "llm" / "prompts" / "planner.md").write_text(
            "DEFAULT",
            encoding="utf-8",
        )

        text = load_system_prompt(
            "planner.md",
            config_dir=str(tmp_path),
            provider="deepseek",
            by_provider={"deepseek": ""},
        )
        assert text == "DEFAULT"

    def test_resolve_prompt_source_reflects_by_provider_winner(self, tmp_path):
        """#348 Source-Indikator must point at the override-file when the
        cascade actually loads it from there."""
        from samuel.adapters.llm.prompts import resolve_prompt_source

        # operator-generic file for the by_provider value
        (tmp_path / "llm" / "prompts").mkdir(parents=True)
        (tmp_path / "llm" / "prompts" / "planner_local.md").write_text(
            "LOCAL",
            encoding="utf-8",
        )

        info = resolve_prompt_source(
            "planner.md",
            config_dir=str(tmp_path),
            provider="deepseek",
            by_provider={"deepseek": "planner_local.md"},
        )
        assert info["source"] == "operator-generic"
        assert info["path"].endswith("planner_local.md")


@pytest.mark.parametrize("failed_layer", ["model", "provider", "generic"])
@pytest.mark.parametrize("failure", ["permission", "invalid_utf8", "stat"])
def test_fallback_read_failure_keeps_source_equal_to_loaded_prompt(
    tmp_path, monkeypatch, failed_layer, failure
):
    from samuel.adapters.llm import prompts

    root = tmp_path / "llm" / "prompts"
    layers = [
        ("model", root / "model" / "test-model" / "planner.md", "MODEL"),
        ("provider", root / "provider" / "deepseek" / "planner.md", "PROVIDER"),
        ("generic", root / "planner.md", "GENERIC"),
    ]
    index = [name for name, _, _ in layers].index(failed_layer)
    for _, path, content in layers[index:]:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    failed_path = layers[index][1]
    if failure == "invalid_utf8":
        failed_path.write_bytes(b"\xff")
    elif failure == "stat":
        import os

        failed_inode = failed_path.stat().st_ino
        original_fstat = os.fstat

        def deny_metadata(descriptor):
            metadata = original_fstat(descriptor)
            if metadata.st_ino == failed_inode:
                raise PermissionError("fixture metadata cannot be read")
            return metadata

        monkeypatch.setattr(os, "fstat", deny_metadata)
    else:
        from samuel.adapters.llm import prompts

        original = prompts._read_prompt

        def deny_failed_file(path, root):
            if path == failed_path:
                raise PermissionError("fixture prompt cannot be read")
            return original(path, root)

        monkeypatch.setattr(prompts, "_read_prompt", deny_failed_file)

    text = prompts.load_system_prompt(
        "planner.md", tmp_path, provider="deepseek", model="test-model"
    )
    source = prompts.resolve_prompt_source(
        "planner.md", tmp_path, provider="deepseek", model="test-model"
    )
    if index < 2:
        expected_path = layers[index + 1][1]
        expected_text = layers[index + 1][2]
        expected_source = "operator-provider:deepseek" if index == 0 else "operator-generic"
    else:
        expected_path = prompts._PACKAGE_PROMPTS_DIR / "planner.md"
        expected_text = expected_path.read_text(encoding="utf-8")
        expected_source = "package"
    assert text == expected_text
    assert source["source"] == expected_source
    assert source["path"] == str(expected_path)
    assert source["mtime"] > 0


@pytest.mark.parametrize("scope", ["generic", "provider:deepseek", "model:test-model"])
@pytest.mark.parametrize("failure", ["permission", "invalid_utf8", "stat"])
def test_scope_read_failure_does_not_fall_back_to_another_profile(
    tmp_path, monkeypatch, scope, failure
):
    from samuel.adapters.llm.prompts import load_prompt_at_scope

    root = tmp_path / "llm" / "prompts"
    sub = {
        "generic": "",
        "provider:deepseek": "provider/deepseek",
        "model:test-model": "model/test-model",
    }[scope]
    failed_path = root / sub / "planner.md"
    failed_path.parent.mkdir(parents=True, exist_ok=True)
    root.mkdir(parents=True, exist_ok=True)
    (root / "planner.md").write_text("GENERIC MUST NOT BE USED", encoding="utf-8")
    failed_path.write_text("UNREADABLE", encoding="utf-8")
    if failure == "invalid_utf8":
        failed_path.write_bytes(b"\xff")
    elif failure == "stat":
        import os

        failed_inode = failed_path.stat().st_ino
        original_fstat = os.fstat

        def deny_metadata(descriptor):
            metadata = original_fstat(descriptor)
            if metadata.st_ino == failed_inode:
                raise PermissionError("fixture metadata cannot be read")
            return metadata

        monkeypatch.setattr(os, "fstat", deny_metadata)
    else:
        from samuel.adapters.llm import prompts

        original = prompts._read_prompt

        def deny_failed_file(path, root):
            if path == failed_path:
                raise PermissionError("fixture prompt cannot be read")
            return original(path, root)

        monkeypatch.setattr(prompts, "_read_prompt", deny_failed_file)
    assert load_prompt_at_scope("planner.md", tmp_path, scope=scope) == ""
    from samuel.adapters.llm.prompts import resolve_prompt_source

    assert resolve_prompt_source("planner.md", tmp_path, scope=scope) == {
        "source": "none",
        "path": "",
        "mtime": 0.0,
    }


@pytest.mark.parametrize(
    "name",
    ["/tmp/outside.md", "../outside.md", "dir/file.md", "x\\file.md", "C:outside.md", "nul\0.md"],
)
def test_all_prompt_readers_reject_non_filename(tmp_path, name):
    from samuel.adapters.llm import prompts

    assert prompts.load_system_prompt(name, tmp_path) == ""
    assert prompts.load_prompt_at_scope(name, tmp_path) == ""
    assert prompts.resolve_prompt_source(name, tmp_path)["source"] == "none"


@pytest.mark.parametrize(
    "component", ["llm", "llm/prompts", "llm/prompts/provider", "llm/prompts/provider/test"]
)
def test_linked_directory_cannot_read_list_write_or_delete_external_prompts(tmp_path, component):
    from samuel.adapters.llm import prompts

    config = tmp_path / "config"
    outside = tmp_path / "outside"
    outside.mkdir()
    config.mkdir()
    link = config / component
    link.parent.mkdir(parents=True, exist_ok=True)
    link.symlink_to(outside, target_is_directory=True)
    suffix = Path("llm/prompts/provider/test").relative_to(component)
    target = outside / suffix
    target.mkdir(parents=True, exist_ok=True)
    victim = target / "unique_external.md"
    victim.write_text("PRIVATE")
    assert prompts.load_prompt_at_scope("unique_external.md", config, "provider:test") == ""
    assert prompts.load_system_prompt("unique_external.md", config, provider="test") == ""
    assert (
        prompts.resolve_prompt_source("unique_external.md", config, provider="test")["source"]
        == "none"
    )
    assert prompts.list_available_prompts(config, "provider:test") == []
    assert not prompts.write_prompt("new.md", "ATTACK", config, "provider:test")["saved"]
    assert not prompts.delete_prompt("unique_external.md", config, "provider:test")["deleted"]
    assert victim.read_text() == "PRIVATE"
    assert not (target / "new.md").exists()


def test_file_symlinks_are_not_read_or_listed_and_delete_only_removes_link(tmp_path):
    from samuel.adapters.llm import prompts

    directory = tmp_path / "llm/prompts"
    directory.mkdir(parents=True)
    outside = tmp_path / "private.md"
    outside.write_text("PRIVATE")
    link = directory / "external.md"
    link.symlink_to(outside)
    assert prompts.load_system_prompt("external.md", tmp_path) == ""
    assert prompts.load_prompt_at_scope("external.md", tmp_path) == ""
    assert prompts.resolve_prompt_source("external.md", tmp_path)["source"] == "none"
    assert "external.md" not in {r["name"] for r in prompts.list_available_prompts(tmp_path)}
    assert prompts.delete_prompt("external.md", tmp_path)["deleted"]
    assert outside.read_text() == "PRIVATE"


def test_fixed_tmp_symlink_cannot_overwrite_external_content(tmp_path):
    from samuel.adapters.llm import prompts

    directory = tmp_path / "llm/prompts"
    directory.mkdir(parents=True)
    outside = tmp_path / "private"
    outside.write_text("PRIVATE")
    (directory / "planner.tmp").symlink_to(outside)
    assert prompts.write_prompt("planner.md", "SAFE", tmp_path)["saved"]
    assert outside.read_text() == "PRIVATE"
    assert (directory / "planner.md").read_text() == "SAFE"
    assert not list(directory.glob(".samuel-prompt-*.tmp"))


def test_prompt_read_does_not_block_on_fifo(tmp_path):
    import os

    from samuel.adapters.llm import prompts

    directory = tmp_path / "llm/prompts"
    directory.mkdir(parents=True)
    os.mkfifo(directory / "pipe.md")
    assert prompts.load_system_prompt("pipe.md", tmp_path) == ""
    assert prompts.resolve_prompt_source("pipe.md", tmp_path)["source"] == "none"


def test_directory_link_swap_after_open_stays_on_original_directory(tmp_path, monkeypatch):
    import os

    from samuel.adapters.llm import prompts

    config = tmp_path / "config"
    directory = config / "llm/prompts"
    directory.mkdir(parents=True)
    (directory / "test.md").write_text("SAFE")
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "test.md").write_text("PRIVATE")
    original_fdopen = os.fdopen

    def swap_after_open(descriptor, *args, **kwargs):
        directory.rename(directory.with_name("original"))
        directory.symlink_to(outside, target_is_directory=True)
        return original_fdopen(descriptor, *args, **kwargs)

    monkeypatch.setattr(os, "fdopen", swap_after_open)
    assert prompts.load_prompt_at_scope("test.md", config) == "SAFE"


def test_prompt_replace_failure_keeps_old_content_and_removes_private_temp(tmp_path, monkeypatch):
    import os

    from samuel.adapters.llm import prompts

    assert prompts.write_prompt("test.md", "OLD", tmp_path)["saved"]

    def fail_replace(*args, **kwargs):
        raise OSError("controlled rename failure")

    monkeypatch.setattr(os, "replace", fail_replace)
    result = prompts.write_prompt("test.md", "NEW", tmp_path)
    assert not result["saved"]
    assert (tmp_path / "llm/prompts/test.md").read_text() == "OLD"
    assert not list((tmp_path / "llm/prompts").glob(".samuel-prompt-*.tmp"))


def test_absolute_existing_prompt_cannot_reach_llm_loader_or_source(tmp_path):
    from samuel.adapters.llm import prompts

    outside = tmp_path / "outside.md"
    outside.write_text("PRIVATE")
    assert prompts.load_system_prompt(str(outside), tmp_path / "config") == ""
    assert prompts.load_prompt_at_scope(str(outside), tmp_path / "config") == ""
    assert prompts.resolve_prompt_source(str(outside), tmp_path / "config")["source"] == "none"


@pytest.mark.parametrize("outside", ["../private.md", "../config-other/private.md"])
def test_checked_prompt_name_rejects_escape_and_common_root_prefix(tmp_path, outside):
    from samuel.adapters.llm import prompts

    root = tmp_path / "config"
    with pytest.raises(OSError, match="outside trusted root"):
        prompts._checked_prompt_name(root / outside, root=root)


@pytest.mark.parametrize("name", ["private.txt", "bad:name.md", "bad\\name.md", "bad\n.md"])
def test_low_level_prompt_read_rejects_invalid_leaf_before_open(tmp_path, monkeypatch, name):
    from samuel.adapters.llm import prompts

    path = tmp_path / name
    path.write_text("PRIVATE", encoding="utf-8")

    def unexpected_directory_access(*args, **kwargs):
        pytest.fail("invalid filename reached filesystem access")

    monkeypatch.setattr(prompts, "_prompt_directory", unexpected_directory_access)
    with pytest.raises(OSError):
        prompts._read_prompt(path, tmp_path)


@pytest.mark.parametrize("scope", ["generic", "provider:test", "model:qwen2.5-coder"])
@pytest.mark.parametrize("name", ["Mein Prompt.md", "Änderung_日本語.md", ".custom.md"])
def test_checked_prompt_operations_preserve_names_scopes_and_relative_roots(
    tmp_path, monkeypatch, scope, name
):
    from samuel.adapters.llm import prompts

    monkeypatch.chdir(tmp_path)
    config = Path("relative-config")
    assert prompts.write_prompt(name, "ORIGINAL", config, scope)["saved"]
    assert prompts.load_prompt_at_scope(name, config, scope) == "ORIGINAL"
    assert prompts.resolve_prompt_source(name, config, scope=scope)["source"] != "none"
    assert name in {row["name"] for row in prompts.list_available_prompts(config, scope)}
    assert prompts.write_prompt(name, "REPLACED", config, scope)["saved"]
    assert prompts.load_prompt_at_scope(name, config, scope) == "REPLACED"
    assert prompts.delete_prompt(name, config, scope)["deleted"]
    assert prompts.load_prompt_at_scope(name, config, scope) == ""


@pytest.mark.parametrize("operation", ["read", "replace", "unlink"])
def test_directory_swap_before_prompt_file_operation_keeps_external_target_untouched(
    tmp_path, monkeypatch, operation
):
    from contextlib import contextmanager

    from samuel.adapters.llm import prompts

    config = tmp_path / "config"
    directory = config / "llm/prompts"
    directory.mkdir(parents=True)
    (directory / "test.md").write_text("ORIGINAL")
    outside = tmp_path / "outside"
    outside.mkdir()
    victim = outside / "test.md"
    victim.write_text("PRIVATE")
    pinned = directory.with_name("pinned")
    open_directory = prompts._prompt_directory

    @contextmanager
    def swap_before_file_operation(path, **kwargs):
        with open_directory(path, **kwargs) as descriptor:
            directory.rename(pinned)
            directory.symlink_to(outside, target_is_directory=True)
            yield descriptor

    monkeypatch.setattr(prompts, "_prompt_directory", swap_before_file_operation)
    if operation == "read":
        assert prompts.load_prompt_at_scope("test.md", config) == "ORIGINAL"
        assert (pinned / "test.md").read_text() == "ORIGINAL"
    elif operation == "replace":
        assert prompts.write_prompt("test.md", "REPLACED", config)["saved"]
        assert (pinned / "test.md").read_text() == "REPLACED"
        assert not list(pinned.glob(".samuel-prompt-*.tmp"))
    else:
        assert prompts.delete_prompt("test.md", config)["deleted"]
        assert not (pinned / "test.md").exists()
    assert victim.read_text() == "PRIVATE"
    assert list(outside.iterdir()) == [victim]


@pytest.mark.parametrize("source", ["model", "provider", "generic", "package"])
def test_optional_prompt_absence_is_normal_cascade_without_warning(tmp_path, caplog, source):
    import logging

    from samuel.adapters.llm import prompts

    paths = {
        "model": tmp_path / "llm/prompts/model/test-model/planner.md",
        "provider": tmp_path / "llm/prompts/provider/test-provider/planner.md",
        "generic": tmp_path / "llm/prompts/planner.md",
    }
    expected = (prompts._PACKAGE_PROMPTS_DIR / "planner.md").read_text()
    if source != "package":
        paths[source].parent.mkdir(parents=True)
        paths[source].write_text("SELECTED OVERRIDE")
        expected = "SELECTED OVERRIDE"
    with caplog.at_level(logging.WARNING, logger=prompts.__name__):
        assert (
            prompts.load_system_prompt(
                "planner.md", tmp_path, provider="test-provider", model="test-model"
            )
            == expected
        )
    assert not [r for r in caplog.records if r.name == prompts.__name__]


@pytest.mark.parametrize("failure", ["permission", "invalid_utf8", "symlink"])
def test_real_prompt_read_problem_still_warns_despite_successful_fallback(
    tmp_path, monkeypatch, caplog, failure
):
    import logging

    from samuel.adapters.llm import prompts

    override = tmp_path / "llm/prompts/planner.md"
    override.parent.mkdir(parents=True)
    if failure == "symlink":
        private = tmp_path / "private.md"
        private.write_text("PRIVATE MUST NEVER BE READ")
        override.symlink_to(private)
    elif failure == "invalid_utf8":
        override.write_bytes(b"\xff")
    else:
        override.write_text("DENIED")
        read = prompts._read_prompt

        def denied(path, root):
            if path == override:
                raise PermissionError("controlled unreadable override")
            return read(path, root)

        monkeypatch.setattr(prompts, "_read_prompt", denied)
    with caplog.at_level(logging.WARNING, logger=prompts.__name__):
        result = prompts.load_system_prompt("planner.md", tmp_path)
    assert result == (prompts._PACKAGE_PROMPTS_DIR / "planner.md").read_text()
    warnings = [r.getMessage() for r in caplog.records if r.name == prompts.__name__]
    assert len(warnings) == 1
    assert "system_prompt unreadable" in warnings[0]
    assert "PRIVATE" not in " ".join(warnings)


def test_exhausted_prompt_cascade_keeps_final_warning(tmp_path, caplog):
    import logging

    from samuel.adapters.llm import prompts

    with caplog.at_level(logging.WARNING, logger=prompts.__name__):
        assert (
            prompts.load_system_prompt(
                "missing-everywhere-890.md", tmp_path, provider="test", model="test"
            )
            == ""
        )
    warnings = [r.getMessage() for r in caplog.records if r.name == prompts.__name__]
    assert len(warnings) == 1
    assert "system_prompt not found: missing-everywhere-890.md" in warnings[0]


@pytest.mark.parametrize("scope", ["generic", "provider:test", "model:test"])
def test_missing_optional_prompt_scope_read_and_library_are_quiet(tmp_path, caplog, scope):
    import logging

    from samuel.adapters.llm import prompts

    with caplog.at_level(logging.WARNING, logger=prompts.__name__):
        assert prompts.load_prompt_at_scope("planner.md", tmp_path, scope) == ""
        rows = prompts.list_available_prompts(tmp_path, scope)
    if scope == "generic":
        assert any(row["name"] == "planner.md" and row["source"] == "package" for row in rows)
    else:
        assert rows == []
    assert not [record for record in caplog.records if record.name == prompts.__name__]


def test_missing_packaged_prompt_library_still_warns(tmp_path, monkeypatch, caplog):
    import logging

    from samuel.adapters.llm import prompts

    monkeypatch.setattr(prompts, "_PACKAGE_PROMPTS_DIR", tmp_path / "missing-package/prompts")
    with caplog.at_level(logging.WARNING, logger=prompts.__name__):
        assert prompts.list_available_prompts(tmp_path / "optional-config") == []
    warnings = [record.getMessage() for record in caplog.records if record.name == prompts.__name__]
    assert len(warnings) == 1
    assert "prompt directory unavailable" in warnings[0]
    assert "missing-package" in warnings[0]
