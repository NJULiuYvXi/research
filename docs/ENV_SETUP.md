# 环境搭建总览（Windows 原生 / Ubuntu 两套）

> 本仓库提供 **两套**可用环境，按需选择。
> - Ubuntu 详细说明：[`../tools/linux/SETUP.md`](../tools/linux/SETUP.md)
> - Windows 详细说明：[`WINDOWS_SETUP.md`](WINDOWS_SETUP.md)

## 1. 我该用哪套？

| | **Ubuntu / WSL**（推荐） | **Windows 原生** |
| --- | --- | --- |
| 代码改动 | 零改动，官方原版 | 需给 `load_lib.py` 加 win32 分支 |
| tree-sitter 语言库 | 官方包，**48 种语言** | 自建的，只有 **Python + Java** |
| 跑真数据集 | ✅ 推荐（ext4 快） | 可以，但仓库 clone 到 NTFS 稍慢 |
| 装环境 | 可能要用 sudo | 不需要 sudo |
| 状态 | 脚本已就绪 | ✅ 已装好，自检 9/9 通过 |

**一句话**：要跑数据集就用 Ubuntu 那套；Windows 那套适合改代码、看结果。

## 2. 快速开始

### 路线 A：Ubuntu / WSL（推荐）

```bash
mkdir -p ~/gl-harness
cp -r <仓库根>/tools/linux/. ~/gl-harness/
cd ~/gl-harness
sed -i 's/\r$//' *.sh
bash setup_ubuntu.sh
```

装完后（默认安装目标 `~/GraphLocator`）：

```bash
cd ~/GraphLocator
cp keys.env.example keys.env && vi keys.env
./run.sh graphlocator.py --help
./run.sh graphlocator.py --dataset_name swe_bench_lite --dataset_language python \
    --model_name gpt-4o-2024-11-20 --results_dir ./results/swe_bench_lite/gpt4o \
    --repo_playground $HOME/repo_playground
```

### 路线 B：Windows 原生（已装好）

在**仓库根目录**下（不是 `src\`）：

```bat
tools\env_run.bat verify_env.py             :: 9/9 自检
copy tools\keys.bat.example tools\keys.bat  :: 填 API Key
tools\env_run.bat graphlocator.py --dataset_name swe_bench_lite --dataset_language python ^
    --model_name gpt-4o-2024-11-20 --results_dir .\results\swe_lite ^
    --repo_playground D:\repo_playground
```

## 3. 两套环境共有的三个注意点

1. **`--repo_playground` 必须挑大盘、放对位置**
   每个 issue 都会 `git clone` 一个仓库并切 commit，跑完整个数据集体积**几十 GB**、文件数**几十万**。
   - Ubuntu 里放 `~/repo_playground`（ext4 原生）—— 千万别放 `/mnt/c` 或 `/mnt/g`，9P 跨文件系统会慢到没法用
   - Windows 里放个有几百 GB 空闲的盘，路径**不要带空格**（代码直接拼字符串传给 subprocess）

2. **API Key 不是建图的必要条件**
   RDFS 构建、Phase I/II 之外的工具链、评测脚本都不需要 key。
   只有真正让 LLM 推理时才需要 `OPENAI_API_KEY` / `ANTHROPIC_API_KEY`。
   代码只读环境变量，**没有用 dotenv**，所以 key 要写在 `tools\keys.bat`（Windows）或 `tools/linux/keys.env`（Ubuntu），由入口脚本加载。

3. **官方 README 有个笔误**
   跑 Multi-SWE-bench Java 那条命令写的是 `--dataset_language python`，应该是 `java`。

## 4. 当前状态

| 项目 | Windows 原生 | Ubuntu |
| --- | --- | --- |
| Python | ✅ 3.13.12 | ⏳ 由脚本装（3.12） |
| 100 个依赖 | ✅ 全装好 | ⏳ 脚本负责 |
| tree-sitter 语言库 | ✅ 自建（Python + Java） | ⏳ 官方包（48 语言） |
| torch | ✅ 2.7.1+cpu | ⏳ 脚本装 CPU 版 |
| 数据集 | ✅ 仓库自带 | ✅ 仓库自带 |
| 自检 | ✅ **9 / 9** | ⏳ 10 项 |
| 还缺 | API Key | 执行 `setup_ubuntu.sh` + API Key |
