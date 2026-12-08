"""Read-only evidence for the Actions job required by a target repository."""

from __future__ import annotations

import base64
import logging
import re
from collections.abc import Callable
from typing import Any
from urllib.parse import quote

import yaml  # type: ignore[import-untyped]

from samuel.adapters.auth.static_token import StaticTokenAuth
from samuel.adapters.gitea.api import GiteaAPI
from samuel.adapters.github.adapter import normalize_github_api_url
from samuel.adapters.github.api import GitHubAPI
from samuel.adapters.scm_workflows import has_python_sources, workflow_files

log = logging.getLogger(__name__)

Read = Callable[..., Any]
_CHECK = "CI-Runner für Pull Requests"


def _finding(status: str, detail: str, fix: str = "") -> dict[str, str]:
    return {"name": _CHECK, "status": status, "detail": detail, "fix": fix}


def _runner_labels(value: Any) -> list[str]:
    values = [value] if isinstance(value, str) else value
    if (
        isinstance(values, list)
        and values
        and all(
            isinstance(label, str) and re.fullmatch(r"[\w.-]{1,128}", label) for label in values
        )
    ):
        return values
    return []


def _last_job(
    read: Read, api: str, file: str, job: str, provider: str
) -> tuple[str, str, int | None]:
    """Describe observed execution separately from present scheduling capacity."""
    size = "limit=30" if provider == "gitea" else "per_page=30"
    runs = read(
        "GET", f"{api}/actions/workflows/{quote(file, safe='')}/runs?event=pull_request&{size}"
    )
    rows = runs["workflow_runs"]
    if not rows:
        return "", "", None
    run = max(
        (r for r in rows if r.get("event") == "pull_request"),
        key=lambda r: int(r["id"]),
        default=None,
    )
    if not run or not re.fullmatch(r"[a-fA-F0-9]{40,64}", str(run.get("head_sha", ""))):
        return "", "", None
    jobs = read("GET", f"{api}/actions/runs/{int(run['id'])}/jobs?{size}")["jobs"]
    match = max(
        (j for j in jobs if j.get("name") == job and j.get("head_sha") == run["head_sha"]),
        key=lambda j: int(j["id"]),
        default=None,
    )
    if not match:
        return "", "", None
    result = match.get("conclusion") or match.get("status")
    names = {
        "success": "bestanden",
        "failure": "fehlgeschlagen",
        "queued": "wartet",
        "running": "läuft",
        "in_progress": "läuft",
        "cancelled": "abgebrochen",
        "skipped": "übersprungen",
    }
    return (
        str(result),
        f" Beobachteter PR-Job für Commit {run['head_sha'][:12]}: {names.get(result, 'Ergebnis offen')}.",
        match.get("runner_id") if isinstance(match.get("runner_id"), int) else None,
    )


def _availability(
    read: Read, api: str, labels: list[str], provider: str, previous_runner: int | None
) -> dict[str, str]:
    if not labels:
        return _finding(
            "warn",
            "Das Runner-Ziel wird im Workflow dynamisch bestimmt.",
            "Im Actions-Lauf die aufgelösten Labels prüfen.",
        )
    target = ", ".join(labels)
    if (
        provider == "github"
        and len(labels) == 1
        and re.fullmatch(
            r"(ubuntu|windows|macos)-(latest|[0-9]+(?:\.[0-9]+)?)(?:-arm(?:64)?)?", labels[0]
        )
    ):
        return _finding(
            "ok",
            f"Workflow fordert den GitHub-gehosteten Runner {target} an. Die Zuteilung erfolgt beim Lauf.",
        )
    inventory = read(
        "GET", f"{api}/actions/runners?" + ("limit=100" if provider == "gitea" else "per_page=100")
    )
    rows = inventory["runners"]
    requested = {label.lower() for label in labels}
    matching = [r for r in rows if requested <= {label["name"].lower() for label in r["labels"]}]
    online = [
        r
        for r in matching
        if not r.get("disabled") and r.get("status") in {"online", "idle", "active"}
    ]
    if any(not r.get("busy") for r in online):
        return _finding("ok", f"Ein passender Runner für {target} ist online.")
    if online or any(r.get("status") == "busy" and not r.get("disabled") for r in matching):
        return _finding(
            "warn",
            f"Passende Runner für {target} sind beschäftigt. Neue Jobs warten.",
            "Den laufenden Job unter Actions verfolgen.",
        )
    if len(rows) < inventory["total_count"]:
        return _finding(
            "warn",
            f"Die Runnerliste für {target} ist unvollständig.",
            "Weitere Runner in den Actions-Einstellungen des Zielrepositories prüfen.",
        )
    if previous_runner and previous_runner not in {r.get("id") for r in rows}:
        return _finding(
            "warn",
            f"Für {target} ist derzeit kein bereiter Repository-Runner sichtbar. Der belegte PR-Job lief auf einem anderen Runner.",
            "Bei einem zentralen oder bedarfsgesteuerten Runner den nächsten Lauf unter Actions prüfen.",
        )
    reason = "offline oder deaktiviert" if matching else "kein passender Repository-Runner sichtbar"
    return _finding(
        "fail",
        f"CI-Runner {target}: {reason}. Ohne verfügbaren Runner bleibt der erforderliche PR-Job in der Warteschlange.",
        f"Unter Repository → Einstellungen → Actions → Runner einen Runner mit {target} registrieren, freigeben oder starten. Bei einem zentralen Runner den PR-Job unter Actions prüfen.",
    )


