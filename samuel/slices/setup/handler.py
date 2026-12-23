from __future__ import annotations

import errno
import hashlib
import json
import logging
import os
import stat
import tempfile
import urllib.parse
from collections.abc import Callable
from pathlib import Path
from typing import Any

from samuel.core.bus import Bus
from samuel.core.config import (
    configured_llm_model,
    load_eval_config,
    resolve_scm_required_status_context,
)
from samuel.core.configuration_mode import ConfigurationAuthority, serialized_configuration_write
from samuel.core.errors import ProposalError
from samuel.core.ports import IConfig, ISecretsProvider, IVersionControl

log = logging.getLogger(__name__)

REQUIRED_DIRS = ["config", "data", "data/logs"]
REQUIRED_ENV = ["SCM_URL", "SCM_TOKEN", "SCM_REPO"]

SCMTester = Callable[[str, str, str, str, str], dict[str, Any]]
LLMTester = Callable[[str, dict[str, Any], str], dict[str, Any]]


def _mapping(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _setup_value(stored: dict[str, str], key: str, *, raw: bool = False) -> str | None:
    # Compose snapshots the initial SCM defaults. The managed setup container
    # survives a failed handoff, so its .env now holds the newer repository,
    # credentials and required check. Read them together, even if cleared.
    if os.environ.get("SAMUEL_MANAGED_PROJECT_HOST") and key.startswith("SCM_") and key in stored:
        return stored[key]
    if raw and key in os.environ:
        return os.environ[key]
    return os.environ.get(key) or stored.get(key)


class SetupHandler:
    def __init__(
        self,
        bus: Bus,
        config: IConfig | None = None,
        project_root: Path | None = None,
        secrets: ISecretsProvider | None = None,
        scm: IVersionControl | None = None,
        scm_tester: SCMTester | None = None,
        llm_tester: LLMTester | None = None,
        configuration_authority: ConfigurationAuthority | None = None,
        project_status: Callable[[], dict[str, Any]] | None = None,
        label_scm: Callable[[], IVersionControl | None] | None = None,
        managed_checkout: Callable[[str, str, str, str, str], tuple[dict[str, Any], str]]
        | None = None,
        local_execution_probe: Callable[[], bool] | None = None,
        ci_proposal: Callable[[str, str, str, str, str, str], dict[str, Any]] | None = None,
    ) -> None:
        self._bus = bus
        self._project_status = project_status
        self._config = config
        self._root = project_root or Path(".")
        self._secrets = secrets
        self._scm = scm
        self._label_scm = label_scm
        self._managed_checkout = managed_checkout
        self._local_execution_probe = local_execution_probe
        self._ci_proposal = ci_proposal
        self._scm_tester = scm_tester
        self._llm_tester = llm_tester
        self._configuration_authority = configuration_authority or ConfigurationAuthority.resolve(
            self._config_dir()
        )

    def dashboard_status(self) -> dict[str, Any]:
        """Non-secret first-run state consumed by the dashboard setup."""

        from samuel.slices.setup.env_io import LLM_PROVIDER_ENV_KEYS, parse_env

        env_path = self._root / ".env"
        try:
            dotenv = (
                parse_env(self._read_regular_bytes(env_path).decode("utf-8"))
                if env_path.exists() or env_path.is_symlink()
                else {}
            )
        except (OSError, UnicodeError) as exc:
            log.warning("Could not read dashboard setup environment %s: %s", env_path, exc)
            dotenv = {}

        def get(key: str) -> str:
            return _setup_value(dotenv, key) or ""

        def get_raw(key: str) -> str | None:
            return _setup_value(dotenv, key, raw=True)

        try:
            required_status_context, required_status_context_source = (
                resolve_scm_required_status_context(get_raw)
            )
        except ValueError:
            required_status_context = str(get_raw("SCM_REQUIRED_STATUS_CONTEXT") or "")
            required_status_context_source = "invalid"

        config_dir = self._config_dir()
        try:
            local_execution = load_eval_config(config_dir).local_project_execution
        except ValueError:
            local_execution = None
        llm_data = self._read_json(config_dir / "llm.json")
        default = _mapping(llm_data.get("default"))
        provider = str(default.get("provider") or "")
        provider_cfg = _mapping(llm_data.get(provider))
        env_key = LLM_PROVIDER_ENV_KEYS.get(provider, "")
        scm_configured = all(get(key) for key in ("SCM_URL", "SCM_TOKEN", "SCM_REPO"))
        api_key_configured = bool(get("SAMUEL_API_KEY"))
        llm_configured = bool(provider) and (
            provider in {"manual", "ollama", "lmstudio"} or bool(env_key and get(env_key))
        )
        from samuel.core.project_binding import project_request_document

        document = None
        try:
            document = project_request_document(config_dir)
            request = document[0] if document else None
            preparation = {
                "status": "prepared" if request else "absent",
                "request": request,
                "host_checks": "not_verified",
                "registration_performed": False,
            }
        except (OSError, ValueError):
            preparation = {
                "status": "invalid",
                "host_checks": "not_verified",
                "registration_performed": False,
            }
        managed_start_pending = (
            bool(os.environ.get("SAMUEL_MANAGED_PROJECT_HOST"))
            and (config_dir / ".managed-start").is_file()
        )
        managed_start_request = None
        retry = False
        # Production no longer mounts the writable managed checkout. Its read-only
        # config still binds the host result to the original project request.
        if document and (
            managed_start_pending or os.environ.get("SAMUEL_PROJECT_BINDING_REQUIRED") == "1"
        ):
            try:
                marker_path = config_dir / ".managed-start"
                if (
                    os.environ.get("SAMUEL_MANAGED_PROJECT_HOST")
                    and not os.path.lexists(marker_path)
                    and not os.path.lexists(config_dir / "project-binding.json")
                ):
                    marker_path = config_dir / ".managed-start.failed"
                marker = self._read_regular_bytes(marker_path).removesuffix(b"\n")
                digest = document[1]
                if marker == digest.encode("ascii"):
                    managed_start_request = digest
                    retry = marker_path.name == ".managed-start.failed"
            except OSError:
                pass
        return {
            "first_run": not (scm_configured and api_key_configured),
            "scm_configured": scm_configured,
            "api_key_configured": api_key_configured,
            "llm_configured": llm_configured,
            "values": {
                "scm_provider": get("SCM_PROVIDER") or "gitea",
                "scm_url": get("SCM_URL"),
                "scm_user": get("SCM_USER"),
                "scm_repo": get("SCM_REPO"),
                "scm_bot_user": get("SCM_BOT_USER"),
                "scm_required_status_context": required_status_context,
                "scm_required_status_context_source": required_status_context_source,
                "project_root": get("PROJECT_ROOT"),
                "local_project_execution": local_execution,
                "dashboard_port": get("DASHBOARD_PORT") or "7777",
                "timezone": self._read_json(config_dir / "agent.json").get("timezone", "UTC"),
                "llm_provider": provider or "deepseek",
                "llm_model": str(provider_cfg.get("model") or ""),
                "llm_base_url": str(provider_cfg.get("url") or ""),
                "configured_providers": [
                    name
                    for name, key in LLM_PROVIDER_ENV_KEYS.items()
                    if key and (dotenv.get(key) or get(key))
                ],
                "log_level": self._read_json(config_dir / "agent.json").get("log_level", "INFO"),
                "llm_key_configured": bool(env_key and get(env_key)),
            },
            "configuration": self._configuration_authority.status(),
            "project": self._project_status() if self._project_status is not None else None,
            "project_preparation": preparation,
            "managed_start_pending": managed_start_pending,
            "managed_start_retry": retry,
            **({"managed_start_request": managed_start_request} if managed_start_request else {}),
            "managed_project": bool(
                os.environ.get("SAMUEL_MANAGED_PROJECT_HOST") and self._managed_checkout
            ),
            "oci_project_registration": os.environ.get("SAMUEL_PROJECT_BINDING_REQUIRED") == "1",
        }

    @serialized_configuration_write(success_field="configured")
    def configure_dashboard(
        self, payload: dict[str, Any], *, action: str = "configure", live_probe: bool = False
    ) -> dict[str, Any]:
        """Validate and atomically persist first-run SCM/LLM configuration."""

        from samuel.slices.setup.env_io import LLM_PROVIDER_ENV_KEYS, merge_env, parse_env

        blocked = self._configuration_authority.blocked_result(success_field="configured")
        # Pure connection checks can run against the effective configuration.
        if blocked is not None and not (
            live_probe and action in {"check-repository", "check-model"}
        ):
            blocked["errors"] = [blocked["error"]]
            return blocked

        if not isinstance(payload, dict):
            return {"configured": False, "errors": ["request body must be an object"]}
        clean = {key: str(value).strip() for key, value in payload.items() if value is not None}
        if any("\n" in value or "\r" in value for value in clean.values()):
            return {"configured": False, "errors": ["configuration values must be single-line"]}

        if action == "configure" and self._project_status is not None:
            project = self._project_status()
            if project.get("remediation"):
                return {
                    "configured": False,
                    "errors": [f"{project['detail']} {project['remediation']}"],
                }

        env_path = self._root / ".env"
        try:
            existing_text = (
                self._read_regular_bytes(env_path).decode("utf-8")
                if env_path.exists() or env_path.is_symlink()
                else ""
            )
        except (OSError, UnicodeError) as exc:
            return {"configured": False, "errors": [f"could not read .env: {exc}"]}
        existing = parse_env(existing_text)

        def current(key: str) -> str:
            return _setup_value(existing, key) or ""

        def current_raw(key: str) -> str | None:
            return _setup_value(existing, key, raw=True)

        config_dir = self._config_dir()
        llm_path = config_dir / "llm.json"
        try:
            llm_data = self._read_json(llm_path, strict=True)
        except (OSError, ValueError) as exc:
            return {"configured": False, "errors": [f"could not read llm.json: {exc}"]}
        existing_default = _mapping(llm_data.get("default"))

        scm_provider = clean.get("scm_provider") or current("SCM_PROVIDER") or "gitea"
        scm_url = (clean.get("scm_url") or current("SCM_URL")).rstrip("/")
        same_server = scm_url == current("SCM_URL").rstrip("/") and scm_provider == (
            current("SCM_PROVIDER") or "gitea"
        )
        scm_token = clean.get("scm_token") or (current("SCM_TOKEN") if same_server else "")
        scm_repo = clean.get("scm_repo") or current("SCM_REPO")
        requested_required_status_context = (
            clean["scm_required_status_context"]
            if "scm_required_status_context" in clean
            else current_raw("SCM_REQUIRED_STATUS_CONTEXT")
        )
        required_status_context_error = ""
        try:
            required_status_context, _source = resolve_scm_required_status_context(
                lambda _key: requested_required_status_context
            )
        except ValueError as exc:
            required_status_context = ""
            required_status_context_error = str(exc)
        llm_provider = clean.get("llm_provider") or str(
            existing_default.get("provider") or "deepseek"
        )
        existing_provider_cfg = _mapping(llm_data.get(llm_provider))
        llm_model = configured_llm_model(
            self._config, llm_provider, clean.get("llm_model") or existing_provider_cfg.get("model")
        )
        llm_base_url = (
            clean.get("llm_base_url") or str(existing_provider_cfg.get("url") or "")
        ).rstrip("/")
        if llm_provider == "ollama":
            llm_base_url = llm_base_url or current("OLLAMA_URL") or "http://localhost:11434"
        elif llm_provider == "lmstudio":
            llm_base_url = llm_base_url or current("LMSTUDIO_URL") or "http://localhost:1234/v1"
        managed = payload.get("managed_start") is True
        managed_host = os.environ.get("SAMUEL_MANAGED_PROJECT_HOST", "")
        from samuel.core.project_binding import PROJECT_BINDING_FILE, PROJECT_REQUEST_FILE

        start_marker = config_dir / ".managed-start"
        if (
            managed_host
            and not (config_dir / PROJECT_BINDING_FILE).exists()
            and (start_marker.exists() or start_marker.is_symlink())
        ):
            return {
                "configured": False,
                "code": "project_start_pending",
                "errors": [
                    "Die Einrichtung wurde bereits an den Installer übergeben. Den Fortschritt unter Einrichtung prüfen. Bei fehlender Rückmeldung das Installationsprotokoll auf dem Dockerhost lesen."
                ],
            }
        if managed and (
            not managed_host or not self._managed_checkout or payload.get("allow_unverified")
        ):
            return {
                "configured": False,
                "errors": [
                    "Verwalteter Start erfordert den Docker-Installer und bestandene Verbindungstests."
                ],
            }
        prepare_project = managed or bool(clean.get("project_host_source"))

        clear_preparation = (
            "project_host_source" in clean
            and not prepare_project
            and os.environ.get("SAMUEL_PROJECT_BINDING_REQUIRED") == "1"
            and not (config_dir / PROJECT_BINDING_FILE).exists()
            and (config_dir / PROJECT_REQUEST_FILE).exists()
        )
        env_key = LLM_PROVIDER_ENV_KEYS.get(llm_provider, "")
        local_provider = llm_provider in {"ollama", "lmstudio"}
        # A hidden address from a previously selected local provider must never
        # redirect a cloud credential to that endpoint.
        if not local_provider:
            llm_base_url = ""
        llm_secret = (
            llm_base_url
            if local_provider
            else (clean.get("llm_api_key") or existing.get(env_key) or current(env_key))
        )
        llm_cfg = {
            "model": llm_model,
            "base_url": llm_base_url,
            "verify_model": action != "add-provider",
        }
        scm_errors = self._scm_errors(scm_provider, scm_url, scm_token, scm_repo)
        llm_errors = self._model_errors(llm_provider, llm_base_url, llm_secret)
        if action == "propose-ci":
            if scm_errors or self._ci_proposal is None:
                return {
                    "configured": False,
                    "errors": scm_errors or ["CI-Vorschlag nicht verfügbar."],
                }
            try:
                proposal = self._ci_proposal(
                    scm_provider,
                    scm_url,
                    scm_token,
                    scm_repo,
                    clean.get("ci_runner", ""),
                    clean.get("ci_preview", ""),
                )
            except ProposalError as exc:
                return {"configured": False, "errors": [str(exc)]}
            except Exception as exc:
                log.warning("CI-Vorschlag fehlgeschlagen (%s)", type(exc).__name__)
                return {
                    "configured": False,
                    "errors": [
                        "Prüfe im SCM den Vorschlagsbranch, vorhandene Pull Requests und die Rechte auf Workflows, Branches und Pull Requests. Danach erneut versuchen."
                    ],
                }
            return {"configured": True, "proposal": proposal}
        if action in {"check-repository", "check-model", "add-provider"}:
            repository = action == "check-repository"
            errors = scm_errors if repository else llm_errors
            if errors:
                return {"configured": False, "errors": errors}
            if repository and self._scm_tester:
                probe = self._scm_tester(
                    scm_provider, scm_url, scm_token, scm_repo, required_status_context
                )
            elif not repository and self._llm_tester and llm_provider != "manual":
                probe = self._llm_tester(llm_provider, llm_cfg, llm_secret)
            else:
                return {
                    "configured": False,
                    "errors": ["Für diese Auswahl ist keine Zugangsprüfung verfügbar."],
                }
            if not probe.get("valid"):
                return {
                    "configured": False,
                    "errors": [probe.get("detail") or "Zugang nicht bestätigt."],
                }
            if action == "add-provider":
                if not env_key:
                    return {
                        "configured": False,
                        "errors": ["Anbieter besitzt keinen speicherbaren Zugang."],
                    }
                try:
                    self._atomic_write_many(
                        [(env_path, merge_env(existing_text, {env_key: llm_secret}), 0o600)],
                        bind_mount_fallback_paths=frozenset({env_path}),
                    )
                except (OSError, ValueError):
                    return {
                        "configured": False,
                        "errors": ["Zugang konnte nicht gespeichert werden."],
                    }
                self._configuration_authority.mark_persisted()
            return {
                "configured": True,
                "probe": probe,
                **({"model": llm_model} if action == "check-model" else {}),
            }
        if action != "configure":
            return {"configured": False, "errors": ["Unbekannte Einrichtungsaktion."]}
        errors = scm_errors + llm_errors
        try:
            port = int(clean.get("dashboard_port") or current("DASHBOARD_PORT") or "7777")
            if not 1 <= port <= 65535:
                raise ValueError
        except ValueError:
            errors.append("dashboard port must be between 1 and 65535")
        if required_status_context_error:
            errors.append(required_status_context_error)
        agent_path = config_dir / "agent.json"
        agent_data = None
        if managed or "timezone" in clean or "log_level" in clean:
            from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

            try:
                agent_data = (
                    json.loads(self._read_regular_bytes(agent_path))
                    if agent_path.exists() or agent_path.is_symlink()
                    else {}
                )
                if not isinstance(agent_data, dict):
                    raise ValueError("agent.json must be an object")
                if "log_level" in clean:
                    if clean["log_level"] in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
                        agent_data["log_level"] = clean["log_level"]
                    else:
                        errors.append(
                            "Loglevel muss DEBUG, INFO, WARNING, ERROR oder CRITICAL sein."
                        )
                if "timezone" in clean:
                    ZoneInfo(clean["timezone"])
                    agent_data["timezone"] = clean["timezone"]
            except (OSError, ValueError, ZoneInfoNotFoundError):
                errors.append("Valid IANA timezone and readable agent.json required")
        if clean.get("dashboard_api_key") and len(clean["dashboard_api_key"]) < 24:
            errors.append("dashboard API key must contain at least 24 characters")
        from samuel.core.project_binding import read_project_binding

        try:
            binding = read_project_binding(config_dir)
        except (ValueError, OSError):
            errors.append("Project registration is invalid; inspect the stopped installation")
            binding = None
        if (
            binding is not None
            and (clean.get("project_root") or current("PROJECT_ROOT"))
            != binding["container_target"]
        ):
            errors.append(
                "PROJECT_ROOT must match the registered OCI mount; change it on the stopped host installation"
            )
        if prepare_project and os.environ.get("SAMUEL_PROJECT_BINDING_REQUIRED") != "1":
            errors.append("Project preparation requires the OCI installation contract")
        if (
            os.environ.get("SAMUEL_PROJECT_BINDING_REQUIRED") == "1"
            and not prepare_project
            and not clear_preparation
            and clean.get("project_root")
            and not Path(clean["project_root"]).expanduser().is_dir()
        ):
            errors.append("Der eingebundene Projektordner ist für S.A.M.U.E.L. nicht erreichbar.")
        if binding is not None and prepare_project:
            errors.append("This installation already has its single project binding")
        if errors:
            return {"configured": False, "errors": errors}

        allow_unverified = bool(payload.get("allow_unverified", False))
        probes: dict[str, Any] = {}
        if self._scm_tester:
            probes["scm"] = self._scm_tester(
                scm_provider, scm_url, scm_token, scm_repo, required_status_context
            )
            if not probes["scm"].get("valid") and not allow_unverified:
                return {
                    "configured": False,
                    "section": "scm",
                    "errors": [f"SCM connection failed: {probes['scm'].get('detail', 'unknown')}"],
                    "probes": probes,
                }
            if binding is not None:
                from samuel.core.git_remote import canonical_repository_url

                observed_repository = probes["scm"].get("repository")
                if (
                    not observed_repository
                    or canonical_repository_url(observed_repository) != binding["repository"]
                ):
                    return {
                        "configured": False,
                        "section": "scm",
                        "errors": [
                            "Das Repository muss zur registrierten Arbeitskopie gehören. Für einen Projektwechsel zuerst die neue Arbeitskopie auf dem Host registrieren."
                        ],
                    }
            if "missing_labels" in probes["scm"]:
                missing = probes["scm"]["missing_labels"]
                if missing is None or (missing and payload.get("sync_project_labels") is not True):
                    return {
                        "configured": False,
                        "section": "scm",
                        "errors": [
                            "Labelbestand nicht prüfbar. Leserechte und config/labels.json prüfen."
                            if missing is None
                            else "Im Repository fehlen Workflow-Labels: "
                            + ", ".join(missing)
                            + ". Wähle die Anlage im Abschnitt Workflow-Labels oder ergänze sie im Repository."
                        ],
                        "probes": probes,
                    }
            runner = probes["scm"].get("ci_runner") or {}
            if (
                runner.get("status") == "fail"
                and not allow_unverified
                and payload.get("acknowledge_ci_runner") is not True
            ):
                return {
                    "configured": False,
                    "section": "scm",
                    "errors": [runner["detail"], runner["fix"]],
                    "probes": probes,
                }
        # Native setup can inspect the selected checkout immediately. An OCI mount
        # becomes visible only after the installer registers it on the host.
        if (
            "project_root" in clean
            and os.environ.get("SAMUEL_PROJECT_BINDING_REQUIRED") != "1"
            and not prepare_project
        ):
            from samuel.core.project_binding import inspect_project

            raw_root = clean["project_root"]
            root = Path(raw_root) if raw_root else None
            if root is None or not root.is_absolute():
                return {
                    "configured": False,
                    "section": "project",
                    "errors": [
                        "Vollständigen Pfad zur Git-Arbeitskopie angeben, z. B. /opt/meine_codebasis."
                    ],
                }
            observed = inspect_project(
                root, repository=probes.get("scm", {}).get("repository") or None
            )
            if not observed["passed"]:
                message = (
                    "Im ausgecheckten Projekt git rev-parse --show-toplevel ausführen "
                    "und den ausgegebenen Pfad übernehmen."
                )
                if observed["reason_code"] in {
                    "project_origin_mismatch",
                    "project_push_origin_mismatch",
                }:
                    message = "Die Git-Arbeitskopie gehört zu einem anderen Repository. origin und das gewählte Repository prüfen."
                return {"configured": False, "section": "project", "errors": [message]}
        if self._llm_tester and llm_provider != "manual":
            probes["llm"] = self._llm_tester(llm_provider, llm_cfg, llm_secret)
            if not probes["llm"].get("valid"):
                return {
                    "configured": False,
                    "section": "llm",
                    "errors": [f"LLM connection failed: {probes['llm'].get('detail', 'unknown')}"],
                    "probes": probes,
                }

        try:
            local_execution = load_eval_config(config_dir).local_project_execution
            execution_update = None
            if "local_project_execution" in payload:
                selected = payload["local_project_execution"]
                if not isinstance(selected, bool):
                    return {
                        "configured": False,
                        "section": "project",
                        "errors": ["Prüfweg auswählen."],
                    }
                if selected != local_execution:
                    execution_update = self._read_json(config_dir / "eval.json", strict=True)
                    execution_update["local_project_execution"] = selected
                    local_execution = selected
        except ValueError:
            return {
                "configured": False,
                "section": "project",
                "errors": ["Prüfpolicy in config/eval.json ist ungültig."],
            }
        if not local_execution:
            probes["execution"] = {
                "valid": None,
                "status": "disabled",
                "detail": "Lokale TEST- und IMPORT-Ausführung ist deaktiviert.",
            }
        elif self._local_execution_probe:
            try:
                verified = self._local_execution_probe()
            except OSError:
                verified = False
            if not verified:
                return {
                    "configured": False,
                    "section": "project",
                    "errors": [
                        "Die lokale Testausführung der Installation ist fehlgeschlagen. Prüfumgebung und temporäres Verzeichnis kontrollieren."
                    ],
                }
            probes["execution"] = {
                "valid": True,
                "detail": "Die Werkzeugprobe ist bestanden. Pakete, Dienste und Tests des Projekts müssen separat geprüft werden.",
            }

        old_api_key = existing.get("SAMUEL_API_KEY") or os.environ.get("SAMUEL_API_KEY", "")
        from samuel.slices.setup.env_io import ensure_security_keys

        security_keys = ensure_security_keys(
            {
                "SAMUEL_API_KEY": clean.get("dashboard_api_key") or old_api_key,
                "SLICE_HMAC_KEY": current("SLICE_HMAC_KEY"),
                "SAMUEL_AUDIT_HMAC_KEY": current("SAMUEL_AUDIT_HMAC_KEY"),
            }
        )
        api_key = security_keys["SAMUEL_API_KEY"]
        generated_api_key = not old_api_key and not clean.get("dashboard_api_key")
        project_request = None
        if managed and self._managed_checkout:
            from samuel.core.errors import GitTransportAuthError

            try:
                project_request, selected_branch = self._managed_checkout(
                    managed_host,
                    str(probes.get("scm", {}).get("repository", "")),
                    clean.get("project_branch", ""),
                    clean.get("scm_user") or current("SCM_USER"),
                    scm_token,
                )
                assert agent_data is not None
                agent_data["default_branch"] = selected_branch
            except GitTransportAuthError:
                return {
                    "configured": False,
                    "section": "scm",
                    "errors": ["Git-Anmeldung prüfen: Benutzer und Repository-Token erforderlich."],
                }
            except (OSError, ValueError) as exc:
                return {"configured": False, "section": "scm", "errors": [str(exc)]}
        elif prepare_project:
            from samuel.core.git_remote import canonical_repository_url
            from samuel.core.project_binding import validate_project_request

            try:
                project_request = validate_project_request(
                    {
                        "schema": "project-registration-request.v1",
                        "host_source": clean["project_host_source"],
                        "container_target": clean.get("project_root", ""),
                        "repository": canonical_repository_url(
                            str(probes.get("scm", {}).get("repository", ""))
                        ),
                        "initial_revision": clean.get("project_initial_revision", ""),
                    }
                )
            except ValueError as exc:
                return {"configured": False, "section": "project", "errors": [str(exc)]}

        updates = {
            "SCM_PROVIDER": scm_provider,
            "SCM_URL": scm_url,
            "SCM_USER": clean.get("scm_user") or current("SCM_USER"),
            "SCM_TOKEN": scm_token,
            "SCM_REPO": scm_repo,
            "SCM_BOT_USER": clean.get("scm_bot_user") or current("SCM_BOT_USER"),
            "SCM_REQUIRED_STATUS_CONTEXT": required_status_context,
            **security_keys,
            "DASHBOARD_PORT": clean.get("dashboard_port") or current("DASHBOARD_PORT") or "7777",
        }
        if clean.get("project_root") and not prepare_project and not clear_preparation:
            updates["PROJECT_ROOT"] = clean["project_root"]
        if env_key:
            updates[env_key] = llm_secret

        default = llm_data.setdefault("default", {})
        if not isinstance(default, dict):
            default = {}
            llm_data["default"] = default
        default["provider"] = llm_provider
        provider_cfg = llm_data.setdefault(llm_provider, {})
        if not isinstance(provider_cfg, dict):
            provider_cfg = {}
            llm_data[llm_provider] = provider_cfg
        if llm_model:
            provider_cfg["model"] = llm_model
        if llm_base_url and llm_provider in {"ollama", "lmstudio"}:
            provider_cfg["url"] = llm_base_url

        entries: list[tuple[Path, str | None, int | None]] = [
            (llm_path, json.dumps(llm_data, indent=2, ensure_ascii=False) + "\n", None),
            (env_path, merge_env(existing_text, updates), 0o600),
        ]
        if execution_update is not None:
            entries.append(
                (
                    config_dir / "eval.json",
                    json.dumps(execution_update, indent=2, ensure_ascii=False) + "\n",
                    None,
                )
            )
        if agent_data is not None:
            entries.append(
                (agent_path, json.dumps(agent_data, indent=2, ensure_ascii=False) + "\n", None)
            )
        if project_request is not None:
            from samuel.core.project_binding import PROJECT_REQUEST_FILE

            entries.append(
                (
                    config_dir / PROJECT_REQUEST_FILE,
                    json.dumps(project_request, sort_keys=True) + "\n",
                    0o600,
                )
            )
        if clear_preparation:
            entries.append((config_dir / PROJECT_REQUEST_FILE, None, None))
        try:
            self._atomic_write_many(entries, bind_mount_fallback_paths=frozenset({env_path}))
        except OSError as exc:
            log.warning("Dashboard setup persistence failed: %s", exc)
            return {"configured": False, "errors": [f"could not persist setup: {exc}"]}

        self.ensure_directories()
        self._configuration_authority.mark_persisted()
        try:
            from samuel.core.events import ConfigChanged

            self._bus.publish(
                ConfigChanged(
                    payload={
                        "setting": "first_run_setup",
                        "source": "dashboard",
                        "fields": ["scm", "llm", "security", "project_root"]
                        + (["timezone"] if agent_data is not None else [])
                        + (["local_project_execution"] if execution_update is not None else []),
                        "reason": "dashboard setup persisted; restart required",
                    }
                )
            )
        except Exception:  # noqa: BLE001
            log.exception("Failed to publish dashboard setup change")
        if payload.get("sync_project_labels") is True:
            labels = self.sync_labels(config_dir / "labels.json")
            if not labels.get("synced"):
                return {
                    "configured": False,
                    "setup_persisted": True,
                    "section": "scm",
                    "errors": [
                        "Konfiguration gespeichert. SCM-Labels konnten "
                        "nicht vollständig angelegt werden. Schreibrecht im gewählten "
                        "Repository prüfen und erneut starten."
                    ],
                }
        if managed:
            request_bytes = self._read_regular_bytes(config_dir / PROJECT_REQUEST_FILE)
            self._atomic_write(
                config_dir / ".managed-start",
                hashlib.sha256(request_bytes).hexdigest() + "\n",
                0o600,
            )
        return {
            "configured": True,
            "restart_required": True,
            "project_prepared": project_request is not None,
            "project_preparation_cleared": clear_preparation,
            "probes": probes,
            "api_key": api_key if generated_api_key else "",
            "configuration": self._configuration_authority.status(),
        }

    def configuration_mutation_blocked(self) -> dict[str, Any] | None:
        return self._configuration_authority.blocked_result(success_field="synced")

    def _config_dir(self) -> Path:
        if self._config:
            return Path(str(self._config.get("agent.config_dir", self._root / "config")))
        return self._root / "config"

    @staticmethod
    def _read_json(path: Path, *, strict: bool = False) -> dict[str, Any]:
        if not path.exists():
            return {}
        try:
            value = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            if strict:
                raise ValueError(str(exc)) from exc
            log.warning("Could not read setup config %s: %s", path, exc)
            return {}
        if strict and not isinstance(value, dict):
            raise ValueError("top-level JSON value must be an object")
        return value if isinstance(value, dict) else {}

    @staticmethod
    def _atomic_write(path: Path, content: str, mode: int | None = None) -> None:
        SetupHandler._atomic_write_many([(path, content, mode)])

    @staticmethod
    def _read_regular_bytes(path: Path) -> bytes:
        if not hasattr(os, "O_NOFOLLOW"):
            raise OSError("safe setup file operations unavailable on this platform")
        descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(descriptor, "rb") as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise OSError("setup target is not a regular file")
            return stream.read()

    @staticmethod
    def _atomic_write_many(
        entries: list[tuple[Path, str | None, int | None]],
        *,
        bind_mount_fallback_paths: frozenset[Path] = frozenset(),
        preserve_metadata: bool = False,
    ) -> None:
        """Stage all files first and roll back if one replacement fails.

        A filesystem cannot atomically rename two independent files at once.
        Staging plus rollback nevertheless prevents a normal write/rename error
        from leaving dashboard setup half-applied.  Docker cannot rename over
        a single-file bind mount.  Callers may explicitly opt such a target
        into the narrowly scoped, synchronised in-place fallback. The existing
        operator may preserve owner and extended attributes for stopped-installation
        release metadata; this option does not allow the in-place fallback.
        """

        if preserve_metadata and bind_mount_fallback_paths:
            raise ValueError("metadata preservation requires replaceable ordinary files")
        metadata: dict[Path, tuple[int, int, dict[str, bytes]]] = {}

        def attributes(path: Path) -> tuple[int, int, dict[str, bytes]]:
            info = path.stat(follow_symlinks=False)
            return (
                info.st_uid,
                info.st_gid,
                {
                    name: os.getxattr(path, name, follow_symlinks=False)
                    for name in os.listxattr(path, follow_symlinks=False)
                },
            )

        def retain_metadata(staged_path: Path, original: Path) -> None:
            if original not in metadata:
                return
            uid, gid, extended = metadata[original]
            os.chown(staged_path, uid, gid, follow_symlinks=False)
            for name in set(os.listxattr(staged_path)) - extended.keys():
                os.removexattr(staged_path, name)
            for name, value in extended.items():
                os.setxattr(staged_path, name, value)
            old_mode = originals[original][1]
            if old_mode is not None:
                staged_path.chmod(old_mode)

        def permission_mode(path: Path) -> int:
            mode = path.stat().st_mode
            return stat.S_IMODE(mode) if preserve_metadata else mode & 0o777

        staged: list[tuple[Path, Path | None, bool]] = []
        originals: dict[Path, tuple[bytes | None, int | None]] = {}
        replaced: list[Path] = []
        temporary: Path | None = None
        try:
            for path, content, mode in entries:
                path.parent.mkdir(parents=True, exist_ok=True)
                if path.is_symlink():
                    raise OSError(errno.ELOOP, "setup target must not be a symlink", path.name)
                originals[path] = (
                    SetupHandler._read_regular_bytes(path) if path.exists() else None,
                    permission_mode(path) if path.exists() else None,
                )
                if preserve_metadata and path.exists():
                    metadata[path] = attributes(path)
                if content is None:
                    staged.append((path, None, False))
                    continue
                effective_mode = mode if mode is not None else originals[path][1]
                requires_in_place = False
                try:
                    temporary = SetupHandler._stage_private_file(
                        content.encode("utf-8"),
                        suffix=".tmp",
                        directory=path.parent,
                        prefix=path.name + ".samuel-setup-",
                        mode=effective_mode,
                    )
                except OSError as exc:
                    if (
                        exc.errno not in {errno.EACCES, errno.EPERM}
                        or path not in bind_mount_fallback_paths
                    ):
                        raise
                    # The image-owned /app directory is not writable by the
                    # non-root runtime user, even though Docker exposes the
                    # individual .env mount as rw.  Stage privately in /tmp;
                    # crossing filesystems rules out rename, so use the same
                    # explicitly permitted in-place path below.
                    temporary = SetupHandler._stage_private_file(
                        content.encode("utf-8"),
                        suffix=".tmp",
                        mode=effective_mode,
                    )
                    requires_in_place = True
                staged.append((path, temporary, requires_in_place))
                retain_metadata(temporary, path)
            for path, temporary, requires_in_place in staged:
                if temporary is None:
                    path.unlink(missing_ok=True)
                    replaced.append(path)
                    continue
                if requires_in_place:
                    # Register before writing: a controlled write error may
                    # have truncated the bind-mounted target, so rollback must
                    # restore its captured content.
                    replaced.append(path)
                    SetupHandler._write_staged_in_place(
                        path, temporary, mode=temporary.stat().st_mode & 0o777
                    )
                    continue
                try:
                    temporary.replace(path)
                except OSError as exc:
                    if exc.errno != errno.EBUSY or path not in bind_mount_fallback_paths:
                        raise
                    # Register before writing: a controlled write error may
                    # have truncated the bind-mounted target, so rollback must
                    # restore its captured content.
                    replaced.append(path)
                    SetupHandler._write_staged_in_place(
                        path, temporary, mode=temporary.stat().st_mode & 0o777
                    )
                else:
                    replaced.append(path)
        except OSError as write_error:
            rollback_failures: list[str] = []
            for path in reversed(replaced):
                try:
                    old_content, old_mode = originals[path]
                    if old_content is None:
                        path.unlink(missing_ok=True)
                        continue
                    # A denied open may leave the target entirely unchanged.
                    # Rewriting it would repeat the denial and prevent rollback
                    # of files which were already changed earlier in the batch.
                    if (
                        SetupHandler._read_regular_bytes(path) == old_content
                        and permission_mode(path) == old_mode
                        and (path not in metadata or attributes(path) == metadata[path])
                    ):
                        continue
                    rollback: Path | None = None
                    try:
                        requires_in_place = False
                        try:
                            rollback = SetupHandler._stage_private_file(
                                old_content,
                                suffix=".rollback",
                                directory=path.parent,
                                prefix=path.name + ".samuel-setup-",
                                mode=old_mode,
                            )
                        except OSError as exc:
                            if (
                                exc.errno not in {errno.EACCES, errno.EPERM}
                                or path not in bind_mount_fallback_paths
                            ):
                                raise
                            rollback = SetupHandler._stage_private_file(
                                old_content,
                                suffix=".rollback",
                                mode=old_mode,
                            )
                            requires_in_place = True
                        retain_metadata(rollback, path)
                        if requires_in_place:
                            SetupHandler._write_staged_in_place(path, rollback, mode=old_mode)
                        else:
                            try:
                                rollback.replace(path)
                            except OSError as exc:
                                if (
                                    exc.errno != errno.EBUSY
                                    or path not in bind_mount_fallback_paths
                                ):
                                    raise
                                SetupHandler._write_staged_in_place(path, rollback, mode=old_mode)
                    finally:
                        if rollback is not None:
                            rollback.unlink(missing_ok=True)
                except OSError:
                    # A permanently unavailable target must not prevent the
                    # remaining independent files from being restored.
                    rollback_failures.append(path.name)
            if rollback_failures:
                raise OSError(
                    write_error.errno,
                    f"{write_error.strerror}; rollback incomplete: {', '.join(rollback_failures)}",
                ) from write_error
            raise
        finally:
            for _path, temporary, _requires_in_place in staged:
                if temporary is not None:
                    temporary.unlink(missing_ok=True)

    @staticmethod
    def _stage_private_file(
        content: bytes,
        *,
        suffix: str,
        directory: Path | None = None,
        prefix: str = "samuel-setup-",
        mode: int | None = None,
    ) -> Path:
        """Create staging exclusively and privately before the first content byte."""
        descriptor, name = tempfile.mkstemp(prefix=prefix, suffix=suffix, dir=directory)
        temporary = Path(name)
        try:
            with os.fdopen(descriptor, "wb") as staged_file:
                os.fchmod(staged_file.fileno(), 0o600)
                staged_file.write(content)
                staged_file.flush()
                os.fsync(staged_file.fileno())
                if mode is not None:
                    os.fchmod(staged_file.fileno(), mode)
        except BaseException:
            temporary.unlink(missing_ok=True)
            raise
        return temporary

    @staticmethod
    def _write_staged_in_place(path: Path, staged: Path, *, mode: int | None) -> None:
        """Synchronously replace one explicit Docker file-bind-mount target.

        The setup process runs while production is stopped.  This retains
        staging and rollback for controlled errors, but is deliberately not a
        substitute for rename atomicity across a process or host crash.
        """

        if not hasattr(os, "O_NOFOLLOW"):
            raise OSError("safe setup file operations unavailable on this platform")
        descriptor = os.open(path, os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(descriptor, "r+b") as target, staged.open("rb") as source:
            if not stat.S_ISREG(os.fstat(target.fileno()).st_mode):
                raise OSError("setup target is not a regular file")
            if mode is not None:
                os.fchmod(target.fileno(), mode)
            target.seek(0)
            while chunk := source.read(1024 * 1024):
                target.write(chunk)
            target.truncate()
            target.flush()
            os.fsync(target.fileno())

    @staticmethod
    def _scm_errors(provider: str, url: str, token: str, repo: str) -> list[str]:
        errors = []
        if provider not in {"gitea", "github"}:
            errors.append("SCM provider must be gitea or github")
        try:
            parsed = urllib.parse.urlsplit(url)
            if parsed.scheme not in {"http", "https"} or not parsed.hostname:
                raise ValueError
            if parsed.username or parsed.password:
                errors.append("SCM URL must not contain credentials")
        except ValueError:
            errors.append("SCM URL must be an absolute http(s) URL")
        if not token:
            errors.append(
                "SCM token is required. Bei geändertem Server einen passenden Token eingeben."
            )
        parts = repo.split("/")
        if len(parts) != 2 or not all(parts) or any(part in {".", ".."} for part in parts):
            errors.append("SCM repository must use owner/name")
        return errors

    @staticmethod
    def _model_errors(provider: str, url: str, secret: str) -> list[str]:
        from samuel.slices.setup.env_io import LLM_PROVIDER_ENV_KEYS

        if provider == "manual":
            return []
        if provider not in LLM_PROVIDER_ENV_KEYS:
            return ["unknown LLM provider"]
        if provider in {"ollama", "lmstudio"}:
            try:
                parsed = urllib.parse.urlsplit(url)
                if (
                    parsed.scheme not in {"http", "https"}
                    or not parsed.hostname
                    or parsed.username
                    or parsed.password
                ):
                    raise ValueError
            except ValueError:
                return ["local LLM URL must be an absolute http(s) URL without credentials"]
        elif not secret:
            return [f"API key required for {provider}"]
        return []

    def check_prerequisites(self) -> dict[str, Any]:
        issues: list[str] = []

        for d in REQUIRED_DIRS:
            p = self._root / d
            if not p.exists():
                issues.append(f"directory missing: {d}")

        for env in REQUIRED_ENV:
            legacy = {"SCM_URL": "GITEA_URL", "SCM_TOKEN": "GITEA_TOKEN", "SCM_REPO": "GITEA_REPO"}
            found = False
            if self._secrets:
                try:
                    if self._secrets.get(env):
                        found = True
                except Exception as exc:  # noqa: BLE001
                    log.warning("Secret provider lookup failed for %s: %s", env, exc)
                if not found:
                    try:
                        legacy_key = legacy.get(env, "")
                        if legacy_key and self._secrets.get(legacy_key):
                            found = True
                    except Exception as exc:  # noqa: BLE001
                        log.warning("Secret provider lookup failed for %s: %s", legacy_key, exc)
            else:
                if os.environ.get(env) or os.environ.get(legacy.get(env, "")):
                    found = True
            if not found:
                issues.append(f"env var missing: {env}")

        return {
            "ready": len(issues) == 0,
            "issues": issues,
        }

    def ensure_directories(self) -> list[str]:
        created: list[str] = []
        for d in REQUIRED_DIRS:
            p = self._root / d
            if not p.exists():
                p.mkdir(parents=True, exist_ok=True)
                created.append(d)
        return created

    def label_inventory(self, observed: list[dict[str, Any]]) -> dict[str, Any]:
        from samuel.slices.setup.env_io import missing_workflow_labels

        return {
            "missing_labels": missing_workflow_labels(self._config_dir() / "labels.json", observed)
        }

    def sync_labels(self, labels_file: Path | None = None) -> dict[str, Any]:
        try:
            scm = self._label_scm() if self._label_scm is not None else self._scm
        except (OSError, ValueError, RuntimeError) as exc:
            log.warning("Stored setup SCM unavailable: %s", type(exc).__name__)
            return {
                "synced": False,
                "error": "Stored SCM configuration unavailable; labels unchanged",
            }
        if scm is None:
            return {"synced": False, "error": "SCM not configured"}

        labels_path = labels_file or (self._root / "config" / "labels.json")
        if not labels_path.exists():
            return {"synced": False, "error": f"Labels file not found: {labels_path}"}

        try:
            with open(labels_path) as f:
                data = json.load(f)
        except (OSError, json.JSONDecodeError) as exc:
            return {"synced": False, "error": f"Failed to read {labels_path}: {exc}"}

        desired = data.get("labels", [])
        try:
            existing_raw = scm.list_labels()
        except Exception as exc:
            log.exception("Failed to list remote labels")
            return {"synced": False, "error": f"list_labels failed: {exc}"}

        existing = {l["name"]: l for l in existing_raw}
        created: list[str] = []
        skipped: list[str] = []
        errors: list[str] = []

        for label in desired:
            name = label["name"]
            if name in existing:
                skipped.append(name)
                continue
            try:
                scm.create_label(
                    name=name,
                    color=label.get("color", "cccccc"),
                    description=label.get("description", ""),
                )
                created.append(name)
                log.info("Created label: %s", name)
            except Exception as exc:
                msg = f"{name}: {exc}"
                errors.append(msg)
                log.warning("Failed to create label %s: %s", name, exc)

        if created and not errors:
            try:
                confirmed = {row["name"] for row in scm.list_labels()}
                missing = [label["name"] for label in desired if label["name"] not in confirmed]
                if missing:
                    errors.append("Nach dem Anlegen fehlen weiterhin Labels: " + ", ".join(missing))
            except Exception as exc:
                log.warning("SCM label readback unavailable (%s)", type(exc).__name__)
                errors.append(
                    "Anlage angefordert. Labelbestand konnte noch nicht bestätigt werden."
                )

        return {
            "synced": len(errors) == 0,
            "created": created,
            "skipped": skipped,
            "errors": errors,
            "total": len(desired),
        }
