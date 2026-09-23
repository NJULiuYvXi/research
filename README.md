# 图模型 × LLM Agent × 代码仓库理解

> 用图结构强化 LLM Agent 对代码仓库的理解 —— 让它先「看懂仓库的图」，再「在图上推理、定位、动手」。

本仓库是「基于图模型的 LLM Agent 代码仓库理解」方向的**研究协作仓**：沉淀该方向的论文资料、方法分析、实验数据、复现代码与工具脚本。

- **研究主题**：图结构（依赖图 / 调用图 / 结构图）如何表示代码仓库，以及如何用它强化 LLM Agent 的理解与操作能力
- **当前重点**：精读并复现 **GraphLocator**（arXiv:2512.22469）—— 见 [`docs/GraphLocator/`](docs/GraphLocator/)
- **仓库维护**：[@NJULiuYvXi](https://github.com/NJULiuYvXi)、[@ztluck78](https://github.com/ztluck78)
- **协作规范**：见 [`AGENTS.md`](AGENTS.md)

---

## 一、研究方向与问题

### 1.1 为什么要「用图」

LLM 做软件工程任务（Issue 定位、代码修改、测试生成）时，面临三个硬约束：

1. **上下文有限**：真实仓库动辄几千上万文件，不可能整仓塞进上下文；
2. **结构信息丢失**：扁平的文本切片 / 向量检索丢掉了代码之间最关键的**调用、继承、import、包含**等结构关系；
3. **幻觉与漂移**：没有约束的自由探索或自由生成，容易产出「看着相关其实无关」的代码。

**图**恰好是仓库的一种天然、可压缩、可扩展的表示：把仓库抽象成节点（文件 / 类 / 函数）与边（依赖关系），就能在**有限的 token 预算里保留结构**，并给 LLM 的推理提供一张**可校验的地图**。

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

| 环节 | 做什么 | 相关代表工作（见 `papers/`） |
| --- | --- | --- |
| 图构建 | 用 tree-sitter 等做静态分析，抽取依赖 / 调用关系 | GraphLocator（RDFS）、RepoGraph |
| 图检索 | 在图上做相似度、传播或排序，缩小候选集 | SWERank、RepoGraph |
| 图引导推理 | 让 LLM 沿图做多跳 / 因果式推理，逐步逼近根因 | GraphLocator（CIG）、CoSIL |
| Agent 图导航 | 把图当作 agent 的动作空间，边探索边收敛 | LocAgent |

> 具体做法、优缺点与可借鉴点，见 [`docs/GraphLocator/`](docs/GraphLocator/) 下的精读与对比分析。

---

## 三、当前进展：GraphLocator 精读与复现

GraphLocator 是本方向一个「把静态依赖图 + LLM 因果推理」结合得比较完整的样本：先用静态分析建**仓库依赖图（RDFS）**当世界模型，再让 LLM 在其上构建**因果溯因图（CIG）**，两阶段完成 Issue → 根因代码的定位。

围绕它已完成的工作：

| 产物 | 位置 |
| --- | --- |
| 论文 16 节精读（含手绘架构图 + 实验数据） | [`docs/GraphLocator/GraphLocator_论文精读.html`](docs/GraphLocator/GraphLocator_论文精读.html) |
| 创新点与可借鉴思路（对标 44 篇引用文献） | [`docs/GraphLocator/GraphLocator_创新点与可借鉴思路.html`](docs/GraphLocator/GraphLocator_创新点与可借鉴思路.html) |
| 论文 Tab.2 全量实验数据 + baseline 清单 | [`docs/GraphLocator/table2_full_data.md`](docs/GraphLocator/table2_full_data.md) |
| 论文全文提取文本 | [`docs/GraphLocator/paper_raw.txt`](docs/GraphLocator/paper_raw.txt) |
| 官方代码复现环境（含 Windows 补丁） | [`src/`](src/) |
| 参考文献全量包 + 索引 | [`papers/`](papers/) |

**实验规模**（论文）：SWE-bench Lite（300，Python）、LocBench（559，Python）、Multi-SWE-bench（128，Java）；对比基线 SWERank-Small/Large、Agentless、LocAgent、CoSIL。

---

## 四、仓库结构

```
research/
├── README.md           # 本文件：方向总说明
├── AGENTS.md           # 协作规范（目录职责、命名、提交规范）
├── docs/               # 共享文档
│   ├── GraphLocator/   # 当前重点：单篇精读 + 分析 + 数据
│   ├── ENV_SETUP.md    # 两套环境总览与注意事项
│   ├── WINDOWS_SETUP.md# Windows 原生环境搭建与踩坑
│   └── minutes/        # 会议纪要（MINUTES-YYYYMMDD[-slug].md）
├── papers/             # 论文资料库
│   ├── README.md / refs.json / refs_raw.json
│   ├── *.pdf           # 引用论文全量包
│   └── compared/       # 重点对比 / 对标论文子集
├── wiki/               # 知识库（概念、方法、工具经验）
├── src/                # 源码（当前：GraphLocator 复现环境）
├── test/               # 测试
├── utils/              # 团队后续开发的代码（公共模块 / 工具）
└── tools/              # 辅助脚本（资料管理 / 文档生成 / 环境搭建，非项目源码）
    ├── fetch_refs.py / patch_refs.py / make_refs_index.py
    ├── collect_compared_papers.py / make_innovation_html.py
    ├── env_run.bat / keys.bat.example / requirements-noheavy.txt
    ├── linux/          # Ubuntu 环境脚本
    └── ts_build/       # Windows tree-sitter 语言库构建工程
```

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

- 协作规则（目录职责、命名、提交规范、平台约束）见 [`AGENTS.md`](AGENTS.md)；
- 大文件（实验数据、轨迹包）不上 GitHub，走南大网盘；
- 任务完成即提交推送到本私有仓 `main` 分支。

---

## 七、参考资料

- GraphLocator 论文：arXiv:2512.22469
- 精读与分析：[`docs/GraphLocator/`](docs/GraphLocator/)
- 参考文献全量包：[`papers/README.md`](papers/README.md)
- 官方代码仓库：<https://github.com/oceaneLIU/GraphLocator>
