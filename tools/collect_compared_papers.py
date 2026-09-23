# -*- coding: utf-8 -*-
"""把《GraphLocator_创新点与可借鉴思路》里实际引用到的参考文献单独挑出来，复制到一个新文件夹。

同时生成一份 README，说明每篇在对比里扮演什么角色。
"""
import io
import json
import os
import shutil

_HERE = os.path.dirname(os.path.abspath(__file__))
# 脚本位于 tools/ 下：向上找含 sources/ 的仓库根
BASE = _HERE
while BASE != os.path.dirname(BASE) and not os.path.isdir(os.path.join(BASE, "sources")):
    BASE = os.path.dirname(BASE)
SRC = os.path.join(BASE, "sources", "papers")
DST = os.path.join(SRC, "compared")
os.makedirs(DST, exist_ok=True)

rows = json.load(io.open(os.path.join(SRC, "refs.json"), encoding="utf-8"))
byref = {r["ref"]: r for r in rows}

# 对比文档里实际引用到的编号（从 md/html 里 grep 出来的，两边一致）
CITED = [6, 11, 18, 19, 21, 25, 31, 35, 37, 45, 47, 49, 54, 55]

# 每篇在对比里扮演的角色（我人工写的，和报告正文对应）
ROLE = {
    6:  ("直接对标", "agentic + 异构图探索的代表；本文说它「依赖表层相关性」"),
    11: ("直接对标", "两阶段代码图搜索；也是 Java 上「接进去反而掉 30.77%」反例的当事方"),
    49: ("直接对标", "最接近的前作，已有 priority-based scheduling —— 证明「优先队列」不是本文首创"),
    31: ("直接对标", "可训练小模型（137M+7B），无 API 成本，文件级 SL 只差 5 个点；也是反向借鉴对象"),
    35: ("对照路线", "embedding 检索派；对照本文「Levenshtein 编辑距离、不花 token」的做法"),
    25: ("反向借鉴", "插件式设计，插进 4 种方法全部提升；本文是单体实现"),
    21: ("反向借鉴", "MCTS 探索整仓库；本文是贪心队列、展开错了不能回溯"),
    47: ("反向借鉴", "ACI（Agent-Computer Interface）界面设计；对照本文 IPython 裸执行的安全短板"),
    45: ("反向借鉴", "极简三阶段、$0.70/issue 的成本意识。也是 §6.1 下游修复评估的两个框架之一"),
    37: ("反向借鉴", "测试时集成推理。也是 §6.1 下游修复评估的两个框架之一"),
    18: ("因果线的质疑", "LLM 给因果边打分对 prompt 极其脆弱"),
    19: ("因果线的先例", "「用因果边引导 LLM 推理」在医疗问答上已有人做过 —— 用来界定本文真正的创新边界"),
    55: ("因果线的质疑", "在 >50 节点的因果网络上 LLM 显著落后于传统算法；本文 CIG 完全由 LLM 估"),
    54: ("（本地无 PDF）", "提了一句：共变更频率可作为 ψ 校准的信号来源"),
}

GROUPS = [
    ("直接对标（本文要超越的对象）", [6, 11, 31, 49],
     "看懂这批方法在做什么，才能判断 GraphLocator 的差异是不是真的。**建议从这里开始。**"),
    ("因果这条线上的一篇先例 + 两篇质疑", [19, 18, 55],
     "这三篇直接决定「让 LLM 估因果概率」这个前提站不站得住，是评价本文最关键的证据。"),
    ("反向借鉴（它们有 GraphLocator 没有的东西）", [25, 21, 47, 45, 37],
     "每篇各有一处做得比 GraphLocator 好或更早 —— 这部分比创新点本身更有用。"),
    ("对照路线（不同技术哲学）", [35],
     "embedding 检索 vs 本文的编辑距离精确匹配，代表两种完全不同的取舍。"),
]


def clean_title(t):
    """去掉从 PDF 引用串里带出来的杂讯。"""
    import re as _re
    t = _re.sub(r"\s*arXiv preprint arXiv[:\s]*[\d.]+.*$", "", t, flags=_re.I)
    t = _re.sub(r"\s*\d+:\d+\s+Liu et al\.?.*$", "", t)
    t = _re.sub(r"\s*(?:Advances in Neural Information Processing Systems|CoRR)\s*\d*.*$", "", t, flags=_re.I)
    t = _re.sub(r"\s*\d+\s*\(\d{4}\),\s*[\d\u2013\-]+\.?\s*$", "", t)
    t = _re.sub(r"\s*\((?:19|20)\d{2}\)\.?\s*$", "", t)
    t = t.replace("Under- standing", "Understanding")
    return t.strip().rstrip(".")

