"""Shared I/O, traversal and report contracts for the two source scanners."""

from __future__ import annotations

import codecs
import json
import os
import stat
from collections.abc import Callable, Iterable, Iterator, Set
from pathlib import Path
from typing import TypeVar

from checks.io import cli_error as cli_error


class FileScanError(Exception):
    """A file could not be read or parsed. Continue with an incomplete result."""


class UsageError(Exception):
    """Invalid scanner input or configuration."""


COMMON_EXCLUDED_DIRS = frozenset({"node_modules", "dist", "coverage"})
SNIPPET_MAX_CHARS = 120
T = TypeVar("T")


def resolve_target(path: Path) -> Path:
    try:
        target = path.resolve()
        if not target.exists():
            raise UsageError(f"目标路径不存在: {target}")
        return target
    except (OSError, RuntimeError) as exc:
        raise UsageError(f"目标路径无法访问: {path}: {exc}") from exc


def iter_files(root: Path, excluded_dirs: Set[str], errors: list[dict]) -> Iterator[Path]:
    """Keep stable traversal order and record unreadable subtrees in the report."""

    def report_error(exc: OSError) -> None:
        errors.append(
            {"path": str(exc.filename or root), "error": f"遍历失败: {exc.strerror or exc}"}
        )

    if root.is_file():
        yield root
        return
    for directory, dirs, names in os.walk(root, onerror=report_error):
        dirs[:] = sorted(
            d
            for d in dirs
            if d not in COMMON_EXCLUDED_DIRS and d not in excluded_dirs and not d.startswith(".umi")
        )
        for name in sorted(names):
            yield Path(directory) / name


def iter_targets(
    root: Path,
    excluded_dirs: Set[str],
    errors: list[dict],
    classify: Callable[[Path], T | None],
    max_bytes: int | None = None,
) -> Iterator[tuple[Path, T]]:
    single = root.is_file()
    for path in iter_files(root, excluded_dirs, errors):
        kind = classify(path)
        if kind is None:
            continue
        if max_bytes is not None and not single:
            try:
                if path.stat().st_size > max_bytes:
                    continue
            except OSError as exc:
                errors.append({"path": str(path), "error": f"读取文件属性失败: {exc}"})
                continue
        yield path, kind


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


def scan_targets(
    targets: Iterable[tuple[Path, T]],
    errors: list[dict],
    reader: Callable[[Path], str],
    scan_file: Callable[[Path, T, str, list[dict]], None],
) -> tuple[list[dict], list[dict], int]:
    findings: list[dict] = []
    scanned = 0
    for path, kind in targets:
        scanned += 1
        try:
            scan_file(path, kind, reader(path), findings)
        except FileScanError as exc:
            errors.append({"path": str(path), "error": str(exc)})
    return findings, errors, scanned


def result_status(findings: list[dict], errors: list[dict], scanned: int) -> str:
    if errors or scanned == 0:
        return "error"
    return "dirty" if findings else "clean"


def group_findings(findings: list[dict]) -> dict[str, list[dict]]:
    groups: dict[str, list[dict]] = {}
    for finding in findings:
        groups.setdefault(finding["rule_id"], []).append(finding)
    return groups


def report_counts(groups: dict[str, list[dict]]) -> dict[str, int]:
    return {rule_id: len(items) for rule_id, items in groups.items()}


def report_footer(scanned: int, counts: dict[str, int], status: str) -> list[str]:
    detail = ", ".join(f"{rule_id}={count}" for rule_id, count in counts.items())
    return [
        f"scanned: {scanned} files",
        f"findings: {sum(counts.values())} ({detail or 'none'})",
        f"RESULT: {status}",
    ]


def emit_report(
    findings: list[dict],
    errors: list[dict],
    scanned: int,
    as_json: bool,
    render: Callable[[list[dict], list[dict], int, str], str],
    blocking: list[dict] | None = None,
    json_findings: list[dict] | None = None,
) -> int:
    status = result_status(findings if blocking is None else blocking, errors, scanned)
    if as_json:
        print(
            json.dumps(
                {
                    "status": status,
                    "scanned": scanned,
                    "counts": report_counts(group_findings(findings)),
                    "findings": findings if json_findings is None else json_findings,
                    "errors": errors,
                },
                ensure_ascii=False,
            )
        )
    else:
        print(render(findings, errors, scanned, status))
    return {"clean": 0, "dirty": 1}.get(status, 2)
