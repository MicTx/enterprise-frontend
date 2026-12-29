"""Coordinate writers and turn normal process stops into recoverable failures."""

from __future__ import annotations

import hashlib
import os
import signal
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from types import FrameType


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


@contextmanager
def exclusive(directory: Path) -> Iterator[None]:
    """Lock the parent, never a child directory that may be renamed."""
    if os.name == "nt":
        lock = directory / ".delivery.lock"
        lock.mkdir()
        try:
            yield
        finally:
            lock.rmdir()
        return

    import fcntl

    fd = os.open(directory, os.O_RDONLY)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise OSError(f"已有交付任务正在写入: {directory}") from exc
        yield
    finally:
        os.close(fd)


@contextmanager
def handle_interrupts() -> Iterator[None]:
    """Unwind once on INT, HUP or TERM. Let cleanup finish on repeated signals."""
    signals = (signal.SIGINT, signal.SIGTERM)
    if hasattr(signal, "SIGHUP"):
        signals += (signal.SIGHUP,)

    def interrupt(number: int, frame: FrameType | None) -> None:
        for sig in signals:
            signal.signal(sig, signal.SIG_IGN)
        raise InterruptedError(f"进程收到信号 {number}")

    previous = {sig: signal.getsignal(sig) for sig in signals}
    try:
        for sig in signals:
            signal.signal(sig, interrupt)
        yield
    finally:
        for sig, handler in previous.items():
            signal.signal(sig, handler)
