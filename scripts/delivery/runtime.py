"""Resolve a manifest into the files shared by a release and its installer."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path, PureWindowsPath

SKILL_NAME_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
VERSION_RE = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?")
EXCLUDED_DIRS = frozenset(
    {"node_modules", ".git", "dist", "coverage", ".spec", "test-results", "playwright-report"}
)
EXCLUDED_FILES = frozenset({"package-lock.json"})
INSTALL_SUPPORT = (
    "scripts/delivery/__init__.py",
    "scripts/delivery/install.py",
    "scripts/delivery/operations.py",
    "scripts/delivery/runtime.py",
)
Files = list[tuple[Path, str]]


class PreconditionError(Exception):
    """Invalid source, manifest or argument (exit 2)."""


class CollectionError(PreconditionError):
    """The runtime cannot be staged (installer exit 1, builder exit 2)."""


def reject_mounts(directory: Path) -> None:
    """Never remove a subtree containing mounts, including same-device Linux binds."""
    if sys.platform == "linux":
        rows = Path("/proc/self/mountinfo").read_bytes().splitlines()
        if not rows:
            raise PreconditionError("无法核实挂载信息，拒绝删除旧目录")
        for row in rows:
            fields = row.split()
            if len(fields) < 7 or not fields[4].startswith(b"/"):
                raise PreconditionError("挂载信息不完整，拒绝删除旧目录")
            name = re.sub(rb"\\([0-3][0-7]{2})", lambda m: bytes([int(m[1], 8)]), fields[4])
            mount = Path(os.fsdecode(name))
            if directory == mount or directory in mount.parents:
                raise PreconditionError(f"旧目录含挂载点，不能自动删除: {mount}")

    def check(folder: Path) -> None:
        mounted = os.path.ismount(folder) if os.name == "nt" else folder.is_mount()
        if mounted:
            raise PreconditionError(f"旧目录含挂载点，不能自动删除: {folder}")
        for child in folder.iterdir():
            if not child.is_symlink() and child.is_dir():
                check(child)

    check(directory)


def is_forbidden(name: str) -> bool:
    return name in (".DS_Store", "__pycache__") or name.endswith((".pyc", ".pyo"))


def excluded_dir(name: str) -> bool:
    return name in EXCLUDED_DIRS or name.startswith(".umi")


def validate_path(entry: str) -> None:
    # Paths are POSIX relative names, including when the zip is unpacked on Windows.
    if (
        not isinstance(entry, str)
        or not entry
        or "\\" in entry
        or ":" in entry
        or any(ord(c) < 32 for c in entry)
        or PureWindowsPath(entry).drive
        or any(part in ("", ".", "..") for part in entry.split("/"))
    ):
        raise PreconditionError(f"runtime 路径非法: {entry!r}")


def check_source(root: Path, entry: str) -> Path:
    """Check every component, including directories replaced since git add."""
    path = root
    for part in entry.split("/"):
        path = path / part
        if path.is_symlink():
            raise CollectionError(f"源路径包含 symlink，拒绝: {path}")
    if not path.is_file() and not path.is_dir():
        raise PreconditionError(f"源文件缺失或类型非法: {entry}")
    return path


def validate_entries(root: Path, entries: list[str]) -> None:
    seen = {"manifest.json"}
    for entry in entries:
        validate_path(entry)
        if entry in seen:
            raise PreconditionError(f"runtime 条目重叠: {entry}")
        seen.add(entry)
    for entry in entries:
        if any(parent.as_posix() in seen for parent in Path(entry).parents):
            raise PreconditionError(f"runtime 条目重叠: {entry}")
        path = root / entry
        try:
            path.resolve().relative_to(root.resolve())
        except (RuntimeError, ValueError) as exc:
            raise PreconditionError(f"runtime 条目越出源根或循环链接: {entry}") from exc
        if not path.exists():
            raise PreconditionError(f"runtime 条目缺失: {entry}")
    if "SKILL.md" not in seen or not (root / "SKILL.md").is_file():
        raise PreconditionError("runtime 必须包含 SKILL.md 文件")


def unique_fields(pairs: list[tuple[str, object]]) -> dict:
    data = dict(pairs)
    if len(data) != len(pairs):
        raise PreconditionError("manifest.json 含重复字段")
    return data


def read_manifest(root: Path) -> dict:
    path = check_source(root, "manifest.json")
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_fields)
    except (OSError, ValueError, RecursionError) as exc:
        raise PreconditionError(f"manifest.json 无法读取或解析: {exc}") from exc
    if (
        not isinstance(manifest, dict)
        or type(manifest.get("schemaVersion")) is not int
        or manifest["schemaVersion"] != 2
    ):
        raise PreconditionError("manifest schema 非法: 需要 schemaVersion 为 2 的对象")
    return manifest


def load_manifest(root: Path, *, installing: bool = False) -> dict:
    manifest = read_manifest(root)
    skill = manifest.get("skill")
    if not isinstance(skill, str) or not SKILL_NAME_RE.fullmatch(skill):
        raise PreconditionError("manifest schema 非法: skill 必须为小写连字符名")
    # Legacy install sources may omit the release version entirely.
    version = manifest.get("version")
    if (not installing or "version" in manifest) and (
        not isinstance(version, str) or not VERSION_RE.fullmatch(version)
    ):
        raise PreconditionError("manifest schema 非法: version 必须为 X.Y.Z 形式")
    entries = manifest.get("runtime")
    if not isinstance(entries, list) or not entries:
        raise PreconditionError("manifest schema 非法: runtime 必须为非空数组")
    validate_entries(root, entries)
    return manifest


def git_output(root: Path, *args: str) -> bytes | None:
    """Only an unavailable git or an absent worktree can select filesystem mode."""
    try:
        result = subprocess.run(
            ["git", "-C", str(root), *args],
            check=False,
            capture_output=True,
            timeout=30,
            env={**os.environ, "LC_ALL": "C", "GIT_LITERAL_PATHSPECS": "1"},
        )
    except FileNotFoundError:
        if args[0] != "ls-files":
            return None
        raise PreconditionError("git ls-files 不可用，拒绝切换收集模式") from None
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise PreconditionError(f"git {args[0]} 执行失败或超时") from exc
    if result.returncode == 0:
        return result.stdout
    if result.returncode == 1 and (
        args[0] == "config" or args == ("rev-parse", "--verify", "--quiet", "HEAD")
    ):
        return None  # No configured remotes or no first commit yet.
    if args[0] in ("rev-parse", "tag") and b"not a git repository" in result.stderr:
        return None
    raise PreconditionError(f"git {args[0]} 失败（退出码 {result.returncode}）")


def split_nul(raw: bytes | None) -> list[str]:
    return [os.fsdecode(item) for item in (raw or b"").split(b"\0") if item]


def tracked_files(root: Path, *, installing: bool = False) -> set[str] | None:
    top = git_output(root, "rev-parse", "--show-toplevel")
    if top is None:
        return None
    if not installing and Path(os.fsdecode(top).rstrip("\n")).resolve() != root.resolve():
        return None
    # Git lists names relative to -C. An untracked archive in another repo
    # must still be usable, while a tracked monorepo subdirectory is filtered.
    tracked = set(split_nul(git_output(root, "ls-files", "-z", "--", ".")))
    if installing and "SKILL.md" not in tracked:
        if tracked:
            raise PreconditionError("Git 源仅部分受跟踪，SKILL.md 未被 git 跟踪")
        return None
    return tracked


def walk_files(directory: Path) -> list[str]:
    """scandir via iterdir propagates access failures instead of dropping subtrees."""

    def visit(folder: Path) -> list[str]:
        files = []
        for child in sorted(folder.iterdir()):
            if child.is_symlink():
                raise CollectionError(f"runtime 目录内发现 symlink: {child}")
            if child.is_dir():
                if not excluded_dir(child.name) and child.name != "__pycache__":
                    files.extend(visit(child))
            else:
                files.append(child.relative_to(directory).as_posix())
        return files

    return visit(directory)


def include(rel: str, installing: bool) -> bool:
    parts = rel.split("/")
    if any(excluded_dir(part) for part in parts[:-1]) or parts[-1] in EXCLUDED_FILES:
        return False
    if any(is_forbidden(part) for part in parts):
        if installing:
            return False
        raise CollectionError(f"runtime 命中 FORBIDDEN 名单: {rel}")
    return True


def collect_dir_files(
    directory: Path, prefix: str, tracked: set[str] | None = None, *, installing: bool = False
) -> Files:
    base = prefix + "/"
    if tracked is None:
        paths = [base + name for name in walk_files(directory)]
    else:
        paths = sorted(rel for rel in tracked if rel.startswith(base))
    selected = []
    for rel in paths:
        validate_path(rel)
        if not include(rel, installing):
            continue
        path = check_source(directory, rel[len(base) :])
        if not path.is_file():
            raise CollectionError(f"runtime 不是常规文件: {rel}")
        selected.append((path, rel))
    if not selected:
        reason = "没有已跟踪文件" if tracked is not None else "没有可交付文件"
        raise CollectionError(f"runtime 条目零产出（{reason}）: {prefix}")
    return selected


def gather_runtime(root: Path, runtime: list[str], *, installing: bool = False) -> Files:
    sources = {entry: check_source(root, entry) for entry in runtime}
    directories = [name for name, path in sources.items() if path.is_dir()]
    tracked = tracked_files(root, installing=installing)
    if tracked is not None:
        missing = sorted(set(sources) - set(directories) - tracked)
        if missing:
            raise PreconditionError(
                f"runtime 文件未被 git 跟踪（先 git add）: {', '.join(missing[:10])}"
            )
        if directories:
            pending = git_output(
                root, "ls-files", "-z", "--others", "--exclude-standard", "--", *directories
            )
            stray = sorted(split_nul(pending))
            if stray:
                raise CollectionError(f"runtime 内有未跟踪且未忽略的文件: {', '.join(stray[:10])}")
    elif directories and not installing:
        print("NOTE: 未使用 git 顶层索引，按文件系统收集（.gitignore 不生效）", file=sys.stderr)
    files = []
    for entry, path in sources.items():
        if path.is_dir():
            files.extend(collect_dir_files(path, entry, tracked, installing=installing))
        elif include(entry, installing):
            files.append((path, entry))
        else:
            raise CollectionError(f"runtime 条目零产出: {entry}")
    return files


def copy_runtime(root: Path, files: Files, target: Path) -> None:
    for source, rel in [*files, (root / "manifest.json", "manifest.json")]:
        destination = target / rel
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination, follow_symlinks=False)
        if destination.is_symlink():
            raise CollectionError(f"复制时源文件变为 symlink: {rel}")
