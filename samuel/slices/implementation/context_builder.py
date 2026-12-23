from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Any

from samuel.core.acceptance import AcceptanceContract, first_criterion_argument
from samuel.core.ports import ISkeletonBuilder
from samuel.core.project_files import (
    allowed_path,
    excerpt_line,
    iter_project_files,
    limit_source_regions,
    linked_selectors,
    source_regions,
    source_text,
    text_anchors,
    text_overview,
)
from samuel.core.types import SkeletonEntry
from samuel.slices.implementation.patch_targets import resolve_patch_target

log = logging.getLogger(__name__)

_STOP_WORDS = {
    # English
    "issue",
    "ticket",
    "task",
    "plan",
    "code",
    "file",
    "test",
    "tests",
    "please",
    "this",
    "that",
    "with",
    "from",
    "into",
    "when",
    "then",
    "should",
    "must",
    "implement",
    "will",
    "can",
    "new",
    "all",
    "any",
    "the",
    "and",
    "for",
    "not",
    "but",
    "are",
    "was",
    "were",
    "have",
    "has",
    "does",
    "did",
    "per",
    "via",
    "add",
    "need",
    "needs",
    "use",
    "used",
    "also",
    "just",
    "make",
    "want",
    # German
    "soll",
    "sollen",
    "muss",
    "müssen",
    "kann",
    "können",
    "wird",
    "werden",
    "ist",
    "sind",
    "bitte",
    "hier",
    "jetzt",
    "wenn",
    "dann",
    "sonst",
    "neu",
    "neue",
    "neuer",
    "neues",
    "alle",
    "alles",
    "eine",
    "einen",
    "einer",
    "ein",
    "eines",
    "dies",
    "diese",
    "dieser",
    "dieses",
    "aufgabe",
    "ziel",
    "context",
    "kontext",
    "beschreibung",
    "gibt",
    "aus",
    "der",
    "die",
    "das",
    "den",
    "dem",
    "des",
    "und",
    "oder",
    "als",
    "auf",
    "bei",
    "beim",
    "von",
    "vom",
    "zur",
    "zum",
    "mit",
    "ohne",
    "für",
    "gegen",
    "ueber",
    "über",
    "unter",
    "nach",
    "vor",
    "weiter",
    "zuerst",
    "ersten",
    "letzten",
    "implementierung",
    "implementierte",
    "umsetzung",
    "genügt",
    "genug",
    "aktuell",
    "bereits",
    "wurde",
    "wurden",
    "gelesen",
    # Generic/magic
    "__init__",
    "__main__",
    "python",
    "samuel",
}

_KEYWORD_PATTERN = re.compile(r"[A-Za-z_][\w]{2,}", re.UNICODE)
_FILE_PATTERN = re.compile(
    r"(?:^|[\s`'\"])([a-zA-Z0-9_/.-]+(?:\.[a-zA-Z]{1,5}))(?=[\s`'\":,)]|$)",
    re.MULTILINE,
)

MAX_KEYWORDS = 12
MAX_GREP_HITS_PER_KEYWORD = 5
MAX_RELEVANT_FILE_LINES = 600
MAX_RELEVANT_FILES = 8


def extract_keywords(*texts: str, limit: int = MAX_KEYWORDS) -> list[str]:
    seen: dict[str, int] = {}
    for text in texts:
        if not text:
            continue
        for match in _KEYWORD_PATTERN.findall(text):
            low = match.lower()
            if low in _STOP_WORDS:
                continue
            if low in seen:
                seen[low] += 1
            else:
                seen[low] = 1
    return [kw for kw, _ in sorted(seen.items(), key=lambda x: (-x[1], x[0]))[:limit]]


