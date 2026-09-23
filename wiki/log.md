---
title: 知识库日志
tags: [log]
updated: 2026-09-23
---

# 日志（log）

按时间**追加**，记录每一次 ingest / query / lint。标题格式固定，便于 `grep` 检索：

```
## [INGEST] 2026-09-23 主题
## [QUERY]  2026-09-23 问题
## [LINT]   2026-09-23 结论
## [INIT]   2026-09-23 初始化
```

---

## [INIT] 2026-09-23 知识库初始化

- 按 Karpathy 的 **LLM Wiki** 模式搭起三层：`sources/`（原始素材，只读）+ `wiki/`（知识层）+ `AGENTS.md`（规则层）。
- 素材归位：`papers/` → `sources/papers/`；`docs/GraphLocator/paper_raw.txt` → `sources/GraphLocator/`。
- 首次编译：由 `sources/GraphLocator/paper_raw.txt` 与 `sources/papers/` 产出
  实体页 [[GraphLocator]]、概念页 [[graph-guided-causal-reasoning]]。
- 建立 `index.md`（目录）与 `log.md`（本文件）。
