"""Markdown conventions shared by the skill router, registry and documentation tests."""

from __future__ import annotations

import re
from collections.abc import Iterator

_HEADING = re.compile(r"^ {0,3}(#{1,6})\s+(.*\S)\s*$")
_FENCE = re.compile(r"^\s*(`{3,}|~{3,})")


def norm(text: str) -> str:
    return re.sub(r"[\W_]+", "", text).lower()


def _prose(text: str) -> Iterator[tuple[int, str]]:
    """Yield zero-based source lines outside fenced code, including longer fences."""
    fence = ""
    for index, line in enumerate(text.splitlines()):
        match = _FENCE.match(line)
        if fence:
            if match and match[1].startswith(fence) and not line[match.end() :].strip():
                fence = ""
        elif match:
            fence = match[1]
        else:
            yield index, line


def strip_fences(text: str) -> str:
    return "\n".join(line for _, line in _prose(text))


def _titles(text: str) -> Iterator[tuple[int, int, str]]:
    for index, line in _prose(text):
        match = _HEADING.match(line)
        if match:
            yield index, len(match[1]), match[2].strip()


def headings(text: str) -> list[tuple[int, str]]:
    return [(level, title) for _, level, title in _titles(text)]


def section(text: str, title: str, level: int = 2) -> str:
    """Keep examples inside a section, ignoring any apparent headings in them."""
    start = None
    for index, depth, name in _titles(text):
        if start is not None and depth <= level:
            return "\n".join(text.splitlines()[start:index])
        if depth == level and name == title:
            start = index + 1
    return "" if start is None else "\n".join(text.splitlines()[start:])


def route_rows(text: str) -> list[str]:
    body = section(section(text, "方法论层"), "按工作面加载", level=3)
    return [line for _, line in _prose(body) if line.startswith("|") and "`references/" in line]