def extract_plan_files(text: str, project_root: Path) -> list[str]:
    if not text:
        return []
    found: list[str] = []
    for match in _FILE_PATTERN.finditer(text):
        candidate = match.group(1).strip()
        if candidate.startswith(("/", "http", "./")) or ".." in candidate:
            continue
        if len(candidate) > 200:
            continue
        if (project_root / candidate).exists():
            if candidate not in found:
                found.append(candidate)
    return found[:MAX_RELEVANT_FILES]


_IDENTIFIER_PATTERN = re.compile(r"[A-Za-z_][A-Za-z0-9_]{3,}")


def _build_symbol_index(
    builders: list[ISkeletonBuilder],
    project_root: Path,
    *,
    exclude_dirs: set[str] | None = None,
    min_symbol_len: int = 4,
) -> dict[str, list[str]]:
    """Map symbol-name -> list of relative file paths where symbol is defined.

    Sprach-agnostisch via registered ISkeletonBuilder.
    """
    index: dict[str, list[str]] = {}
    root_resolved = project_root.resolve()
    seen_builders: set[int] = set()
    for builder in builders:
        if id(builder) in seen_builders:
            continue
        seen_builders.add(id(builder))
        for f in iter_project_files(
            project_root,
            extensions=builder.supported_extensions,
            max_size_kb=50,
            exclude_dirs=exclude_dirs,
        ):
            if source_text(root_resolved, f.relative_to(root_resolved).as_posix()) is None:
                continue
            try:
                entries = builder.extract(f)
            except Exception as exc:  # noqa: BLE001
                log.warning(
                    "Skeleton extraction failed in %s for %s: %s",
                    type(builder).__name__,
                    f,
                    exc,
                )
                continue
            rel = str(f.relative_to(root_resolved))
            for entry in entries:
                name = str(entry.name)
                if len(name) < min_symbol_len:
                    continue
                if name in _NOISE_MAGIC_NAMES:
                    continue
                index.setdefault(name, [])
                if rel not in index[name]:
                    index[name].append(rel)
    return index


_MAX_AMBIGUOUS_DEFS = 1
_MIN_UNAMBIGUOUS_SYMBOL_LEN = 6


def _in_any_scope(path: str, scopes: set[str]) -> bool:
    for scope in scopes:
        if scope.endswith("/"):
            if path.startswith(scope):
                return True
        elif path == scope or path.startswith(scope + "/"):
            return True
    return False


def expand_via_symbol_references(
    files: list[str],
    project_root: Path,
    *,
    builders: list[ISkeletonBuilder] | None = None,
    exclude_dirs: set[str] | None = None,
    max_added: int = MAX_RELEVANT_FILES,
    allowed_scopes: set[str] | None = None,
    blocked_scopes: set[str] | None = None,
) -> list[str]:
    """Expand plan-files by finding referenced symbols that are defined elsewhere.

    Sprach-agnostisch: Liest jede plan-file als Text, extrahiert alle
    Identifier (regex), sucht sie im Skeleton-Index aller anderen Files.
    Wenn ein Symbol in file B definiert ist und in plan-file A referenziert wird,
    wird B als relevant eingestuft.

    Ambiguous symbols (>3 Definitionen, z.B. Interface-Methoden) werden übersprungen.
    Test-Fixture-Pfade werden nachgelagert sortiert.
    """
    if not builders:
        return list(files)

    expanded: list[str] = list(files)
    seen = set(files)
    candidates: list[tuple[int, str]] = []

    index = _build_symbol_index(builders, project_root, exclude_dirs=exclude_dirs)

    from samuel.core.project_files import CODE_EXTENSIONS, CONFIG_EXTENSIONS

    scan_exts = CODE_EXTENSIONS | CONFIG_EXTENSIONS

    for rel in files:
        full = project_root / rel
        if not full.exists() or not full.is_file():
            continue
        if full.suffix not in scan_exts:
            # Doc-Files (.md/.txt/...) triggern keine Symbol-Expansion
            continue
        content = source_text(project_root, rel, exclude_dirs)
        if content is None:
            continue
        referenced = set(_IDENTIFIER_PATTERN.findall(content))
        for sym in referenced:
            defs = index.get(sym)
            if not defs:
                continue
            # Ambiguous symbols only propagate if they're long enough (rare, specific)
            if len(defs) > _MAX_AMBIGUOUS_DEFS and len(sym) < _MIN_UNAMBIGUOUS_SYMBOL_LEN:
                continue
            if len(defs) > _MAX_AMBIGUOUS_DEFS * 2:  # cap hard
                continue
            for target_rel in defs:
                if target_rel == rel or target_rel in seen:
                    continue
                # Skip test/fixture paths unless plan-file itself is a test
                src_is_test = "tests/" in rel or "/test_" in rel or "fixtures/" in rel
                tgt_is_test = (
                    "tests/" in target_rel or "/test_" in target_rel or "fixtures/" in target_rel
                )
                if tgt_is_test and not src_is_test:
                    continue
                if blocked_scopes and _in_any_scope(target_rel, blocked_scopes):
                    continue
                if allowed_scopes and not _in_any_scope(target_rel, allowed_scopes):
                    continue
                candidates.append((0, target_rel))
                seen.add(target_rel)

    candidates.sort(key=lambda c: (c[0], c[1]))
    for _, target_rel in candidates[:max_added]:
        expanded.append(target_rel)
    return expanded


