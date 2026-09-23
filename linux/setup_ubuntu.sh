#!/usr/bin/env bash
# ============================================================================
#  GraphLocator on WSL / Ubuntu  —— 一把梭环境安装脚本
# ============================================================================
#  在 WSL 的 Ubuntu 里执行：
#      bash setup_ubuntu.sh
#
#  可选环境变量：
#      TARGET=/home/you/GraphLocator   安装到哪（默认 $HOME/GraphLocator）
#      SRC_DIR=/mnt/c/...              不从 GitHub 克隆，改用本地已有的一份拷贝
#      PY=/usr/bin/python3.12          指定解释器（默认自动挑 >=3.10 的 python3）
#      SKIP_TORCH=1                    不装 torch（eval_metric.py 会 import 不了，其它功能正常）
#      USE_UV=0                        强制不用 uv，走 python3 -m venv
#      PIP_INDEX=https://pypi.tuna.tsinghua.edu.cn/simple   换国内源
# ============================================================================

# --- 自我保护：脚本如果是 CRLF 换行，先转成 LF 再重新执行 --------------------
# （从 Windows 侧拷过来的 .sh 经常带 \r，bash 会报 "$'\r': command not found"）
if grep -q $'\r' "${BASH_SOURCE[0]}" 2>/dev/null; then
  _tmp="$(mktemp)"
  sed 's/\r$//' "${BASH_SOURCE[0]}" > "$_tmp"
  echo "[INFO] 检测到 CRLF 换行，已自动转成 LF 并重新执行"
  exec bash "$_tmp" "$@"
fi

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

REPO_URL="https://github.com/oceaneLIU/GraphLocator.git"
TARGET="${TARGET:-$HOME/GraphLocator}"
SRC_DIR="${SRC_DIR:-}"
PY="${PY:-}"
SKIP_TORCH="${SKIP_TORCH:-0}"
USE_UV="${USE_UV:-auto}"
PIP_INDEX="${PIP_INDEX:-}"

# 项目里放辅助脚本的目录名
AUX_DIR="linux"

C_B=$'\033[1;34m'; C_G=$'\033[1;32m'; C_Y=$'\033[1;33m'; C_R=$'\033[1;31m'; C_0=$'\033[0m'
step() { printf '\n%s==> %s%s\n' "$C_B" "$*" "$C_0"; }
ok()   { printf '%s  [OK] %s%s\n'   "$C_G" "$*" "$C_0"; }
warn() { printf '%s  [!!] %s%s\n'   "$C_Y" "$*" "$C_0"; }
die()  { printf '\n%s  [ERROR] %s%s\n' "$C_R" "$*" "$C_0" >&2; exit 1; }

# ---------------------------------------------------------------- 0. 环境体检
step "0/6 环境体检"

[ "$(uname -s)" = "Linux" ] || die "这个脚本要在 WSL 的 Linux 里跑，当前是 $(uname -s)。"

if grep -qiE 'microsoft|wsl' /proc/version 2>/dev/null; then
  ok "运行在 WSL（$(grep -o 'WSL[0-9]*' /proc/version | head -1)）"
else
  warn "没检测到 WSL 特征，但仍是 Linux，继续。"
fi
[ -n "${WSL_DISTRO_NAME:-}" ] && ok "发行版：$WSL_DISTRO_NAME"
ok "内核 $(uname -r) / 架构 $(uname -m)"

[ "$(uname -m)" = "x86_64" ] || die \
  "官方自带的 languages-linux-x86_64.so 只支持 x86_64，当前是 $(uname -m)。"

FREE_GB="$(df -BG --output=avail "$HOME" 2>/dev/null | tail -1 | tr -dc '0-9')"
FREE_GB="${FREE_GB:-0}"
if [ "$FREE_GB" -lt 40 ] 2>/dev/null; then
  warn "HOME 所在分区只剩 ${FREE_GB} GB。装环境够用，但跑数据集要几十 GB（--repo_playground）。"
else
  ok "HOME 剩余空间：${FREE_GB} GB"
fi

# ---------------------------------------------------------------- 1. 系统依赖
step "1/6 检查系统依赖 (git / curl / 编译器)"

NEED_APT=()
command -v git >/dev/null 2>&1 || NEED_APT+=(git)
command -v curl >/dev/null 2>&1 || NEED_APT+=(curl)
if ! command -v cc >/dev/null 2>&1 && ! command -v gcc >/dev/null 2>&1; then
  NEED_APT+=(build-essential)
fi

if [ "${#NEED_APT[@]}" -gt 0 ]; then
  warn "缺少：${NEED_APT[*]}"
  if command -v sudo >/dev/null 2>&1; then
    echo "    需要 sudo 安装（会提示输密码）..."
    sudo apt-get update -qq
    sudo apt-get install -y "${NEED_APT[@]}"
    ok "系统依赖装好了"
  else
    die "缺 ${NEED_APT[*]} 且没有 sudo。请手动执行：apt-get install -y ${NEED_APT[*]}"
  fi
else
  ok "git / curl / 编译器都齐了（$(cc --version 2>/dev/null | head -1 | cut -c1-45)）"
