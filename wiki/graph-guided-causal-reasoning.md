---
title: 图引导的因果推理
type: concept
tags: [concept, graph, causality, code-localization]
sources:
  - sources/GraphLocator/paper_raw.txt
  - sources/papers/01_cause-effect-can-large-language-models-truly-und.pdf
updated: 2026-09-23
---

# 图引导的因果推理（graph-guided causal reasoning）

**一句话**：先用静态分析把仓库变成一张确定的依赖图（世界模型），再让 LLM 在这张图上做溯因推理、逐跳逼近根因。**图负责约束走法，LLM 负责判断方向。**

## 为什么需要「图」

LLM 直接理解大型仓库有三个硬约束：上下文装不下整仓、扁平文本丢掉了调用 / 继承 / 依赖结构、自由生成容易幻觉。
图把仓库压成「节点 + 边」，既省 token 又保留结构，还能给每一步推理提供**可校验的落点**。

## 与三条相邻路线的区别

| 路线 | 做法 | 局限 |
| --- | --- | --- |
| 扁平相似度检索（如 SWERank） | 算「代码块 ↔ Issue」的语义相似度 | 没有结构，捞回「相关但无关」的噪声 |
| 自由 Agent 导航（如 LocAgent） | 让 LLM 在仓库里自主探索 | 注意力涣散、因果链断裂 |
| 图引导因果推理（如 GraphLocator） | 图当约束 + LLM 做溯因，逐跳逼近根因 | 依赖图质量；因果有效性缺少理论论证 |

## 争议：LLM 能可靠地做因果判断吗

一批工作（如 *Cause and effect: can LLMs truly understand causality?*、*Unveiling causal reasoning in LLMs: reality or mirage?*）的结论是：LLM 容易混淆相关与因果，其「因果」判断更像是背训练分布。

图引导这条路线的应对方式是**把问题降级**：不让 LLM 做开放世界的因果发现，而是做**闭域代码诊断** —— 候选「因」必须是仓库里真实存在的代码实体，而且只在静态依赖关系上相邻。这样即便因果打分有噪声，危害也被限制在探索顺序上。

## 相关

- [[GraphLocator]] —— 该思路的一个完整实现