_BACKTICK_PATTERN = re.compile(r"`([^`\n]{3,80})`")
_SYMBOL_MIN_LEN = 4
_NOISE_MAGIC_NAMES = {
    "__init__",
    "__main__",
    "__new__",
    "__repr__",
    "__str__",
    "__call__",
    "__eq__",
    "__hash__",
    "__enter__",
    "__exit__",
    "__iter__",
    "__next__",
    "__len__",
    "__getitem__",
    "__setitem__",
    "__contains__",
    "__del__",
}


def _symbols_in_text(text: str) -> tuple[set[str], set[str]]:
    backticks: set[str] = set()
    for m in _BACKTICK_PATTERN.finditer(text or ""):
        term = m.group(1).strip()
        if len(term) >= _SYMBOL_MIN_LEN:
            backticks.add(term)
    all_tokens = set(re.findall(r"[A-Za-z_][A-Za-z0-9_]{3,}", text or ""))
    return backticks, all_tokens


def filter_skeleton(
    builders: list[ISkeletonBuilder],
    project_root: Path,
    *,
    issue_text: str = "",
    plan_files: list[str] | None = None,
    exclude_dirs: set[str] | None = None,
    max_file_size_kb: int = 20,
    max_entries: int = 60,
) -> list[tuple[str, SkeletonEntry]]:
    if not builders:
        return []

    plan_file_set = set(plan_files or [])
    root_resolved = project_root.resolve()

    backticks, all_tokens = _symbols_in_text(issue_text)
    matches: list[tuple[str, SkeletonEntry, int]] = []
    seen_builders: set[int] = set()

    for builder in builders:
        if id(builder) in seen_builders:
            continue
        seen_builders.add(id(builder))
        for f in iter_project_files(
            project_root,
            extensions=builder.supported_extensions,
            max_size_kb=max_file_size_kb,
            exclude_dirs=exclude_dirs,
        ):
            if source_text(root_resolved, f.relative_to(root_resolved).as_posix()) is None:
                continue
            try:
                entries = builder.extract(f)
            except Exception as exc:  # noqa: BLE001
                log.warning(
                    "Skeleton filtering failed in %s for %s: %s",
                    type(builder).__name__,
                    f,
                    exc,
                )
                continue

            rel = str(f.relative_to(root_resolved))
            is_plan_file = rel in plan_file_set

            for entry in entries:
                name = str(entry.name)
                score = 0
                if len(name) < _SYMBOL_MIN_LEN and not is_plan_file:
                    continue
                if name in _NOISE_MAGIC_NAMES and name not in backticks and not is_plan_file:
                    continue
                if name in backticks:
                    score += 5
                if name in all_tokens:
                    score += 3
                if is_plan_file:
                    score += 4
                if score > 0:
                    matches.append((rel, entry, score))

    matches.sort(key=lambda m: (-m[2], m[0], m[1].line_start))
    return [(rel, entry) for rel, entry, _ in matches[:max_entries]]


