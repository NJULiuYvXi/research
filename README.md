# 图模型 × LLM Agent × 代码仓库理解

> 用图结构强化 LLM Agent 对代码仓库的理解 —— 让它先「看懂仓库的图」，再「在图上推理、定位、动手」。

本仓库是「基于图模型的 LLM Agent 代码仓库理解」方向的**研究协作仓**：沉淀原始素材（论文、文本）、
编译好的知识库、复现代码、人类成果文档与工具脚本。

- **研究主题**：图结构（依赖图 / 调用图 / 结构图）如何表示代码仓库，以及如何用它强化 LLM Agent 的理解与操作能力
- **当前重点**：精读并复现 **GraphLocator**（arXiv:2512.22469）—— 见 [`docs/GraphLocator/`](docs/GraphLocator/)
- **知识库**：[`wiki/`](wiki/index.md) —— 采用 **LLM Wiki** 模式（见 [`AGENTS.md`](AGENTS.md) 第 7 节）
- **仓库维护**：[@NJULiuYvXi](https://github.com/NJULiuYvXi)、[@ztluck78](https://github.com/ztluck78)

---

## 一、研究方向与问题

### 1.1 为什么要「用图」

LLM 做软件工程任务（Issue 定位、代码修改、测试生成）时，面临三个硬约束：

1. **上下文有限**：真实仓库动辄几千上万文件，不可能整仓塞进上下文；
2. **结构信息丢失**：扁平的文本切片 / 向量检索丢掉了代码之间最关键的**调用、继承、import、包含**等结构关系；
3. **幻觉与漂移**：没有约束的自由探索或自由生成，容易产出「看着相关其实无关」的代码。

**图**恰好是仓库的一种天然、可压缩、可扩展的表示：把仓库抽象成节点（文件 / 类 / 函数）与边（依赖关系），
就能在**有限的 token 预算里保留结构**，并给 LLM 的推理提供一张**可校验的地图**。

### 1.2 该方向绕不开的几个问题

| 问题 | 具体要回答什么 |
| --- | --- |
| **表示** | 仓库该抽成什么图？粒度（文件 / 类 / 函数）、边类型、跨语言、增量更新 |
| **注入** | 图怎么给到 Agent？当检索索引、当导航空间、还是当推理的约束骨架 |
| **推理** | 如何在图上组织多跳、回溯、因果式的推理，而不是一次性相似度匹配 |
| **可信** | 如何抑制幻觉、让每一步都落在真实代码上 |
| **成本** | 图构建（静态 vs 动态）、探索预算、token 消耗的权衡 |

---

## 二、技术路线（方向视角）

按「图上的一条流水线」来切分，当前主流工作大致落在下面几个环节：

| 环节 | 做什么 | 相关代表工作（见 `sources/papers/`） |
| --- | --- | --- |
| 图构建 | 用 tree-sitter 等做静态分析，抽取依赖 / 调用关系 | GraphLocator（RDFS）、RepoGraph |
| 图检索 | 在图上做相似度、传播或排序，缩小候选集 | SWERank、RepoGraph |
| 图引导推理 | 让 LLM 沿图做多跳 / 因果式推理，逐步逼近根因 | GraphLocator（CIG）、CoSIL |
| Agent 图导航 | 把图当作 agent 的动作空间，边探索边收敛 | LocAgent |

> 具体做法、优缺点与可借鉴点，见 [`wiki/GraphLocator.md`](wiki/GraphLocator.md) 与 [`docs/GraphLocator/`](docs/GraphLocator/)。

---

## 三、当前进展：GraphLocator 精读与复现

GraphLocator 是本方向一个「把静态依赖图 + LLM 因果推理」结合得比较完整的样本：
先用静态分析建**仓库依赖图（RDFS）**当世界模型，再让 LLM 在其上构建**因果溯因图（CIG）**，
两阶段完成 Issue → 根因代码的定位。

| 产物 | 位置 |
| --- | --- |
| 知识页（实体 / 概念） | [`wiki/`](wiki/index.md) |
| 论文 16 节精读（含手绘架构图 + 实验数据） | [`docs/GraphLocator/GraphLocator_论文精读.html`](docs/GraphLocator/GraphLocator_论文精读.html) |
| 创新点与可借鉴思路（对标 44 篇引用文献） | [`docs/GraphLocator/GraphLocator_创新点与可借鉴思路.html`](docs/GraphLocator/GraphLocator_创新点与可借鉴思路.html) |
| 论文 Tab.2 全量实验数据 + baseline 清单 | [`docs/GraphLocator/table2_full_data.md`](docs/GraphLocator/table2_full_data.md) |
| 论文原文文本 | [`sources/GraphLocator/paper_raw.txt`](sources/GraphLocator/paper_raw.txt) |
| 官方代码复现环境（含 Windows 补丁） | [`src/`](src/) |
| 参考文献全量包 + 索引 | [`sources/papers/`](sources/papers/) |

**实验规模**（论文）：SWE-bench Lite（300，Python）、LocBench（559，Python）、Multi-SWE-bench（128，Java）；
对比基线 SWERank-Small/Large、Agentless、LocAgent、CoSIL。

---

## 四、仓库结构

```
research/
├── README.md           # 本文件：方向总说明
├── AGENTS.md           # 协作规范 + 知识库维护规则（规则层）
├── sources/            # ① 原始素材层（只读、不可变）
│   ├── papers/         #   论文全量包 + 索引（含 compared/ 对比子集）
│   └── GraphLocator/   #   论文原文文本
├── wiki/               # ② 知识层（**由 LLM 编写与维护**）
│   ├── index.md        #   内容目录
│   ├── log.md          #   时间线（ingest / query / lint）
│   └── *.md            #   实体页 / 概念页 / 对比页
├── docs/               # ③ 人类阅读的成果文档
│   ├── GraphLocator/   #   精读页 + 创新点分析 + Tab.2 数据
│   ├── ENV_SETUP.md / WINDOWS_SETUP.md
│   └── minutes/        #   会议纪要
├── src/                # 源码（当前：GraphLocator 复现环境）
├── test/               # 测试
├── utils/              # 团队后续开发的代码（公共模块 / 工具）
└── tools/              # 辅助脚本（资料管理 / 文档生成 / 环境搭建）
```

### 知识库怎么运转（LLM Wiki 模式）

知识**编译一次、持续维护**，而不是每次提问都从原始素材从头推导：

| 层 | 目录 | 谁维护 |
| --- | --- | --- |
| 原始素材 | `sources/` | 人放入，**只读** |
| 知识层 | `wiki/` | **LLM 编写与维护**，人只提问、定规则 |
| 规则层 | `AGENTS.md`（第 7 节） | 人 |

三个操作：**ingest**（素材 → 知识页）、**query**（提问，好答案回写）、**lint**（定期校验矛盾 / 过时 / 孤岛页）。
页面规范（YAML front matter、`[[内链]]`、出处可追）见 [`AGENTS.md`](AGENTS.md) 第 7 节。

> 约定：`docs/` 下**每个研究主题一个子目录**（如 `GraphLocator/`），新增论文 / 子课题时照此扩展。

---

## 五、快速开始

### 5.1 环境（二选一）

| | **Ubuntu（推荐跑数据集）** | **Windows 原生（已装好）** |
| --- | --- | --- |
| 代码改动 | 零改动，官方原版 | 已打 Windows 补丁 |
| tree-sitter 语言库 | 官方包（48 种语言） | 自建（Python + Java） |
| 适合 | 跑真数据集（ext4 快） | 改代码、看结果 |

- Ubuntu：[`tools/linux/SETUP.md`](tools/linux/SETUP.md)
- Windows：[`docs/WINDOWS_SETUP.md`](docs/WINDOWS_SETUP.md)
- 共有注意事项：[`docs/ENV_SETUP.md`](docs/ENV_SETUP.md)

### 5.2 跑一次定位

```bash
# Ubuntu（在安装目标 ~/GraphLocator 下）
./run.sh graphlocator.py --dataset_name swe_bench_lite --dataset_language python \
    --model_name gpt-4o-2024-11-20 --results_dir ./results/swe_lite \
    --repo_playground $HOME/repo_playground
```

```bat
:: Windows（在仓库根目录下）
tools\env_run.bat verify_env.py
```

> ⚠️ `--repo_playground` 必须放在大盘（每个 issue 要 clone 一个仓库，全量跑几十 GB），路径不要带空格。
> ⚠️ RDFS 构建与评测**不需要 API Key**，只有真正让 LLM 推理时才需要。

---

## 六、协作与规范

- 协作规则（目录职责、命名、提交规范、平台约束）与知识库规则，见 [`AGENTS.md`](AGENTS.md)；
- 大文件（实验数据、轨迹包）不上 GitHub，走南大网盘；
- 任务完成即提交推送到本私有仓 `main` 分支。

---

## 七、参考资料

- GraphLocator 论文：arXiv:2512.22469
- 知识库入口：[`wiki/index.md`](wiki/index.md)
- 精读与分析：[`docs/GraphLocator/`](docs/GraphLocator/)
- 参考文献全量包：[`sources/papers/README.md`](sources/papers/README.md)
- 官方代码仓库：<https://github.com/oceaneLIU/GraphLocator>