# 复制 PDF
copied, missing = [], []
for n in CITED:
    r = byref.get(n, {})
    f = r.get("file")
    if f and os.path.exists(os.path.join(SRC, f)):
        shutil.copy2(os.path.join(SRC, f), os.path.join(DST, f))
        copied.append((n, f))
    else:
        missing.append(n)

# 顺手把对比文档本身也放进来，让文件夹自洽
for extra in ["GraphLocator_创新点与可借鉴思路.html", "GraphLocator_创新点与可借鉴思路.md"]:
    p = os.path.join(BASE, "docs", "GraphLocator", extra)
    if os.path.exists(p):
        shutil.copy2(p, os.path.join(DST, extra))

# ---- 生成 README ----
o = []
w = o.append
w("# 创新点对比涉及的参考文献")
w("")
w("这个文件夹是从 `../papers/`（55 篇引用的全量包，44 篇有 PDF）里**单独挑出来的子集** ——")
w("只包含《GraphLocator_创新点与可借鉴思路》里**实际引用并用来做判断**的文献。")
w("")
w("| | |")
w("| --- | --- |")
w("| 全量包 | `../papers/`（55 条引用，44 篇 PDF，110 MB） |")
w("| **本文件夹** | **%d 篇对比直接涉及的文献 + 2 份对比文档** |" % len(copied))
w("| 挑选依据 | 从对比文档的 `.md` 与 `.html` 里 grep 出所有 `[编号]` 引用（两边结果一致） |")
w("")
w("## 怎么读（推荐顺序）")
w("")
w("如果你想自己验一遍这篇对比，按这个顺序最省事：")
w("")
for i, (gname, ns, why) in enumerate(GROUPS, 1):
    files = [byref[n]["file"].split("_")[0] for n in ns if byref.get(n, {}).get("file")]
    w("%d. **%s** → %s" % (i, gname, " / ".join("`%s`" % f for f in files)))
    w("   %s" % why)
w("")
w("---")
w("")
w("## 完整清单")
w("")
w("| # | 标题 | arXiv | 在对比里的角色 | 说明 | 文件 |")
w("| ---: | --- | --- | --- | --- | --- |")
for n, f in sorted(copied):
    r = byref[n]
    role, desc = ROLE.get(n, ("", ""))
    a = r.get("arxiv") or ""
    a_link = "[%s](https://arxiv.org/abs/%s)" % (a.split("v")[0], a) if a else "[官方 PDF](%s)" % r.get("url", "")
    w("| %d | %s | %s | **%s** | %s | `%s` |"
      % (n, clean_title(r["title"]), a_link, role, desc, f))
w("")
w("**%d 篇本地没有 PDF：**" % len(missing))
for n in missing:
    role, desc = ROLE.get(n, ("", ""))
    w("- `[%d]` %s —— %s" % (n, clean_title(byref[n]["title"]), desc))
    if byref[n].get("url"):
        w("  官方链接：%s" % byref[n]["url"])
w("")
w("---")
w("")
w("## 按角色分组")
w("")
for gname, ns, why in GROUPS:
    w("- **%s**（%d 篇）：%s" % (gname, len(ns), "、".join("`[%d]`" % n for n in ns)))
w("")
w("---")
w("")
w("## 附带的对比文档")
w("")
w("- `GraphLocator_创新点与可借鉴思路.html` —— 排版版，含 2 张手绘 SVG（建议先看这个）")
w("- `GraphLocator_创新点与可借鉴思路.md` —— Markdown 版，方便摘抄")
w("")
w("> 这两个文件在 `../` 下也有一份，这里是拷贝，方便整个文件夹直接打包带走。")
w("")

io.open(os.path.join(DST, "README.md"), "w", encoding="utf-8").write("\n".join(o))

print("已复制 %d 篇 PDF 到 papers_compared/" % len(copied))
print("缺少 PDF：", missing)
sz = sum(os.path.getsize(os.path.join(DST, f)) for f in os.listdir(DST) if f.endswith(".pdf"))
print("PDF 合计 %.1f MB" % (sz / 1048576.0))