def inspect_actions(provider: str, url: str, token: str, repo: str, context: str) -> dict[str, Any]:
    """Use only the supplied runtime credential. Never register a runner or trigger a job."""
    auth = StaticTokenAuth(token)
    read: Read = (
        GiteaAPI(url, auth, timeout=4).request_once
        if provider == "gitea"
        else GitHubAPI(auth, base_url=normalize_github_api_url(url), timeout=4).request
    )
    return inspect_workflows(read, repo, provider, context)


def inspect_workflows(read: Read, repo: str, provider: str, context: str) -> dict[str, Any]:
    files = None
    python_ci_available = False
    unreadable = _finding(
        "warn",
        "Live-Status des CI-Runners mit diesem Zugang nicht prüfbar.",
        "Unter Einstellungen → Actions → Runner im Zielrepository den Online-Status und das Runner-Label mit dem Workflow vergleichen.",
    )
    try:
        directory = provider
        files = workflow_files(read, repo, directory)
        if provider == "gitea" and files == []:
            directory = "github"
            files = workflow_files(read, repo, directory)
        if files is None:
            return {"workflow_files": None, "ci_runner": unreadable}
        api = "/repos/" + "/".join(quote(part, safe="") for part in repo.split("/"))
        python_ci_available = files == [] and has_python_sources(read, api)
        matches = []
        if len(files) > 20:
            return {
                "workflow_files": files,
                "ci_runner": _finding(
                    "warn",
                    "Zu viele Workflowdateien für die Kurzprüfung.",
                    "Den Pflichtjob unter Actions prüfen.",
                ),
            }
        for file in files:
            raw = read("GET", f"{api}/contents/.{directory}/workflows/{quote(file, safe='')}")
            if len(raw["content"]) > 128 * 1024:
                raise ValueError("workflow too large")
            doc = yaml.load(base64.b64decode(raw["content"]), Loader=yaml.BaseLoader)
            if not isinstance(doc, dict):
                raise ValueError("invalid workflow")
            triggers = doc.get("on") or {}
            if not (
                triggers == "pull_request"
                or isinstance(triggers, (list, dict))
                and "pull_request" in triggers
            ):
                continue
            for key, job in doc.get("jobs", {}).items():
                name = job.get("name") or key
                if context in {
                    name,
                    f"{doc.get('name', file)} / {name} (pull_request)",
                    f"{doc.get('name', file)} / {name}",
                }:
                    matches.append((file, name, _runner_labels(job.get("runs-on"))))
        if len(matches) != 1:
            result = _finding(
                "warn",
                f"Pflichtprüfung {context} keinem eindeutigen Actions-Job zugeordnet.",
                "Bei externer CI deren Status am Pull Request prüfen. Für Actions Workflow und Prüfnamen abgleichen.",
            )
        else:
            file, name, labels = matches[0]
            try:
                conclusion, evidence, previous = _last_job(read, api, file, name, provider)
            except Exception as exc:
                log.debug("Letzter PR-Job nicht lesbar (%s)", type(exc).__name__)
                conclusion, evidence, previous = "", "", None
            try:
                result = _availability(
                    read, api, labels, provider, previous if conclusion == "success" else None
                )
            except Exception as exc:
                log.debug("Repository-Runnerliste nicht lesbar (%s)", type(exc).__name__)
                result = {
                    **unreadable,
                    "detail": f"Erforderlicher Runner {', '.join(labels)}. " + unreadable["detail"],
                }
            if result["status"] == "ok" and conclusion != "success":
                result["status"] = "warn"
                result["fix"] = (
                    "Den erforderlichen Job an einem Pull Request ausführen und das Actions-Protokoll prüfen."
                )
            if evidence and conclusion == "success":
                result["detail"] = evidence.strip() + " " + result["detail"]
            else:
                result["detail"] += (
                    evidence or " Ein ausgeführter PR-Job ist noch nicht nachgewiesen."
                )
    except Exception as exc:
        log.debug("Workflow für die Runnerprüfung nicht auswertbar (%s)", type(exc).__name__)
        result = unreadable
    return {
        "workflow_files": files,
        "ci_runner": result,
        "python_ci_available": python_ci_available,
    }
