# GraphLocator 研究（基于图模型强化 LLM Agent 的代码仓库理解）

> 让 LLM Agent 先「看懂仓库的图」，再「推理出问题的因」——从 Issue 精准定位到需要修改的代码。

本仓库是「基于图模型的 LLM Agent 代码仓库理解」方向的共享协作仓，沉淀论文精读、方法分析、实验数据、复现环境与工具脚本。

- **对标论文**：*GraphLocator: Graph-guided Causal Reasoning for Issue Localization*（arXiv:2512.22469，北大 + 字节）
- **官方代码**：<https://github.com/oceaneLIU/GraphLocator>
- **仓库维护**：[@NJULiuYvXi](https://github.com/NJULiuYvXi)、[@ztluck78](https://github.com/ztluck78)
- **协作规范**：见 [`AGENTS.md`](AGENTS.md)

---

## 一、研究背景

### 1.1 问题：Issue 定位

给定一条自然语言 Issue（如「用 `--flag` 跑会崩」），在真实仓库中找出**真正需要修改的文件 / 函数**，是自动化修 bug（SWE-bench 类任务）的第一步，也是最关键的一步。

### 1.2 现有做法的两个死角

| 路线 | 代表 | 问题 |
| --- | --- | --- |
| 扁平相似度检索 | SWERank 等 | 只看「代码块和 Issue 语义像不像」，捞回一堆相关但无关的噪声 |
| 自由 Agent 探索 | LocAgent 等 | 让 LLM 在仓库里乱逛，注意力涣散、因果链断裂，多跳追不到根因 |

### 1.3 我们的思路：先建图，再推理

**把「仓库理解」变成「在图上做因果溯因」**：

1. 先用**静态分析**（tree-sitter）把仓库结构抽象成一张确定性的依赖图 —— 客观、零 LLM、可缓存；
2. 再让 **LLM 在这张图上**做受限的因果推理，逐步逼近根因代码。

---

## 二、核心方法：RDFS + CIG 两阶段

### 2.1 RDFS：仓库依赖图（地图）

- **怎么来**：tree-sitter 解析 AST + 静态分析（import / 继承 / 调用），构建 **文件 → 类 → 函数** 的分层异构图；层内是依赖，跨层是包含。
- **特点**：纯静态、**零 LLM**、确定性、可缓存，一次建好供后续两阶段共用。
- **作用**：回答「这个仓库长什么样」。它是 LLM 推理的**假设空间边界**——每个候选代码都必须是图里真实存在的节点，从根上压制幻觉。

### 2.2 Phase I：症状顶点定位（SearchAgent）

- LLM 带着 `search_vertex / search_edge / finish` 工具，在 RDFS 上自主搜索，把「Issue 描述的现象」对齐到**具体代码顶点**，得到种子位置（症状集合）。
- 这一步只保证**语义对齐**，不保证是根因。

### 2.3 Phase II：因果溯因（CausalAgent + dynamic CIG）

- LLM 生成「子问题」作为因子，接地（φ）到 RDFS 顶点，并给因子间的因果边打概率 ψ，形成 **CIG（因果 Issue 图）**。
- 循环（最多 20 轮）：优先级队列取 ψ 最大的因子 → 沿 RDFS 取一跳邻居作为新观测 → 结合「Issue + 当前 CIG + 新观测」让 LLM 判断「这些是不是它的原因」→ 加因子 / 改 ψ。CIG 由此动态生长。
- **关键设计**：ψ 只用于**决定探索顺序**（优先级队列），不参与最终答案打分；最终结果由所有节点挂接的代码实体**并集**给出。

### 2.4 输出与评测

汇总 CIG 各节点接地的代码，输出**文件 / 模块 / 函数**三层定位结果，按 top-k 命中率评测（recall / F1 / SuccLoc）。

### 2.5 实验规模（论文）

| 数据集 | 规模 | 语言 |
| --- | --- | --- |
| SWE-bench Lite | 300 | Python |
| LocBench | 559 | Python |
| Multi-SWE-bench | 128 | Java |

对比基线：SWERank-Small / Large、Agentless、LocAgent、CoSIL。全量数据见 [`docs/table2_full_data.md`](docs/table2_full_data.md)。

---

## 三、仓库结构

```
research/
├── README.md           # 本文件：项目总说明
├── AGENTS.md           # Agent 协作规范（命名、提交、平台约束）
├── docs/               # 共享文档
│   ├── GraphLocator_论文精读.html          # 论文 16 节精读（含手绘架构图 + 实验数据）
│   ├── GraphLocator_创新点与可借鉴思路.html # 对标 44 篇引用文献的创新点分析
│   ├── GraphLocator_创新点与可借鉴思路.md   # 同上（Markdown 版）
│   ├── table2_full_data.md                # 论文 Tab.2 全量数据 + baseline 清单
│   ├── WINDOWS_SETUP.md                   # Windows 原生环境搭建与踩坑
│   ├── ENV_SETUP.md                       # 两套环境总览与注意事项
│   ├── paper_raw.txt                      # 论文全文提取文本
│   └── minutes/                           # 会议纪要（MINUTES-YYYYMMDD[-slug].md）
├── papers/             # 论文资料
│   ├── README.md                  # 索引表（已下载 / 按主题分组 / 未拿到）
│   ├── refs.json / refs_raw.json  # 参考文献元数据
│   ├── *.pdf                      # 引用论文全量包
│   └── compared/                  # 创新点对比中实际引用的论文 + 角色说明
├── wiki/               # 知识库（概念、方法、工具经验）
├── src/                # 源码：GraphLocator 复现环境（含 Windows 补丁）
├── test/               # 测试
└── utils/              # 仓库级工具脚本
    ├── fetch_refs.py / patch_refs.py / make_refs_index.py   # 论文批量下载与索引
    ├── collect_compared_papers.py                            # 抽取对比论文子集
    ├── make_innovation_html.py                               # 生成创新点分析 HTML
    ├── env_run.bat / keys.bat.example                        # Windows 运行入口
    ├── linux/                                                # Ubuntu 环境脚本
    └── ts_build/                                             # Windows tree-sitter 语言库构建工程
```

---

## 四、快速开始

### 4.1 环境（二选一）

| | **Ubuntu（推荐跑数据集）** | **Windows 原生（已装好）** |
| --- | --- | --- |
| 代码改动 | 零改动，官方原版 | 已打 Windows 补丁 |
| tree-sitter 语言库 | 官方包（48 种语言） | 自建（Python + Java） |
| 适合 | 跑真数据集（ext4 快） | 改代码、看结果 |

- Ubuntu：[`utils/linux/SETUP.md`](utils/linux/SETUP.md)
- Windows：[`docs/WINDOWS_SETUP.md`](docs/WINDOWS_SETUP.md)
- 两套环境共有的注意事项：[`docs/ENV_SETUP.md`](docs/ENV_SETUP.md)

### 4.2 跑一次定位

```bash
# Ubuntu（在安装目标 ~/GraphLocator 下）
./run.sh graphlocator.py --dataset_name swe_bench_lite --dataset_language python \
    --model_name gpt-4o-2024-11-20 --results_dir ./results/swe_lite \
    --repo_playground $HOME/repo_playground
```

```bat
:: Windows（在仓库根目录下）
utils\env_run.bat verify_env.py
```

> ⚠️ `--repo_playground` 必须放在大盘（每个 issue 要 clone 一个仓库，全量跑几十 GB），路径不要带空格。
> ⚠️ RDFS 构建与评测**不需要 API Key**，只有真正让 LLM 推理时才需要。

---

## 五、协作与规范

- 协作规则（目录职责、命名、提交规范、平台约束）见 [`AGENTS.md`](AGENTS.md)；
- 大文件（实验数据、轨迹包）不上 GitHub，走南大网盘；
- 任务完成即提交推送到本私有仓 `main` 分支。

---

## 六、参考资料

- GraphLocator 论文：arXiv:2512.22469（全文文本见 [`docs/paper_raw.txt`](docs/paper_raw.txt)）
- 论文精读页：[`docs/GraphLocator_论文精读.html`](docs/GraphLocator_论文精读.html)
- 创新点与可借鉴思路：[`docs/GraphLocator_创新点与可借鉴思路.html`](docs/GraphLocator_创新点与可借鉴思路.html)
- 参考文献全量包：[`papers/README.md`](papers/README.md)
- 官方代码仓库：<https://github.com/oceaneLIU/GraphLocator>
