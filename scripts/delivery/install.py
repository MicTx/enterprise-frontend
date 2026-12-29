"""Transactional installer. Load helpers only from the trusted installer directory."""

from __future__ import annotations

import argparse
import shutil
import sys
import tempfile
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from delivery.operations import exclusive, handle_interrupts, sha256_of
from delivery.runtime import (
    CollectionError,
    Files,
    PreconditionError,
    copy_runtime,
    gather_runtime,
    load_manifest,
    read_manifest,
    reject_mounts,
)

SKILL_NAME = "enterprise-frontend"
DEFAULT_SOURCE = Path(__file__).resolve().parents[2] / SKILL_NAME
Fingerprint = dict[str, str]


class InstallParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        self.exit(2, f"ERROR: 未知选项或参数错误: {message}\n{self.format_help()}")


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = InstallParser(
        prog="./install.sh",
        allow_abbrev=False,
        usage="用法: ./install.sh <目标目录> [选项]",
        description="依赖 bash >= 3.2、python3 >= 3.9。只安装到指定目录。",
        epilog="退出码: 0 成功或已最新，1 安装失败，2 用法或前置校验失败。",
    )
    parser.add_argument("target", metavar="目标目录")
    parser.add_argument(
        "--skill-dir", default=str(DEFAULT_SOURCE), help="源目录，默认使用归档内的 enterprise-frontend/"
    )
    parser.add_argument("--force", action="store_true", help="内容相同也替换")
    parser.add_argument("--no-backup", action="store_true", help="装后校验成功才删除旧版备份")
    parser.add_argument("--dry-run", action="store_true", help="校验来源并预览，不写盘")
    args = parser.parse_args(argv)
    if not args.target or not args.skill_dir:
        parser.error("目录不能为空")
    return args


def check_target(target: Path, current: Path) -> None:
    if target.exists() and not target.is_dir():
        raise PreconditionError(f"目标不是目录: {target}")
    if current.is_symlink() or (current.exists() and not current.is_dir()):
        raise PreconditionError(f"安装落点必须是普通目录，拒绝文件或 symlink: {current}")


def check_existing(current: Path, source: Path, *, discard: bool) -> None:
    if not current.is_dir():
        return
    if current.samefile(source) or any(current.samefile(parent) for parent in source.parents):
        raise PreconditionError(f"安装落点与源目录重叠: {current}")
    if not any(current.iterdir()):
        return
    marker = current / "SKILL.md"
    manifest = current / "manifest.json"
    if not discard and (marker.is_file() or manifest.is_file()):
        return  # A damaged installation can be replaced with its backup intact.
    if manifest.is_symlink() or not manifest.is_file():
        raise PreconditionError(f"无法确认既有目录归属，拒绝替换: {current}")
    data = read_manifest(current)
    if (
        data.get("skill") != SKILL_NAME
        or not isinstance(data.get("runtime"), list)
        or "SKILL.md" not in data["runtime"]
    ):
        raise PreconditionError(f"无法确认旧安装，保留原目录: {current}")
    if discard:
        reject_mounts(current)


def plan(source: Path, target: Path, *, discard: bool) -> Files:
    if source == target or source in target.parents or target in source.parents:
        raise PreconditionError("目标与源相同或互为祖先/后代")
    check_target(target, target / SKILL_NAME)
    check_existing(target / SKILL_NAME, source, discard=discard)
    manifest = load_manifest(source, installing=True)
    if manifest["skill"] != SKILL_NAME:
        raise PreconditionError(f"manifest.skill 必须为 {SKILL_NAME}")
    return gather_runtime(source, manifest["runtime"], installing=True)


def fingerprint(root: Path) -> Fingerprint | None:
    """Compare bytes without following links or opening pipes in the old tree."""
    entries = {}
    for child in root.iterdir():
        if child.is_symlink():
            return None
        if child.is_file():
            entries[child.name] = sha256_of(child)
        elif child.is_dir():
            nested = fingerprint(child)
            if not nested:
                return None
            entries.update({f"{child.name}/{name}": value for name, value in nested.items()})
        else:
            return None
    return entries


def verify_install(current: Path, expected: Fingerprint) -> None:
    if current.is_symlink() or fingerprint(current) != expected:
        raise OSError(f"装后校验失败: {current}")


def switch(candidate: Path, current: Path, backup: Path, expected: Fingerprint) -> None:
    """Undo only our own renames, even if a signal followed a successful rename."""
    if backup.exists() or backup.is_symlink():
        raise OSError(f"备份路径已占用: {backup}")
    had_old = current.exists()
    identity = candidate.stat()
    try:
        if had_old:
            current.rename(backup)
        candidate.rename(current)
        verify_install(current, expected)
    except BaseException as error:
        try:
            if not candidate.exists() and current.exists() and not current.is_symlink():
                installed = current.stat()
                if (installed.st_dev, installed.st_ino) == (identity.st_dev, identity.st_ino):
                    current.rename(candidate)
            if had_old and backup.exists():
                if current.exists() or current.is_symlink():
                    raise OSError(f"安装落点已占用: {current}")
                backup.rename(current)
                print("已回滚旧安装。", file=sys.stderr)
        except OSError as rollback:
            raise OSError(f"{error}；回滚失败: {rollback}；检查旧安装备份: {backup}") from error
        raise


def install(source: Path, current: Path, files: Files, args: argparse.Namespace) -> None:
    target = current.parent
    target.mkdir(parents=True, exist_ok=True)
    with exclusive(target), tempfile.TemporaryDirectory(prefix=".install-staging.", dir=target) as temp:
        check_target(target, current)
        check_existing(current, source, discard=args.no_backup)
        candidate = Path(temp) / SKILL_NAME
        backup = target / f".install-backup.{SKILL_NAME}.{Path(temp).suffix[1:]}"
        expected = {rel: sha256_of(path) for path, rel in files}
        expected["manifest.json"] = sha256_of(source / "manifest.json")
        copy_runtime(source, files, candidate)
        if fingerprint(candidate) != expected:
            raise OSError("暂存内容与来源不一致，安装已停止")
        if current.exists() and not args.force and fingerprint(current) == expected:
            print("already up to date")
            return
        switch(candidate, current, backup, expected)
        print(f"installed: {current}")
        if backup.exists():
            if args.no_backup:
                try:
                    reject_mounts(backup)
                    shutil.rmtree(backup)
                except (OSError, PreconditionError) as exc:
                    raise OSError(f"新版已校验，清理备份失败: {backup} ({exc})") from exc
            else:
                print(f"backup: {backup}")


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        with handle_interrupts():
            source = Path(args.skill_dir).resolve()
            target = Path(args.target).resolve()
            current = target / SKILL_NAME
            files = plan(source, target, discard=args.no_backup)
            if args.dry_run:
                print(f"dry-run: {source} → {current}（{len(files) + 1} 个文件，未写盘）")
                if current.exists():
                    print("校验成功后删除备份" if args.no_backup else "替换时保留旧版备份")
            else:
                install(source, current, files, args)
    except (CollectionError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    except (PreconditionError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
