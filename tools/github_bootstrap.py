#!/usr/bin/env python3
"""Build the GitHub first-install entry from an approved release and its public TUF root."""

from __future__ import annotations

import argparse
import base64
import gzip
import hashlib
import io
import json
import re
import subprocess
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.container_init import read_manifest  # noqa: E402

RELEASES = "https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/download"
IMAGE = "ghcr.io/alexander-benesch/samuel"
HELPERS = ("tools/samuel-container", "tools/container_init.py")


def verify_snapshot_identity(root: Path, commit: str) -> None:
    """Bind the installer to the canonical GitHub account and parentless snapshot."""
    identity = "Alexander-Benesch <161381656+Alexander-Benesch@users.noreply.github.com>"
    actual = subprocess.check_output(
        ["git", "--no-replace-objects", "show", "-s", "--format=%H%n%an <%ae>%n%cn <%ce>", "HEAD"],
        cwd=root,
        text=True,
    ).splitlines()
    headers = (
        subprocess.check_output(
            ["git", "--no-replace-objects", "cat-file", "commit", "HEAD"], cwd=root
        )
        .split(b"\n\n", 1)[0]
        .splitlines()
    )
    if actual != [commit, identity, identity] or any(h.startswith(b"parent ") for h in headers):
        raise ValueError("unexpected GitHub release snapshot, author or committer")