fi

# ---------------------------------------------------------------- 2. Python
step "2/6 准备 Python (>= 3.10) 与虚拟环境"

ensure_venv_module() {
  "$1" -c 'import venv, ensurepip' >/dev/null 2>&1 && return 0
  warn "$1 缺少 venv/ensurepip 模块"
  command -v sudo >/dev/null 2>&1 || return 1
  sudo apt-get install -y python3-venv python3-pip >/dev/null || return 1
  "$1" -c 'import venv, ensurepip' >/dev/null 2>&1
}

UV_BIN=""
if [ "$USE_UV" != "0" ]; then
  if command -v uv >/dev/null 2>&1; then
    UV_BIN="$(command -v uv)"
  elif [ -x "$HOME/.local/bin/uv" ]; then
    UV_BIN="$HOME/.local/bin/uv"
  else
    echo "    尝试安装 uv（自带独立 Python，不需要 sudo）..."
    curl -LsSf https://astral.sh/uv/install.sh 2>/dev/null | sh >/dev/null 2>&1 || true
    [ -x "$HOME/.local/bin/uv" ] && UV_BIN="$HOME/.local/bin/uv"
    [ -z "$UV_BIN" ] && warn "uv 装不上（大概是网络问题），退回系统 python3"
  fi
fi
[ -n "$UV_BIN" ] && ok "用 uv：$UV_BIN"

if [ -z "$PY" ] && [ -n "$UV_BIN" ]; then
  PY="$("$UV_BIN" python find 3.12 2>/dev/null || true)"
  if [ -z "$PY" ]; then
    echo "    让 uv 拉一个独立的 Python 3.12 ..."
    "$UV_BIN" python install 3.12 >/dev/null 2>&1 || warn "uv python install 失败，退回系统 python3"
    PY="$("$UV_BIN" python find 3.12 2>/dev/null || true)"
  fi
fi

if [ -z "$PY" ]; then
  for c in python3.13 python3.12 python3.11 python3.10 python3; do
    command -v "$c" >/dev/null 2>&1 || continue
    v="$("$c" -c 'import sys;print("%d%02d"%sys.version_info[:2])' 2>/dev/null || echo 0)"
    if [ "$v" -ge 310 ] 2>/dev/null; then PY="$(command -v "$c")"; break; fi
  done
fi
[ -n "$PY" ] || die "找不到 Python >= 3.10。请先 apt install python3 python3-venv，或用 PY=... 指定。"

PYVER_STR="$("$PY" -c 'import sys;print(".".join(map(str,sys.version_info[:3])))')"
ok "使用解释器：$PY  (Python $PYVER_STR)"

# ---------------------------------------------------------------- 3. 代码
step "3/6 准备代码"

if [ -n "$SRC_DIR" ]; then
  [ -d "$SRC_DIR" ] || die "SRC_DIR 不存在：$SRC_DIR"
  echo "    从本地拷贝：$SRC_DIR"
  mkdir -p "$TARGET"
  tar -C "$SRC_DIR" --exclude='__pycache__' --exclude='*.pyc' -cf - . | tar -C "$TARGET" -xf -
  ok "拷贝完成 -> $TARGET"
elif [ -d "$TARGET/.git" ]; then
  echo "    已存在，拉取更新：$TARGET"
  git -C "$TARGET" pull --ff-only || warn "pull 失败，继续用现有代码"
else
  echo "    克隆 $REPO_URL -> $TARGET"
  if ! git clone --depth 1 "$REPO_URL" "$TARGET"; then
    die "克隆失败。GitHub 连不上就先在 Ubuntu 里配代理，或用本地副本：
    SRC_DIR=/mnt/c/Users/a/WorkBuddy/2026-09-15-15-04-12/GraphLocator/code bash setup_ubuntu.sh"
  fi
fi
ok "代码就绪 -> $TARGET"

# 关键：还原成官方原版（丢掉 Windows 专用补丁，Linux 上根本不需要它）
if [ -d "$TARGET/.git" ]; then
  git -C "$TARGET" checkout -- . >/dev/null 2>&1 && ok "已还原为官方原版源码"
fi

TSSO="$TARGET/rdfs/dependency_graph/lib/languages-linux-x86_64.so"
if [ -f "$TSSO" ]; then
  ok "官方 Linux 语言库就位（$(du -h "$TSSO" | cut -f1)，48 种语言，不需要任何补丁）"
else
  warn "找不到 $TSSO —— 自检会失败，可能克隆不完整。"
fi

# ---------------------------------------------------------- 3.5 辅助脚本
mkdir -p "$TARGET/$AUX_DIR"
for f in run.sh verify_env.py keys.env.example setup_ubuntu.sh; do
  if [ -f "$SCRIPT_DIR/$f" ] && [ ! -f "$TARGET/$AUX_DIR/$f" ]; then
    cp "$SCRIPT_DIR/$f" "$TARGET/$AUX_DIR/$f"
  fi