def grep_keywords(
    project_root: Path,
    keywords: list[str],
    *,
    extensions: set[str] | None = None,
    exclude_dirs: set[str] | None = None,
    max_hits_per_keyword: int = MAX_GREP_HITS_PER_KEYWORD,
    allowed_scopes: set[str] | None = None,
    blocked_scopes: set[str] | None = None,
) -> dict[str, list[tuple[str, int, str]]]:
    if not keywords:
        return {}

    from samuel.core.project_files import CODE_EXTENSIONS

    exts = extensions or CODE_EXTENSIONS
    hits: dict[str, list[tuple[str, int, str]]] = {kw: [] for kw in keywords}
    patterns: dict[str, re.Pattern[str]] = {
        kw: re.compile(rf"\b{re.escape(kw)}\b", re.IGNORECASE) for kw in keywords
    }
    root_resolved = project_root.resolve()

    for f in iter_project_files(project_root, extensions=exts, exclude_dirs=exclude_dirs):
        rel = str(f.relative_to(root_resolved))
        content = source_text(root_resolved, rel)
        if content is None:
            continue
        lines = content.splitlines()
        if blocked_scopes and _in_any_scope(rel, blocked_scopes):
            continue
        if allowed_scopes and not _in_any_scope(rel, allowed_scopes):
            continue
        for lineno, line in enumerate(lines, start=1):
            for kw in keywords:
                if len(hits[kw]) >= max_hits_per_keyword:
                    continue
                if patterns[kw].search(line):
                    hits[kw].append((rel, lineno, excerpt_line(line.strip())[:200]))

    return {kw: hs for kw, hs in hits.items() if hs}


def load_file_excerpt(
    project_root: Path,
    rel_path: str,
    *,
    start: int = 0,
    end: int = 0,
    max_lines: int = MAX_RELEVANT_FILE_LINES,
) -> str:
    full = project_root / rel_path
    if not full.exists() or not full.is_file():
        return ""
    content = source_text(project_root, rel_path)
    if content is None:
        return ""
    lines = content.splitlines()

    if start > 0 and end > 0:
        start_idx = max(0, start - 1)
        end_idx = min(len(lines), end)
    else:
        start_idx = 0
        end_idx = min(len(lines), max_lines)
    return "\n".join(f"{i + 1:5d} | {excerpt_line(lines[i])}" for i in range(start_idx, end_idx))[
        :16000
    ]


def extract_file_skeleton(
    project_root: Path,
    rel: str,
    builders: list[ISkeletonBuilder] | None,
) -> list[SkeletonEntry]:
    """#152: vollstaendiges Skeleton EINER Datei (alle Signaturen), fuer den
    TOC-Modus grosser ankerloser Files. Anders als ``filter_skeleton`` wird hier
    nicht keyword-gefiltert. Leer bei unbekannter Sprache / Parse-Fehler."""
    if not builders:
        return []
    full = project_root / rel
    if source_text(project_root, rel) is None:
        return []
    for builder in builders:
        if full.suffix in builder.supported_extensions:
            try:
                return builder.extract(full)
            except Exception as exc:  # noqa: BLE001
                log.warning(
                    "Full skeleton extraction failed in %s for %s: %s",
                    type(builder).__name__,
                    full,
                    exc,
                )
                return []
    return []


SLICE_CONTEXT_WINDOW = 5
MAX_SLICE_LINES = 200


