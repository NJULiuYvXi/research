> ⚠️ **路径说明（2026-09-23 仓库重组后）**
> 本文件记录的是重组**之前**的操作过程，文中旧路径请按下表对照：
>
> | 文中旧路径 | 现在的位置 |
> | --- | --- |
> | `code/` | `src/` |
> | `env_run.bat` / `keys.bat.example` | `tools/` 下 |
> | `linux/` | `tools/linux/` |
> | `ts_build/` | `tools/ts_build/` |
> | `papers_compared/` | `sources/papers/compared/` |
> | 顶层的精读/分析 `*.html`、`*.md` | `docs/GraphLocator/` 下 |
> | 顶层 `fetch_refs.py` 等脚本 | `tools/` 下 |

# 在 WSL / Ubuntu 上跑 GraphLocator

> 这是**推荐路线**：官方支持 Linux，`languages-linux-x86_64.so` 直接用，**不需要任何补丁**，
> 而且 48 种语言的语法解析器都是全的（Windows 那条路线只有 Python + Java）。

---

## 一、一条命令搞定

在本机的 **Ubuntu 24.04** 终端里（Windows 侧路径：`G:\WSL\Ubuntu-24.04-G\`）：

```bash
cd ~
curl -O https://raw.githubusercontent.com/oceaneLIU/GraphLocator/main/README.md   # 只是为了确认能联网
# 把 linux/ 这个目录拷进 Ubuntu（见下方"怎么把脚本送进去"），然后：
bash setup_ubuntu.sh
```

脚本会依次完成：

| 步骤 | 做什么 |
| --- | --- |
| 0 | 体检：确认在 Linux / x86_64、报剩余磁盘 |
| 1 | 缺 `git`/`curl`/编译器就 `apt` 装上（会要 sudo 密码） |
| 2 | 找 Python ≥ 3.10（优先用 `uv` 拉一个独立的 3.12，**不需要 sudo**） |
| 3 | `git clone` 官方仓库到 `~/GraphLocator`，并**还原成原版**（丢掉 Windows 补丁） |
| 4 | 建 `.venv` |
| 5 | 装依赖：`requirements.txt`（排除 torch/tree_sitter）→ 源码编译 `tree_sitter==0.20.4` → CPU 版 torch |
| 6 | 跑 10 项自检 |

### 怎么把脚本送进去

**方式 A（最简单，不用联网拿脚本）** —— 直接从 Windows 侧复制：

```bash
# 在 Ubuntu 里执行
mkdir -p ~/gl-harness
cp -r /mnt/c/Users/a/WorkBuddy/2026-09-15-15-04-12/GraphLocator/linux/. ~/gl-harness/
cd ~/gl-harness
sed -i 's/\r$//' *.sh          # 保险起见清一下 CRLF
bash setup_ubuntu.sh
```

**方式 B** —— 如果 GitHub 能通，脚本自己会把仓库克隆好。

**方式 C** —— 完全不联网：用 Windows 上已经克隆好的那份代码

```bash
SRC_DIR=/mnt/c/Users/a/WorkBuddy/2026-09-15-15-04-12/GraphLocator/code \
TARGET=$HOME/GraphLocator \
bash setup_ubuntu.sh
```

（脚本会执行 `git checkout -- .` 把 Windows 补丁还原掉，所以拿到的还是官方原版。）

---

## 二、代理问题（大概率会遇到）

Windows 侧有 Clash 在跑，但 **WSL 默认不走 Windows 的代理**。

### WSL2 镜像网络模式（推荐，WSL 2.0+）

在 Windows 的 `C:\Users\a\.wslconfig` 里加：

```ini
[wsl2]
networkingMode=mirrored
autoProxy=true
```

然后 `wsl --shutdown` 重启。之后 WSL 里 `localhost:7890` 就是 Windows 上的 Clash 端口。

### 或者在 Ubuntu 里手动设代理

```bash
# 取 Windows 宿主 IP（NAT 模式下是 /etc/resolv.conf 里的 nameserver）
WIN_HOST=$(ip route show default | awk '{print $3}')
export http_proxy="http://$WIN_HOST:7890"
export https_proxy="http://$WIN_HOST:7890"
```

> Clash 要打开 **"允许局域网连接"**，否则 WSL 连不上它的端口。

### pip 走国内源（绕过代理）

```bash
PIP_INDEX=https://pypi.tuna.tsinghua.edu.cn/simple bash setup_ubuntu.sh
```

注意：`tree_sitter` 和 `torch` 这两个包在清华源上可能没有，脚本里 torch 用的是官方 CPU 源，
如果公司/校园网挡了 `download.pytorch.org`，就加 `SKIP_TORCH=1` 先跳过
（只影响 `eval_metric.py`，主流程照跑）。

---

## 三、跑起来

```bash
cd ~/GraphLocator

