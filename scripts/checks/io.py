"""Shared file contracts. Callers choose the appropriate diagnostic and exit code."""

from __future__ import annotations

import hashlib
import json
import math
import os
import stat
import sys
import tempfile
from pathlib import Path, PureWindowsPath
from typing import BinaryIO, NoReturn


def safe_relative_path(value: object) -> str | None:
    """Accept portable slash-separated paths without traversal or empty parts."""
    if not isinstance(value, str) or not value.strip():
        return None
    if (
        "\\" in value
        or ":" in value
        or value.startswith(("/", "~"))
        or PureWindowsPath(value).drive
    ):
        return None
    if not value.isprintable():
        return None
    if any(part in {"", ".", ".."} for part in value.split("/")):
        return None
    return value


def is_schema_v1(value: object) -> bool:
    return type(value) is int and value == 1


def _unique_fields(pairs: list[tuple[str, object]]) -> dict:
    obj = dict(pairs)
    if len(pairs) != len(obj):
        raise ValueError("JSON 含重复字段")
    return obj


def _invalid_number(value: str) -> NoReturn:
    raise ValueError("JSON 含非有限数值")


def _finite_float(value: str) -> float:
    number = float(value)
    if not math.isfinite(number):
        _invalid_number(value)
    return number


def loads_json(text: str) -> object:
    """Reject ambiguous inputs instead of silently accepting the last duplicate key."""
    try:
        return json.loads(
            text,
            object_pairs_hook=_unique_fields,
            parse_constant=_invalid_number,
            parse_float=_finite_float,
        )
    except RecursionError as exc:
        raise ValueError("JSON 嵌套过深") from exc


def read_json(path: Path) -> object:
    return loads_json(path.read_text(encoding="utf-8"))


def sha256_stream(stream: BinaryIO) -> str:
    digest = hashlib.sha256()
    for block in iter(lambda: stream.read(1 << 20), b""):
        digest.update(block)
    return digest.hexdigest()


def sha256_of(path: Path) -> str:
    with path.open("rb") as stream:
        return sha256_stream(stream)


def write_atomic(path: Path, text: str) -> None:
    """Replace a generated document on the same volume, preserving its permissions."""
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        previous = path.lstat()
    except FileNotFoundError:
        previous = None
    if previous is not None and (not stat.S_ISREG(previous.st_mode) or previous.st_nlink != 1):
        raise OSError(f"输出路径必须是无链接的普通文件: {path}")
    with tempfile.TemporaryDirectory(dir=path.parent, prefix=f".{path.name}.") as staging:
        staged = Path(staging) / path.name
        staged.write_bytes(text.encode("utf-8"))
        with staged.open("rb") as stream:
            if previous is not None:
                staged.chmod(previous.st_mode & 0o777)
            os.fsync(stream.fileno())
        os.replace(staged, path)


def cli_error(message: str, as_json: bool) -> int:
    if as_json:
        print(json.dumps({"status": "error", "error": message}, ensure_ascii=False))
    else:
        print(f"ERROR: {message}", file=sys.stderr)
    return 2
