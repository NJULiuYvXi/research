---
title: 知识库目录
tags: [index]
updated: 2026-09-23
---

# 知识库目录（index）

本页索引 `wiki/` 下的所有知识页。**页面由 LLM 依据 `sources/` 编译并持续维护**，
人只负责提供素材、提问与设定规则（见 [`../AGENTS.md`](../AGENTS.md)）。

## 实体页（entity / 论文、方法、工具）

| 页面 | 一句话 | 来源 |
| --- | --- | --- |
| [[GraphLocator]] | 用「仓库依赖图 RDFS + 因果溯因图 CIG」两阶段做 Issue 定位 | `sources/GraphLocator/paper_raw.txt` |

## 概念页（concept / 术语、机制）

| 页面 | 一句话 |
| --- | --- |
| [[graph-guided-causal-reasoning]] | 图引导的因果推理：图负责约束走法，LLM 负责判断方向 |

## 待编译（backlog）

`sources/` 里已有素材、但还没成页的内容：

- **论文页**：`sources/papers/` 中的其余工作 —— SWERank、LocAgent、CoSIL、RepoGraph、Agentless …
- **概念页**：RDFS（仓库依赖图）、CIG（因果 Issue 图）、ψ 与探索预算、Issue 定位评测（recall / F1 / SuccLoc）
- **对比页**：图检索 vs 向量检索 vs 自由 Agent；「LLM 能否可靠地做因果判断」的争论

## 导航

- 时间线：[`log.md`](log.md)
- 原始素材：[`../sources/`](../sources/)
- 人类成果文档（HTML 精读页等）：[`../docs/`](../docs/)
