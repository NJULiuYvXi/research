# GraphLocator 本地工程

论文精读 + 代码 + **两套**可用环境（Windows 原生 / WSL Ubuntu）。

- 论文：*GraphLocator: Graph-guided Causal Reasoning for Issue Localization* (arXiv:2512.22469, PKU + 字节)
- 官方仓库：<https://github.com/oceaneLIU/GraphLocator>

---

## 1. 先看这个：我该用哪套环境？

| | **WSL / Ubuntu**（推荐） | **Windows 原生** |
| --- | --- | --- |
| 代码改动 | 零改动，官方原版 | 需给 `load_lib.py` 加 win32 分支 |
| tree-sitter 语言库 | 官方包，**48 种语言** | 自建的，只有 **Python + Java** |
| 跑真数据集 | ✅ 推荐（ext4 快） | 可以，但仓库 clone 到 NTFS 稍慢 |
| 装环境 | 可能要用 sudo | 不需要 sudo |
| 状态 | 脚本已就绪，**待你在 Ubuntu 里执行** | ✅ 已装好，自检 9/9 通过 |

**一句话**：要跑数据集就用 Ubuntu 那套；已经在 Windows 上装好的一套也不用扔，改代码看结果完全够用。

---

## 2. 快速开始

### ★ 路线 A：WSL / Ubuntu（推荐）

本机的 Ubuntu 24.04 在 `G:\WSL\Ubuntu-24.04-G\`。在 **Ubuntu 终端**里：

```bash
mkdir -p ~/gl-harness
cp -r /mnt/c/Users/a/WorkBuddy/2026-09-15-15-04-12/GraphLocator/linux/. ~/gl-harness/
cd ~/gl-harness
sed -i 's/\r$//' *.sh
bash setup_ubuntu.sh
```

装完后：

```bash
cd ~/GraphLocator
cp keys.env.example keys.env && vi keys.env
./run.sh graphlocator.py --help
./run.sh graphlocator.py --dataset_name swe_bench_lite --dataset_language python \
    --model_name gpt-4o-2024-11-20 --results_dir ./results/swe_bench_lite/gpt4o \
    --repo_playground $HOME/repo_playground
```

👉 详细说明与坑：[`linux/SETUP.md`](linux/SETUP.md)

### 路线 B：Windows 原生（已装好）

在 `GraphLocator\` 目录下（**不是** `code\`）：

```bat
env_run.bat verify_env.py            :: 9/9 自检
copy keys.bat.example keys.bat       :: 填 API Key
env_run.bat graphlocator.py --dataset_name swe_bench_lite --dataset_language python ^
    --model_name gpt-4o-2024-11-20 --results_dir .\results\swe_lite ^
    --repo_playground D:\repo_playground
