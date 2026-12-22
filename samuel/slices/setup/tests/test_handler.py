from __future__ import annotations

import errno
import hashlib
import json
import os
import stat
import subprocess
from pathlib import Path
from typing import Any

import pytest

from samuel.core.bus import Bus
from samuel.core.ports import IConfig
from samuel.slices.setup.handler import REQUIRED_DIRS, SetupHandler


@pytest.fixture(autouse=True)
def _explicit_setup_configuration_mode(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SAMUEL_CONFIGURATION_MODE", "setup")


class MockConfig(IConfig):
    def get(self, key: str, default: Any = None) -> Any:
        return default

    def feature_flag(self, name: str) -> bool:
        return False


class FakeSCM:
    def __init__(self, existing: list[dict] | None = None, fail_on: set[str] | None = None) -> None:
        self._labels = list(existing or [])
        self._fail_on = fail_on or set()
        self.created: list[dict] = []

    def list_labels(self) -> list[dict]:
        return list(self._labels)

    def create_label(self, name: str, color: str, description: str = "") -> dict:
        if name in self._fail_on:
            raise RuntimeError(f"simulated failure for {name}")
        new = {
            "id": len(self._labels) + 1,
            "name": name,
            "color": color,
            "description": description,
        }
        self._labels.append(new)
        self.created.append(new)
        return new


@pytest.mark.parametrize(
    "case",
    [
        "valid",
        "no-newline",
        "released",
        "released-stale",
        "released-bound",
        "unmanaged",
        "missing-marker",
        "missing-request",
        "stale",
        "reformatted",
        "invalid-request",
        "short",
        "uppercase",
        "extra-newline",
        "marker-symlink",
        "request-symlink",
        "marker-fifo",
        "request-fifo",
    ],
)
def test_managed_start_request_is_bound_to_regular_project_request_bytes(
    tmp_path, monkeypatch, case
):
    from samuel.core.project_binding import PROJECT_REQUEST_FILE

    monkeypatch.setenv("SAMUEL_MANAGED_PROJECT_HOST", "/srv/samuel/project")
    config = tmp_path / "config"
    config.mkdir()
    request = config / PROJECT_REQUEST_FILE
    document = {
        "schema": "project-registration-request.v1",
        "host_source": "/srv/samuel/project",
        "container_target": "/workspace/project",
        "repository": "https://gitea.example.test/owner/repo",
        "initial_revision": "a" * 40,
    }
    request.write_text(json.dumps(document) + "\n")
    digest = hashlib.sha256(request.read_bytes()).hexdigest()
    marker = config / ".managed-start"
    marker.write_text(digest + "\n")
    if case.startswith("released"):
        monkeypatch.setenv("SAMUEL_PROJECT_BINDING_REQUIRED", "1")
        if case == "released-stale":
            marker.write_text("b" * 64 + "\n")
        if case == "released-bound":
            (config / "project-binding.json").write_text("{}")
        marker.rename(config / ".managed-start.failed")
    elif case == "no-newline":
        marker.write_text(digest)
    elif case == "unmanaged":
        monkeypatch.delenv("SAMUEL_MANAGED_PROJECT_HOST")
    elif case == "missing-marker":
        marker.unlink()
    elif case == "missing-request":
        request.unlink()
    elif case == "stale":
        marker.write_text("b" * 64 + "\n")
    elif case == "reformatted":
        request.write_text(json.dumps(document, indent=2) + "\n")
    elif case == "invalid-request":
        request.write_text("{}")
        marker.write_text(hashlib.sha256(request.read_bytes()).hexdigest() + "\n")
    elif case == "short":
        marker.write_text(digest[:32])
    elif case == "uppercase":
        marker.write_text(digest.upper() + "\n")
    elif case == "extra-newline":
        marker.write_text(digest + "\n\n")
    elif case.endswith("-symlink"):
        path = marker if case.startswith("marker") else request
        target = config / "target"
        path.rename(target)
        path.symlink_to(target)
    elif case.endswith("-fifo"):
        path = marker if case.startswith("marker") else request
        path.unlink()
        os.mkfifo(path)
    before = {p.name: p.read_bytes() for p in config.iterdir() if p.is_file()}
    handler = SetupHandler(Bus(), project_root=tmp_path)
    status = handler.dashboard_status()
    assert status["managed_start_retry"] is (case == "released")
    if case in {"valid", "no-newline", "released"}:
        assert status["managed_start_request"] == digest
    else:
        assert "managed_start_request" not in status
    assert status["managed_start_pending"] is (
        not case.startswith("released")
        and case not in {"unmanaged", "missing-marker", "marker-fifo"}
    )
    assert {p.name: p.read_bytes() for p in config.iterdir() if p.is_file()} == before


class TestSetupHandler:
    @staticmethod
    def _clear_setup_env(monkeypatch: pytest.MonkeyPatch) -> None:
        for key in (
            "SCM_PROVIDER",
            "SCM_URL",
            "SCM_USER",
            "SCM_TOKEN",
            "SCM_REPO",
            "SCM_BOT_USER",
            "SCM_REQUIRED_STATUS_CONTEXT",
            "SAMUEL_API_KEY",
            "SLICE_HMAC_KEY",
            "SAMUEL_AUDIT_HMAC_KEY",
            "DEEPSEEK_API_KEY",
            "OLLAMA_URL",
        ):
            monkeypatch.delenv(key, raising=False)

    @staticmethod
    def _dashboard_payload(**overrides: Any) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "scm_provider": "gitea",
            "scm_url": "https://gitea.example.test",
            "scm_token": "scm-secret",
            "scm_repo": "owner/repo",
            "dashboard_port": "7777",
            "llm_provider": "deepseek",
            "llm_model": "deepseek-chat",
            "llm_api_key": "llm-secret",
        }
        payload.update(overrides)
        return payload

    def test_native_setup_requires_and_confirms_missing_labels(self, tmp_path, monkeypatch):
        self._clear_setup_env(monkeypatch)
        config = tmp_path / "config"
        config.mkdir()
        (config / "labels.json").write_text(json.dumps({"labels": [{"name": "ready-for-agent"}]}))
        scm = FakeSCM()
        handler = SetupHandler(Bus(), project_root=tmp_path, scm=scm)
        handler._scm_tester = lambda *_: {
            "valid": True,
            **handler.label_inventory(scm.list_labels()),
        }
        payload = self._dashboard_payload()
        rejected = handler.configure_dashboard(payload)
        assert not rejected["configured"] and rejected["section"] == "scm"
        assert not (tmp_path / ".env").exists() and not scm.created
        assert handler.configure_dashboard({**payload, "sync_project_labels": True})["configured"]
        assert handler.configure_dashboard(payload)["configured"]
        assert [row["name"] for row in scm.created] == ["ready-for-agent"]

    def test_native_dashboard_checks_selected_checkout_before_persisting(
        self, tmp_path, monkeypatch
    ):
        self._clear_setup_env(monkeypatch)
        monkeypatch.delenv("SAMUEL_PROJECT_BINDING_REQUIRED", raising=False)
        checkout = tmp_path / "quellcode"
        checkout.mkdir()
        repository = "https://gitea.example.test/owner/repo"
        handler = SetupHandler(
            Bus(),
            project_root=tmp_path,
            scm_tester=lambda *_args: {"valid": True, "repository": repository},
        )

        def save(path):
            return handler.configure_dashboard(self._dashboard_payload(project_root=str(path)))

        for invalid in ("", "relative", tmp_path / "missing", checkout):
            assert save(invalid)["section"] == "project"
            assert not (tmp_path / ".env").exists()

        def git(*args):
            subprocess.run(["git", "-C", str(checkout), *args], check=True, capture_output=True)

        git("init")
        git(
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.invalid",
            "commit",
            "--allow-empty",
            "-m",
            "Initial",
        )
        git("remote", "add", "origin", repository + "-other")
        assert "ander" in save(checkout)["errors"][0]
        assert not (tmp_path / ".env").exists()
        git("remote", "set-url", "origin", repository)
        assert save(checkout)["configured"]

    def test_dashboard_status_never_exposes_secrets(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._clear_setup_env(monkeypatch)
        (tmp_path / ".env").write_text(
            "SCM_URL=https://gitea.example.test\nSCM_TOKEN=top-secret\n"
            "SCM_REPO=owner/repo\nSAMUEL_API_KEY=dashboard-secret\n"
            "DEEPSEEK_API_KEY=llm-secret\n"
        )
        (tmp_path / "config").mkdir()
        (tmp_path / "config" / "llm.json").write_text(
            json.dumps({"default": {"provider": "deepseek"}, "deepseek": {}})
        )

        result = SetupHandler(Bus(), project_root=tmp_path).dashboard_status()

        serialized = json.dumps(result)
        assert result["first_run"] is False
        assert result["values"]["llm_key_configured"] is True
        assert result["values"]["scm_required_status_context"] == (
            "CI / lint-and-test (pull_request)"
        )
        assert result["values"]["scm_required_status_context_source"] == "shipped_default"
        assert "top-secret" not in serialized
        assert "dashboard-secret" not in serialized
        assert "llm-secret" not in serialized

    def test_dashboard_configure_persists_and_emits_event(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        from samuel.slices.setup.env_io import parse_env

        self._clear_setup_env(monkeypatch)
        events: list[Any] = []
        bus = Bus()
        bus.subscribe("ConfigChanged", events.append)
        handler = SetupHandler(
            bus,
            project_root=tmp_path,
            scm_tester=lambda *_args: {"valid": True, "detail": "ok"},
            llm_tester=lambda *_args: {"valid": True, "detail": "ok"},
        )

        result = handler.configure_dashboard(self._dashboard_payload())

        assert result["configured"] is True
        assert result["restart_required"] is True
        assert len(result["api_key"]) == 48
        dotenv = parse_env((tmp_path / ".env").read_text())
        assert dotenv["SCM_TOKEN"] == "scm-secret"
        assert dotenv["SCM_REQUIRED_STATUS_CONTEXT"] == "CI / lint-and-test (pull_request)"
        assert dotenv["DEEPSEEK_API_KEY"] == "llm-secret"
        assert dotenv["SAMUEL_API_KEY"] == result["api_key"]
        assert len(dotenv["SLICE_HMAC_KEY"]) == 64
        assert len(dotenv["SAMUEL_AUDIT_HMAC_KEY"]) == 64
        assert (tmp_path / ".env").stat().st_mode & 0o777 == 0o600
        llm = json.loads((tmp_path / "config" / "llm.json").read_text())
        assert llm["default"]["provider"] == "deepseek"
        assert llm["deepseek"]["model"] == "deepseek-chat"
        assert events[0].payload["source"] == "dashboard"

    def test_managed_label_retry_and_duplicate_submit(self, tmp_path, monkeypatch):
        self._clear_setup_env(monkeypatch)
        monkeypatch.setenv("SAMUEL_MANAGED_PROJECT_HOST", "/srv/samuel/project")
        monkeypatch.setenv("SAMUEL_PROJECT_BINDING_REQUIRED", "1")
        config = tmp_path / "config"
        config.mkdir()
        (config / "labels.json").write_text(
            json.dumps({"labels": [{"name": "ready"}, {"name": "plan"}]})
        )
        failures = {"plan"}
        scm = FakeSCM(fail_on=failures)
        handler = SetupHandler(
            Bus(),
            project_root=tmp_path,
            scm=scm,
            scm_tester=lambda *_: {
                "valid": True,
                "repository": "https://gitea.example.test/owner/repo",
            },
            llm_tester=lambda *_: {"valid": True},
            managed_checkout=lambda *_: ({"initial_revision": "a" * 40}, "main"),
        )
        payload = self._dashboard_payload(managed_start=True, sync_project_labels=True)
        first = handler.configure_dashboard(payload)
        assert not first["configured"] and first["setup_persisted"]
        assert not (config / ".managed-start").exists()
        failures.clear()
        assert handler.configure_dashboard(payload)["configured"]
        assert [row["name"] for row in scm.created] == ["ready", "plan"]
        previous = (config / "llm.json").read_bytes()
        result = handler.configure_dashboard({**payload, "llm_model": "other"})
        assert result["code"] == "project_start_pending"
        assert handler.dashboard_status()["managed_start_pending"]
        assert (config / "llm.json").read_bytes() == previous

    def test_managed_retry_uses_the_saved_repository_settings(self, tmp_path, monkeypatch):
        self._clear_setup_env(monkeypatch)
        monkeypatch.setenv("SAMUEL_MANAGED_PROJECT_HOST", "/srv/samuel/project")
        monkeypatch.setenv("SAMUEL_PROJECT_BINDING_REQUIRED", "1")
        # Compose took its environment snapshot before the first dashboard save.
        shipped = "CI / lint-and-test (pull_request)"
        selected = "CI / demo-tests (pull_request)"
        monkeypatch.setenv("SCM_REQUIRED_STATUS_CONTEXT", shipped)
        config = tmp_path / "config"
        config.mkdir()
        observed: list[tuple[str, ...]] = []

        def verify_scm(*args: str) -> dict[str, Any]:
            observed.append(args)
            return {"valid": True, "repository": "https://gitea.example.test/owner/repo"}

        handler = SetupHandler(
            Bus(),
            project_root=tmp_path,
            scm_tester=verify_scm,
            llm_tester=lambda *_: {"valid": True},
            managed_checkout=lambda host, repo, *_: (
                {
                    "schema": "project-registration-request.v1",
                    "host_source": host,
                    "container_target": "/workspace/project",
                    "repository": repo,
                    "initial_revision": "a" * 40,
                },
                "main",
            ),
        )
        payload = self._dashboard_payload(managed_start=True)
        first = handler.configure_dashboard({**payload, "scm_required_status_context": selected})
        assert first["configured"]
        (config / ".managed-start").rename(config / ".managed-start.failed")
        status = handler.dashboard_status()
        assert status["managed_start_retry"]
        assert status["values"]["scm_required_status_context"] == selected
        assert handler.configure_dashboard(
            {**payload, "scm_token": "", "llm_api_key": "", "timezone": "Europe/Vienna"}
        )["configured"]
        assert len(observed) == 2 and observed[-1] == observed[0]
        assert observed[-1][-1] == selected
        assert handler.dashboard_status()["values"]["timezone"] == "Europe/Vienna"
        monkeypatch.delenv("SAMUEL_MANAGED_PROJECT_HOST")
        assert handler.dashboard_status()["values"]["scm_required_status_context"] == shipped

    def test_dashboard_timezone_preserves_agent_settings_and_requires_restart(
        self, tmp_path, monkeypatch
    ):
        self._clear_setup_env(monkeypatch)
        config = tmp_path / "config"
        config.mkdir()
        agent = config / "agent.json"
        agent.write_text(
            '{"timezone":"UTC","data_dir":"retained-state","resume":{"enabled":false}}'
        )
        events: list[Any] = []
        bus = Bus()
        bus.subscribe("ConfigChanged", events.append)
        handler = SetupHandler(bus, project_root=tmp_path)
        result = handler.configure_dashboard(self._dashboard_payload(timezone="Europe/Berlin"))
        assert result["configured"] and result["restart_required"]
        assert json.loads(agent.read_bytes()) == {
            "timezone": "Europe/Berlin",
            "data_dir": "retained-state",
            "resume": {"enabled": False},
        }
        assert handler.dashboard_status()["values"]["timezone"] == "Europe/Berlin"
        assert "timezone" in events[0].payload["fields"]

    def test_select_local_execution_in_setup(self, tmp_path, monkeypatch):
        self._clear_setup_env(monkeypatch)
        handler = SetupHandler(Bus(), project_root=tmp_path, local_execution_probe=lambda: False)
        payload = self._dashboard_payload()
        assert handler.dashboard_status()["values"]["local_project_execution"] is False
        assert handler.configure_dashboard(payload)["configured"]
        enable = {**payload, "local_project_execution": True}
        assert not handler.configure_dashboard(enable)["configured"]
        policy = tmp_path / "config" / "eval.json"
        assert not policy.exists()
        policy.write_text(json.dumps({"test_timeout": 42, "_comment": "operator"}))
        handler._local_execution_probe = lambda: True
        assert handler.configure_dashboard(enable)["configured"]
        assert handler.dashboard_status()["values"]["local_project_execution"] is True
        assert json.loads(policy.read_text()) == {
            "test_timeout": 42,
            "_comment": "operator",
            "local_project_execution": True,
        }
        assert handler.configure_dashboard(payload)["configured"]
        assert not handler.configure_dashboard({**payload, "local_project_execution": "false"})[
            "configured"
        ]
        assert handler.dashboard_status()["values"]["local_project_execution"] is True
        handler._local_execution_probe = lambda: pytest.fail("probe on disabled path")
        assert handler.configure_dashboard({**payload, "local_project_execution": False})[
            "configured"
        ]
        assert handler.dashboard_status()["values"]["local_project_execution"] is False

    @pytest.mark.parametrize("timezone", ["", "Unknown/Zone", "../UTC", "/etc/passwd"])
    def test_invalid_dashboard_timezone_has_no_partial_configuration(
        self, tmp_path, monkeypatch, timezone
    ):
        self._clear_setup_env(monkeypatch)
        handler = SetupHandler(Bus(), project_root=tmp_path)
        result = handler.configure_dashboard(self._dashboard_payload(timezone=timezone))
        assert result["configured"] is False
        assert "IANA timezone" in str(result["errors"])
        assert not (tmp_path / ".env").exists()
        assert not (tmp_path / "config").exists()

    @pytest.mark.parametrize("source", ["invalid-json", "non-object", "symlink"])
    def test_timezone_rejects_unknown_agent_config_without_other_writes(
        self, tmp_path, monkeypatch, source
    ):
        self._clear_setup_env(monkeypatch)
        config = tmp_path / "config"
        config.mkdir()
        agent = config / "agent.json"
        if source == "symlink":
            outside = tmp_path / "outside.json"
            outside.write_text('{"timezone":"UTC","preserve":true}')
            agent.symlink_to(outside)
        else:
            agent.write_text("{" if source == "invalid-json" else "[]")
        original = agent.read_bytes()
        result = SetupHandler(Bus(), project_root=tmp_path).configure_dashboard(
            self._dashboard_payload(timezone="Europe/Berlin")
        )
        assert not result["configured"]
        assert agent.read_bytes() == original
        assert not (tmp_path / ".env").exists()
        assert not (config / "llm.json").exists()

    def test_setup_without_timezone_preserves_existing_agent_bytes(self, tmp_path, monkeypatch):
        self._clear_setup_env(monkeypatch)
        config = tmp_path / "config"
        config.mkdir()
        agent = config / "agent.json"
        original = b'{ "timezone" : "America/New_York", "data_dir" : "retained" }\n'
        agent.write_bytes(original)
        result = SetupHandler(Bus(), project_root=tmp_path).configure_dashboard(
            self._dashboard_payload()
        )
        assert result["configured"]
        assert agent.read_bytes() == original

    def test_dashboard_configure_persists_custom_required_context(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        from samuel.slices.setup.env_io import parse_env

        self._clear_setup_env(monkeypatch)
        handler = SetupHandler(
            Bus(),
            project_root=tmp_path,
            scm_tester=lambda *_args: {"valid": True},
            llm_tester=lambda *_args: {"valid": True},
        )

        result = handler.configure_dashboard(
            self._dashboard_payload(scm_required_status_context="CI / demo-tests (pull_request)")
        )

        assert result["configured"] is True
        dotenv = parse_env((tmp_path / ".env").read_text())
        assert dotenv["SCM_REQUIRED_STATUS_CONTEXT"] == "CI / demo-tests (pull_request)"
        status = handler.dashboard_status()
        assert status["values"]["scm_required_status_context_source"] == "configured"

    def test_dashboard_configure_rejects_explicit_empty_required_context(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._clear_setup_env(monkeypatch)
        handler = SetupHandler(Bus(), project_root=tmp_path)

        result = handler.configure_dashboard(
            self._dashboard_payload(scm_required_status_context="")
        )

        assert result["configured"] is False
        assert any("SCM_REQUIRED_STATUS_CONTEXT" in error for error in result["errors"])

    def test_existing_dashboard_key_is_preserved_but_not_returned(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._clear_setup_env(monkeypatch)
        (tmp_path / ".env").write_text("SAMUEL_API_KEY=existing-key\n")
        handler = SetupHandler(
            Bus(),
            project_root=tmp_path,
            scm_tester=lambda *_args: {"valid": True},
            llm_tester=lambda *_args: {"valid": True},
        )

        result = handler.configure_dashboard(self._dashboard_payload())

        assert result["configured"] is True
        assert result["api_key"] == ""
        assert "existing-key" not in json.dumps(result)

    def test_runtime_security_values_and_existing_llm_provider_are_preserved(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        from samuel.slices.setup.env_io import parse_env

        self._clear_setup_env(monkeypatch)
        monkeypatch.setenv("SLICE_HMAC_KEY", "runtime-webhook-key")
        monkeypatch.setenv("SAMUEL_AUDIT_HMAC_KEY", "runtime-audit-key")
        monkeypatch.setenv("DASHBOARD_PORT", "8123")
        (tmp_path / "config").mkdir()
        (tmp_path / "config" / "llm.json").write_text(
            '{"default": {"provider": "manual"}, "manual": {}}\n'
        )
        handler = SetupHandler(
            Bus(),
            project_root=tmp_path,
            scm_tester=lambda *_args: {"valid": True},
        )
        payload = self._dashboard_payload()
        for key in ("llm_provider", "llm_model", "llm_api_key", "dashboard_port"):
            payload.pop(key)

        result = handler.configure_dashboard(payload)

        assert result["configured"] is True
        dotenv = parse_env((tmp_path / ".env").read_text())
        assert dotenv["SLICE_HMAC_KEY"] == "runtime-webhook-key"
        assert dotenv["SAMUEL_AUDIT_HMAC_KEY"] == "runtime-audit-key"
        assert dotenv["DASHBOARD_PORT"] == "8123"
        llm = json.loads((tmp_path / "config" / "llm.json").read_text())
        assert llm["default"]["provider"] == "manual"

    def test_failed_probe_does_not_write_without_explicit_override(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._clear_setup_env(monkeypatch)
        handler = SetupHandler(
            Bus(),
            project_root=tmp_path,
            scm_tester=lambda *_args: {"valid": False, "detail": "401"},
        )

        result = handler.configure_dashboard(self._dashboard_payload())

        assert result["configured"] is False
        assert "401" in result["errors"][0]
        assert not (tmp_path / ".env").exists()
        assert not (tmp_path / "config" / "llm.json").exists()

    def test_scm_override_cannot_persist_unusable_model(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._clear_setup_env(monkeypatch)
        handler = SetupHandler(
            Bus(),
            project_root=tmp_path,
            scm_tester=lambda *_args: {"valid": False, "detail": "offline"},
            llm_tester=lambda *_args: {"valid": False, "detail": "offline"},
        )

        result = handler.configure_dashboard(self._dashboard_payload(allow_unverified=True))

        assert result["configured"] is False
        assert result["section"] == "llm"
        assert not (tmp_path / ".env").exists()

    def test_malformed_llm_config_is_not_overwritten(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._clear_setup_env(monkeypatch)
        (tmp_path / "config").mkdir()
        llm_path = tmp_path / "config" / "llm.json"
        llm_path.write_text("{broken")
        handler = SetupHandler(Bus(), project_root=tmp_path)

        result = handler.configure_dashboard(self._dashboard_payload())

        assert result["configured"] is False
        assert "llm.json" in result["errors"][0]
        assert llm_path.read_text() == "{broken"
        assert not (tmp_path / ".env").exists()

    def test_rejects_newline_injection_before_writing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._clear_setup_env(monkeypatch)
        result = SetupHandler(Bus(), project_root=tmp_path).configure_dashboard(
            self._dashboard_payload(scm_token="valid\nINJECTED=yes")
        )
        assert result["configured"] is False
        assert not (tmp_path / ".env").exists()

    def test_local_llm_uses_default_url_as_env_value(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        from samuel.slices.setup.env_io import parse_env

        self._clear_setup_env(monkeypatch)
        handler = SetupHandler(
            Bus(),
            project_root=tmp_path,
            scm_tester=lambda *_args: {"valid": True},
            llm_tester=lambda *_args: {"valid": True},
        )

        result = handler.configure_dashboard(
            self._dashboard_payload(llm_provider="ollama", llm_api_key="")
        )

        assert result["configured"] is True
        dotenv = parse_env((tmp_path / ".env").read_text())
        assert dotenv["OLLAMA_URL"] == "http://localhost:11434"
        llm = json.loads((tmp_path / "config" / "llm.json").read_text())
        assert llm["ollama"]["url"] == "http://localhost:11434"

    def test_validation_failure_leaves_existing_files_unchanged(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._clear_setup_env(monkeypatch)
        (tmp_path / ".env").write_text("KEEP=yes\n")
        result = SetupHandler(Bus(), project_root=tmp_path).configure_dashboard(
            self._dashboard_payload(scm_url="not-a-url")
        )
        assert result["configured"] is False
        assert (tmp_path / ".env").read_text() == "KEEP=yes\n"

    def test_multi_file_write_rolls_back_on_second_replace_failure(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._clear_setup_env(monkeypatch)
        (tmp_path / "config").mkdir()
        llm_path = tmp_path / "config" / "llm.json"
        old_llm = '{"default": {"provider": "manual"}}\n'
        llm_path.write_text(old_llm)
        original_replace = Path.replace

        def fail_env_replace(path: Path, target: Path):
            if path.name.startswith(".env.samuel-setup-") and path.suffix == ".tmp":
                raise OSError("simulated env rename failure")
            return original_replace(path, target)

        monkeypatch.setattr(Path, "replace", fail_env_replace)
        handler = SetupHandler(
            Bus(),
            project_root=tmp_path,
            scm_tester=lambda *_args: {"valid": True},
            llm_tester=lambda *_args: {"valid": True},
        )

        result = handler.configure_dashboard(self._dashboard_payload())

        assert result["configured"] is False
        assert llm_path.read_text() == old_llm
        assert not (tmp_path / ".env").exists()

    def test_atomic_write_many_uses_rename_when_available(self, tmp_path: Path) -> None:
        env_path = tmp_path / ".env"
        env_path.write_text("OLD=yes\n")

        SetupHandler._atomic_write_many([(env_path, "NEW=yes\n", 0o600)])

        assert env_path.read_text() == "NEW=yes\n"
        assert stat.S_IMODE(env_path.stat().st_mode) == 0o600

    def test_atomic_write_many_supports_explicit_busy_bind_mount(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        env_path = tmp_path / ".env"
        env_path.write_text("OLD=yes\n")
        env_path.chmod(0o644)
        original_replace = Path.replace

        def busy_env_replace(path: Path, target: Path):
            if path.name.startswith(".env.samuel-setup-") and path.suffix == ".tmp":
                raise OSError(errno.EBUSY, "simulated bind mount")
            return original_replace(path, target)

        monkeypatch.setattr(Path, "replace", busy_env_replace)

        SetupHandler._atomic_write_many(
            [(env_path, "NEW=yes\n", 0o600)],
            bind_mount_fallback_paths=frozenset({env_path}),
        )

        assert env_path.read_text() == "NEW=yes\n"
        assert stat.S_IMODE(env_path.stat().st_mode) == 0o600

    def test_busy_bind_mount_stages_outside_non_writable_image_directory(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        env_path = tmp_path / ".env"
        env_path.write_text("OLD=yes\n")
        original_stage = SetupHandler._stage_private_file

        def deny_sibling_staging(
            content, *, suffix, directory=None, prefix="samuel-setup-", mode=None
        ):
            if directory == env_path.parent and prefix == ".env.samuel-setup-":
                raise OSError(errno.EACCES, "simulated image directory")
            return original_stage(
                content, suffix=suffix, directory=directory, prefix=prefix, mode=mode
            )

        monkeypatch.setattr(SetupHandler, "_stage_private_file", deny_sibling_staging)

        SetupHandler._atomic_write_many(
            [(env_path, "NEW=yes\n", 0o600)],
            bind_mount_fallback_paths=frozenset({env_path}),
        )

        assert env_path.read_text() == "NEW=yes\n"
        assert stat.S_IMODE(env_path.stat().st_mode) == 0o600

    def test_busy_bind_mount_error_before_in_place_write_rolls_back(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        config_path = tmp_path / "config" / "llm.json"
        config_path.parent.mkdir()
        config_path.write_text("old-config\n")
        env_path = tmp_path / ".env"
        env_path.write_text("OLD=yes\n")
        original_replace = Path.replace

        def fail_before_env_write(path: Path, target: Path):
            if path.name.startswith("llm.json.samuel-setup-") and path.suffix == ".tmp":
                raise OSError(errno.EIO, "simulated pre-write failure")
            return original_replace(path, target)

        monkeypatch.setattr(Path, "replace", fail_before_env_write)

        with pytest.raises(OSError, match="pre-write"):
            SetupHandler._atomic_write_many(
                [(config_path, "new-config\n", None), (env_path, "NEW=yes\n", 0o600)],
                bind_mount_fallback_paths=frozenset({env_path}),
            )

        assert config_path.read_text() == "old-config\n"
        assert env_path.read_text() == "OLD=yes\n"

    @pytest.mark.parametrize("denied_errno", [errno.EACCES, errno.EPERM])
    def test_non_writable_image_directory_allows_private_bindmount_rollback(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, denied_errno: int
    ) -> None:
        import tempfile

        config_path = tmp_path / "llm.json"
        config_path.write_text("old-config\n")
        env_path = tmp_path / ".env"
        env_path.write_text("OLD=yes\n")
        env_path.chmod(0o600)
        original_stage = SetupHandler._stage_private_file
        original_in_place = SetupHandler._write_staged_in_place
        original_mkstemp = tempfile.mkstemp
        private_files: list[Path] = []
        writes = 0

        def deny_sibling_staging(
            content, *, suffix, directory=None, prefix="samuel-setup-", mode=None
        ):
            if directory == env_path.parent and prefix == ".env.samuel-setup-":
                raise OSError(denied_errno, "image-owned parent directory")
            return original_stage(
                content, suffix=suffix, directory=directory, prefix=prefix, mode=mode
            )

        def record_private_file(*args: Any, **kwargs: Any) -> tuple[int, str]:
            descriptor, name = original_mkstemp(*args, **kwargs)
            if kwargs.get("dir") is None:
                private_files.append(Path(name))
            return descriptor, name

        def fail_after_first_write(path: Path, staged: Path, *, mode: int | None) -> None:
            nonlocal writes
            writes += 1
            original_in_place(path, staged, mode=mode)
            if writes == 1:
                raise OSError(errno.EIO, "controlled post-write failure")

        monkeypatch.setattr(SetupHandler, "_stage_private_file", deny_sibling_staging)
        monkeypatch.setattr(tempfile, "mkstemp", record_private_file)
        monkeypatch.setattr(SetupHandler, "_write_staged_in_place", fail_after_first_write)

        with pytest.raises(OSError) as failure:
            SetupHandler._atomic_write_many(
                [(config_path, "new-config\n", None), (env_path, "NEW=yes\n", 0o600)],
                bind_mount_fallback_paths=frozenset({env_path}),
            )

        assert failure.value.errno == errno.EIO
        assert env_path.read_text() == "OLD=yes\n"
        assert config_path.read_text() == "old-config\n"
        assert stat.S_IMODE(env_path.stat().st_mode) == 0o600
        assert writes == 2
        assert len(private_files) == 2
        assert all(not path.exists() for path in private_files)

    def test_busy_bind_mount_write_failure_rolls_back_prior_files(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        config_path = tmp_path / "config" / "llm.json"
        config_path.parent.mkdir()
        config_path.write_text("old-config\n")
        env_path = tmp_path / ".env"
        env_path.write_text("OLD=yes\n")
        original_replace = Path.replace
        original_in_place = SetupHandler._write_staged_in_place

        def busy_env_replace(path: Path, target: Path):
            if path.name.startswith(".env.samuel-setup-") and path.suffix == ".tmp":
                raise OSError(errno.EBUSY, "simulated bind mount")
            return original_replace(path, target)

        def fail_new_env_write(path: Path, staged: Path, *, mode: int | None) -> None:
            if staged.name.startswith(".env.samuel-setup-") and staged.suffix == ".tmp":
                raise OSError(errno.EIO, "simulated in-place failure")
            original_in_place(path, staged, mode=mode)

        monkeypatch.setattr(Path, "replace", busy_env_replace)
        monkeypatch.setattr(SetupHandler, "_write_staged_in_place", fail_new_env_write)

        with pytest.raises(OSError, match="in-place failure"):
            SetupHandler._atomic_write_many(
                [(config_path, "new-config\n", None), (env_path, "NEW=yes\n", 0o600)],
                bind_mount_fallback_paths=frozenset({env_path}),
            )

        assert config_path.read_text() == "old-config\n"
        assert env_path.read_text() == "OLD=yes\n"

    @pytest.mark.parametrize("partial_write", [False, True])
    def test_permanent_bindmount_write_denial_still_restores_prior_config(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, partial_write: bool
    ) -> None:
        config_path = tmp_path / "llm.json"
        config_path.write_text("old-config\n")
        env_path = tmp_path / ".env"
        env_path.write_text("OLD=yes\n")
        env_path.chmod(0o400)
        original_stage = SetupHandler._stage_private_file
        writes = 0

        def deny_sibling_staging(
            content, *, suffix, directory=None, prefix="samuel-setup-", mode=None
        ):
            if directory == env_path.parent and prefix == ".env.samuel-setup-":
                raise OSError(errno.EACCES, "image-owned parent directory")
            return original_stage(
                content, suffix=suffix, directory=directory, prefix=prefix, mode=mode
            )

        def permanent_denial(path: Path, staged: Path, *, mode: int | None) -> None:
            nonlocal writes
            writes += 1
            if partial_write and writes == 1:
                # Inject partial bytes as the fixture owner, without requiring root.
                path.chmod(0o600)
                try:
                    path.write_bytes(b"PARTIAL\n")
                finally:
                    path.chmod(0o400)
            raise OSError(errno.EACCES, "controlled persistent write denial")

        monkeypatch.setattr(SetupHandler, "_stage_private_file", deny_sibling_staging)
        monkeypatch.setattr(SetupHandler, "_write_staged_in_place", permanent_denial)

        with pytest.raises(OSError) as failure:
            SetupHandler._atomic_write_many(
                [(config_path, "new-config\n", None), (env_path, "NEW=yes\n", 0o600)],
                bind_mount_fallback_paths=frozenset({env_path}),
            )

        assert config_path.read_text() == "old-config\n"
        assert failure.value.errno == errno.EACCES
        assert stat.S_IMODE(env_path.stat().st_mode) == 0o400
        if partial_write:
            assert env_path.read_bytes() == b"PARTIAL\n"
            assert "rollback incomplete: .env" in str(failure.value)
            assert writes == 2
        else:
            assert env_path.read_text() == "OLD=yes\n"
            assert writes == 1
            assert "rollback incomplete" not in str(failure.value)
        assert not list(tmp_path.glob("*.samuel-setup.*"))

    def test_busy_bind_mount_rolls_back_when_later_replace_fails(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        env_path = tmp_path / ".env"
        env_path.write_text("OLD=yes\n")
        config_path = tmp_path / "config" / "llm.json"
        config_path.parent.mkdir()
        config_path.write_text("old-config\n")
        original_replace = Path.replace

        def busy_then_fail(path: Path, target: Path):
            if path.name.startswith(".env.samuel-setup-") and path.suffix == ".tmp":
                raise OSError(errno.EBUSY, "simulated bind mount")
            if path.name.startswith("llm.json.samuel-setup-") and path.suffix == ".tmp":
                raise OSError(errno.EIO, "simulated later failure")
            return original_replace(path, target)

        monkeypatch.setattr(Path, "replace", busy_then_fail)

        with pytest.raises(OSError, match="later failure"):
            SetupHandler._atomic_write_many(
                [(env_path, "NEW=yes\n", 0o600), (config_path, "new-config\n", None)],
                bind_mount_fallback_paths=frozenset({env_path}),
            )

        assert env_path.read_text() == "OLD=yes\n"
        assert config_path.read_text() == "old-config\n"

    def test_rejects_short_custom_dashboard_key(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._clear_setup_env(monkeypatch)
        result = SetupHandler(Bus(), project_root=tmp_path).configure_dashboard(
            self._dashboard_payload(dashboard_api_key="too-short")
        )
        assert result["configured"] is False
        assert "24" in result["errors"][0]

    def test_check_prerequisites_missing_dirs(self, tmp_path: Path) -> None:
        bus = Bus()
        handler = SetupHandler(bus, project_root=tmp_path)

        result = handler.check_prerequisites()

        assert result["ready"] is False
        for d in REQUIRED_DIRS:
            assert any(d in issue for issue in result["issues"])

    def test_check_prerequisites_dirs_present(self, tmp_path: Path) -> None:
        bus = Bus()
        for d in REQUIRED_DIRS:
            (tmp_path / d).mkdir(parents=True, exist_ok=True)
        handler = SetupHandler(bus, project_root=tmp_path)

        result = handler.check_prerequisites()

        dir_issues = [i for i in result["issues"] if "directory missing" in i]
        assert len(dir_issues) == 0

    def test_ensure_directories_creates_dirs(self, tmp_path: Path) -> None:
        bus = Bus()
        handler = SetupHandler(bus, project_root=tmp_path)

        created = handler.ensure_directories()

        assert len(created) == len(REQUIRED_DIRS)
        for d in REQUIRED_DIRS:
            assert (tmp_path / d).is_dir()
            assert d in created

    def test_ensure_directories_skips_existing(self, tmp_path: Path) -> None:
        bus = Bus()
        for d in REQUIRED_DIRS:
            (tmp_path / d).mkdir(parents=True, exist_ok=True)
        handler = SetupHandler(bus, project_root=tmp_path)

        created = handler.ensure_directories()

        assert len(created) == 0

    def test_ensure_then_check_prerequisites(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        bus = Bus()
        monkeypatch.setenv("SCM_URL", "http://example.com")
        monkeypatch.setenv("SCM_TOKEN", "tok")
        monkeypatch.setenv("SCM_REPO", "owner/repo")
        handler = SetupHandler(bus, project_root=tmp_path)

        handler.ensure_directories()
        result = handler.check_prerequisites()

        assert result["ready"] is True
        assert result["issues"] == []

    def test_env_vars_missing_reported(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        bus = Bus()
        for d in REQUIRED_DIRS:
            (tmp_path / d).mkdir(parents=True, exist_ok=True)
        monkeypatch.delenv("SCM_URL", raising=False)
        monkeypatch.delenv("SCM_TOKEN", raising=False)
        monkeypatch.delenv("SCM_REPO", raising=False)
        monkeypatch.delenv("GITEA_URL", raising=False)
        monkeypatch.delenv("GITEA_TOKEN", raising=False)
        monkeypatch.delenv("GITEA_REPO", raising=False)
        handler = SetupHandler(bus, project_root=tmp_path)

        result = handler.check_prerequisites()

        assert result["ready"] is False
        env_issues = [i for i in result["issues"] if "env var missing" in i]
        assert len(env_issues) == 3


class TestSyncLabels:
    def _write_labels(self, tmp_path: Path, names: list[str]) -> Path:
        (tmp_path / "config").mkdir(exist_ok=True)
        labels_file = tmp_path / "config" / "labels.json"
        with open(labels_file, "w") as f:
            json.dump(
                {
                    "labels": [
                        {"name": n, "color": "cccccc", "description": f"{n} desc"} for n in names
                    ]
                },
                f,
            )
        return labels_file

    def test_sync_creates_missing_labels(self, tmp_path: Path) -> None:
        scm = FakeSCM(
            existing=[{"id": 1, "name": "ready-for-agent", "color": "0e8a16", "description": ""}]
        )
        self._write_labels(tmp_path, ["ready-for-agent", "in-progress", "needs-review"])
        handler = SetupHandler(Bus(), project_root=tmp_path, scm=scm)

        result = handler.sync_labels()

        assert result["synced"] is True
        assert result["created"] == ["in-progress", "needs-review"]
        assert result["skipped"] == ["ready-for-agent"]
        assert result["errors"] == []
        assert {l["name"] for l in scm.created} == {"in-progress", "needs-review"}

    def test_sync_is_idempotent(self, tmp_path: Path) -> None:
        scm = FakeSCM(
            existing=[
                {"id": 1, "name": "in-progress", "color": "1d76db", "description": ""},
                {"id": 2, "name": "needs-review", "color": "fbca04", "description": ""},
            ]
        )
        self._write_labels(tmp_path, ["in-progress", "needs-review"])
        handler = SetupHandler(Bus(), project_root=tmp_path, scm=scm)

        result = handler.sync_labels()

        assert result["synced"] is True
        assert result["created"] == []
        assert len(result["skipped"]) == 2
        assert scm.created == []

    def test_sync_reports_errors_but_continues(self, tmp_path: Path) -> None:
        scm = FakeSCM(existing=[], fail_on={"in-progress"})
        self._write_labels(tmp_path, ["ready-for-agent", "in-progress", "needs-review"])
        handler = SetupHandler(Bus(), project_root=tmp_path, scm=scm)

        result = handler.sync_labels()

        assert result["synced"] is False
        assert "ready-for-agent" in result["created"]
        assert "needs-review" in result["created"]
        assert any("in-progress" in e for e in result["errors"])

    def test_sync_without_scm_returns_error(self, tmp_path: Path) -> None:
        handler = SetupHandler(Bus(), project_root=tmp_path, scm=None)
        result = handler.sync_labels()
        assert result["synced"] is False
        assert "SCM not configured" in result["error"]

    def test_sync_with_missing_file_returns_error(self, tmp_path: Path) -> None:
        handler = SetupHandler(Bus(), project_root=tmp_path, scm=FakeSCM())
        result = handler.sync_labels(tmp_path / "does-not-exist.json")
        assert result["synced"] is False
        assert "not found" in result["error"]


@pytest.mark.parametrize("broken", [False, True])
def test_setup_writer_rejects_env_symlinks_and_preserves_other_files(tmp_path, broken):
    outside = tmp_path / "outside"
    if not broken:
        outside.write_text("PRIVATE")
    env = tmp_path / ".env"
    env.symlink_to(outside)
    config = tmp_path / "llm.json"
    config.write_text("OLD")
    with pytest.raises(OSError):
        SetupHandler._atomic_write_many(
            [(config, "NEW", None), (env, "SECRET", 0o600)],
            bind_mount_fallback_paths=frozenset({env}),
        )
    assert config.read_text() == "OLD"
    assert env.is_symlink()
    assert outside.read_text() == "PRIVATE" if not broken else not outside.exists()
    assert not list(tmp_path.glob("*.samuel-setup-*"))


def test_predictable_setup_temp_symlink_cannot_overwrite_external_file(tmp_path):
    outside = tmp_path / "outside"
    outside.write_text("PRIVATE")
    env = tmp_path / ".env"
    env.with_name(".env.samuel-setup.tmp").symlink_to(outside)
    SetupHandler._atomic_write_many([(env, "NEW", 0o600)])
    assert outside.read_text() == "PRIVATE"
    assert env.read_text() == "NEW"
    assert stat.S_IMODE(env.stat().st_mode) == 0o600


def test_bindmount_fallback_permission_failure_precedes_any_secret_write(tmp_path, monkeypatch):
    env = tmp_path / ".env"
    env.write_text("OLD")
    env.chmod(0o644)
    staged = tmp_path / "staged"
    staged.write_text("NEW SECRET")
    original_fchmod = os.fchmod
    inode = env.stat().st_ino

    def deny_target_permissions(descriptor, mode):
        if os.fstat(descriptor).st_ino == inode:
            raise PermissionError("controlled permissions failure")
        return original_fchmod(descriptor, mode)

    monkeypatch.setattr(os, "fchmod", deny_target_permissions)
    with pytest.raises(PermissionError):
        SetupHandler._write_staged_in_place(env, staged, mode=0o600)
    assert env.read_text() == "OLD"
    assert stat.S_IMODE(env.stat().st_mode) == 0o644


def test_bindmount_fallback_never_follows_replaced_target_symlink(tmp_path):
    outside = tmp_path / "outside"
    outside.write_text("PRIVATE")
    env = tmp_path / ".env"
    env.symlink_to(outside)
    staged = tmp_path / "staged"
    staged.write_text("NEW SECRET")
    with pytest.raises(OSError):
        SetupHandler._write_staged_in_place(env, staged, mode=0o600)
    assert outside.read_text() == "PRIVATE"


def test_setup_read_rejects_fifo_without_blocking(tmp_path):
    env = tmp_path / ".env"
    os.mkfifo(env)
    with pytest.raises(OSError, match="regular file"):
        SetupHandler._read_regular_bytes(env)


def test_section_probes_never_save_or_forward_a_key_to_another_server(tmp_path):
    config = tmp_path / "config"
    config.mkdir()
    env = tmp_path / ".env"
    original = "SCM_URL=https://first.example\nSCM_TOKEN=stored\nSCM_REPO=qa/demo\n"
    env.write_text(original)
    requests = []

    def probe(provider, url, token, repo, required_context):
        assert required_context == "CI / lint-and-test (pull_request)"
        requests.append((url, token))
        return {"valid": True}

    handler = SetupHandler(Bus(), project_root=tmp_path, scm_tester=probe)
    assert not handler.configure_dashboard(
        {"scm_url": "https://second.example"}, action="check-repository"
    )["configured"]
    assert requests == []
    assert handler.configure_dashboard({}, action="check-repository")["configured"]
    assert requests == [("https://first.example", "stored")]
    assert env.read_text() == original
    assert not list(config.iterdir())


def test_extra_cloud_key_is_probed_before_storage_and_preserves_routes(tmp_path):
    config = tmp_path / "config"
    config.mkdir()
    routing = config / "llm.json"
    routing.write_text('{"default":{"provider":"deepseek","fallbacks":["manual"]}}')
    before = routing.read_bytes()
    seen = []

    def probe(provider, cfg, key):
        seen.append((provider, cfg["base_url"], key))
        return {"valid": key == "accepted"}

    handler = SetupHandler(Bus(), project_root=tmp_path, llm_tester=probe)
    payload = {
        "llm_provider": "openrouter",
        "llm_api_key": "accepted",
        "llm_base_url": "https://other.example",
    }
    assert handler.configure_dashboard(payload, action="check-model")["configured"]
    assert not (tmp_path / ".env").exists()
    assert handler.configure_dashboard(payload, action="add-provider")["configured"]
    assert not handler.configure_dashboard(
        {**payload, "llm_api_key": "invalid"}, action="add-provider"
    )["configured"]
    assert (tmp_path / ".env").read_text() == "OPENROUTER_API_KEY=accepted\n"
    assert routing.read_bytes() == before
    assert all(not url for provider, url, key in seen)
