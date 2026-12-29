#!/usr/bin/env bash
# Archive and checkout entry point. Never run code from --skill-dir.
set -eu

root="$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd -P)"
installer="$root/scripts/delivery/install.py"
if [ ! -f "$installer" ]; then
  printf '%s\n' 'ERROR: 缺少 scripts/delivery/，请完整解包后运行安装器。' >&2
  exit 2
fi
if ! command -v python3 >/dev/null 2>&1; then
  printf '%s\n' 'ERROR: 需要 python3 >= 3.9。' >&2
  exit 2
fi
exec python3 -I -B "$installer" "$@"
