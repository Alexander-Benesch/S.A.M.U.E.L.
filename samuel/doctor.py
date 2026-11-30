"""Shared inspection of the effective installation for CLI and dashboard."""

from __future__ import annotations

import logging
import os
from collections.abc import Callable
from pathlib import Path
from typing import Any

from samuel.core.permission_diagnostics import (
    PermissionActor,
    PermissionDiagnostic,
    PermissionOperation,
    PermissionOutcome,
)

log = logging.getLogger(__name__)


def _scm_probe(
    provider: str,
    url: str,
    token: str,
    repo: str = "",
    *,
    branch_protection_token: str | None = None,
) -> dict:
    """Live-Verbindungstest gegen das SCM. Ist ``repo`` bekannt, wird der
    Repo-Endpoint geprueft (braucht nur ``repo``-Scope) — sonst ``/user``.

    Der historische Verbindungsstatus fuer HTTP 403 an ``/user`` bleibt
    erhalten. Die separate Berechtigungsdiagnose belegt daraus weder ein
    gueltiges Credential noch einen bestimmten fehlenden Scope."""
    import json
    import urllib.error
    import urllib.request

    operation = PermissionOperation.REPOSITORY_READ if repo else PermissionOperation.IDENTITY_READ

    def result(outcome: PermissionOutcome, *, status: int | None = None, **fields: Any) -> dict:
        return {
            **fields,
            "permission_diagnostic": PermissionDiagnostic(
                PermissionActor.RUNTIME,
                operation,
                outcome,
                status,
                "GET",
                "/repos/{owner}/{repo}" if repo else "/user",
            ).to_dict(),
        }

    if not (url and token):
        return result(PermissionOutcome.UNKNOWN, ok=False, detail="URL/Token fehlt")
    from samuel.adapters.github.adapter import normalize_github_api_url

    base = normalize_github_api_url(url) if provider == "github" else f"{url.rstrip('/')}/api/v1"
    api = f"{base}/repos/{repo}" if repo else f"{base}/user"
    try:
        req = urllib.request.Request(api, headers={"Authorization": f"token {token}"})
        with urllib.request.urlopen(req, timeout=8) as r:  # noqa: S310
            data = json.loads(r.read())
        if repo:
            probe = result(
                PermissionOutcome.SUCCEEDED,
                ok=True,
                detail=f"Repo {data.get('full_name', repo)} erreichbar",
            )
            if provider in {"gitea", "github"}:
                probe["default_branch"] = str(data.get("default_branch") or "main")
                probe["branch_protection"] = _branch_protection_probe(
                    provider,
                    url,
                    branch_protection_token or token,
                    repo,
                    str(data.get("default_branch") or "main"),
                    protected=branch_protection_token is not None,
                )
            return probe
        return result(
            PermissionOutcome.SUCCEEDED, ok=True, detail=f"eingeloggt als {data.get('login', '?')}"
        )
    except urllib.error.HTTPError as exc:
        if exc.code == 403 and not repo:
            return result(
                PermissionOutcome.DENIED,
                status=exc.code,
                ok=True,
                detail="Identitätsendpoint abgewiesen (HTTP 403); Tokenrechte nicht belegt",
            )
        return result(
            PermissionOutcome.DENIED if exc.code in {401, 403} else PermissionOutcome.UNKNOWN,
            status=exc.code,
            ok=False,
            detail=f"HTTP {exc.code}",
        )
    except Exception as exc:  # noqa: BLE001
        return {
            **result(PermissionOutcome.UNKNOWN, ok=False),
            "detail": f"SCM-Probe fehlgeschlagen ({type(exc).__name__})",
        }


def _gitea_branch_protection_probe(
    url: str,
    token: str,
    repo: str,
    branch: str,
) -> dict[str, Any]:
    return _branch_protection_probe("gitea", url, token, repo, branch)