def resolve_slice_request(
    project_root: Path,
    rel: str,
    start: int,
    end: int,
    *,
    builders: list[ISkeletonBuilder] | None = None,
) -> str | None:
    """#152: einen ``SLICE: rel:start-end``-Request aufloesen.

    Validierung:
    - Pfad muss innerhalb ``project_root`` liegen und existieren (kein Traversal).
    - ``start``/``end`` werden auf die Dateigrenzen geklemmt; ungueltige Bereiche
      (start > Dateilaenge, start > end) -> ``None``.
    - Bereich wird auf ``MAX_SLICE_LINES`` gedeckelt (kein Blind-Dump).
    - Skeleton-Abgleich (±``SLICE_CONTEXT_WINDOW`` Zeilen): die Notiz vermerkt,
      ob der Bereich ein bekanntes Symbol trifft.

    Returns den fertig formatierten Block (mit Zeilennummern) oder ``None``.
    """
    content = source_text(project_root, rel)
    if content is None:
        return None
    total = len(content.splitlines())
    if start < 1 or start > total or end < start:
        return None
    end = min(end, total, start + MAX_SLICE_LINES - 1)

    note = ""
    skeleton = extract_file_skeleton(project_root, rel, builders)
    if skeleton:
        w = SLICE_CONTEXT_WINDOW
        hit = next(
            (e for e in skeleton if e.line_start - w <= end and e.line_end + w >= start),
            None,
        )
        note = f" — trifft {hit.kind} `{hit.name}`" if hit else " — kein bekanntes Symbol (±5)"
    excerpt = load_file_excerpt(project_root, rel, start=start, end=end)
    if not excerpt:
        return None
    return f"### {rel}:{start}-{end}{note}\n```\n{excerpt}\n```"


def render_skeleton_section(matches: list[tuple[str, SkeletonEntry]]) -> str:
    if not matches:
        return ""
    lines = ["## Repo-Skeleton (keyword-gefiltert, mit Zeilennummern)"]
    by_file: dict[str, list[SkeletonEntry]] = {}
    for rel, entry in matches:
        by_file.setdefault(rel, []).append(entry)
    for rel in sorted(by_file):
        lines.append(f"\n### {rel}")
        for e in by_file[rel]:
            lines.append(f"- **{e.kind}** `{e.name}` Zeilen {e.line_start}-{e.line_end}")
    return "\n".join(lines)


def render_grep_section(hits: dict[str, list[tuple[str, int, str]]]) -> str:
    if not hits:
        return ""
    lines = ["## Keyword-Vorkommen im Projekt (Grep)"]
    for kw, items in hits.items():
        lines.append(f"\n### `{kw}`")
        for rel, lineno, text in items:
            lines.append(f"- {rel}:{lineno} — `{text}`")
    return "\n".join(lines)


SMALL_FILE_THRESHOLD_LINES = 150
FALLBACK_TOC_THRESHOLD = 300


