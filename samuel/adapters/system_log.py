"""Private, bounded, multi-process diagnostic journal. Never reads the audit trail."""

from __future__ import annotations

import fcntl
import gzip
import os
import re
import stat
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

# Only complete rows of the fixed wire format can enter a report. In particular
# neither the text of an exception nor a logger's formatted message is a field.
ROW = re.compile(
    rb"[0-9]{13} [a-f0-9]{16} (?:[a-f0-9]{40}|[a-f0-9]{64}|unknown)[+?]? "
    rb"(?:DEBUG|INFO|WARNING|ERROR|CRITICAL) "
    rb"(?:F-[0-9a-f]{16}|G-[0-9]{1,2}[ab]?|SAM-[0-9]{5}) "
    rb"(?:START|RETURN|UNWIND|YIELD|RESUME|THROW|BLOCKED|REJECTED|SKIPPED|"
    rb"PASSED|MISSING_EVIDENCE|NOT_APPLICABLE|SKIPPED_PRECONDITION|MANUAL_PENDING|NOT_EVALUATED|"
    rb"FAILED|POSTED|RETRY|WARNING|ERROR|CRITICAL|STOP|UNAVAILABLE|OK) [0-9]{1,6}"
)
_SEGMENT = re.compile(r"([0-9]{16})\.log(\.gz)?")


class Journal:
    interval = 12 * 3600
    lifetime = 7 * 86400
    limit = 50 * 1024**2
    capacity = 500 * 1024**2

    def __init__(self, directory: Path) -> None:
        self.directory = directory

    @contextmanager
    def _locked(self) -> Iterator[None]:
        self.directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        fd = os.open(self.directory, os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            info = os.fstat(fd)
            if info.st_uid != os.geteuid() or info.st_mode & 0o077:
                raise PermissionError("unsafe diagnostic directory")
            fcntl.flock(fd, fcntl.LOCK_EX)
            yield
        finally:
            os.close(fd)

    def _files(self, now_us: int) -> list[Path]:
        files = []
        for path in self.directory.iterdir():
            match = _SEGMENT.fullmatch(path.name)
            if not match:
                continue
            info = path.lstat()
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_mode & 0o077:
                raise PermissionError("unsafe diagnostic file")
            age_us = now_us - int(match[1])
            if age_us >= self.lifetime * 1_000_000:
                path.unlink()
            else:
                files.append(path)
        return sorted(files)

    def _archive(self, path: Path) -> Path:
        archive = path.with_suffix(".log.gz")
        # A partial archive is never preferred to its surviving original.
        tmp = self.directory / ".rotating"
        tmp.unlink(missing_ok=True)
        fd = os.open(tmp, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        try:
            with (
                os.fdopen(fd, "wb") as target,
                path.open("rb") as source,
                gzip.GzipFile(fileobj=target, mode="wb", compresslevel=1) as output,
            ):
                while block := source.read(1024**2):
                    output.write(block)
            tmp.replace(archive)
            path.unlink()
            return archive
        finally:
            tmp.unlink(missing_ok=True)

    def append(self, block: bytes) -> None:
        if len(block) > min(self.limit, self.capacity):
            raise ValueError("diagnostic block too large")
        with self._locked():
            now_us = int(time.time() * 1_000_000)
            files = self._files(now_us)
            active = next((p for p in reversed(files) if p.suffix == ".log"), None)
            if active and (
                now_us - int(active.stem) >= self.interval * 1_000_000
                or active.stat().st_size + len(block) > self.limit
            ):
                self._archive(active)
                files = self._files(now_us)
                active = None
            size = sum(p.stat().st_size for p in files)
            while files and size + len(block) > self.capacity:
                old = files.pop(0)
                size -= old.stat().st_size
                old.unlink()
                if old == active:
                    active = None
            if block:
                path = active or self.directory / f"{now_us:016}.log"
                fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT | os.O_NOFOLLOW, 0o600)
                with os.fdopen(fd, "ab") as stream:
                    stream.write(block)

    def recent(self) -> tuple[list[str], int, bool]:
        """Bound reads, including decompression, even for damaged files."""
        parts: list[bytes] = []
        budget = 2 * 1024**2
        incomplete = False
        with self._locked():
            files = self._files(int(time.time() * 1_000_000))
            total = sum(p.stat().st_size for p in files)
            for path in reversed(files):
                if not budget:
                    incomplete = True
                    break
                with path.open("rb") as source:
                    if path.suffix == ".gz":
                        with gzip.GzipFile(fileobj=source) as archive:
                            data = archive.read(self.limit + 1)
                        if len(data) > self.limit:
                            raise ValueError("oversized archive")
                        incomplete |= len(data) > budget
                        data = data[-budget:]
                    else:
                        offset = max(0, path.stat().st_size - budget)
                        incomplete |= bool(offset)
                        source.seek(offset)
                        data = source.read(budget)
                    parts.append(data)
                    budget -= len(data)
        rows = []
        for chunk in reversed(parts):
            for line in chunk.splitlines():
                if ROW.fullmatch(line):
                    rows.append(line.decode("ascii"))
                else:
                    incomplete = True
        return rows, total, incomplete