```

👉 详细说明与坑：[`WINDOWS_SETUP.md`](WINDOWS_SETUP.md)

---

## 3. 目录说明

```
GraphLocator\
├─ README.md                    ← 你在这里（总入口）
├─ GraphLocator_论文精读.html    ← 16 节论文讲解页（含手绘 SVG 图 + 实验数据 + 英文原文引用框）
├─ GraphLocator_创新点与可借鉴思路.html ← ★ 对标 44 篇引用文献的创新点分析（含 2 张手绘 SVG + 12 张表）
├─ GraphLocator_创新点与可借鉴思路.md  ← 同一内容的 Markdown 版
├─ make_innovation_html.py      ← 生成上面那个 HTML（复用精读页的样式，改内容重跑即可）
├─ table2_full_data.md          ← 论文 Tab.2 全量数据（3 数据集 × 3 粒度 × 4 指标 × 2 模型）+ baseline 清单
├─ paper_raw.txt                ← pymupdf 提取的论文全文（21 页）
│
├─ papers\                      ← ★ 论文引用的 55 篇参考文献（全量包）
│   ├─ README.md                索引表（按「已下载 / 按主题分组 / 未拿到」三节）
│   ├─ refs.json                每条的完整元数据（原始引用串、标题、年份、arXiv、匹配分数）
│   └─ *.pdf                    44 篇 arXiv / 开放获取论文（110 MB）
├─ papers_compared\             ← ★ 上面那个子集：创新点对比里实际引用的 13 篇（32 MB）
│   ├─ README.md                每篇在对比里扮演什么角色 + 推荐阅读顺序
│   ├─ *.pdf                    13 篇，共 380 页，已逐篇校验
│   └─ GraphLocator_创新点与可借鉴思路.{html,md}   拷贝一份，方便整个文件夹打包带走
├─ collect_compared_papers.py   ← 生成 papers_compared/
├─ refs_raw.json                ← 从论文里解析出的 55 条原始参考文献
├─ fetch_refs.py                ← 批量下载脚本（arXiv API 检索 + 下载）
├─ patch_refs.py                ← 人工校正脚本（补漏、修错配、换官方免费源）
├─ make_refs_index.py           ← 生成 papers/README.md
│
├─ code\                        ← 官方仓库（Windows 补丁已打在此，见 WINDOWS_SETUP.md）
│   ├─ rdfs\ ...\lib\languages-win-x86_64.dll   ★ 自建的 Windows 语言库
│   └─ verify_env.py                            ★ Windows 自检脚本
│
├─ linux\                       ← WSL / Ubuntu 这套（官方原版，零改动）
│   ├─ SETUP.md                 详细文档
│   ├─ setup_ubuntu.sh          一把梭安装
│   ├─ run.sh                   统一入口
│   ├─ verify_env.py            10 项自检
│   └─ keys.env.example
│
├─ ts_build\                    ← Windows 语言库构建工程（Linux 下用不到）
│   ├─ build_ts_dll.bat         重建 languages-win-x86_64.dll
│   ├─ install_tree_sitter.bat  源码编译 tree_sitter
│   ├─ exports.def
│   └─ tree-sitter-python\ / tree-sitter-java\   （锁定 commit 的源码）
│
├─ env_run.bat                  ← Windows 统一入口
├─ keys.bat.example             ← Windows 的 Key 模板
├─ requirements-noheavy.txt     ← 去掉 torch/tree_sitter 的依赖清单
└─ WINDOWS_SETUP.md             ← Windows 详细文档 + 踩坑表
```

---

## 4. 两套环境共有的三个注意点

1. **`--repo_playground` 必须挑大盘、放对位置**
   每个 issue 都会 `git clone` 一个仓库并切 commit，跑完整个数据集体积**几十 GB**、文件数**几十万**。
   - Ubuntu 里放 `~/repo_playground`（ext4 原生）—— 千万别放 `/mnt/c` 或 `/mnt/g`，9P 跨文件系统会慢到没法用
   - Windows 里放个有几百 GB 空闲的盘，路径**不要带空格**（代码直接拼字符串传给 subprocess）

2. **API Key 不是建图的必要条件**
   RDFS 构建、Phase I/II 之外的工具链、评测脚本都不需要 key。
   只有真正让 LLM 推理时才需要 `OPENAI_API_KEY` / `ANTHROPIC_API_KEY`。
   代码只读环境变量，**没有用 dotenv**，所以 key 要写在 `keys.bat`（Windows）或 `keys.env`（Linux）里，由入口脚本加载。

3. **官方 README 有个笔误**
   跑 Multi-SWE-bench Java 那条命令写的是 `--dataset_language python`，应该是 `java`。

---

## 5. 当前状态

| 项目 | Windows 原生 | WSL / Ubuntu |
| --- | --- | --- |
| Python 3.13 / 3.12 | ✅ 3.13.12 | ⏳ 由脚本装（3.12） |
| 100 个依赖 | ✅ 全装好 | ⏳ 脚本负责 |
| tree-sitter 语言库 | ✅ 自建（Python+Java） | ⏳ 官方包（48 语言） |
| torch | ✅ 2.7.1+cpu | ⏳ 脚本装 CPU 版 |
| 数据集 | ✅ 仓库自带 | ✅ 仓库自带 |
| 自检 | ✅ **9 / 9** | ⏳ 10 项 |
| 还缺 | API Key | 执行 `setup_ubuntu.sh` + API Key |