# 1) 配 Key
cp keys.env.example keys.env
vi keys.env

# 2) 试跑
./run.sh graphlocator.py --help
./run.sh linux/verify_env.py

# 3) 跑 SWE-bench Lite
./run.sh graphlocator.py \
    --dataset_name swe_bench_lite --dataset_language python \
    --model_name gpt-4o-2024-11-20 \
    --results_dir ./results/swe_bench_lite/gpt4o \
    --repo_playground $HOME/repo_playground
```

`run.sh` 做三件事：找 `.venv` → 加载 `keys.env` → `cd` 到仓库根目录再执行。
（最后一步很关键，代码里用的是 `./datasets/...` 这种相对路径。）

### ⚠️ `--repo_playground` 放在哪非常重要

每处理一个 issue，代码会 `git clone` 一个开源仓库并 checkout 到指定 commit。
跑完整个数据集，这个目录会涨到**几十 GB**，而且会产生**几十万个小文件**。

- ✅ 放 `$HOME/repo_playground` —— 在 WSL 的 ext4 原生文件系统里，**快**
- ❌ 放 `/mnt/c/...` 或 `/mnt/g/...` —— 走 9P 协议跨文件系统，小文件操作**会慢到无法忍受**

同理，**项目本身也应该放在 `$HOME` 下**，别在 `/mnt/c` 里直接跑。

---

## 四、WSL 与 Windows 两条路线的取舍

| | WSL / Ubuntu（推荐） | Windows 原生 |
| --- | --- | --- |
| 代码改动 | **零改动**，官方原版 | 需给 `load_lib.py` 打 patch |
| tree-sitter 语言库 | 官方 48 种语言全有 | 自建的只有 Python + Java |
| 文件 I/O 性能 | ext4，快 | NTFS，尚可 |
| 环境隔离 | 独立 Linux，随便折腾 | 和 Windows 环境混在一起 |
| `repo_playground` | `~/repo_playground` | 挑个大盘（C 剩 770 GB） |
| 装环境要 sudo | 可能要（`python3-venv`、`build-essential`） | 不需要 |

**结论**：跑真数据集用 WSL；只在 Windows 上改代码/看结果，用 Windows 原生也够。
两边环境互不冲突，可以都留着。

---

## 五、自检 10 项在验什么

```
[PASS] python 版本 / 平台                     Python 3.12.x on linux
[PASS] 导入 tree_sitter                       包本身可用
[PASS] 定位官方 tree-sitter 语言库            拿到 languages-linux-x86_64.so（63 MB）
[PASS] 加载 python / java 语法                两个 ABI 14 的 grammar 都能用
[PASS] 真实解析一段 Python 代码                Parser + Query 正确捕获类和函数
[PASS] 构建 RDFS 端到端                        真的跑通依赖图构建
[PASS] litellm                                 LLM 调用层可用
[PASS] eval_metric（torch）                    评测脚本能 import
[PASS] 数据集文件是否齐全                      6 个文件都在，不用下 HuggingFace
[PASS] API Key 环境变量                        没设也能建图，只是不能调模型
```

第 6 项是关键 —— 它真的调用了 `construct_dependency_graph()`，
走完 `tree-sitter 加载 → AST 解析 → 实体抽取 → 边构建` 全链路。
这一项过了才说明环境是真的通。

---

## 六、常见问题

**`bash: $'\r': command not found`**
脚本是从 Windows 拷过来的，带 CRLF。`sed -i 's/\r$//' *.sh`。
（`setup_ubuntu.sh` 自己会检测并自我修复，但 `run.sh` 不会。）

**`RuntimeError: Unsupported platform: win32`**
说明你在跑 Windows 上那份打过补丁前的代码 —— 但你已经在 Linux 了，不该出现。
检查是不是把 Windows 的 `load_lib.py` 拷过来了，`git checkout -- .` 还原即可。

**`No matching distribution found for tree_sitter==0.20.4`**
这个版本确实没有新 Python 的预编译轮子，脚本是用 `pip install` 走 sdist 现场编译的。
如果报编译错误，确认 `gcc` 在（`sudo apt install build-essential`）。

**pip 卡住不动**
配代理或换源，见 §2。

**`OSError: [Errno 28] No space left on device`**
WSL 的 ext4.vhdx 是动态增长的，但它的**上限**受 `.wslconfig` 里 `memory`/磁盘限制影响。
空间不够时清理 `~/repo_playground`，或把 distro 迁到 G 盘（本来就有一个在 `G:\WSL\`）。