def render_files_section(
    project_root: Path,
    files: list[str],
    *,
    max_lines: int = MAX_RELEVANT_FILE_LINES,
    skeleton_matches: list[tuple[str, SkeletonEntry]] | None = None,
    grep_hits: dict[str, list[tuple[str, int, str]]] | None = None,
    file_skeletons: dict[str, list[SkeletonEntry]] | None = None,
    issue_words: set[str] | None = None,
) -> str:
    """Rendert die Relevant-Files-Section.

    Strategie:
    - Kleine Files (<= SMALL_FILE_THRESHOLD_LINES): komplett
    - Große Files: gemeinsame Ausschnitte um Symbole, Text- und Selektortreffer
    - Große Files ohne jeden Anker (> FALLBACK_TOC_THRESHOLD): #152 Skeleton-TOC
      (Signaturen + Zeilen) statt Blind-Load; LLM kann gezielt SLICE anfordern.
    - Große Files ohne Anker (<= Threshold): Header (erste N Zeilen als Fallback)
    """
    if not files:
        return ""

    regions_by_file: dict[str, list[tuple[int, int]]] = {}
    if skeleton_matches:
        for rel, entry in skeleton_matches:
            if rel in files:
                regions_by_file.setdefault(rel, []).append((entry.line_start, entry.line_end))
    grep_linenos: dict[str, list[int]] = {}
    if grep_hits:
        for _kw, hits in grep_hits.items():
            for rel, lineno, _text in hits:
                if rel in files:
                    grep_linenos.setdefault(rel, []).append(lineno)

    # Retain only selected templates for linking. Plan boilerplate can displace
    # the issue label from the five global grep terms.
    templates = {}
    for rel in files:
        if Path(rel).suffix.lower() in {".html", ".htm"}:
            markup = source_text(project_root, rel)
            if markup is not None:
                templates[rel] = markup
                if issue_words:
                    grep_linenos.setdefault(rel, []).extend(
                        text_anchors(markup.splitlines(), issue_words)
                    )
    selectors = linked_selectors(templates, regions_by_file, grep_linenos)
    lines = ["## Relevante Dateien (aus Plan)"]
    for rel in files:
        content = templates[rel] if rel in templates else source_text(project_root, rel)
        if content is None:
            continue
        file_lines = content.splitlines()

        total = len(file_lines)
        lines.append(f"\n### {rel} ({total} Zeilen)")

        if total <= min(SMALL_FILE_THRESHOLD_LINES, max_lines):
            lines.append("```")
            lines.append(
                "\n".join(
                    f"{i:5d} | {excerpt_line(file_lines[i - 1])}" for i in range(1, total + 1)
                )
            )
            lines.append("```")
            continue

        merged = source_regions(
            file_lines, regions_by_file.get(rel, []), grep_linenos.get(rel, []), selectors
        )
        if merged:
            if sum(end - start + 1 for start, end in merged) > max_lines:
                merged = limit_source_regions(
                    merged, regions_by_file.get(rel, []), max_lines, total
                )
                lines.append("_(Auszug gekürzt)_")
            for s, e in merged:
                lines.append(f"\n_(Zeilen {s}-{e} von {total})_")
                lines.append("```")
                lines.append(
                    "\n".join(
                        f"{i:5d} | {excerpt_line(file_lines[i - 1])}" for i in range(s, e + 1)
                    )
                )
                lines.append("```")
        elif total > FALLBACK_TOC_THRESHOLD:
            # #152: Kein Anker UND zu groß für Blind-Load -> Skeleton-as-TOC
            # (Signaturen + Zeilen) statt Code, plus SLICE-Aufforderung. Der
            # 600-Zeilen-Blind-Load war fast immer nur Imports.
            toc = (file_skeletons or {}).get(rel) or []
            lines.append(
                f"\n_Datei groß ({total} Zeilen), kein Issue-spezifischer Anker — "
                f"Skeleton-TOC statt Code-Auszug. Fordere konkrete Zeilen mit "
                f"`SLICE: {rel}:START-END` an (max. 5 Runden)._"
            )
            if not toc:
                lines.append("Textübersicht · keine verwertbare Struktur")
                lines.append(text_overview(file_lines))
            if toc:
                for skeleton_entry in sorted(toc, key=lambda x: x.line_start)[:100]:
                    lines.append(
                        f"- L{skeleton_entry.line_start}-{skeleton_entry.line_end} "
                        f"**{skeleton_entry.kind}** `{skeleton_entry.name}`"
                    )
        else:
            head = min(total, max_lines)
            lines.append(
                f"\n_(Erste {head} Zeilen von {total} — kein spezifischer Anker gefunden)_"
            )
            lines.append("```")
            lines.append(
                "\n".join(f"{i:5d} | {excerpt_line(file_lines[i - 1])}" for i in range(1, head + 1))
            )
            lines.append("```")
    return "\n".join(lines)


