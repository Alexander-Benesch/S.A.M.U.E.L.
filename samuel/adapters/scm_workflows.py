"""Repository evidence used by setup for Gitea and GitHub Actions."""

import base64
import hashlib
import re
from collections.abc import Callable
from typing import Any
from urllib.parse import quote

from samuel.adapters.gitea.api import GiteaAPIError
from samuel.adapters.github.api import GitHubAPIError
from samuel.core.errors import ProposalError
from samuel.core.types import PR


def repository_labels(request: Callable[..., Any], repo: str, provider: str) -> list[dict]:
    per_page = 50 if provider == "gitea" else 100
    parameter = "limit" if provider == "gitea" else "per_page"
    page = 1
    labels: dict[int, dict] = {}
    while True:
        batch = request("GET", f"/repos/{repo}/labels?{parameter}={per_page}&page={page}")
        if not isinstance(batch, list) or not all(isinstance(row, dict) for row in batch):
            raise ValueError(f"{provider} list labels returned an invalid list")
        before = len(labels)
        labels.update((row["id"], row) for row in batch)
        if len(batch) < per_page:
            return list(labels.values())
        if len(labels) == before:
            raise ValueError(f"{provider} label pagination did not advance")
        page += 1


def workflow_files(request: Callable[..., Any], repo: str, provider: str) -> list[str] | None:
    directory = ".gitea/workflows" if provider == "gitea" else ".github/workflows"
    repo_path = "/".join(quote(part, safe="") for part in repo.split("/"))
    contents = f"/repos/{repo_path}/contents"
    try:
        items = request("GET", f"{contents}/{directory}")
    except (GiteaAPIError, GitHubAPIError) as exc:
        if exc.status != 404:
            return None
        # A hidden repository can return 404 even when its labels are readable.
        # Only a readable parent listing can establish that a directory is absent.
        parent_path = contents
        for part in directory.split("/"):
            try:
                parent = request("GET", parent_path)
            except (GiteaAPIError, GitHubAPIError):
                return None
            if not isinstance(parent, list):
                return None
            if part not in [entry.get("name") for entry in parent if isinstance(entry, dict)]:
                return []
            parent_path += "/" + part
        return None
    if not isinstance(items, list):
        return None
    return sorted(
        item["name"]
        for item in items
        if isinstance(item, dict)
        and item.get("type") == "file"
        and isinstance(item.get("name"), str)
        and item["name"].lower().endswith((".yml", ".yaml"))
    )


def has_python_sources(request: Callable[..., Any], api: str) -> bool:
    """Only offer the optional template when the SCM has observed Python sources."""
    try:
        languages = request("GET", f"{api}/languages")
    except (GiteaAPIError, GitHubAPIError, OSError):
        return False
    count = languages.get("Python") if isinstance(languages, dict) else None
    return type(count) is int and count > 0


