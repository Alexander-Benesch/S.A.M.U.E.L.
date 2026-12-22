"""CPython execution events. Never inspect frames, arguments, values or exceptions."""

from __future__ import annotations

import hashlib
import sys
from collections.abc import Callable, Iterator
from functools import lru_cache
from pathlib import Path
from types import CodeType
from typing import Any

_ROOT = Path(__file__).resolve().parents[1]
_EVENTS = ("PY_START", "PY_RETURN", "PY_UNWIND", "PY_YIELD", "PY_RESUME", "PY_THROW")


def function_id(code: CodeType) -> str:
    # Code equality alone can alias functions in distinct modules.
    return _identify(code.co_filename, code.co_qualname, code)


@lru_cache(maxsize=16384)
def _identify(filename: str, qualname: str, code: CodeType) -> str:
    path = Path(filename)
    if not path.is_relative_to(_ROOT) or path.suffix != ".py":
        return ""
    relative = path.relative_to(_ROOT).as_posix()
    if relative in {
        "adapters/function_trace.py",
        "adapters/system_log.py",
        "adapters/diagnostics.py",
    }:
        return ""
    column = (
        next((pos[2] for pos in code.co_positions() if pos[2]), 0)
        if code.co_name.startswith("<")
        else 0
    )
    key = f"{relative}:{code.co_firstlineno}:{qualname}:{column}"
    return "F-" + hashlib.blake2s(key.encode(), digest_size=8).hexdigest()


def _functions(code: CodeType) -> Iterator[CodeType]:
    # Imports after activation also emit PY_START for the module body.
    yield code
    for child in code.co_consts:
        if isinstance(child, CodeType):
            yield from _functions(child)


def directory() -> Iterator[tuple[str, str]]:
    """Rebuild the index from the matching distribution without importing its modules."""
    for path in sorted(_ROOT.rglob("*.py")):
        for code in _functions(compile(path.read_bytes(), str(path), "exec", dont_inherit=True)):
            if key := function_id(code):
                yield key, f"{path.relative_to(_ROOT)}:{code.co_firstlineno} {code.co_qualname}"


class FunctionTrace:
    def __init__(self, sink: Callable[[str, str], None]) -> None:
        self.sink = sink
        self.tool: int | None = None
        self.failure: dict[str, str] = {}

    def _callback(self, name: str) -> Callable[..., Any]:
        def record(code: CodeType, *_: object) -> Any:
            try:
                key = function_id(code)
                if key:
                    self.sink(key, name)
                elif name not in ("UNWIND", "THROW"):
                    return sys.monitoring.DISABLE
            except Exception:
                self.failure.update({"error": "SAM-10004"})
            return None

        return record

    def start(self) -> None:
        monitor = sys.monitoring
        for tool in (3, 4):
            try:
                monitor.use_tool_id(tool, "samuel.diagnostics")
            except ValueError:
                continue
            self.tool = tool
            mask = 0
            try:
                for name in _EVENTS:
                    event = getattr(monitor.events, name)
                    monitor.register_callback(tool, event, self._callback(name.removeprefix("PY_")))
                    mask |= event
                monitor.set_events(tool, mask)
            except Exception:
                self.stop()
                raise
            return
        raise RuntimeError("no monitoring tool available")

    def stop(self) -> None:
        if self.tool is not None:
            monitor = sys.monitoring
            monitor.set_events(self.tool, 0)
            for name in _EVENTS:
                monitor.register_callback(self.tool, getattr(monitor.events, name), None)
            monitor.free_tool_id(self.tool)
            self.tool = None


if __name__ == "__main__":
    for number, location in directory():
        print(number, location)