def _branch_protection_probe(
    provider: str,
    url: str,
    token: str,
    repo: str,
    branch: str,
    *,
    protected: bool = False,
) -> dict[str, Any]:
    """Read native SCM rules through the existing provider clients.

    Normal runtime work and this operator rule-read are separate capabilities.
    A denied read alone does not identify the missing token scope or role.
    The probe keeps
    SCM connectivity separate from release readiness; ``build_doctor_report``
    evaluates missing access or a deviating rule fail-closed (#423, #528).
    """
    import urllib.error
    import urllib.parse
    import urllib.request

    from samuel.adapters.auth.static_token import StaticTokenAuth
    from samuel.adapters.gitea.api import GiteaAPI, GiteaAPIError
    from samuel.adapters.github.adapter import normalize_github_api_url
    from samuel.adapters.github.api import GitHubAPI, GitHubAPIError

    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):  # type: ignore[no-untyped-def]
            raise urllib.error.HTTPError(req.full_url, code, "redirect rejected", headers, fp)

    actor = PermissionActor.OPERATOR if protected else PermissionActor.RUNTIME

    def result(outcome: PermissionOutcome, *, status: int | None = None, **fields: Any) -> dict:
        return {
            **fields,
            "permission_diagnostic": PermissionDiagnostic(
                actor,
                PermissionOperation.BRANCH_READ,
                outcome,
                status,
                "GET",
                "/repos/{owner}/{repo}/branches/{branch}/protection"
                if provider == "github"
                else "/repos/{owner}/{repo}/branch_protections/{branch}",
            ).to_dict(),
        }

    safe_branch = urllib.parse.quote(branch, safe="")
    repo_parts = repo.split("/")
    if len(repo_parts) != 2 or any(not part or part in {".", ".."} for part in repo_parts):
        return result(
            PermissionOutcome.UNKNOWN, access="unknown", detail="ungueltiges Zielrepository"
        )
    safe_repo = "/".join(urllib.parse.quote(part, safe="") for part in repo_parts)
    try:
        opener = urllib.request.build_opener(NoRedirect()) if protected else None
        auth = StaticTokenAuth(token)
        if provider == "github":
            client = GitHubAPI(
                auth,
                base_url=normalize_github_api_url(url),
                timeout=8,
                opener=opener,
                diagnostic_actor=actor,
            )
            rules = client.request("GET", f"/repos/{safe_repo}/branches/{safe_branch}/protection")
        else:
            rules = GiteaAPI(url, auth, timeout=8, opener=opener, diagnostic_actor=actor).request(
                "GET", f"/repos/{safe_repo}/branch_protections/{safe_branch}"
            )
        if not isinstance(rules, dict):
            return result(
                PermissionOutcome.UNKNOWN, access="unknown", detail="ungueltige Regelantwort"
            )
        return result(
            PermissionOutcome.SUCCEEDED,
            access="ok",
            configured=True,
            branch=branch,
            rules=rules,
            detail=f"Regeln fuer {branch} lesbar",
        )
    except (GiteaAPIError, GitHubAPIError) as exc:
        if exc.status == 403:
            return result(
                PermissionOutcome.DENIED,
                status=exc.status,
                access="restricted",
                detail="Branchschutz-Read abgewiesen (HTTP 403); Operator prueft gezielt Endpoint und Credential. Erforderliches Mindestrecht unbekannt.",
            )
        if exc.status == 404:
            return result(
                PermissionOutcome.UNKNOWN,
                status=exc.status,
                access="ok",
                configured=False,
                branch=branch,
                detail=f"Keine Regel fuer {branch} konfiguriert; HTTP 404 allein belegt keine Zugriffsrechte",
            )
        return result(
            PermissionOutcome.DENIED if exc.status == 401 else PermissionOutcome.UNKNOWN,
            status=exc.status,
            access="unknown",
            detail=f"HTTP {exc.status} beim Branchschutz-Read",
        )
    except Exception as exc:  # noqa: BLE001
        return {
            **result(PermissionOutcome.UNKNOWN, access="unknown"),
            "detail": f"Branchschutz-Read fehlgeschlagen ({type(exc).__name__})",
        }