def propose_python_ci(
    request: Callable[..., Any],
    repo: str,
    provider: str,
    repository_identity: str,
    find_pr: Callable[..., PR | None],
    create_pr: Callable[[str, str, str, str], PR],
    runner: str,
    expected_preview: str,
) -> dict[str, Any]:
    """Preview a single file, then open a reviewable PR against the observed base."""
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,62}", runner):
        raise ProposalError("Gib das Label eines CI-Runners mit Python und pytest an.")
    directory = ".gitea/workflows" if provider == "gitea" else ".github/workflows"
    path = f"{directory}/samuel-python.yml"
    api = "/repos/" + "/".join(quote(part, safe="") for part in repo.split("/"))
    commit_key = "id" if provider == "gitea" else "sha"
    base = request("GET", api)["default_branch"]
    revision = request("GET", f"{api}/branches/{quote(base, safe='')}")["commit"][commit_key]
    if not re.fullmatch(r"[a-f0-9]{40}|[a-f0-9]{64}", revision):
        raise ProposalError("Der Stand des Zielbranchs konnte nicht bestätigt werden.")
    directories = [provider, "github"] if provider == "gitea" else [provider]
    if any(workflow_files(request, repo, kind) != [] for kind in directories):
        raise ProposalError(
            "Vorhandene oder nicht lesbare CI. Prüfe die bestehenden Workflows im Repository."
        )
    if not has_python_sources(request, api):
        raise ProposalError("Die Python-CI-Vorlage benötigt im Repository erkannte Python-Quellen.")
    content = (
        "name: CI\non: [pull_request]\npermissions:\n  contents: read\n"
        "jobs:\n  lint-and-test:\n"
        f"    runs-on: '{runner}'\n"
        "    timeout-minutes: 15\n    steps:\n"
        "      - uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262\n"
        "        with:\n          persist-credentials: false\n"
        "          ref: ${{ github.event.pull_request.head.sha }}\n"
        "      - name: Python-Syntax prüfen\n        run: python -m compileall -q .\n"
        "      - name: Tests ausführen\n        run: python -m pytest -q\n"
    )
    digest = hashlib.sha256(
        "\0".join((provider, repository_identity, base, revision, path, content)).encode()
    ).hexdigest()
    result = {
        "path": path,
        "base": base,
        "revision": revision,
        "preview": digest,
        "diff": f"--- /dev/null\n+++ b/{path}\n"
        + "\n".join("+" + line for line in content.splitlines()),
    }
    if not expected_preview:
        return result
    if expected_preview != digest:
        raise ProposalError(
            "Repository oder Vorlage haben sich geändert. Öffne die Vorschau erneut."
        )
    head = "samuel/setup-ci-" + digest[:16]
    if base == head:
        raise ProposalError("Für die Vorlage wird ein eigener Vorschlagsbranch benötigt.")
    marker = "samuel-setup-ci:" + digest
    previous = find_pr(marker, head=head, base=base)
    if previous is not None:
        return {
            **result,
            "pr_number": previous.number,
            "pr_state": previous.state,
            "pr_url": previous.html_url,
        }

    def read_branch() -> dict[str, Any] | None:
        try:
            response = request("GET", f"{api}/branches/{quote(head, safe='')}")
            if not isinstance(response, dict):
                raise ProposalError("Der Vorschlagsbranch ist nicht lesbar.")
            return response
        except (GiteaAPIError, GitHubAPIError) as exc:
            if getattr(exc, "status", None) == 404:
                return None
            raise

    branch = read_branch()
    if branch is None:
        if provider == "gitea":
            request("POST", f"{api}/branches", {"new_branch_name": head, "old_ref_name": revision})
        else:
            request("POST", f"{api}/git/refs", {"ref": "refs/heads/" + head, "sha": revision})
        branch = read_branch()
    if not branch:
        raise ProposalError(
            "Vorschlagsbranch noch nicht lesbar. Prüfe ihn im SCM und versuche es erneut."
        )
    message = "CI für Python-Projekt prüfen"
    if branch["commit"][commit_key] == revision:
        request(
            "POST" if provider == "gitea" else "PUT",
            f"{api}/contents/{path}",
            {
                "branch": head,
                "message": message,
                "content": base64.b64encode(content.encode()).decode(),
            },
        )
    # Bind retries to exactly one generated file and one commit on the approved base.
    branch = read_branch()
    if not branch:
        raise ProposalError("Vorschlagsbranch nicht lesbar.")
    tip = str(branch["commit"][commit_key])
    commit_api = "git/commits" if provider == "gitea" else "commits"
    commit = request("GET", f"{api}/{commit_api}/{quote(tip, safe='')}")
    actual = request("GET", f"{api}/contents/{path}?ref={quote(tip, safe='')}")
    if (
        [parent.get("sha") for parent in commit.get("parents", [])] != [revision]
        or [item.get("filename") for item in commit.get("files", [])] != [path]
        or base64.b64decode(actual.get("content", "")) != content.encode()
    ):
        raise ProposalError("Der Vorschlagsbranch enthält andere Änderungen. Prüfe ihn im SCM.")
    pr = create_pr(
        head,
        base,
        message,
        f"Syntaxprüfung und pytest für Python. Bitte Runner und Projektabhängigkeiten prüfen.\n\n<!-- {marker} -->",
    )
    return {**result, "pr_number": pr.number, "pr_state": pr.state, "pr_url": pr.html_url}
