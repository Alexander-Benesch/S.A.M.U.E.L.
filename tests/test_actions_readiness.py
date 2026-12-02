import base64

import pytest

from samuel.adapters.actions_readiness import inspect_workflows

CHECK = "CI / lint-and-test (pull_request)"
SHA = "a" * 40


def check(
    rows,
    *,
    runs_on="qa",
    context=CHECK,
    conclusion="success",
    provider="gitea",
    cached_sha=SHA,
    previous_runner=None,
):
    content = f"name: CI\non: [pull_request]\njobs:\n  lint-and-test:\n    runs-on: {runs_on}\n"

    def read(method, url):
        assert method == "GET"
        if url.endswith("workflows"):
            return [{"type": "file", "name": "ci.yml"}]
        if url.endswith("/ci.yml"):
            return {"content": base64.b64encode(content.encode()).decode()}
        if "/runners?" in url:
            if rows is None:
                raise PermissionError
            return {"runners": rows, "total_count": len(rows)}
        if "/ci.yml/runs?" in url:
            return {"workflow_runs": [{"id": 1, "event": "pull_request", "head_sha": SHA}]}
        if "/1/jobs?" in url:
            return {
                "jobs": [
                    {
                        "id": 2,
                        "name": "lint-and-test",
                        "head_sha": cached_sha,
                        "runner_id": previous_runner,
                        "conclusion": conclusion,
                    }
                ]
            }
        raise AssertionError(url)

    return inspect_workflows(read, "team/repo", provider, context)["ci_runner"]


@pytest.mark.parametrize(
    ("rows", "status"),
    [
        ([], "fail"),
        (None, "warn"),
        ([{"labels": [{"name": "qa"}], "status": "offline"}], "fail"),
        ([{"labels": [{"name": "qa"}], "status": "online", "disabled": True}], "fail"),
        ([{"labels": [{"name": "qa"}], "status": "online", "busy": True}], "warn"),
        ([{"labels": [{"name": "QA"}], "status": "online"}], "ok"),
    ],
)
def test_repository_runner_is_independent_of_previous_success(rows, status):
    finding = check(rows)
    assert finding["status"] == status
    assert "bestanden" in finding["detail"]
    assert "qa" in finding["detail"].lower()


def test_dynamic_external_and_hosted_checks_do_not_require_a_static_gitea_runner():
    assert check([], runs_on="${{ matrix.runner }}")["status"] == "warn"
    assert check([], context="other CI")["status"] == "warn"
    assert check([], runs_on="ubuntu-latest", provider="github")["status"] == "ok"


def test_all_labels_required_and_failed_or_unrelated_job_never_gives_green():
    online = [{"labels": [{"name": "qa"}], "status": "online"}]
    assert check(online, runs_on="[qa, arm64]")["status"] == "fail"
    assert check(online, conclusion="failure")["status"] == "warn"
    assert check(online, cached_sha="b" * 40)["status"] == "warn"


def test_previous_job_on_unlisted_runner_keeps_shared_capacity_unconfirmed():
    finding = check([], previous_runner=42)
    assert finding["status"] == "warn" and "anderen Runner" in finding["detail"]


@pytest.mark.parametrize("languages,available", [({"Python": 18}, True), ({"Ruby": 25}, False)])
def test_missing_workflow_offers_python_template_only_with_scm_evidence(languages, available):
    def read(method, url):
        assert method == "GET"
        if url.endswith("/languages"):
            return languages
        assert url.endswith("/workflows")
        return []

    result = inspect_workflows(read, "org/project", "gitea", CHECK)
    assert result["workflow_files"] == []
    assert result["python_ci_available"] is available
