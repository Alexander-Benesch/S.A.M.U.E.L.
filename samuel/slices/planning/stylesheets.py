"""Find local stylesheet context for visible text located in an HTML source."""

from __future__ import annotations

import posixpath
import re
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

from samuel.core.project_files import iter_project_files


@dataclass
class _Element:
    tag: str
    selectors: list[str]
    line: int
    text: str = ""


class _TemplateStyles(HTMLParser):
    def __init__(self, phrases: set[str]) -> None:
        super().__init__()
        self.phrases = phrases
        self.links: list[str] = []
        self.tags: dict[str, int] = {}
        self.selectors: set[str] = set()
        self.locations: list[tuple[str, int, str]] = []
        self.elements: list[_Element] = []
        self.has_base = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key: value for key, value in attrs if value}
        if tag == "base" and "href" in values:
            self.has_base = True
        if tag == "link" and "stylesheet" in values.get("rel", "").lower().split():
            self.links.append(values.get("href", ""))
        if tag in {
            "area",
            "base",
            "br",
            "col",
            "embed",
            "hr",
            "img",
            "input",
            "link",
            "meta",
            "param",
            "source",
            "track",
            "wbr",
        }:
            return
        self.tags.setdefault(tag, self.getpos()[0])
        selectors = ["." + cls for cls in values.get("class", "").split()]
        if "id" in values:
            selectors.append("#" + values["id"])
        if tag in {"footer", "header"}:
            selectors.append(tag)
        self.elements.append(_Element(tag, selectors, self.getpos()[0]))

    def handle_data(self, data: str) -> None:
        for element in self.elements[-2:]:
            element.text = (element.text + " " + " ".join(data.split()))[:256]

    def handle_endtag(self, tag: str) -> None:
        if self.elements and self.elements[-1].tag == tag:
            element = self.elements.pop()
            phrase = " ".join(element.text.split())
            if phrase in self.phrases:
                if len(self.locations) < 32:
                    self.locations.append((phrase, element.line, element.tag))
                self.selectors.update(element.selectors)
                if self.elements:
                    self.selectors.update(self.elements[-1].selectors)


_STATIC_URL = re.compile(
    r"""\{\{\s*url_for\(\s*['"]static['"]\s*,\s*(?:path|filename)\s*=\s*['"]/?([\w./-]+\.css)['"]\s*\)\s*\}\}"""
)


def _local_link(template: str, href: str) -> str:
    directory = Path(template).parent
    static_url = _STATIC_URL.fullmatch(href)
    if static_url:
        templates = next(
            (p for p in (directory, *directory.parents) if p.name == "templates"), None
        )
        asset = static_url[1]
        if templates is None or any(part in {"", ".", ".."} for part in asset.split("/")):
            return ""
        return (templates.parent / "static" / asset).as_posix()
    try:
        url = urlsplit(href)
    except ValueError:
        return ""
    if (
        not url.scheme
        and not url.netloc
        and url.path.startswith("/static/")
        and ".." not in url.path.split("/")
    ):
        parent = next(
            (p.parent for p in (directory, *directory.parents) if p.name == "templates"), Path(".")
        )
        return (parent / url.path.lstrip("/")).as_posix()
    if url.scheme or url.netloc or not url.path or url.path.startswith("/"):
        return ""
    return posixpath.normpath(posixpath.join(directory.as_posix(), url.path))


def linked_element(
    template: str, markup: str, path: str, css: str, terms: set[str]
) -> tuple[int, int] | None:
    """Bind a shared term to one real element and its directly linked type rule."""
    parser = _TemplateStyles(set())
    try:
        parser.feed(markup)
        parser.close()
    except (ValueError, AssertionError):
        return None
    if parser.has_base or not any(_local_link(template, link) == path for link in parser.links):
        return None
    tags = terms.intersection(parser.tags)
    if not tags:
        return None
    # Ignore comments and quoted values without moving the source lines.
    rules = re.sub(
        r"""/\*.*?(?:\*/|\Z)|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'""",
        lambda m: re.sub(r"[^\n]", " ", m[0]),
        css,
        flags=re.DOTALL,
    )
    for match in _RULE.finditer(rules):
        if ":" not in match[2]:
            continue
        for selector in re.finditer(r"(?:^|,)\s*(\w+)\s*(?=,|$)", match[1]):
            tag = selector[1].casefold()
            if tag in tags:
                return parser.tags[tag], 1 + rules.count(
                    "\n", 0, match.start(1) + selector.start(1)
                )
    return None


_RULE = re.compile(r"(?:^|(?<=[{}]))([^{}]+)\{([^{}]*)\}")


def linked_stylesheets(
    root: Path,
    unique_hits: dict[str, str],
    exclude_dirs: list[str] | None,
    max_size_kb: int,
    *,
    phrases: tuple[str, ...] = (),
    background: bool = False,
    text_locations: list[str] | None = None,
) -> tuple[list[str], dict[str, list[str]]]:
    """Only direct local links count. Mutation grounding also needs a matching CSS rule."""
    templates = {path for path in unique_hits.values() if Path(path).suffix in {".htm", ".html"}}
    if not templates:
        return [], {}
    eligible = {
        file.relative_to(root.resolve()).as_posix()
        for file in iter_project_files(
            root, extensions={".css"}, exclude_dirs=exclude_dirs, max_size_kb=max_size_kb
        )
    }
    linked: list[str] = []
    grounded: dict[str, list[str]] = {}
    for template in sorted(templates):
        parser = _TemplateStyles(
            set(phrases) | {phrase for phrase, path in unique_hits.items() if path == template}
        )
        try:
            source = root / template
            if source.stat().st_size > max_size_kb * 1024:
                continue
            parser.feed(source.read_text(encoding="utf-8", errors="replace"))
            parser.close()
        except (OSError, ValueError):
            continue
        if text_locations is not None:
            text_locations.extend(
                f"{template}:L{line} <{tag}> — {phrase}" for phrase, line, tag in parser.locations
            )
        if parser.has_base:
            continue
        for href in parser.links:
            path = _local_link(template, href)
            if path not in eligible or (path not in linked and len(linked) >= 8):
                continue
            try:
                css = (root / path).read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            if path not in linked:
                linked.append(path)
            # A literal class or id rule for the located element, including selector lists.
            rules = re.sub(r"/\*.*?\*/", "", css, flags=re.DOTALL)
            for match in _RULE.finditer(rules):
                selectors = {part.strip() for part in match[1].split(",")}
                if selectors & parser.selectors or (
                    background
                    and selectors & {"html", "body", ":root"}
                    and re.search(r"\bbackground(?:-color)?\s*:", match[2], re.I)
                ):
                    snippets = grounded.setdefault(path, [])
                    snippet = " ".join(match[0].split())[:600]
                    if snippet not in snippets and len(snippets) < 12:
                        snippets.append(snippet)
    return linked, grounded