done
# 顺手清掉从 Windows 带过来的 CRLF
for f in "$TARGET/$AUX_DIR/run.sh" "$TARGET/$AUX_DIR/setup_ubuntu.sh"; do
  [ -f "$f" ] && sed -i 's/\r$//' "$f" 2>/dev/null
done
if [ -f "$TARGET/$AUX_DIR/run.sh" ] && [ ! -f "$TARGET/run.sh" ]; then
  cp "$TARGET/$AUX_DIR/run.sh" "$TARGET/run.sh"
  sed -i 's/\r$//' "$TARGET/run.sh" 2>/dev/null
fi
if [ -f "$TARGET/$AUX_DIR/keys.env.example" ] && [ ! -f "$TARGET/keys.env.example" ]; then
  cp "$TARGET/$AUX_DIR/keys.env.example" "$TARGET/keys.env.example"
fi
chmod +x "$TARGET/run.sh" "$TARGET/$AUX_DIR/run.sh" "$TARGET/$AUX_DIR/setup_ubuntu.sh" 2>/dev/null || true
ok "辅助脚本就位（run.sh / verify_env.py / keys.env.example）"

# ---------------------------------------------------------------- 4. venv
step "4/6 建虚拟环境"

VENV_DIR="$TARGET/.venv"
if [ -x "$VENV_DIR/bin/python" ]; then
  ok "复用已有 venv：$VENV_DIR"
elif [ -n "$UV_BIN" ]; then
  "$UV_BIN" venv "$VENV_DIR" --python "$PY" >/dev/null
  ok "venv 创建完成（uv）"
else
  ensure_venv_module "$PY" || die "无法创建 venv：缺少 python3-venv 且没有 sudo。"
  "$PY" -m venv "$VENV_DIR"
  ok "venv 创建完成"
fi

VPY="$VENV_DIR/bin/python"
"$VPY" -m pip install -q --upgrade pip setuptools wheel || warn "升级 pip/setuptools 失败，继续"

# ---------------------------------------------------------------- 5. 依赖
step "5/6 安装 Python 依赖（大约 5-10 分钟）"

PIP_ARGS=(-q)
[ -n "$PIP_INDEX" ] && PIP_ARGS+=(-i "$PIP_INDEX")

# torch 单独处理：requirements 里锁的 2.7.1 在 Linux 上会拉 2 GB+ 的 CUDA 版，
# 而 eval_metric.py 只用 `from torch import Tensor` 做类型标注，CPU 版足够
TMP_REQ="$(mktemp)"
grep -v -E '^(torch|tree_sitter)==' "$TARGET/requirements.txt" > "$TMP_REQ"

echo "    (a) 装除 torch / tree_sitter 之外的依赖 ..."
"$VPY" -m pip install "${PIP_ARGS[@]}" -r "$TMP_REQ"

echo "    (b) 源码编译 tree_sitter==0.20.4（官方没给新 Python 的轮子）..."
"$VPY" -m pip install "${PIP_ARGS[@]}" "tree_sitter==0.20.4"

if [ "$SKIP_TORCH" != "1" ]; then
  echo "    (c) 装 CPU 版 torch==2.7.1 ..."
  if ! "$VPY" -m pip install "${PIP_ARGS[@]}" torch==2.7.1 \
        --index-url https://download.pytorch.org/whl/cpu; then
    warn "torch 装失败。不影响主流程，只是 eval_metric.py 用不了。手动补："
    warn "  $VPY -m pip install torch==2.7.1 --index-url https://download.pytorch.org/whl/cpu"
  fi
else
  warn "按 SKIP_TORCH=1 跳过 torch"
fi
rm -f "$TMP_REQ"

# ---------------------------------------------------------------- 6. 自检
step "6/6 环境自检"

cd "$TARGET"
VERIFY_RC=0
PYTHONPATH="$TARGET" PYTHONUTF8=1 "$VPY" "$AUX_DIR/verify_env.py" || VERIFY_RC=$?

printf '\n%s================================================================%s\n' "$C_B" "$C_0"
if [ "$VERIFY_RC" -eq 0 ]; then
  printf '%s  环境配置完成，自检全部通过%s\n' "$C_G" "$C_0"
else
  printf '%s  环境已安装，但自检有未通过项（见上面输出）%s\n' "$C_Y" "$C_0"
fi
printf '%s================================================================%s\n' "$C_B" "$C_0"
cat <<EOF

下一步（都在 $TARGET 下操作）：

  1) 配 API Key（只有真正调 LLM 才需要；建图和 RDFS 不需要）
       cp keys.env.example keys.env
       vi keys.env

  2) 试跑
       ./run.sh graphlocator.py --help

  3) 跑 SWE-bench Lite
       ./run.sh graphlocator.py \\
           --dataset_name swe_bench_lite --dataset_language python \\
           --model_name gpt-4o-2024-11-20 \\
           --results_dir ./results/swe_bench_lite/gpt4o \\
           --repo_playground \$HOME/repo_playground

  提醒：--repo_playground 会持续 clone 几十个仓库（几十 GB），
        放在 \$HOME 下（ext4 原生盘）比放 /mnt/g 快很多很多。
EOF
exit "$VERIFY_RC"