def build_entry(manifest_path: Path, root_path: Path) -> bytes:
    # Only the publisher provides these inputs. The user gets one versioned HTTPS asset.
    manifest_data = manifest_path.read_bytes()
    document = json.loads(manifest_data)
    image = document["container"]["reference"]
    if not re.fullmatch(re.escape(IMAGE) + r"@sha256:[0-9a-f]{64}", image):
        raise ValueError("expected the official digest-bound public container image")
    manifest = read_manifest(manifest_path, hashlib.sha256(manifest_data).hexdigest(), image)
    verify_snapshot_identity(ROOT, manifest["commit"])
    version = manifest["version"]
    base_url = f"{RELEASES}/v{version}/"
    root = root_path.read_bytes()
    from tuf.api.metadata import Metadata, Root

    metadata = Metadata.from_bytes(root)
    if not isinstance(metadata.signed, Root) or metadata.signed.is_expired():
        raise ValueError("expected current public TUF root metadata")
    metadata.verify_delegate("root", metadata)
    profile = {
        "schema_version": 1,
        "bootstrap_image": image,
        "trust_root_sha256": hashlib.sha256(root).hexdigest(),
        "metadata_url": base_url,
        "targets_url": base_url,
        "manifest_target": "release-manifest.json",
    }
    members = {"trusted-root.json": root, "bootstrap-profile.json": json.dumps(profile).encode()}
    archive_name = f"samuel-oci-{version}.tar.gz"
    matches = [item for item in manifest["artifacts"] if item["name"] == archive_name]
    archive = (manifest_path.parent / archive_name).read_bytes()
    if len(matches) != 1 or matches[0] != {
        "name": archive_name,
        "size": len(archive),
        "sha256": hashlib.sha256(archive).hexdigest(),
    }:
        raise ValueError("installer archive differs from the release manifest")
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:gz") as kit:
        for name in HELPERS:
            selected = [item for item in kit if item.name == f"samuel-oci/{name}"]
            if len(selected) != 1 or not selected[0].isreg():
                raise ValueError(f"invalid installer archive member: {name}")
            source = kit.extractfile(selected[0])
            assert source is not None
            members[name] = source.read()

    payload = io.BytesIO()
    with tarfile.open(fileobj=payload, mode="w") as bundle:
        for name, value in members.items():
            member = tarfile.TarInfo(name)
            member.size = len(value)
            member.mode = 0o644
            bundle.addfile(member, io.BytesIO(value))
    compressed = gzip.compress(payload.getvalue(), mtime=0)
    digest = hashlib.sha256(compressed).hexdigest()
    encoded = base64.encodebytes(compressed).decode("ascii")
    # The permanent, root-owned directory is also used by the printed production-start command.
    # Reserve it only after the complete embedded payload has been verified.
    return f"""#!/usr/bin/env bash
set -euo pipefail
umask 077
if [[ $# == 1 && $1 == --help ]]; then
    echo 'sudo bash samuel-install.sh [--port HOSTPORT]  (Standard: 7777)'
    exit 0
fi
[[ $EUID == 0 && -t 0 && -t 2 ]] || {{ echo 'Den Installer mit sudo bash in einem interaktiven Terminal starten.' >&2; exit 1; }}
# The entry and its interactive child share the foreground process group.
trap '' TSTP
install_log=$(mktemp /var/log/samuel-install.XXXXXXXX.log) || {{ echo 'Installationslog konnte nicht angelegt werden. Freien Platz und Schreibzugriff unter /var/log prüfen.' >&2; exit 1; }}
exec 9>>"$install_log"
export SAMUEL_INSTALL_LOG="$install_log" SAMUEL_INSTALL_PROGRESS=1 COMPOSE_ANSI=never COMPOSE_PROGRESS=quiet
cat <<'SAMUEL_LOGO'

   ####    ###    #   #   #   #   #####   #
  #       #   #   ## ##   #   #   #       #
   ###    #####   # # #   #   #   ####    #
      #   #   #   #   #   #   #   #       #
  ####  . #   # . #   # .  ###  . ##### . ##### .

SAMUEL_LOGO
log_title="Hinweis zum Installationsprotokoll"
log_command="sudo less $install_log"
log_width=52
if (( ${{#log_command}} > log_width )); then log_width=${{#log_command}}; fi
# Size the spaces before substituting the multibyte border, even in LC_ALL=C.
printf -v top '%*s' "$((log_width - ${{#log_title}} - 1))" ''
printf -v bottom '%*s' "$((log_width + 2))" ''
printf '┌─ %s %s┐\\n' "$log_title" "${{top// /─}}"
printf '│ %-*s │\\n' "$log_width" "Auf dem Dockerhost lesen mit:" "$log_width" "$log_command"
printf '└%s┘\\n\\n' "${{bottom// /─}}"
stage=
bootstrap_step=Aufruf
finish() {{
    local rc=$?
    trap - EXIT
    set +e
    if [[ -n "$stage" ]]; then rm -rf -- "$stage" 2>&9 || printf 'Temporäres Verzeichnis konnte nicht entfernt werden.\\n' >&9; fi
    if (( rc != 0 )); then
        printf '%s ERROR schritt=%s exit=%s\\n' "$(date -u +%FT%TZ)" "$bootstrap_step" "$rc" >&9
        printf '\\nFEHLER · Installation beendet (Exit %s).\\nProtokoll lesen: sudo less %s\\n' "$rc" "$install_log" >&2
    else
        printf '%s OK Hintergrundprozess bereit\\n' "$(date -u +%FT%TZ)" >&9
        printf '\\nOK · Der Betriebsstart läuft im Hintergrund.\\nDu kannst dieses Terminal schließen.\\nProtokoll lesen: sudo less %s\\n' "$install_log"
    fi
    exit "$rc"
}}
trap finish EXIT
trap 'printf "Unterbrochen. Zur Wiederaufnahme denselben Installer starten.\\n" >&9; exit 130' INT
trap 'printf "Beendet durch SIGTERM.\\n" >&9; exit 143' TERM
printf '%s INFO bootstrap\\n' "$(date -u +%FT%TZ)" >&9
if [[ $# != 0 ]] && ! [[ $# == 2 && $1 == --port && $2 =~ ^[0-9]{{1,5}}$ ]]; then
    echo 'Aufruf: sudo bash samuel-install.sh [--port HOSTPORT]' >&9; exit 2
fi
bootstrap_step=Arbeitsverzeichnis
stage=$(mktemp -d /opt/.samuel-bootstrap.XXXXXXXX 2>&9)
bootstrap_step=Bootstrap-Prüfung
base64 --decode >"$stage/payload" 2>&9 <<'SAMUEL_PAYLOAD'
{encoded}SAMUEL_PAYLOAD
printf '%s  %s\\n' '{digest}' "$stage/payload" | sha256sum --check --status || {{ echo 'Die Prüfsumme des eingebetteten Installers stimmt nicht.' >&9; exit 1; }}
bootstrap_step=Installer-entpacken
mkdir "$stage/kit" 2>&9
tar -xzf "$stage/payload" -C "$stage/kit" --no-same-owner 2>&9
kit=/opt/samuel-bootstrap-v{version}-{digest[:16]}
if ! mv -T -- "$stage/kit" "$kit" 2>/dev/null; then
    [[ -d "$kit" && ! -L "$kit" && $(stat -c '%u:%a' "$kit") == 0:700 ]] || {{ echo 'Vorhandenes Installer-Verzeichnis oder dessen Berechtigungen prüfen.' >&9; exit 1; }}
    diff --no-dereference -qr -- "$stage/kit" "$kit" >&9 2>&1 || {{ echo 'Vorhandene Installer-Dateien weichen vom Release ab.' >&9; exit 1; }}
fi
bootstrap_step=Docker-Installation
bash "$kit/tools/samuel-container" install "$@"
""".encode()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("public_root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    entry = build_entry(args.manifest, args.public_root)
    with args.output.open("xb") as dest:
        dest.write(entry)


if __name__ == "__main__":
    main()
