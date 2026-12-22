"""Small, lazy Tree-sitter adapter. No project-provided imports or queries."""

from __future__ import annotations

import re
from functools import lru_cache
from importlib import import_module
from importlib.metadata import version
from pathlib import Path
from typing import Any

from samuel.core.ports import ISkeletonBuilder
from samuel.core.types import SkeletonEntry

_LANG = {
    ".java": "java",
    ".go": "go",
    ".html": "html",
    ".htm": "html",
    ".css": "css",
    ".js": "javascript",
    ".jsx": "javascript",
    ".tsx": "typescript",
    ".ts": "typescript",
}


@lru_cache(maxsize=9)
def grammar(ext: str) -> tuple[Any, str]:
    try:
        from tree_sitter import Language

        language = _LANG[ext]
        module = "tree_sitter_" + language
        name = {".tsx": "language_tsx", ".ts": "language_typescript"}.get(ext, "language")
        return Language(getattr(import_module(module), name)()), f"{module}@{version(module)}"
    except (ImportError, OSError, AttributeError, TypeError, ValueError, KeyError):
        return None, ""


def parser_for(ext: str) -> Any:
    lang, _ = grammar(ext)
    if lang is None:
        return None
    from tree_sitter import Parser

    # Parsers are mutable. Only the immutable language is shared across calls.
    return Parser(lang)


def _text(node: Any) -> str:
    return node.text[:180].decode("utf-8", "replace").strip() if node else ""


def _symbol(node: Any) -> tuple[str, str]:
    kind = node.type
    name = _text(node.child_by_field_name("name"))
    if kind == "method_declaration":
        receiver = node.child_by_field_name("receiver")
        if receiver and receiver.named_child_count:
            item = receiver.named_children[0].child_by_field_name("type")
            receiver_type = _text(item).lstrip("*").split("[")[0]
            if receiver_type:
                name = receiver_type + "." + name
        return "method", name
    if kind in {
        "class_declaration",
        "function_declaration",
        "interface_declaration",
        "record_declaration",
        "enum_declaration",
        "constructor_declaration",
    }:
        return kind.split("_")[0], name
    if kind == "type_spec":
        typ = node.child_by_field_name("type")
        return {"struct_type": "struct", "interface_type": "interface"}.get(
            getattr(typ, "type", ""), "type"
        ), name
    if kind in {"start_tag", "self_closing_tag"}:
        tag = _text(node.named_children[0]) if node.named_child_count else ""
        return "element", tag
    if kind == "rule_set" and node.named_child_count:
        return "selector", _text(node.named_children[0])
    if kind == "property_name":
        return "property", _text(node)
    if kind == "attribute" and node.named_child_count == 2:
        attr, value = node.named_children
        if _text(attr) in {"src", "href"}:
            ref = _text(value).strip("\"'")
            if re.fullmatch(r"[\w./ -]+", ref):
                return "reference", ref
    return "", ""


class GrammarBuilder(ISkeletonBuilder):
    supported_extensions = {".html", ".htm", ".java", ".css"}

    def tool_version(self, extension: str) -> str:
        return grammar(extension)[1]

    def extract(self, file: Path) -> list[SkeletonEntry]:
        parser = parser_for(file.suffix)
        if parser is None:
            return []
        tree = parser.parse(file.read_bytes())
        result: list[SkeletonEntry] = []
        todo = [tree.root_node]
        while todo and len(result) < 1024:
            node = todo.pop()
            kind, name = _symbol(node)
            if name:
                end = node.parent if kind == "element" and node.parent else node
                result.append(
                    SkeletonEntry(
                        name,
                        kind,
                        str(file),
                        node.start_point[0] + 1,
                        end.end_point[0] + 1,
                        language=_LANG[file.suffix],
                    )
                )
            todo.extend(reversed(node.named_children))
        return result
