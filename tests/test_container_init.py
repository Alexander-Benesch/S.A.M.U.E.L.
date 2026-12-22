from __future__ import annotations

import hashlib
import json
import os
import subprocess
import tarfile
from pathlib import Path
from typing import Any

import pytest

from tools.container_init import ContainerInitError, initialize, read_manifest, verify_image_inspect
from tools.release_gate import ReleaseGateError, verify_oci_install_delivery

ROOT = Path(__file__).parents[1]
IMAGE = "registry.example/samuel@sha256:" + "a" * 64


def _manifest() -> dict:
    return {
        "schema_version": 2,
        "product": "samuel",
        "version": "2.0.0a27",
        "tag": "v2.0.0a27",
        "commit": "b" * 40,
        "container": {
            "reference": IMAGE,
            "image": "registry.example/samuel",
            "digest": "sha256:" + "a" * 64,
            "platform": "linux/amd64",
            "tag": "v2.0.0a27",
        },
    }


def _inputs(tmp_path: Path) -> dict:
    roots = [tmp_path / name for name in ("operator", "state", "workspaces")]
    for path in roots:
        path.mkdir()
    defaults = tmp_path / "defaults"
    (defaults / "llm").mkdir(parents=True)
    (defaults / "agent.json").write_text(json.dumps({"workspace": {"work_dir": "old"}}))
    (defaults / "llm" / "defaults.json").write_text('{"planning":{"provider":"manual"}}\n')
    return {
        "manifest": _manifest(),
        "manifest_sha256": "c" * 64,
        "config_root": roots[0],
        "data_root": roots[1],
        "work_root": roots[2],
        "defaults": defaults,
        "compose_source": ROOT,
        "host_config_root": "/etc/samuel",
        "host_data_root": "/var/lib/samuel",
        "host_work_root": "/srv/samuel/workspaces",
        "port": 7777,
        "project": "samuel-test",
        "owner": (os.getuid(), os.getgid()),
    }


def test_clean_install_materializes_defaults_and_separate_compose_environment(tmp_path: Path):
    inputs = _inputs(tmp_path)
    assert initialize(**inputs) == "initialized"
    config = inputs["config_root"]
    assert not (config / ".installation-completion.json").exists()
    from samuel.slices.setup.env_io import parse_env

    keys = parse_env((config / ".env").read_text())
    assert len(keys["SAMUEL_API_KEY"]) == 48
    assert len(keys["SLICE_HMAC_KEY"]) == len(keys["SAMUEL_AUDIT_HMAC_KEY"]) == 64
    assert (config / ".env").stat().st_mode & 0o777 == 0o600
    assert (config / "config" / "llm" / "defaults.json").read_text().startswith('{"planning"')
    agent = json.loads((config / "config" / "agent.json").read_text())
    assert agent["data_dir"] == "/app/data"
    assert agent["workspace"]["work_dir"] == "/samuel-workspaces"
    variables = (config / "compose.env").read_text()
    assert f"SAMUEL_IMAGE={IMAGE}\n" in variables
    assert "SAMUEL_DASHBOARD_BIND=127.0.0.1\n" in variables
    assert "SAMUEL_ENV_FILE=/etc/samuel/.env\n" in variables
    assert "SAMUEL_API_KEY" not in variables
    assert (inputs["data_root"] / "backups").is_dir()
    prompts = config / "config/llm/prompts"
    assert prompts.is_dir()
    assert (prompts.stat().st_uid, prompts.stat().st_gid) == inputs["owner"]
    assert prompts.stat().st_mode & 0o777 == 0o700
    assert (config / "compose" / "docker-compose.setup.yml").read_bytes() == (
        ROOT / "docker-compose.setup.yml"
    ).read_bytes()


def test_rerun_preserves_changed_operator_config_secrets_and_state(tmp_path: Path):
    inputs = _inputs(tmp_path)
    initialize(**inputs)
    config = inputs["config_root"]
    (config / ".env").write_text("SAMUEL_API_KEY=operator-value\n")
    (config / "config" / "agent.json").write_text('{"operator":"changed"}\n')
    (inputs["data_root"] / "state.sqlite3").write_bytes(b"operator-state")
    before = {
        p: p.read_bytes()
        for root in (config, inputs["data_root"])
        for p in root.rglob("*")
        if p.is_file()
    }
    assert initialize(**inputs) == "already_initialized"
    assert all(p.read_bytes() == value for p, value in before.items())


def test_first_audit_writer_and_later_cli_setup_share_the_initial_key(
    tmp_path: Path, monkeypatch, capsys
) -> None:
    from samuel import cli
    from samuel.adapters.audit.jsonl import JSONLAuditSink, verify_chain
    from samuel.slices.setup.env_io import parse_env
    from tests.test_cli_setup import _isolated_setup

    inputs = _inputs(tmp_path)
    initialize(**inputs)
    config_root = inputs["config_root"]
    initial = parse_env((config_root / ".env").read_text())
    key = initial["SAMUEL_AUDIT_HMAC_KEY"]
    assert key
    audit = tmp_path / "first-writer.jsonl"
    JSONLAuditSink(audit, rotation="none", hmac_key=key).write({"phase": "initial maintenance"})
    args = _isolated_setup(config_root, monkeypatch)
    assert cli._cmd_setup(args) == 0
    configured = parse_env((config_root / ".env").read_text())
    for name in ("SAMUEL_API_KEY", "SLICE_HMAC_KEY", "SAMUEL_AUDIT_HMAC_KEY"):
        assert configured[name] == initial[name]
    JSONLAuditSink(audit, rotation="none", hmac_key=configured["SAMUEL_AUDIT_HMAC_KEY"]).write(
        {"phase": "configured runtime"}
    )
    assert verify_chain(audit, key)["ok"] is True
    output = capsys.readouterr()
    assert all(secret not in output.out + output.err for secret in initial.values())


