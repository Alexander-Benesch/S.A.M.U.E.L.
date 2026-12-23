"""Installer-issued evidence for one initial setup-to-production transition.

Only the root installer publishes this document, after verifying an actual
fresh installation. Generating JSON is not authorization: consumers must load
its protected, read-only-mounted file and bind it to the configuration journal.
"""

from __future__ import annotations

import json
import os
import re
import secrets
import stat
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

_MAX_PROOF_BYTES = 4096


def _hex_digest(value: object) -> bool:
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


@dataclass(frozen=True)
class InstallationCompletionProof:
    binding: str
    nonce: str
    _source: Path | None = field(default=None, init=False, repr=False, compare=False)

    def validate(self, binding: str) -> None:
        """Recheck the issuer file, not just a caller-supplied object or flag."""
        if self._source is None or self != read_installation_completion_proof(
            self._source, binding
        ):
            raise ValueError("Installer-issued installation completion proof required.")


def installation_completion_document(binding: str) -> dict[str, Any]:
    """Build publisher bytes; the root installer owns issuance and protection."""
    if not _hex_digest(binding):
        raise ValueError("Verified installation binding required.")
    return {
        "schema_version": 1,
        "purpose": "initial-production",
        "binding": binding,
        "nonce": secrets.token_hex(32),
    }


def read_installation_completion_proof(path: Path, binding: str) -> InstallationCompletionProof:
    """Load a bounded root-owned regular file without following a final symlink.

    The issuer keeps the host file in its private config root. Only maintenance
    receives a read-only mount. Invalid/missing evidence raises ValueError; it
    never silently falls back to an unproven installation exception.
    """
    if not _hex_digest(binding):
        raise ValueError("Verified installation binding required.")
    if not hasattr(os, "O_NOFOLLOW"):
        raise ValueError("Safe installation completion proof loading unavailable.")
    try:
        descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(descriptor, "rb") as stream:
            metadata = os.fstat(stream.fileno())
            if (
                not stat.S_ISREG(metadata.st_mode)
                or metadata.st_uid != 0
                or metadata.st_mode & 0o022
                or not 0 < metadata.st_size <= _MAX_PROOF_BYTES
            ):
                raise ValueError("Protected root-owned installation completion file required.")
            content = stream.read(_MAX_PROOF_BYTES + 1)
        if len(content) > _MAX_PROOF_BYTES:
            raise ValueError("Installation completion proof exceeds size limit.")
        document = json.loads(content)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError("Installation completion proof unavailable or invalid.") from exc
    if (
        not isinstance(document, dict)
        or set(document) != {"schema_version", "purpose", "binding", "nonce"}
        or type(document["schema_version"]) is not int
        or document["schema_version"] != 1
        or document["purpose"] != "initial-production"
        or document["binding"] != binding
        or not _hex_digest(document["nonce"])
    ):
        raise ValueError("Installation completion proof schema or binding invalid.")
    proof = InstallationCompletionProof(binding=binding, nonce=document["nonce"])
    object.__setattr__(proof, "_source", path.absolute())
    return proof
