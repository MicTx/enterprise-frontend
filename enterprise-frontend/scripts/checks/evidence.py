"""Shared validation of paths, digests and versions in visual evidence."""

from __future__ import annotations

import re
import stat
from pathlib import Path

from .io import safe_relative_path

_SHA256 = re.compile(r"[0-9a-fA-F]{64}")


def checked_file(root: Path, relative: str) -> Path:
    """Return a regular file beneath root, rejecting symlinks at every level.

    The supplied root is the trust boundary. Missing paths raise OSError and
    invalid paths or non-regular entries raise ValueError.
    """
    if safe_relative_path(relative) is None:
        raise ValueError("unsafe relative path")
    if stat.S_ISLNK(root.lstat().st_mode):
        raise ValueError(f"symbolic link is not allowed: {root}")
    target = root
    parts = relative.split("/")
    for index, part in enumerate(parts):
        target = target / part
        mode = target.lstat().st_mode
        if stat.S_ISLNK(mode):
            raise ValueError(f"symbolic link is not allowed: {target}")
        if index < len(parts) - 1 and not stat.S_ISDIR(mode):
            raise ValueError(f"not a directory: {target}")
        if index == len(parts) - 1 and not stat.S_ISREG(mode):
            raise ValueError(f"not a regular file: {target}")
    return target


def is_sha256(value: object) -> bool:
    return isinstance(value, str) and _SHA256.fullmatch(value) is not None


def alpha_aware_equal(rgba_a, rgba_b) -> bool:
    """同 RGB 不同 alpha 判不等；三通道输入退化为 RGB 比较。"""
    a, b = tuple(rgba_a), tuple(rgba_b)
    if len(a) == 4 and len(b) == 4:
        return a == b
    return a[:3] == b[:3]