def test_security_keys_exist_before_initialization_receipt_is_published(tmp_path, monkeypatch):
    import tools.container_init as module
    from samuel.slices.setup.env_io import parse_env

    original = module._write
    inputs = _inputs(tmp_path)
    observed = []

    def write(path, content, **kwargs):
        if path.name == ".container-install.json":
            keys = parse_env((inputs["config_root"] / ".env").read_text())
            assert all(
                keys.get(name)
                for name in ("SAMUEL_API_KEY", "SLICE_HMAC_KEY", "SAMUEL_AUDIT_HMAC_KEY")
            )
            observed.append(True)
        return original(path, content, **kwargs)

    monkeypatch.setattr(module, "_write", write)
    initialize(**inputs)
    assert observed == [True]


def test_key_generation_failure_never_publishes_completed_installation(tmp_path, monkeypatch):
    from samuel.slices.setup import env_io

    inputs = _inputs(tmp_path)

    def unavailable(_size):
        raise OSError("random source unavailable")

    monkeypatch.setattr(env_io.secrets, "token_hex", unavailable)
    with pytest.raises(OSError, match="random source"):
        initialize(**inputs)
    assert not (inputs["config_root"] / ".env").exists()
    assert not (inputs["config_root"] / ".container-install.json").exists()


@pytest.mark.parametrize("root_name", ["config_root", "data_root", "work_root"])
def test_nonempty_roots_fail_before_changes(tmp_path: Path, root_name: str):
    inputs = _inputs(tmp_path)
    existing = inputs[root_name] / "existing.yaml"
    existing.write_text("operator: retained\n")
    with pytest.raises(ContainerInitError, match="must be empty"):
        initialize(**inputs)
    assert existing.read_text() == "operator: retained\n"
    assert not (inputs["config_root"] / "config").exists()


@pytest.mark.parametrize(
    "field,value",
    [
        ("port", 0),
        ("project", "../other"),
        ("host_data_root", "/data\nSAMUEL_IMAGE=bad"),
        ("host_work_root", "/srv/../other"),
    ],
)
def test_invalid_layout_fails_before_changes(tmp_path: Path, field: str, value):
    inputs = _inputs(tmp_path)
    inputs[field] = value
    with pytest.raises(ContainerInitError):
        initialize(**inputs)
    assert not any(inputs["config_root"].iterdir())


def test_symlink_default_is_rejected_before_writes(tmp_path: Path):
    inputs = _inputs(tmp_path)
    (inputs["defaults"] / "escaped.json").symlink_to(tmp_path / "external")
    with pytest.raises(ContainerInitError, match="symlink"):
        initialize(**inputs)
    assert not any(inputs["config_root"].iterdir())


def test_changed_image_binding_is_not_an_update(tmp_path: Path):
    inputs = _inputs(tmp_path)
    initialize(**inputs)
    inputs["manifest"] = dict(inputs["manifest"], commit="d" * 40)
    with pytest.raises(ContainerInitError, match="not an update"):
        initialize(**inputs)


def test_manifest_hash_and_immutable_identity(tmp_path: Path):
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(_manifest()))
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    assert read_manifest(path, digest, IMAGE)["version"] == "2.0.0a27"
    with pytest.raises(ContainerInitError, match="SHA-256 mismatch"):
        read_manifest(path, "0" * 64, IMAGE)
    with pytest.raises(ContainerInitError, match="container.reference"):
        read_manifest(path, digest, "registry.example/samuel:latest")
    with pytest.raises(ContainerInitError, match="container.reference"):
        read_manifest(path, digest, IMAGE.replace("a" * 64, "d" * 64))


@pytest.mark.parametrize(
    "field,value", [("schema_version", 1), ("tag", "v2.0.0a15"), ("commit", "short")]
)
def test_inconsistent_manifest_identity_is_rejected(tmp_path: Path, field: str, value):
    manifest = _manifest()
    manifest[field] = value
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest))
    with pytest.raises(ContainerInitError, match="identity"):
        read_manifest(path, hashlib.sha256(path.read_bytes()).hexdigest(), IMAGE)


def test_image_labels_and_actual_user_must_match_manifest(monkeypatch):
    manifest = _manifest()
    owner = (123, 456)
    monkeypatch.setattr(os, "getuid", lambda: owner[0])
    monkeypatch.setattr(os, "getgid", lambda: owner[1])
    inspected: list[dict[str, Any]] = [
        {
            "Config": {
                "Labels": {
                    "org.opencontainers.image.version": manifest["version"],
                    "org.opencontainers.image.revision": manifest["commit"],
                }
            },
            "Os": "linux",
            "Architecture": "amd64",
            "RepoDigests": [IMAGE],
        }
    ]
    verify_image_inspect(manifest, inspected, owner)
    inspected[0]["Config"]["Labels"]["org.opencontainers.image.revision"] = "d" * 40
    with pytest.raises(ContainerInitError, match="OCI identity"):
        verify_image_inspect(manifest, inspected, owner)