def render_constraints_section(constraints: list[str]) -> str:
    if not constraints:
        return ""
    return "## Architektur-Constraints\n" + "\n".join(f"- {c}" for c in constraints)


def _path_matches_module(pattern: str, file_path: str) -> bool:
    if pattern.endswith("/"):
        return file_path.startswith(pattern)
    return file_path == pattern or file_path.startswith(pattern + "/")


def _resolve_module_info(files: list[str], modules: list[dict]) -> list[dict]:
    result: list[dict] = []
    seen_paths: set[str] = set()
    for mod in modules:
        mod_path = mod.get("path", "")
        if not mod_path or mod_path in seen_paths:
            continue
        if any(_path_matches_module(mod_path, f) for f in files):
            result.append(mod)
            seen_paths.add(mod_path)
    return result


def _resolve_expansion_scope(
    files: list[str],
    modules: list[dict],
    policy: dict,
) -> dict[str, Any]:
    allowed: set[str] = set()
    blocked: set[str] = set()
    roles: set[str] = set()
    for f in files:
        for mod in modules:
            mod_path = mod.get("path", "")
            if mod_path and _path_matches_module(mod_path, f):
                roles.add(mod.get("role", ""))
    for role in roles:
        p = policy.get(role, {})
        allowed.update(p.get("allowed_scopes", []))
        blocked.update(p.get("blocked_scopes", []))
    return {"allowed": allowed, "blocked": blocked, "roles": roles}


def render_module_context_section(module_info: list[dict]) -> str:
    if not module_info:
        return ""
    lines = ["## Betroffene Module (Architektur-Rolle)"]
    for m in module_info:
        role = m.get("role", "")
        desc = m.get("description", "")
        constraints = m.get("constraints", [])
        lines.append(f"\n### {m['path']}  ({role})")
        if desc:
            lines.append(f"_{desc}_")
        for c in constraints:
            lines.append(f"- {c}")
    return "\n".join(lines)


def _new_file_context(contract: AcceptanceContract | None, project_root: Path) -> list[str]:
    """Describe verifiable missing targets for a bound, file-only creation plan."""
    if contract is None or contract.source_snapshot is None or contract.scope is None:
        return []
    scope = contract.scope
    if scope.architecture_expansion != "disabled" or any(e.kind != "file" for e in scope.entries):
        return []
    expected = {
        first_criterion_argument(c.text)
        for c in contract.criteria
        if c.required and c.tag == "DIFF"
    }
    if expected != {e.value for e in scope.entries}:
        return []
    missing = []
    for path in sorted(expected):
        target, _ = resolve_patch_target(project_root, path)
        if target is None or target.relative != path:
            return []
        try:
            target.path.lstat()
        except FileNotFoundError:
            missing.append(f"- `{path}` (im Checkout nicht vorhanden; Neuanlage mit WRITE)")
        except OSError:
            return []
        else:
            return []
    return missing[:MAX_RELEVANT_FILES]


