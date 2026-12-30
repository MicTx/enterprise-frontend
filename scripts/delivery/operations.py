"""Coordinate writers and turn normal process stops into recoverable failures."""

from __future__ import annotations

import os
import signal
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from types import FrameType


def identity(path: Path) -> tuple[int, int] | None:
    """Identify directory entries without following a replacement symlink."""
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    return info.st_dev, info.st_ino


def require_vacant(path: Path) -> None:
    if identity(path) is not None:
        raise FileExistsError(f"路径已占用，拒绝覆盖: {path}")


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
