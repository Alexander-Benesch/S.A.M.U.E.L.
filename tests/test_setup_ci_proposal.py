import base64

import pytest

from samuel.adapters.github.api import GitHubAPIError
from samuel.adapters.scm_workflows import propose_python_ci, repository_labels, workflow_files
from samuel.core.errors import ProposalError
from samuel.core.types import PR


def test_hidden_workflow_directory_requires_readable_parent():
    def hidden(method, path):
        raise GitHubAPIError(404, method, path)

    assert workflow_files(hidden, "org/project", "github") is None


@pytest.mark.parametrize("languages", [{"Python": 18}, {"JavaScript": 29}, {}, None])
def test_github_preview_binds_target_and_retries_a_single_pr(languages):
    base, tip = "a" * 40, "b" * 40
    repo = "org/project"
    prefix = f"/repos/{repo}"
    file_path = ".github/workflows/samuel-python.yml"
    branches = {"main": base}
    files: dict[str, str] = {}
    writes = []
    pull_requests: dict[tuple[str, str], PR] = {}

    def request(method, url, payload=None):
        path = url.removeprefix(prefix)
        if method == "GET":
            if path == "":
                return {"default_branch": "main"}
            if path == "/languages":
                return languages
            if path == "/contents":
                return [{"type": "file", "name": "test_app.py"}]
            if path.startswith("/branches/"):
                branch = path.removeprefix("/branches/").replace("%2F", "/")
                if branch in branches:
                    return {"commit": {"sha": branches[branch]}}
            if path.startswith("/commits/"):
                return {"parents": [{"sha": base}], "files": [{"filename": file_path}]}
            if path == f"/contents/{file_path}?ref={tip}":
                return {"content": files[tip]}
            raise GitHubAPIError(404, method, path)
        writes.append(path)
        if path == "/git/refs" and method == "POST":
            head = payload["ref"].removeprefix("refs/heads/")
            assert payload["sha"] == base and head.startswith("samuel/setup-ci-")
            branches[head] = base
        elif path == f"/contents/{file_path}" and method == "PUT":
            head = payload["branch"]
            assert branches[head] == base and head != "main"
            branches[head] = tip
            files[tip] = payload["content"]
        else:
            pytest.fail(f"unexpected write {method} {path}")

    def find_pr(marker, *, head, base):
        return pull_requests.get((head, base))

    def create_pr(head, base, title, body):
        assert "<!-- samuel-setup-ci:" in body
        pr = PR(2, 2, title, "https://example.invalid/org/project/pull/2")
        pull_requests[head, base] = pr
        return pr

    args = (request, repo, "github", "https://example.invalid/org/project", find_pr, create_pr)
    if not languages or "Python" not in languages:
        with pytest.raises(ProposalError, match="Python-Quellen"):
            propose_python_ci(*args, "runner", "")
        assert not writes
        return
    preview = propose_python_ci(*args, "runner", "")
    assert "persist-credentials: false" in preview["diff"]
    with pytest.raises(ProposalError, match="geändert"):
        propose_python_ci(*args, "other-runner", preview["preview"])
    assert writes == []
    for _ in range(2):
        assert propose_python_ci(*args, "runner", preview["preview"])["pr_number"] == 2
    assert writes == ["/git/refs", f"/contents/{file_path}"]
    assert branches["main"] == base
    assert b"python -m pytest -q" in base64.b64decode(files[tip])


@pytest.mark.parametrize("provider,limit", [("gitea", 50), ("github", 100)])
def test_label_inventory_reads_later_pages(provider, limit):
    def request(method, path):
        assert method == "GET"
        if path.endswith("&page=1"):
            return [{"id": number, "name": f"project-{number}"} for number in range(limit)]
        assert path.endswith("&page=2")
        return [{"id": limit, "name": "ready-for-agent"}]

    labels = repository_labels(request, "org/project", provider)
    assert len(labels) == limit + 1 and labels[-1]["name"] == "ready-for-agent"
