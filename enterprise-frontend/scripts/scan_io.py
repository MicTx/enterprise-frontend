"""Shared I/O and exit semantics for the two source scanners."""

from __future__ import annotations

import codecs
import os
import stat
from collections.abc import Iterator, Set
from pathlib import Path


class FileScanError(Exception):
    """A file could not be read or parsed. Continue with an incomplete result."""


def iter_files(root: Path, excluded_dirs: Set[str], errors: list[dict]) -> Iterator[Path]:
    """Keep stable traversal order and record unreadable subtrees in the report."""

    def report_error(exc: OSError) -> None:
        errors.append({"path": str(exc.filename or root), "error": f"遍历失败: {exc.strerror or exc}"})

    if root.is_file():
        yield root
        return
    for directory, dirs, names in os.walk(root, onerror=report_error):
        dirs[:] = sorted(d for d in dirs if d not in excluded_dirs and not d.startswith(".umi"))
        for name in sorted(names):
            yield Path(directory) / name


def read_source(path: Path) -> str:
    try:
        if not stat.S_ISREG(path.stat().st_mode):
            raise FileScanError("需要常规源码文件")
        raw = path.read_bytes()
    except OSError as exc:
        raise FileScanError(f"读取失败: {exc.strerror or exc}") from exc
    utf16 = raw.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE))
    if not utf16 and b"\0" in raw[:8192]:
        raise FileScanError("源码前 8192 字节含 NUL（二进制或未知编码），拒绝按空内容扫描")
    try:
        if utf16:
            return raw.decode("utf-16").replace("\r\n", "\n")
        try:
            return raw.decode("utf-8-sig").replace("\r\n", "\n")
        except UnicodeDecodeError:
            # Legacy projects in the scanner regression suite include GBK files.
            return raw.decode("gbk").replace("\r\n", "\n")
    except UnicodeDecodeError as exc:
        raise FileScanError(f"源码解码失败: {exc}") from exc


def result_status(findings: list[dict], errors: list[dict], scanned: int) -> str:
    if errors or scanned == 0:
        return "error"
    return "dirty" if findings else "clean"