def doctor_environment(config_dir: Path) -> Callable[[str], str | None]:
    from samuel.slices.setup.env_io import parse_env
    from samuel.slices.setup.handler import SetupHandler

    env_path = config_dir.parent / ".env"
    dotenv = (
        parse_env(SetupHandler._read_regular_bytes(env_path).decode("utf-8"))
        if env_path.exists()
        else {}
    )

    def get(key: str) -> str | None:
        if key in os.environ:
            return os.environ[key]
        return dotenv.get(key)

    return get


def inspect_installation(
    config_dir: Path, get: Callable[[str], str | None], branch_token: str | None = None
) -> tuple[list[dict], dict[str, Any]]:
    """Use the same effective configuration for the terminal and dashboard."""
    from samuel.slices.setup.env_io import build_doctor_report

    scm_probe = None
    scm_url = get("SCM_URL")
    scm_token = get("SCM_TOKEN")
    if scm_url and scm_token:
        scm_probe = _scm_probe(
            get("SCM_PROVIDER") or "gitea",
            scm_url,
            scm_token,
            repo=get("SCM_REPO") or "",
            branch_protection_token=branch_token,
        )

        if scm_probe.get("ok") and get("SCM_REPO"):
            from samuel.adapters.actions_readiness import inspect_actions
            from samuel.core.config import DEFAULT_SCM_REQUIRED_STATUS_CONTEXT

            scm_probe.update(
                inspect_actions(
                    get("SCM_PROVIDER") or "gitea",
                    scm_url,
                    scm_token,
                    get("SCM_REPO") or "",
                    get("SCM_REQUIRED_STATUS_CONTEXT") or DEFAULT_SCM_REQUIRED_STATUS_CONTEXT,
                )
            )

    from samuel.project_binding import configured_project_status

    project = configured_project_status(config_dir)
    checks = build_doctor_report(
        get,
        config_dir,
        scm_probe,
        project_status=project,
    )
    # Persist normalized runner evidence and capacity figures. The operator path
    # is available only in the live project check.
    runner = (scm_probe or {}).get("ci_runner")
    findings = [
        {
            "name": row["name"],
            "status": row["status"],
            "fix": row.get("fix", ""),
            **({"detail": row["detail"]} if row == runner else {}),
            **(
                {"detail": project["capacity_summary"]}
                if row["name"] == "Workspace-Speicher"
                else {}
            ),
        }
        for row in checks
        if row["status"] in {"fail", "warn"}
    ]
    summary = {
        "checks": len(checks),
        "passed": sum(row["status"] == "ok" for row in checks),
        "warnings": sum(row["status"] == "warn" for row in checks),
        "failed": sum(row["status"] == "fail" for row in checks),
        "failed_checks": [row["name"] for row in findings if row["status"] == "fail"],
        "findings": findings,
    }
    _record_doctor_qualification(
        config_dir, status="failed" if summary["failed"] else "passed", summary=summary
    )
    return checks, summary


def _record_doctor_qualification(
    config_dir: Path,
    *,
    status: str,
    summary: dict[str, Any],
) -> None:
    """Record doctor evidence only when the runtime state already exists."""

    from samuel.adapters.state.sqlite import DATABASE_FILENAME, SQLiteStateStore, resolve_data_dir
    from samuel.core.config import FileConfig
    from samuel.core.health_projection import record_projection

    try:
        config = FileConfig(config_dir)
        data_dir = resolve_data_dir(config.get("agent.data_dir", "data"), config_dir=config_dir)
        if not (data_dir / DATABASE_FILENAME).is_file():
            return
        state = SQLiteStateStore(data_dir)
        record_projection(
            state.projections,
            kind="doctor",
            status=status,
            instance_uuid=state.status().authority_instance,
            summary=summary,
        )
    except Exception as exc:  # noqa: BLE001 - doctor result remains authoritative
        log.warning("Doctor qualification projection unavailable: %s", type(exc).__name__)
