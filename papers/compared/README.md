# 创新点对比涉及的参考文献

这个文件夹是从 `../papers/`（55 篇引用的全量包，44 篇有 PDF）里**单独挑出来的子集** ——
只包含《GraphLocator_创新点与可借鉴思路》里**实际引用并用来做判断**的文献。

| | |
| --- | --- |
| 全量包 | `../papers/`（55 条引用，44 篇 PDF，110 MB） |
| **本文件夹** | **13 篇对比直接涉及的文献 + 2 份对比文档** |
| 挑选依据 | 从对比文档的 `.md` 与 `.html` 里 grep 出所有 `[编号]` 引用（两边结果一致） |

## 怎么读（推荐顺序）

如果你想自己验一遍这篇对比，按这个顺序最省事：

1. **直接对标（本文要超越的对象）** → `06` / `11` / `31` / `49`
   看懂这批方法在做什么，才能判断 GraphLocator 的差异是不是真的。**建议从这里开始。**
2. **因果这条线上的一篇先例 + 两篇质疑** → `19` / `18` / `55`
   这三篇直接决定「让 LLM 估因果概率」这个前提站不站得住，是评价本文最关键的证据。
3. **反向借鉴（它们有 GraphLocator 没有的东西）** → `25` / `21` / `47` / `45` / `37`
   每篇各有一处做得比 GraphLocator 好或更早 —— 这部分比创新点本身更有用。
4. **对照路线（不同技术哲学）** → `35`
   embedding 检索 vs 本文的编辑距离精确匹配，代表两种完全不同的取舍。

---

## 完整清单

| # | 标题 | arXiv | 在对比里的角色 | 说明 | 文件 |
| ---: | --- | --- | --- | --- | --- |
| 6 | Locagent: Graph-guided llm agents for code localization | [2503.09089](https://arxiv.org/abs/2503.09089) | **直接对标** | agentic + 异构图探索的代表；本文说它「依赖表层相关性」 | `06_locagent-graph-guided-llm-agents-code-localizati.pdf` |
| 11 | CoSIL: Software Issue Localization via LLM-Driven Code Repository Graph Searching | [2503.22424](https://arxiv.org/abs/2503.22424) | **直接对标** | 两阶段代码图搜索；也是 Java 上「接进去反而掉 30.77%」反例的当事方 | `11_cosil-software-issue-localization-llm-driven-cod.pdf` |
| 18 | Can large language models build causal graphs? | [2303.05279](https://arxiv.org/abs/2303.05279) | **因果线的质疑** | LLM 给因果边打分对 prompt 极其脆弱 | `18_can-large-language-models-build-causal-graphs-ar.pdf` |
| 19 | Causal graphs meet thoughts: Enhancing complex reasoning in graph- augmented llms | [2501.14892](https://arxiv.org/abs/2501.14892) | **因果线的先例** | 「用因果边引导 LLM 推理」在医疗问答上已有人做过 —— 用来界定本文真正的创新边界 | `19_causal-graphs-meet-thoughts-enhancing-complex-re.pdf` |
| 21 | How to understand whole software repository | [2406.01422](https://arxiv.org/abs/2406.01422) | **反向借鉴** | MCTS 探索整仓库；本文是贪心队列、展开错了不能回溯 | `21_how-understand-whole-software-repository.pdf` |
| 25 | RepoGraph: Enhancing AI Software Engineering with Repository-level Code Graph | [2410.14684](https://arxiv.org/abs/2410.14684) | **反向借鉴** | 插件式设计，插进 4 种方法全部提升；本文是单体实现 | `25_repograph-enhancing-ai-software-engineering-repo.pdf` |
| 31 | SweRank: Software Issue Localization with Code Ranking | [2505.07849](https://arxiv.org/abs/2505.07849) | **直接对标** | 可训练小模型（137M+7B），无 API 成本，文件级 SL 只差 5 个点；也是反向借鉴对象 | `31_swerank-software-issue-localization-code-ranking.pdf` |
| 35 | CoRNStack: High-Quality Contrastive Data for Better Code Retrieval and Reranking | [2412.01007](https://arxiv.org/abs/2412.01007v3) | **对照路线** | embedding 检索派；对照本文「Levenshtein 编辑距离、不花 token」的做法 | `35_cornstack-high-quality-contrastive-data-better-c.pdf` |
| 37 | Trae Agent: An LLM-based Agent for Software Engineering with Test-time Scaling | [2507.23370](https://arxiv.org/abs/2507.23370) | **反向借鉴** | 测试时集成推理。也是 §6.1 下游修复评估的两个框架之一 | `37_trae-agent-llm-based-agent-software-engineering.pdf` |
| 45 | Agentless: Demystifying llm-based software engineering agents | [2407.01489](https://arxiv.org/abs/2407.01489) | **反向借鉴** | 极简三阶段、$0.70/issue 的成本意识。也是 §6.1 下游修复评估的两个框架之一 | `45_agentless-demystifying-llm-based-software-engine.pdf` |
| 47 | Swe-agent: Agent-computer interfaces enable automated software engineering | [2405.15793](https://arxiv.org/abs/2405.15793v3) | **反向借鉴** | ACI（Agent-Computer Interface）界面设计；对照本文 IPython 裸执行的安全短板 | `47_swe-agent-agent-computer-interfaces-enable-autom.pdf` |
| 49 | OrcaLoca: An LLM Agent Framework for Software Issue Localization | [2502.00350](https://arxiv.org/abs/2502.00350) | **直接对标** | 最接近的前作，已有 priority-based scheduling —— 证明「优先队列」不是本文首创 | `49_orcaloca-llm-agent-framework-software-issue-loca.pdf` |
| 55 | Causalbench: A comprehensive benchmark for causal learning capability of large language models | [2404.06349](https://arxiv.org/abs/2404.06349) | **因果线的质疑** | 在 >50 节点的因果网络上 LLM 显著落后于传统算法；本文 CIG 完全由 LLM 估 | `55_causalbench-comprehensive-benchmark-causal-learn.pdf` |

**1 篇本地没有 PDF：**
- `[54]` Understanding evolutionary coupling by fine-grained co-change relationship analysis —— 提了一句：共变更频率可作为 ψ 校准的信号来源

---

## 按角色分组

- **直接对标（本文要超越的对象）**（4 篇）：`[6]`、`[11]`、`[31]`、`[49]`
- **因果这条线上的一篇先例 + 两篇质疑**（3 篇）：`[19]`、`[18]`、`[55]`
- **反向借鉴（它们有 GraphLocator 没有的东西）**（5 篇）：`[25]`、`[21]`、`[47]`、`[45]`、`[37]`
- **对照路线（不同技术哲学）**（1 篇）：`[35]`

---

## 附带的对比文档

- `GraphLocator_创新点与可借鉴思路.html` —— 排版版，含 2 张手绘 SVG（建议先看这个）
- `GraphLocator_创新点与可借鉴思路.md` —— Markdown 版，方便摘抄

> 这两个文件在 `../` 下也有一份，这里是拷贝，方便整个文件夹直接打包带走。
