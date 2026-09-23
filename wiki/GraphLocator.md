---
title: GraphLocator
type: entity
tags: [paper, code-localization, graph, causality]
sources:
  - sources/GraphLocator/paper_raw.txt
  - sources/papers/06_locagent-graph-guided-llm-agents-code-localizati.pdf
updated: 2026-09-23
---

# GraphLocator

**一句话**：用「仓库依赖图（RDFS）+ 因果溯因图（CIG）」两阶段引导 LLM，从一条 Issue 精准定位到真正需要修改的代码。

## 基本信息

| 项 | 内容 |
| --- | --- |
| 论文 | *GraphLocator: Graph-guided Causal Reasoning for Issue Localization* |
| arXiv | 2512.22469 |
| 官方代码 | <https://github.com/oceaneLIU/GraphLocator> |
| 我们的复现环境 | [`../src/`](../src/) |
| 深度材料 | [`../docs/GraphLocator/`](../docs/GraphLocator/)（精读页 / 创新点分析 / Tab.2 数据） |

## 方法：两张图、两个阶段

### RDFS —— 世界模型（地图）

- 用 tree-sitter 解析 AST + 静态分析（import / 继承 / 调用），构建 **文件 → 类 → 函数** 的分层异构图。
- **纯静态、零 LLM**、确定性、可缓存；一次建好，供后面两个阶段共用。
- 作用：把 LLM 的**假设空间**限制在真实存在的代码实体上 —— 这是抑制幻觉的关键。

### Phase I —— 症状顶点定位（SearchAgent）

- LLM 带着 `search_vertex / search_edge / finish` 工具在 RDFS 上搜索，把 Issue 描述的**现象**对齐到具体代码顶点。
- 只保证语义对齐，不保证是根因。

### Phase II —— 因果溯因（CausalAgent + dynamic CIG）

- LLM 生成子问题作为**因子**，接地（φ）到 RDFS 顶点，并给因子间因果边打概率 **ψ**，形成 CIG。
- 循环（最多 20 轮）：优先级队列取 ψ 最大的因子 → 沿 RDFS 取一跳邻居作为新观测 → 让 LLM 判断「这些是不是它的原因」→ 加因子 / 改 ψ。CIG 由此动态生长。

## 关键设计取舍

1. **ψ 只用于决定探索顺序**（喂给优先级队列），**不参与最终答案打分**；最终结果取 CIG 所有节点接地代码的**并集**，不看权重。
2. **不声称是统计意义上的因果推断**：CIG 只是给 LLM 的溯因推理提供一张结构化假设图；消融表明其价值在**相对排序**而非绝对概率。
3. 因此「LLM 因果打分不可靠」的批评，在工程上被降级为「最多影响探索顺序与覆盖率」，而不是直接污染答案集。

## 实验规模（论文）

| 数据集 | 规模 | 语言 |
| --- | --- | --- |
| SWE-bench Lite | 300 | Python |
| LocBench | 559 | Python |
| Multi-SWE-bench | 128 | Java |

对比基线：SWERank-Small / Large、Agentless、LocAgent、CoSIL。

## 相关

- [[graph-guided-causal-reasoning]] —— 它属于该思路的一个完整实现
- 对比工作（见 `sources/papers/compared/`）：SWERank（扁平检索）、LocAgent（自由 Agent 图导航）、CoSIL（两阶段图搜索）
