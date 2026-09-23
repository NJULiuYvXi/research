#!/usr/bin/env bash
# ============================================================================
#  GraphLocator 统一入口（Ubuntu / 任意 Linux / WSL）
#  对应 Windows 下的 utils/env_run.bat
# ============================================================================
#  用法：
#      ./run.sh graphlocator.py --help
#      ./run.sh ../utils/linux/verify_env.py       # Ubuntu 环境自检
#
#  它会自动搞定三件事：
#   1. 找到虚拟环境（兼容"仓库就在根目录""仓库在 ./src/ 或 ./code/ 下"几种布局）
#   2. 加载同目录的 keys.env（如果存在）
#   3. 把代码根目录加进 PYTHONPATH，并把工作目录切进去
#      —— 因为代码里用的是 ./datasets/... 这类相对路径
# ============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# 从脚本所在目录向上找，定位含 graphlocator.py 的代码根
find_repo_root() {
  local d="$1"
  while [ -n "$d" ] && [ "$d" != "/" ]; do
    if [ -f "$d/graphlocator.py" ]; then printf '%s' "$d"; return 0; fi
    if [ -f "$d/src/graphlocator.py" ]; then printf '%s' "$d/src"; return 0; fi
    if [ -f "$d/code/graphlocator.py" ]; then printf '%s' "$d/code"; return 0; fi
    d="$(dirname "$d")"
  done
  return 1
}

if ! REPO_ROOT="$(find_repo_root "$SCRIPT_DIR")"; then
  echo "[ERROR] 从 $SCRIPT_DIR 向上找不到 graphlocator.py。" >&2
  echo "        请把 run.sh 放在项目里，或先运行 bash utils/linux/setup_ubuntu.sh" >&2
  exit 1
fi
REPO_PARENT="$(dirname "$REPO_ROOT")"

# --- 虚拟环境 ---------------------------------------------------------------
PY=""
for cand in "$REPO_ROOT/.venv/bin/python" "$REPO_PARENT/.venv/bin/python" \
            "$REPO_ROOT/.venv/Scripts/python.exe" "$REPO_PARENT/.venv/Scripts/python.exe"; do
  if [ -x "$cand" ]; then PY="$cand"; break; fi
done
if [ -z "$PY" ]; then
  echo "[ERROR] 找不到虚拟环境。" >&2
  echo "        先运行: bash utils/linux/setup_ubuntu.sh" >&2
  exit 1
fi

# --- API Key ----------------------------------------------------------------
for kf in "$SCRIPT_DIR/keys.env" "$REPO_PARENT/keys.env" "$REPO_ROOT/keys.env"; do
  if [ -f "$kf" ]; then
    set -a
    # shellcheck disable=SC1090
    . "$kf"
    set +a
    break
  fi
done

# --- 运行 ------------------------------------------------------------------
export PYTHONPATH="$REPO_ROOT${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONUTF8=1
export PYTHONIOENCODING=utf-8

cd "$REPO_ROOT"
exec "$PY" "$@"