@pytest.mark.parametrize("operation", ["init", "install", "setup", "start"])
def test_shell_rejects_invalid_checksum_without_docker_or_host_mutations(
    tmp_path: Path, monkeypatch, operation
):
    executable = tmp_path / "bin"
    executable.mkdir()
    called = tmp_path / "docker-called"
    docker = executable / "docker"
    docker.write_text('#!/bin/sh\ntouch "$DOCKER_CALL_MARKER"\nexit 97\n')
    docker.chmod(0o755)
    monkeypatch.setenv("PATH", str(executable) + os.pathsep + os.environ["PATH"])
    monkeypatch.setenv("DOCKER_CALL_MARKER", str(called))
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps(_manifest()))
    root = tmp_path / "empty-host"
    result = subprocess.run(
        [
            "bash",
            str(ROOT / "tools" / "samuel-container"),
            operation,
            "--manifest",
            str(manifest),
            "--manifest-sha256",
            "0" * 64,
            "--image",
            IMAGE,
            "--root",
            str(root),
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 1
    assert "SHA-256 mismatch" in result.stderr
    assert not root.exists()
    assert not called.exists()


def _installer_archive(
    tmp_path: Path, *, omit: str = "", stale_doc: bool = False, stale_headline: bool = False
) -> Path:
    import io

    path = tmp_path / "samuel-2.0.0a27.tar.gz"
    with tarfile.open(path, "w:gz") as archive:
        for name in (
            "tools/samuel-container",
            "tools/container_init.py",
            "docker-compose.yml",
            "docker-compose.setup.yml",
            "docs/INSTALL.md",
        ):
            if name == omit:
                continue
            raw = (ROOT / name).read_bytes()
            if name == "docs/INSTALL.md" and stale_doc:
                raw = raw.replace(
                    b"<!-- oci-first-install:start -->",
                    b"<!-- oci-first-install:start -->\ngit checkout v2.0.0a15\n",
                )
            if name == "docs/INSTALL.md" and stale_headline:
                raw = "`v2.0.0a26` ist der jüngste veröffentlichte Alpha-Kandidat.\n".encode() + raw
            member = tarfile.TarInfo("samuel-2.0.0a27/" + name)
            member.size = len(raw)
            archive.addfile(member, io.BytesIO(raw))
    return path


def test_release_gate_checks_actual_shipped_installer_archive(tmp_path: Path):
    verify_oci_install_delivery(_installer_archive(tmp_path))


@pytest.mark.parametrize(
    "omit", ["tools/samuel-container", "tools/container_init.py", "docker-compose.setup.yml"]
)
def test_release_gate_rejects_missing_operator_delivery(tmp_path: Path, omit: str):
    with pytest.raises(ReleaseGateError, match="lacks OCI first-install"):
        verify_oci_install_delivery(_installer_archive(tmp_path, omit=omit))


def test_release_gate_rejects_historical_identity_in_current_installation_commands(tmp_path: Path):
    with pytest.raises(ReleaseGateError, match="hard-code"):
        verify_oci_install_delivery(_installer_archive(tmp_path, stale_doc=True))


def _published_kit(tmp_path: Path) -> tuple[dict, Path]:
    from tools.release_gate import materialize_oci_installer

    paths = materialize_oci_installer(ROOT, tmp_path, "2.0.0a27")
    manifest = _manifest()
    manifest["artifacts"] = [
        {
            "name": p.name,
            "size": p.stat().st_size,
            "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
        }
        for p in paths
    ]
    return manifest, paths[0]


def test_release_bound_installer_checks_archive_and_extracted_files(tmp_path: Path):
    from tools.container_init import verify_delivery

    manifest, archive = _published_kit(tmp_path)
    verify_delivery(manifest, archive, ROOT)
    manifest["artifacts"][0]["sha256"] = "0" * 64
    with pytest.raises(ContainerInitError, match="artifact binding mismatch"):
        verify_delivery(manifest, archive, ROOT)


@pytest.mark.parametrize(
    "name", ["docker-compose.yml", "docker-compose.setup.yml", "tools/samuel-container"]
)
def test_mixed_or_changed_operator_files_are_rejected(tmp_path: Path, name: str):
    import shutil

    from tools.container_init import verify_delivery

    manifest, archive = _published_kit(tmp_path)
    source = tmp_path / "source"
    source.mkdir()
    with tarfile.open(archive, "r:gz") as bundle:
        for member in bundle.getmembers():
            if member.isdir():
                continue
            path = source.joinpath(*Path(member.name).parts[1:])
            path.parent.mkdir(parents=True, exist_ok=True)
            stream = bundle.extractfile(member)
            assert stream is not None
            with path.open("wb") as out:
                shutil.copyfileobj(stream, out)
    (source / name).write_text("changed operator delivery\n")
    with pytest.raises(ContainerInitError, match="binding mismatch|differs from release"):
        verify_delivery(manifest, archive, source)


def test_published_installer_is_deterministic_and_create_only(tmp_path: Path):
    from tools.release_gate import materialize_oci_installer

    _, archive = _published_kit(tmp_path)
    original = archive.read_bytes()
    assert materialize_oci_installer(ROOT, tmp_path, "2.0.0a27")[0].read_bytes() == original
    archive.write_bytes(b"other release asset")
    with pytest.raises(ReleaseGateError, match="existing OCI installer asset differs"):
        materialize_oci_installer(ROOT, tmp_path, "2.0.0a27")


@pytest.mark.parametrize("root_name", ["log_root", "backup_root"])
def test_nonempty_external_logs_and_backups_block_initialization(tmp_path: Path, root_name: str):
    inputs = _inputs(tmp_path)
    for name in ("log_root", "backup_root"):
        inputs[name] = tmp_path / name
        inputs[name].mkdir()
    (inputs[root_name] / "existing").write_text("preserve")
    with pytest.raises(ContainerInitError, match="must be empty"):
        initialize(**inputs)
    assert (inputs[root_name] / "existing").read_text() == "preserve"
    assert not (inputs["config_root"] / ".container-install.json").exists()


def test_partial_io_failure_never_writes_completed_receipt(tmp_path: Path, monkeypatch):
    import tools.container_init as module

    inputs = _inputs(tmp_path)

    def no_space(*args, **kwargs):
        raise OSError("disk full")

    monkeypatch.setattr(module, "_write", no_space)
    with pytest.raises(OSError, match="disk full"):
        initialize(**inputs)
    assert not (inputs["config_root"] / ".container-install.json").exists()
    # Partial config blocks a new bootstrap rather than being overwritten.
    with pytest.raises(ContainerInitError, match="must be empty"):
        initialize(**inputs)


@pytest.mark.parametrize(
    "failure,expected",
    [
        ("missing", "docker missing"),
        ("daemon", "daemon inaccessible"),
        ("old-engine", "Engine >=26"),
        ("old-compose", "Compose >=2.26"),
        ("missing-compose", "Compose plugin missing"),
        ("host-arch", "host platform"),
        ("daemon-arch", "daemon platform"),
        ("pull", "image unavailable"),
        ("login", "existing docker login"),
        ("invalid-manifest", "immutable container.reference"),
        ("verify", "invalid release manifest"),
    ],
)
def test_bootstrap_preflight_and_registry_failures_preserve_empty_host(
    tmp_path: Path, failure: str, expected: str
):
    import shutil

    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    for name in ("dirname", "sha256sum", "realpath", "sed", "mktemp", "cp", "chmod", "rm"):
        executable = shutil.which(name)
        assert executable is not None
        (bin_dir / name).symlink_to(executable)
    (bin_dir / "uname").write_text(
        '#!/bin/bash\nif [[ "$1" == -s ]]; then echo Linux; elif [[ "$FAILURE" == host-arch ]]; then echo aarch64; else echo x86_64; fi\n'
    )
    (bin_dir / "uname").chmod(0o755)
    if failure != "missing":
        (bin_dir / "docker").write_text("""#!/bin/bash
case "$1/$2" in
 version/--format) [[ "$FAILURE" != daemon ]] || exit 1; if [[ "$FAILURE" == old-engine ]]; then echo 25.0.0; else echo 26.1.5; fi ;;
 info/--format) if [[ "$FAILURE" == daemon-arch ]]; then echo linux/aarch64; else echo linux/x86_64; fi ;;
 compose/version) [[ "$FAILURE" != missing-compose ]] || exit 1; if [[ "$FAILURE" == old-compose ]]; then echo 2.20.0; else echo 2.26.1; fi ;;
 pull/--platform) if [[ "$FAILURE" == pull || "$FAILURE" == login ]]; then echo 'private-diagnostic-SCM_TOKEN=should-never-leak' >&2; exit 1; fi ;;
 image/inspect) echo '[]' ;;
 run/--rm) echo 'invalid release manifest' >&2; exit 1 ;;
 *) exit 99 ;;
esac
""")
        (bin_dir / "docker").chmod(0o755)
    manifest = tmp_path / "release-manifest.json"
    manifest.write_text(json.dumps({} if failure == "invalid-manifest" else _manifest()))
    root = tmp_path / "new-host"
    result = subprocess.run(
        [
            "/bin/bash",
            str(ROOT / "tools/samuel-container"),
            "init",
            "--manifest",
            str(manifest),
            "--manifest-sha256",
            hashlib.sha256(manifest.read_bytes()).hexdigest(),
            "--root",
            str(root),
        ],
        env={"PATH": str(bin_dir), "FAILURE": failure},
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0
    assert expected in result.stderr
    assert "should-never-leak" not in result.stdout + result.stderr
    assert not root.exists()


@pytest.mark.parametrize("failure", ["cli-setup", "start", "readiness", "identity"])
def test_runtime_failure_does_not_claim_completed_installation(tmp_path: Path, failure: str):
    import shutil
    import sys

    probe_config = tmp_path / "probe-config"
    probe_config.mkdir()
    (probe_config / "auth.json").write_text('{"access_mode":"legacy_api_key"}')
    probe_fixture = tmp_path / "api-fixture.py"
    probe_fixture.write_text("""import io,json,os,sys,urllib.request
for index,arg in enumerate(sys.argv):
 if arg=='-e':
  key,value=sys.argv[index+1].split('=',1);os.environ[key]=value
os.environ['SAMUEL_API_KEY']='synthetic-fixture-key'
os.environ['SAMUEL_BUILD_REVISION']='d'*40
os.environ.setdefault('SAMUEL_INSTALL_EXPECTED_VERSION','2.0.0a27')
def response(request,timeout):
 path=request.full_url
 if path.endswith('/setup/status'):value={'configuration':{'mode':'setup'}}
 elif path.endswith('/dashboard/status'):value={'build':{'product_version':'2.0.0a27','revision':'d'*40}}
 else:value={'healthy':True}
 return io.BytesIO(json.dumps(value).encode())
urllib.request.urlopen=response
exec(sys.argv[-1])
""")
    _, archive = _published_kit(tmp_path)
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps(_manifest()))
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    for name in (
        "dirname",
        "sha256sum",
        "realpath",
        "sed",
        "mktemp",
        "cp",
        "chmod",
        "rm",
        "cmp",
        "mkdir",
    ):
        executable = shutil.which(name)
        assert executable is not None
        (bin_dir / name).symlink_to(executable)
    (bin_dir / "sleep").write_text("#!/bin/bash\nexit 0\n")
    (bin_dir / "uname").write_text(
        '#!/bin/bash\nif [[ "$1" == -s ]]; then echo Linux; else echo x86_64; fi\n'
    )
    (bin_dir / "docker").write_text("""#!/bin/bash
case "$1/$2" in
 version/--format) echo 26.1.5 ;;
 info/--format) echo linux/amd64 ;;
 compose/version) echo 2.26.1 ;;
 pull/--platform) exit 0 ;;
 image/inspect) if [[ "$3" == --format ]]; then if [[ "$4" == *version* ]]; then echo 2.0.0a27; else echo bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb; fi; else echo '[]'; fi ;;
 inspect/--format) echo "$TEST_IMAGE" ;;
 run/--rm)
  if [[ " $* " == *" -i "* ]]; then while IFS= read -r ignored; do :; done; fi
  if [[ " $* " == *" init "* ]]; then
    previous=""
    for arg in "$@"; do
      if [[ "$previous" == --config-root ]]; then printf '{}' > "$arg/.container-install.json"; echo "SAMUEL_DASHBOARD_BIND=127.0.0.1" > "$arg/compose.env"; fi
      previous="$arg"
    done
  fi
  echo initialized ;;
 compose/--env-file)
  if [[ " $* " == *" maintenance "* ]]; then
    echo SAMUEL_MAINTENANCE_READY
    read -r marker
    [[ "$marker" == COMMIT ]] || exit 1
    echo SAMUEL_MAINTENANCE_COMMITTED
    exit 0
  fi
  for arg in "$@"; do
    if [[ "$arg" == run && "$FAILURE" == cli-setup ]]; then exit 1; fi
    if [[ "$arg" == up && "$FAILURE" == start ]]; then exit 1; fi
    if [[ "$arg" == exec ]]; then
      if [[ "$FAILURE" == identity ]]; then exec "$TEST_INTERPRETER" "$TEST_PROBE_SCRIPT" "$@"; fi
      exit 1
    fi
    if [[ "$arg" == ps ]]; then echo synthetic-container; fi
  done ;;
 *) exit 99 ;;
esac
""")
    for name in ("sleep", "uname", "docker"):
        (bin_dir / name).chmod(0o755)
    env = {
        "PATH": str(bin_dir),
        "FAILURE": failure,
        "TEST_INTERPRETER": sys.executable,
        "TEST_PROBE_SCRIPT": str(probe_fixture),
        "TEST_IMAGE": IMAGE,
        "SAMUEL_RUNTIME_CONFIG_DIR": str(probe_config),
    }
    # env must inherit this controlled PATH rather than the real host Docker.
    actual_env = shutil.which("env")
    assert actual_env is not None
    (bin_dir / "env").symlink_to(actual_env)
    result = subprocess.run(
        [
            "/bin/bash",
            str(ROOT / "tools/samuel-container"),
            "install",
            "--manifest",
            str(manifest),
            "--manifest-sha256",
            hashlib.sha256(manifest.read_bytes()).hexdigest(),
            "--installer-archive",
            str(archive),
            "--root",
            str(tmp_path / "host"),
        ],
        env=env,
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert result.returncode != 0
    assert "runtime ready" not in result.stdout and "Open:" not in result.stdout
    assert "failed" in result.stderr


def test_image_runtime_architecture_is_validated_before_ownership(monkeypatch):
    import tools.container_init as module

    monkeypatch.setattr(module.importlib.metadata, "version", lambda _: "2.0.0a27")
    monkeypatch.setenv("SAMUEL_BUILD_REVISION", "b" * 40)
    monkeypatch.setattr(module.platform, "system", lambda: "Linux")
    monkeypatch.setattr(module.platform, "machine", lambda: "aarch64")
    with pytest.raises(ContainerInitError, match="platform mismatch"):
        module.verify_runtime(_manifest())


@pytest.mark.parametrize(
    "relative", ["compose.env", "compose/docker-compose.yml", "compose/docker-compose.setup.yml"]
)
def test_changed_installed_compose_control_blocks_before_runtime_start(
    tmp_path: Path, relative: str
):
    inputs = _inputs(tmp_path)
    initialize(**inputs)
    operator = inputs["config_root"] / "config/agent.json"
    before = operator.read_bytes()
    control = inputs["config_root"] / relative
    control.write_text("SAMUEL_IMAGE=foreign-runtime\n")
    with pytest.raises(ContainerInitError, match="differs from release binding"):
        initialize(**inputs)
    assert operator.read_bytes() == before


def test_compose_internal_bind_cannot_be_shadowed_by_wizard_environment(monkeypatch):
    from samuel.cli import _resolve_dashboard_bind

    monkeypatch.setenv("DASHBOARD_HOST", "127.0.0.1")
    monkeypatch.setenv("DASHBOARD_PORT", "9090")

    for filename in ("docker-compose.yml", "docker-compose.setup.yml"):
        line = next(
            line
            for line in (ROOT / filename).read_text().splitlines()
            if line.strip().startswith("command:")
        )
        command = json.loads(line.split(":", 1)[1].strip())
        assert _resolve_dashboard_bind(
            command[command.index("--host") + 1], int(command[command.index("--port") + 1])
        ) == ("0.0.0.0", 7777)


@pytest.mark.parametrize("mode", ["setup", "production"])
@pytest.mark.parametrize("local_ready", [True, False])
@pytest.mark.parametrize("healthy", [True, False])
def test_readiness_distinguishes_empty_setup_from_production(
    tmp_path, monkeypatch, mode, local_ready, healthy
):
    import io
    import urllib.request

    source = (ROOT / "tools/samuel-container").read_text()
    probe = source.split("probe='", 1)[1].split("'\n# Compare", 1)[0]
    (tmp_path / "auth.json").write_text('{"access_mode":"legacy_api_key"}')
    monkeypatch.setenv("SAMUEL_RUNTIME_CONFIG_DIR", str(tmp_path))
    monkeypatch.setenv("SAMUEL_API_KEY", "test-key")
    monkeypatch.setenv("SAMUEL_INSTALL_EXPECTED_MODE", mode)
    monkeypatch.setenv("SAMUEL_INSTALL_EXPECTED_VERSION", "2.0.0a27")
    monkeypatch.setenv("SAMUEL_INSTALL_EXPECTED_REVISION", "b" * 40)

    def response(request, timeout):
        if request.full_url.endswith("/setup/status"):
            value = {"configuration": {"mode": mode}}
        elif request.full_url.endswith("/dashboard/status"):
            value = {"build": {"product_version": "2.0.0a27", "revision": "b" * 40}}
        else:
            value = {
                "healthy": healthy,
                "checks": {key: True for key in ("python", "git", "config", "state", "authority")},
            }
            value["checks"]["authority"] = local_ready
        return io.BytesIO(json.dumps(value).encode())

    monkeypatch.setattr(urllib.request, "urlopen", response)
    expected_ready = local_ready if mode == "setup" else healthy
    if expected_ready:
        exec(probe, {})
    else:
        with pytest.raises(AssertionError):
            exec(probe, {})


def test_release_gate_rejects_stale_current_release_claim_outside_oci_commands(tmp_path):
    with pytest.raises(ReleaseGateError, match="current release claim"):
        verify_oci_install_delivery(_installer_archive(tmp_path, stale_headline=True))


@pytest.mark.parametrize("case", ["register", "running", "symlink", "doctor"])
def test_project_operator_path_uses_registered_overlay_only(tmp_path: Path, case: str):
    import shutil

    _, archive = _published_kit(tmp_path)
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps(_manifest()))
    host = tmp_path / "host"
    config = host / "etc/samuel"
    (config / "config").mkdir(parents=True)
    (config / ".container-install.json").write_text("{}")
    for relative in (
        "var/lib/samuel",
        "var/log/samuel",
        "srv/samuel/workspaces",
        "srv/samuel/backups",
    ):
        (host / relative).mkdir(parents=True)
    source = tmp_path / "source"
    source.mkdir()
    if case == "symlink":
        link = tmp_path / "link"
        link.symlink_to(source, target_is_directory=True)
        source = link
    if case == "doctor":
        (config / "config/project-binding.json").write_text("{}")
    log = tmp_path / "docker.log"
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    # Routing fixture: host permission enforcement is tested separately.
    stat = bin_dir / "stat"
    stat.write_text("#!/bin/sh\necho '0 0 755 1 1'\n")
    stat.chmod(0o755)
    docker = bin_dir / "docker"
    docker.write_text("""#!/bin/bash
printf '%s\\n' "$*" >> "$TEST_LOG"
case "$1/$2" in
 version/--format) echo 26.1.5 ;;
 info/--format) echo linux/amd64 ;;
 compose/version) echo 2.26.1 ;;
 pull/--platform) exit 0 ;;
 image/inspect) echo '[]' ;;
 run/--rm) if [[ " $* " == *" -i "* ]]; then while IFS= read -r ignored; do :; done; fi ;;
 compose/--env-file)
  if [[ " $* " == *" maintenance "* ]]; then
    echo SAMUEL_MAINTENANCE_READY
    read -r marker
    [[ "$marker" == COMMIT ]] || exit 1
    echo SAMUEL_MAINTENANCE_COMMITTED
  elif [[ " $* " == *" ps "* && "$TEST_CASE" == running ]]; then echo running-container; fi ;;
 *) exit 99 ;;
esac
""")
    docker.chmod(0o755)
    path = str(bin_dir) + os.pathsep + os.environ["PATH"]
    args = [
        "/bin/bash",
        str(ROOT / "tools/samuel-container"),
        "doctor" if case == "doctor" else "project",
        "--manifest",
        str(manifest),
        "--manifest-sha256",
        hashlib.sha256(manifest.read_bytes()).hexdigest(),
        "--installer-archive",
        str(archive),
        "--root",
        str(host),
    ]
    if case != "doctor":
        args += [
            "--project-source",
            str(source),
            "--project-target",
            "/projects/target",
            "--project-repository",
            "https://git.example/o/r",
            "--project-revision",
            "c" * 40,
        ]
    result = subprocess.run(
        args,
        env={**os.environ, "PATH": path, "TEST_LOG": str(log), "TEST_CASE": case},
        text=True,
        capture_output=True,
        timeout=10,
    )
    calls = log.read_text()
    if case in {"running", "symlink"}:
        assert result.returncode != 0
        assert "register-project" not in calls
    else:
        assert result.returncode == 0, result.stderr
        preflight = next(line for line in calls.splitlines() if " verify-installed " in line)
        assert all(
            f"dst=/prepare/{name},readonly" in preflight
            for name in ("config-root", "data", "workspaces", "logs", "backups")
        )
        if case == "register":
            assert f"type=bind,src={source},dst=/prepare/project" in calls
            assert "register-project" in calls
            assert "Registration completed" in result.stdout
            assert " up " not in calls
        else:
            assert f"-f {config}/compose/docker-compose.project.yml" in calls
            assert "run --rm --no-deps samuel doctor" in calls
    assert shutil.which("docker", path=path) == str(docker)


@pytest.mark.parametrize(
    "case",
    [
        "valid",
        "missing",
        "replaced",
        "symlink",
        "owner",
        "writable",
        "parent_owner",
        "parent_writable",
    ],
)
def test_host_binding_prevents_recreate_effect_on_invalid_source(tmp_path, case):
    script = (ROOT / "tools/samuel-container").read_text()
    # Execute the shipped host check; deterministic stat simulates host owners
    # without requiring privilege in CI. Symlinks/missing paths use real paths.
    function = script[script.index("check_project_host() {") : script.index('\n[[ "${1:-}"')]
    source = tmp_path / "source"
    source.mkdir()
    if case == "missing":
        source.rmdir()
    elif case == "symlink":
        real = tmp_path / "real"
        source.rename(real)
        source.symlink_to(real)
    stat = tmp_path / "stat"
    stat.write_text("""#!/bin/bash
path="${@: -1}"
if [[ "$path" == "$TEST_SOURCE" ]]; then
 case "$TEST_CASE" in
  replaced) echo '999 999 700 1 43' ;;
  owner) echo '1000 999 700 1 42' ;;
  writable) echo '999 999 770 1 42' ;;
  *) echo '999 999 700 1 42' ;;
 esac
else
 case "$TEST_CASE" in
  parent_owner) echo '999 999 755 1 1' ;;
  parent_writable) echo '0 0 775 1 1' ;;
  *) echo '0 0 755 1 1' ;;
 esac
fi
""")
    stat.chmod(0o755)
    effect = tmp_path / "container-created"
    completed = subprocess.run(
        [
            "/bin/bash",
            "-c",
            "set -e\nfail() { exit 23; }\n"
            + function
            + '\ncheck_project_host "$1" 1 42 999 999\ntouch "$2"',
            "probe",
            str(source),
            str(effect),
        ],
        env={
            **os.environ,
            "PATH": str(tmp_path) + os.pathsep + os.environ["PATH"],
            "TEST_SOURCE": str(source),
            "TEST_CASE": case,
        },
        capture_output=True,
        text=True,
    )
    assert (completed.returncode == 0) is (case == "valid")
    assert effect.exists() is (case == "valid")


def test_existing_only_verification_preserves_all_files_and_never_uses_defaults(
    tmp_path, monkeypatch
):
    import shutil

    inputs = _inputs(tmp_path)
    initialize(**inputs)
    config = inputs["config_root"]
    (config / ".env").write_text("SAMUEL_API_KEY=fixture-operator-value\n")
    (inputs["data_root"] / "authority-evidence.json").write_text('{"preserved":true}\n')
    before = {
        p: (p.read_bytes(), p.stat().st_mode, p.stat().st_mtime_ns)
        for name in ("config_root", "data_root", "work_root")
        for p in inputs[name].rglob("*")
        if p.is_file()
    }

    def no_copy(*args, **kwargs):
        pytest.fail("existing-only verification must not copy defaults")

    monkeypatch.setattr(shutil, "copytree", no_copy)
    inputs["defaults"] = tmp_path / "absent-defaults"
    assert initialize(**inputs, existing_only=True) == "already_initialized"
    assert all(
        (p.read_bytes(), p.stat().st_mode, p.stat().st_mtime_ns) == data
        for p, data in before.items()
    )


@pytest.mark.parametrize("populated", [False, True])
def test_existing_only_never_initializes_when_receipt_is_missing(tmp_path, populated):
    inputs = _inputs(tmp_path)
    if populated:
        (inputs["data_root"] / "state.sqlite3").write_bytes(b"must-be-preserved")
    before = {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}
    with pytest.raises(ContainerInitError, match="existing installation receipt required"):
        initialize(**inputs, existing_only=True)
    assert {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()} == before
    assert not (inputs["config_root"] / ".container-install.json").exists()
    assert not (inputs["config_root"] / ".env").exists()


@pytest.mark.parametrize(
    "failure", ["receipt", "compose", "environment", "secret-permissions", "symlink"]
)
def test_existing_only_preserves_existing_integrity_checks(tmp_path, failure):
    inputs = _inputs(tmp_path)
    initialize(**inputs)
    config = inputs["config_root"]
    if failure == "receipt":
        inputs["manifest_sha256"] = "d" * 64
    elif failure == "compose":
        (config / "compose/docker-compose.yml").write_text("altered")
    elif failure == "environment":
        (config / "compose.env").write_text("SAMUEL_IMAGE=altered\n")
    elif failure == "secret-permissions":
        (config / ".env").chmod(0o644)
    else:
        original = config / ".container-install.json"
        original.rename(config / "saved-receipt")
        original.symlink_to(config / "saved-receipt")
    before = {p: p.read_bytes() for p in config.rglob("*") if p.is_file()}
    with pytest.raises(ContainerInitError):
        initialize(**inputs, existing_only=True)
    assert {p: p.read_bytes() for p in config.rglob("*") if p.is_file()} == before


def test_fresh_install_issues_root_proof_bound_to_exact_receipt_bytes(tmp_path, monkeypatch):
    import tools.container_init as module

    inputs = _inputs(tmp_path)
    config = inputs["config_root"]
    proof_path = config / ".installation-completion.json"
    original_write = module._write
    original_fchown = os.fchown
    root_ownership = []

    def fchown(fd, uid, gid):
        if (uid, gid) == (0, 0):
            root_ownership.append(os.fstat(fd).st_ino)
            if os.geteuid() != 0:
                return  # Model the privileged issuer in unprivileged CI, without skipping.
        original_fchown(fd, uid, gid)

    def write(path, content, **kwargs):
        if path.name == ".container-install.json":
            assert not proof_path.exists()
            content += "\n "  # A semantically identical receipt with different actual bytes.
        if path == proof_path:
            assert (config / "compose.env").is_file()
            assert (config / ".env").is_file()
            assert (config / ".container-install.json").is_file()
            assert kwargs == {"owner": (0, 0), "mode": 0o444}
        return original_write(path, content, **kwargs)

    monkeypatch.setattr(os, "fchown", fchown)
    monkeypatch.setattr(module, "_write", write)
    assert initialize(**inputs, prepare_installation_completion=True) == "initialized"
    proof = json.loads(proof_path.read_bytes())
    receipt_bytes = (config / ".container-install.json").read_bytes()
    assert proof == {
        "schema_version": 1,
        "purpose": "initial-production",
        "binding": hashlib.sha256(receipt_bytes).hexdigest(),
        "nonce": proof["nonce"],
    }
    assert len(bytes.fromhex(proof["nonce"])) == 32
    assert (
        proof["binding"]
        != hashlib.sha256(
            (json.dumps(json.loads(receipt_bytes), indent=2) + "\n").encode()
        ).hexdigest()
    )
    assert proof_path.is_file() and not proof_path.is_symlink()
    assert proof_path.stat().st_mode & 0o777 == 0o444
    assert config.stat().st_mode & 0o007 == 0
    assert proof_path.stat().st_ino in root_ownership
    if os.geteuid() == 0:
        assert (proof_path.stat().st_uid, proof_path.stat().st_gid) == (0, 0)
    before = {
        p: (p.read_bytes(), p.stat().st_mode, p.stat().st_mtime_ns)
        for p in config.rglob("*")
        if p.is_file()
    }
    for existing_only in (False, True):
        assert (
            initialize(**inputs, existing_only=existing_only, prepare_installation_completion=True)
            == "already_initialized"
        )
        assert all(
            (p.read_bytes(), p.stat().st_mode, p.stat().st_mtime_ns) == saved
            for p, saved in before.items()
        )
    proof_path.unlink()
    assert initialize(**inputs, prepare_installation_completion=True) == "already_initialized"
    assert not proof_path.exists()  # A missing proof cannot be reissued on a retry.


@pytest.mark.parametrize("existing_only", [False, True])
def test_existing_install_never_acquires_proof(tmp_path, existing_only):
    inputs = _inputs(tmp_path)
    initialize(**inputs)
    assert (
        initialize(**inputs, existing_only=existing_only, prepare_installation_completion=True)
        == "already_initialized"
    )
    assert not (inputs["config_root"] / ".installation-completion.json").exists()


@pytest.mark.parametrize(
    "blocker", ["existing_only", "config_root", "data_root", "work_root", "symlink"]
)
def test_proof_issuance_requires_verified_empty_initialization(tmp_path, blocker):
    inputs = _inputs(tmp_path)
    proof_path = inputs["config_root"] / ".installation-completion.json"
    if blocker in {"config_root", "data_root", "work_root"}:
        (inputs[blocker] / "retained").write_text("operator data")
    elif blocker == "symlink":
        proof_path.symlink_to(tmp_path / "absent")
    before = {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}
    with pytest.raises(ContainerInitError):
        initialize(
            **inputs,
            existing_only=blocker == "existing_only",
            prepare_installation_completion=True,
        )
    assert not proof_path.exists()
    assert not (inputs["config_root"] / ".container-install.json").exists()
    assert {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()} == before


def test_failed_receipt_write_never_issues_proof(tmp_path, monkeypatch):
    import tools.container_init as module

    inputs = _inputs(tmp_path)
    original = module._write

    def write(path, content, **kwargs):
        if path.name == ".container-install.json":
            raise OSError("receipt publication failed")
        return original(path, content, **kwargs)

    monkeypatch.setattr(module, "_write", write)
    with pytest.raises(OSError, match="receipt publication"):
        initialize(**inputs, prepare_installation_completion=True)
    assert not (inputs["config_root"] / ".installation-completion.json").exists()


@pytest.mark.parametrize(
    "command",
    [
        "verify",
        "verify-installed",
        "verify-update-source",
        "prepare-smoke",
        "prepare-toolchain",
        "register-project",
        "prepare-bootstrap",
        "installed-operator",
        "installation-inputs",
        "prepare-update",
        "recover-update",
        "update-step",
        "update-context",
        "project-request",
    ],
)
def test_issuer_cli_flag_is_rejected_outside_init(command, monkeypatch, capsys):
    import tools.container_init as module

    monkeypatch.setattr(
        "sys.argv", ["container_init", command, "--prepare-installation-completion"]
    )
    with pytest.raises(SystemExit) as exc:
        module.main()
    assert exc.value.code == 2
    assert "only valid with init" in capsys.readouterr().err


@pytest.mark.parametrize("prepare", [False, True])
def test_init_cli_passes_explicit_issuer_flag(tmp_path, monkeypatch, prepare):
    import tools.container_init as module

    inputs = _inputs(tmp_path)
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps(_manifest()))
    argv = [
        "container_init",
        "init",
        "--manifest",
        str(manifest),
        "--manifest-sha256",
        hashlib.sha256(manifest.read_bytes()).hexdigest(),
        "--image",
        IMAGE,
    ]
    if prepare:
        argv.append("--prepare-installation-completion")
    received = []

    def initialize_stub(**kwargs):
        received.append(kwargs["prepare_installation_completion"])
        return "initialized"

    monkeypatch.setattr("sys.argv", argv)
    monkeypatch.setattr(module, "verify_runtime", lambda manifest: inputs["owner"])
    monkeypatch.setattr(module, "initialize", initialize_stub)
    monkeypatch.setattr("samuel.project_binding.verify_project_registration", lambda path: None)
    assert module.main() == 0
    assert received == [prepare]


@pytest.mark.parametrize("proxy", ["", "https://dashboard.example.org:8443"])
def test_dashboard_publication_survives_restart_without_overrides(tmp_path: Path, proxy: str):
    inputs = _inputs(tmp_path)
    (inputs["defaults"] / "auth.json").write_bytes((ROOT / "config/auth.json").read_bytes())
    (inputs["defaults"] / "llm/defaults.json").write_bytes(
        (ROOT / "config/llm/defaults.json").read_bytes()
    )
    inputs["port"] = 18999
    config = inputs["config_root"]
    assert (
        initialize(
            **inputs, first_local_account=True, dashboard_bind="192.0.2.9", dashboard_proxy=proxy
        )
        == "initialized"
    )
    original = (config / ".container-install.json").read_bytes()
    assert json.loads(original)["dashboard_bind"] == "192.0.2.9"
    assert "SAMUEL_DASHBOARD_BIND=192.0.2.9\n" in (config / "compose.env").read_text()
    assert json.loads((config / "config/auth.json").read_text())["secure_cookies"] is bool(proxy)
    assert initialize(**inputs, existing_only=True) == "already_initialized"
    assert original == (config / ".container-install.json").read_bytes()
    with pytest.raises(ContainerInitError):
        initialize(**inputs, existing_only=True, dashboard_bind="192.0.2.10")
    (config / "compose.env").write_text("SAMUEL_DASHBOARD_BIND=0.0.0.0\n")
    with pytest.raises(ContainerInitError, match="Compose environment"):
        initialize(**inputs, existing_only=True)


def test_dashboard_addresses_exclude_unusable_and_docker_devices():
    from tools.container_init import dashboard_addresses

    def nic(name, address, flags=("UP",)):
        return {
            "flags": flags,
            "ifname": name,
            "addr_info": [{}, {"scope": "global", "local": address}],
        }

    assert dashboard_addresses(
        [
            nic("lo", "127.0.0.1"),
            nic("offline", "192.0.2.7", ()),
            nic("vpn", "fd00::7"),
            nic("eth0", "192.0.2.12"),
            nic("br-a123456789ab", "172.20.0.1"),
            nic("custom0", "172.21.0.1"),
            nic("docker0", "172.17.0.1"),
            nic("veth8", "192.0.2.11"),
            nic("wan", "169.254.1.1"),
        ],
        {"custom0"},
    ) == ["192.0.2.12 eth0", "[fd00::7] vpn"]


@pytest.mark.parametrize(
    "bind,proxy",
    [
        ("", ""),
        ("0.0.0.0", ""),
        ("::", ""),
        ("[::]", ""),
        ("[::ffff:127.0.0.1]", ""),
        ("localhost", ""),
        ("127.0.0.2", ""),
        ("192.0.2.1\nEVIL=1", ""),
        ("127.0.0.1", "http://host"),
        ("127.0.0.1", "https://name:password@host"),
        ("127.0.0.1", "https://host/path"),
        ("127.0.0.1", "https://host?key=value"),
        ("127.0.0.1", "https://host:0"),
        ("127.0.0.1", "https://host\nA=B"),
    ],
)
def test_bad_publication_never_initializes_paths(tmp_path: Path, bind, proxy):
    inputs = _inputs(tmp_path)
    with pytest.raises(ContainerInitError):
        initialize(**inputs, first_local_account=True, dashboard_bind=bind, dashboard_proxy=proxy)
    assert not list(inputs["config_root"].iterdir())
