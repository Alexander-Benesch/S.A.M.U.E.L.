"""Sprachunabhängige zentrale Datei-Iteration für alle Slices.

Ersetzt verstreute rglob()-Aufrufe. Garantiert konsistente Exclude-Regeln
(venv, .git, node_modules, etc.), File-Size-Filter und optionale
Extension-Filter. Kein Slice scannt das Projekt mehr direkt.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Any

from samuel.core.security_policy import redact_secrets

DEFAULT_EXCLUDE_DIRS: frozenset[str] = frozenset(
    {
        "__pycache__",
        ".git",
        ".venv",
        "venv",
        "node_modules",
        ".tox",
        ".mypy_cache",
        ".pytest_cache",
        "dist",
        "build",
        ".direnv",
        ".eggs",
        ".ruff_cache",
        "coverage",
        ".coverage",
        "htmlcov",
        ".hypothesis",
        ".nox",
        ".cache",
        "data",
        "target",
        "out",
        "bin",
        "obj",
    }
)

DEFAULT_EXCLUDE_FILES: frozenset[str] = frozenset(
    {
        "package-lock.json",
        "yarn.lock",
        "pnpm-lock.yaml",
        "poetry.lock",
        "Pipfile.lock",
        "uv.lock",
        "Cargo.lock",
        "go.sum",
        "composer.lock",
        "Gemfile.lock",
    }
)

CODE_EXTENSIONS: frozenset[str] = frozenset(
    {
        ".py",
        ".pyi",
        ".js",
        ".jsx",
        ".mjs",
        ".cjs",
        ".ts",
        ".tsx",
        ".go",
        ".java",
        ".kt",
        ".scala",
        ".groovy",
        ".rs",
        ".rb",
        ".php",
        ".swift",
        ".m",
        ".mm",
        ".c",
        ".cc",
        ".cpp",
        ".cxx",
        ".h",
        ".hh",
        ".hpp",
        ".hxx",
        ".cs",
        ".vb",
        ".fs",
        ".lua",
        ".ex",
        ".exs",
        ".erl",
        ".hrl",
        ".sh",
        ".bash",
        ".zsh",
        ".sql",
        ".lisp",
        ".clj",
        ".cljs",
        ".cljc",
    }
)

CONFIG_EXTENSIONS: frozenset[str] = frozenset(
    {
        ".json",
        ".yaml",
        ".yml",
        ".toml",
        ".ini",
        ".env",
    }
)

AC_GREP_EXTENSIONS = CODE_EXTENSIONS | CONFIG_EXTENSIONS | {".html", ".htm", ".css"}

DOC_EXTENSIONS: frozenset[str] = frozenset(
    {
        ".md",
        ".rst",
        ".txt",
        ".adoc",
    }
)


def iter_project_files(
    root: Path | str,
    *,
    extensions: Iterable[str] | None = None,
    max_size_kb: int | None = None,
    exclude_dirs: Iterable[str] | None = None,
    exclude_files: Iterable[str] | None = None,
    follow_symlinks: bool = False,
    strict: bool = False,
) -> Iterator[Path]:
    """Iteriere Projekt-Dateien mit konsistenter Exclude-Logik.

    Args:
        root: Projekt-Wurzel (absolut oder relativ).
        extensions: Nur Dateien mit diesen Suffixes (inkl. Dot, z.B. ".py").
                    None = alle Extensions.
        max_size_kb: Dateien über dieser Größe überspringen. None = keine Grenze.
        exclude_dirs: Zusätzliche Verzeichnis-Namen (merged mit DEFAULT_EXCLUDE_DIRS).
        exclude_files: Zusätzliche Datei-Namen (merged mit DEFAULT_EXCLUDE_FILES).
        follow_symlinks: Standard False (sicher gegen Zyklen).

    Yields:
        Path-Objekte relativ zum root.
    """
    root_path = Path(root).resolve()
    if not root_path.is_dir():
        return

    excl_dirs = DEFAULT_EXCLUDE_DIRS | frozenset(exclude_dirs or ())
    excl_files = DEFAULT_EXCLUDE_FILES | frozenset(exclude_files or ())
    ext_filter = frozenset(extensions) if extensions is not None else None
    max_bytes = max_size_kb * 1024 if max_size_kb else None

    def _walk(dir_path: Path) -> Iterator[Path]:
        try:
            entries = list(dir_path.iterdir())
        except OSError:
            if strict:
                raise
            return
        for entry in entries:
            if entry.is_symlink() and not follow_symlinks:
                continue
            if entry.is_dir():
                if entry.name in excl_dirs:
                    continue
                yield from _walk(entry)
            elif entry.is_file():
                if entry.name in excl_files:
                    continue
                if ext_filter is not None and entry.suffix not in ext_filter:
                    continue
                if max_bytes is not None:
                    try:
                        if entry.stat().st_size > max_bytes:
                            continue
                    except OSError:
                        continue
                yield entry

    files = list(_walk(root_path))
    files.sort(key=lambda path: path.relative_to(root_path).as_posix())
    yield from files


def list_project_files(
    root: Path | str,
    **kwargs: Any,
) -> list[Path]:
    """Convenience: iter_project_files als sortierte Liste."""
    return sorted(iter_project_files(root, **kwargs))


# Bounded text view for local planning, implementation and follow-up excerpts.


_LIMIT = 1024 * 1024
_PRIVATE = re.compile(
    r"(?i)(?:\.env(?:\..*)?|.*\.(?:env|pem|key|p12|pfx|keystore)|\.ssh|\.aws|\.netrc|\.npmrc|\.docker|\.gnupg|\.git.*config|id_(?:rsa|ed25519)|(?:credentials?|secrets?)(?:\..*)?)"
)


def allowed_path(root: Path, rel: str, exclude: Iterable[str] | None = None) -> bool:
    path = Path(rel)
    if (
        not path.parts
        or path.is_absolute()
        or path.as_posix() != rel
        or ".." in path.parts
        or "\\" in rel
        or any(ord(c) < 32 for c in rel)
        or path.name in DEFAULT_EXCLUDE_FILES
        or not (DEFAULT_EXCLUDE_DIRS | set(exclude or ())).isdisjoint(path.parts[:-1])
        or any(_PRIVATE.fullmatch(p) for p in path.parts)
    ):
        return False
    try:
        base = root.resolve()
        return (base / path).resolve() == base / path and not any(
            (base / p).is_symlink() for p in (path, *path.parents)
        )
    except (OSError, RuntimeError, ValueError):
        return False


def source_text(root: Path, rel: str, exclude: Iterable[str] | None = None) -> str | None:
    if not allowed_path(root, rel, exclude):
        return None
    file = root / rel
    try:
        if not file.is_file() or file.stat().st_size > _LIMIT:
            return None
        with file.open("rb") as stream:
            raw = stream.read(_LIMIT + 1)
        if b"\0" in raw or len(raw) > _LIMIT:
            return None
        return raw.decode("utf-8-sig")
    except (OSError, UnicodeError):
        return None


def excerpt_line(line: str) -> str:
    clean = redact_secrets(line)
    return clean if len(clean) <= 512 else clean[:510] + " …"


def text_overview(lines: list[str], keywords: Iterable[str] = ()) -> str:
    """Give line anchors even when no structure parser can interpret this file."""
    words = {word.casefold() for word in keywords}
    anchors = [
        n
        for n, line in enumerate(lines)
        if line.strip()
        and any(token.casefold() in words for token in re.findall(r"\w+", line[:1024]))
    ][:8]
    if not anchors:
        step = max(1, len(lines) // 6)
        anchors = list(range(0, len(lines), step))[:6]
    return "\n".join(f"{n + 1:5d} | {excerpt_line(lines[n])}" for n in anchors)