def build_full_context(
    *,
    issue_number: int,
    issue_title: str,
    issue_body: str,
    plan_text: str,
    project_root: Path,
    contract: AcceptanceContract | None = None,
    skeleton_builders: list[ISkeletonBuilder] | None = None,
    architecture_constraints: list[str] | None = None,
    architecture_config_path: Path | None = None,
    exclude_dirs: set[str] | None = None,
    keyword_extensions: set[str] | None = None,
    used_methods: set[str] | None = None,
) -> dict[str, str]:
    keywords = extract_keywords(issue_title, issue_body, plan_text)
    declared = (
        [entry.value for entry in contract.scope.entries if entry.kind == "file"]
        if contract and contract.scope
        else []
    )
    plan_files = (
        [rel for rel in declared if (project_root / rel).is_file()]
        if declared
        else extract_plan_files(f"{issue_body}\n{plan_text}", project_root)
    )
    unavailable = [
        path
        for path in declared
        if not allowed_path(project_root, path, exclude_dirs)
        or ((project_root / path).exists() and source_text(project_root, path) is None)
    ]
    plan_files = [rel for rel in plan_files if allowed_path(project_root, rel, exclude_dirs)]

    # Architecture: ermittle erlaubte/blockierte Scopes BASIEREND auf den initialen plan_files
    arch_scope: dict[str, Any] = {}
    module_info: list[dict] = []
    global_constraints: list[str] = list(architecture_constraints or [])
    arch_path = architecture_config_path or (project_root / "config" / "architecture.json")
    arch_data: dict[str, Any] = {}
    if arch_path.exists():
        try:
            import json as _json

            arch_data = _json.loads(arch_path.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            arch_data = {}

    if isinstance(arch_data, dict) and arch_data:
        if architecture_constraints is None:
            rules = arch_data.get("global_constraints", [])
            if isinstance(rules, list) and all(isinstance(rule, str) for rule in rules):
                global_constraints = list(rules)
        module_info = _resolve_module_info(plan_files, arch_data.get("modules", []))
        arch_scope = _resolve_expansion_scope(
            plan_files,
            arch_data.get("modules", []),
            arch_data.get("expansion_policy", {}),
        )

    if skeleton_builders:
        plan_files = expand_via_symbol_references(
            plan_files,
            project_root,
            builders=skeleton_builders,
            exclude_dirs=exclude_dirs,
            allowed_scopes=arch_scope.get("allowed") or None,
            blocked_scopes=arch_scope.get("blocked") or None,
        )
    issue_text_for_matching = f"{issue_title}\n{issue_body}\n{plan_text}"

    skeleton_matches: list[tuple[str, SkeletonEntry]] = []
    if skeleton_builders:
        skeleton_matches = filter_skeleton(
            skeleton_builders,
            project_root,
            issue_text=issue_text_for_matching,
            plan_files=plan_files,
            exclude_dirs=exclude_dirs,
        )

    grep_hits = grep_keywords(
        project_root,
        keywords[:5],
        extensions=keyword_extensions,
        exclude_dirs=exclude_dirs,
        allowed_scopes=arch_scope.get("allowed") or None,
        blocked_scopes=arch_scope.get("blocked") or None,
    )

    # #152: vollstaendiges Per-File-Skeleton fuer den TOC-Modus grosser
    # ankerloser Files (nur Plan-Files, nur wenn Builder vorhanden).
    file_skeletons: dict[str, list[SkeletonEntry]] = {}
    if skeleton_builders:
        for rel in plan_files:
            sk = extract_file_skeleton(project_root, rel, skeleton_builders)
            if sk:
                file_skeletons[rel] = sk

    if used_methods is not None:
        for builder in skeleton_builders or []:
            for path in set(file_skeletons) | {rel for rel, _ in skeleton_matches}:
                ext = Path(path).suffix
                if ext in builder.supported_extensions:
                    used_methods.add(
                        getattr(builder, "tool_version", lambda _: "")(ext)
                        or type(builder).__name__
                    )
        if any(path not in file_skeletons for path in plan_files):
            used_methods.add("text")
    return {
        **({"unavailable_targets": ", ".join(unavailable)} if unavailable else {}),
        "keywords": ", ".join(keywords),
        "plan_files": "\n".join(
            [*(f"- `{f}`" for f in plan_files), *_new_file_context(contract, project_root)]
        ),
        "skeleton": render_skeleton_section(skeleton_matches),
        "grep": render_grep_section(grep_hits),
        "relevant_files": render_files_section(
            project_root,
            plan_files,
            skeleton_matches=skeleton_matches,
            grep_hits=grep_hits,
            file_skeletons=file_skeletons,
            issue_words=set(extract_keywords(issue_title, issue_body)),
        ),
        "module_context": render_module_context_section(module_info),
        "constraints": render_constraints_section(global_constraints),
    }
