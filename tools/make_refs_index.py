# -*- coding: utf-8 -*-
"""读 papers/refs.json，生成 papers/README.md 索引表。"""
import io
import json
import os
import re

_HERE = os.path.dirname(os.path.abspath(__file__))
# 脚本位于 tools/ 下：向上找含 sources/ 的仓库根
BASE = _HERE
while BASE != os.path.dirname(BASE) and not os.path.isdir(os.path.join(BASE, "sources")):
    BASE = os.path.dirname(BASE)
PAPERS = os.path.join(BASE, "sources", "papers")

# 已知不是「可下载论文」或没有免费版的条目（人工核对后标注）
NO_PAPER = {
    10: ("书", "Imbens & Rubin, *Causal Inference for Statistics, Social, and Biomedical Sciences*（Cambridge University Press）",
         "https://www.cambridge.org/9780521885881"),
    27: ("书", "Judea Pearl, *Causality: Models, Reasoning, and Inference*（Cambridge University Press, 2nd ed.）",
         "https://www.cambridge.org/9780521895606"),
    24: ("代码仓库，不是论文", "Moatless Tools（一个开源 agent 工具，原引用给的也是 GitHub 地址）",
         "https://github.com/aorwall/moatless-tools"),
    36: ("工具文档，不是论文", "Mermaid（画流程图用的工具，原引用就是它的文档）",
         "https://mermaid.js.org"),
    26: ("开放获取但自动抓取被挡",
         "Pearl 2009, *Causal Inference in Statistics: An Overview*, Statistics Surveys 3:96–146。"
         "该刊是开放获取，但 Project Euclid 有反爬，脚本拿到的是 HTML 挑战页 —— **手动点链接即可免费下载**",
         "https://doi.org/10.1214/09-SS057"),
    22: ("付费期刊", "Masek & Paterson 1980, *A Faster Algorithm Computing String Edit Distances*, J. Comput. Syst. Sci. 20(1)",
         "https://doi.org/10.1016/0022-0000(80)90002-1"),
    42: ("付费期刊", "Winship & Morgan 1999, *The Estimation of Causal Effects from Observational Data*, Annual Review of Sociology 25",
         "https://doi.org/10.1146/annurev.soc.25.1.659"),
    23: ("付费期刊", "Nogueira et al. 2022, *Methods and Tools for Causal Discovery and Causal Inference*, WIREs Data Mining and Knowledge Discovery 12(2)",
         "https://doi.org/10.1002/widm.1449"),
    2:  ("会议论文（ACM 付费）", "Böhme et al. 2017, *Where Is the Bug and How Is It Fixed? An Experiment with Practitioners*, FSE 2017",
         "https://doi.org/10.1145/3106237.3106267"),
    54: ("会议论文（IEEE 付费）", "Zhou et al. 2019, *Understanding Evolutionary Coupling by Fine-Grained Co-Change Relationship Analysis*, ICPC 2019",
         "https://doi.org/10.1109/ICPC.2019.00045"),
    53: ("workshop 论文，未找到公开版",
         "Lyu et al. 2022, *Can Large Language Models Distinguish Cause from Effect?*, UAI 2022 Workshop on Causal Representation Learning",
         "https://www.auai.org/uai2022/"),
    6:  ("", "", ""),
}

def clean_title(t):
    """去掉从 PDF 里带出来的杂讯：arXiv 前缀、页眉页码、卷期页码。"""
    t = re.sub(r"\s*arXiv preprint arXiv[:\s]*[\d.]+.*$", "", t, flags=re.I)
    t = re.sub(r"\s*\d+:\d+\s+Liu et al\.?.*$", "", t)
    t = re.sub(r"\s*(?:Advances in Neural Information Processing Systems|CoRR)\s*\d*.*$", "", t, flags=re.I)
    t = re.sub(r"\s*\d+\s*\(\d{4}\),\s*[\d–\-]+\.?\s*$", "", t)
    t = re.sub(r"\s*\((?:19|20)\d{2}\)\.?\s*$", "", t)
    return t.strip().rstrip(".")


def arxiv_link(r):
    a = r.get("arxiv")
    if a:
        return "[%s](https://arxiv.org/abs/%s)" % (a.split("v")[0], a)
    u = r.get("url")
    if u:
        return "[官方 PDF](%s)" % u
    return "—"


STATUS_LABEL = {
    "downloaded": "已下载",
    "exists": "已存在",
    "no-arxiv": "未找到免费版",
    "download-failed": "下载失败",
}

rows = json.load(io.open(os.path.join(PAPERS, "refs.json"), encoding="utf-8"))
for _r in rows:
    _r["title"] = clean_title(_r["title"])

n_pdf = sum(1 for r in rows if r["status"] in ("downloaded", "exists"))
total_bytes = sum(os.path.getsize(os.path.join(PAPERS, r["file"]))
                  for r in rows if r.get("file") and os.path.exists(os.path.join(PAPERS, r["file"])))
MB = total_bytes / 1048576.0

out = []
w = out.append
w("# GraphLocator 论文引用文献包")
w("")
w("> 来源论文：*GraphLocator: Graph-guided Causal Reasoning for Issue Localization*（arXiv:2512.22469）")
w("> 共 **%d** 条参考文献，其中 **%d** 条拿到了 PDF（约 %.1f MB）。" % (len(rows), n_pdf, MB))
w("")
w("下载策略：参考文献里写明 arXiv 编号的直接按编号取；没写的用 arXiv API 按标题检索，"
  "标题相似度 ≥ 0.70 才下；查不到的书 / 付费期刊 / 工具另列。"
  "其中 7 条是**人工校正**过的（见第三节末尾说明）。")
w("")
w("---")
w("")
w("## 一、已下载（%d 篇）" % n_pdf)
w("")
w("| # | 标题 | 年 | arXiv | 匹配方式 | 文件 |")
w("| ---: | --- | --- | --- | --- | --- |")
for r in rows:
    if r["status"] not in ("downloaded", "exists"):
        continue
    src = r.get("source", "")
    if src.startswith("search:"):
        src = "自动检索 %.2f" % float(src.split(":")[1])
    else:
        src = {"explicit": "原文标注", "manual": "**人工校正**",
               "retracted-wrong-match": "已撤下"}.get(src, src)
    t = r["title"].replace("|", "\\|")
    w("| %d | %s | %s | %s | %s | `%s` |"
      % (r["ref"], t, r.get("year", ""), arxiv_link(r), src, r.get("file", "")))
w("")

miss = [r for r in rows if r["status"] not in ("downloaded", "exists")]
w("## 二、按主题分组（读论文时的推荐顺序）")
w("")
w("论文的 55 条引用可以分成 7 类。**如果要顺着读，建议按下面的顺序**——先补 SE 定位的背景，"
  "再看它借来的因果理论，最后看 LLM 因果能力的证据。表格里 📄 = 本地已有 PDF。")
w("")

TOPICS = [
    ("① Issue 定位 / 仓库级代码工程（本文的直接对手与前作）",
     "最该先读的一批：GraphLocator 就是在这条线上和它们比的。",
     [6, 11, 45, 49, 47, 39, 37, 31, 35, 51, 52, 12, 50, 46, 25, 21, 3, 9, 40, 24, 36, 2, 54]),
    ("② 因果推断的理论基础（SCM / 因果发现）",
     "CIG 的「仓库领域结构因果模型」这个类比就是从这批来的。",
     [10, 23, 26, 27, 28, 29, 33, 38, 42, 48]),
    ("③ LLM 的因果能力（能不能真做因果推理）",
     "这批决定了「让 LLM 估因果概率」这件事到底靠不靠谱，也是论文自己的效度威胁之一。",
     [1, 7, 13, 14, 17, 18, 19, 20, 34, 43, 53, 55]),
    ("④ 推理 / 思维链 / 反事实",
     "多步推理为什么容易崩（论文说 agentic 方法「注意力涣散」）的理论背景。",
     [5, 15, 16, 30, 41, 44]),
    ("⑤ 其他",
     "NLP 里的因果推断、字符串编辑距离算法、文本生成图模型。",
     [8, 22, 32, 4]),
]

covered = set()
for title, why, nums in TOPICS:
    w("### %s" % title)
    w("")
    w("*%s*" % why)
    w("")
    w("| # | 标题 | arXiv | 本地 PDF |")
    w("| ---: | --- | --- | --- |")
    for n in nums:
        r = next((x for x in rows if x["ref"] == n), None)
        if not r:
            continue
        covered.add(n)
        a = arxiv_link(r)
        f = "📄 `%s`" % r["file"] if r.get("file") else "—"
        w("| %d | %s | %s | %s |" % (n, r["title"].replace("|", "\\|"), a, f))
    w("")

rest = sorted(set(x["ref"] for x in rows) - covered)
if rest:
    w("> 未分类：%s" % ", ".join(str(x) for x in rest))
    w("")

w("---")
w("")
w("## 三、没拿到 PDF 的（%d 条）" % len(miss))
w("")
w("| # | 标题 | 年份 | 类型 | 原因 | 官方链接 |")
w("| ---: | --- | --- | --- | --- | --- |")
SHORT = {
    26: "开放获取，但被站点反爬拦截",
    42: "付费期刊（曾误配，已撤下错误文件）",
}
for r in miss:
    n = r["ref"]
    kind, desc, url = NO_PAPER.get(n, ("未收录", r["title"], ""))
    reason = SHORT.get(n, STATUS_LABEL.get(r["status"], r["status"]))
    w("| %d | %s | %s | %s | %s | %s |" % (n, r["title"].replace("|", "\\|"), r.get("year", ""),
                                           kind, reason,
                                           ("[链接](%s)" % url) if url else "—"))
w("")
w("> 11 条的分类：**书 2 本**（[10] Imbens & Rubin、[27] Pearl 的 *Causality*，都是 Cambridge 出版，"
  "没有合法免费版）；**付费期刊/会议论文 6 篇**（[2] FSE、[22] Elsevier、[23] Wiley、[42] Annual Reviews、"
  "[54] IEEE ICPC、[53] UAI workshop，学校图书馆账号基本都能下）；"
  "**不是论文的 2 条**（[24] 开源工具、[36] 画图软件 Mermaid）；"
  "**开放获取但抓不到 1 条**（[26] 手动点链接即可免费下）。")
w("")
w("### 自动检索的两处校正（人工核对后修的）")
w("")
w("- **[42] 撤下了一个错误 PDF。** 原引用是 Winship & Morgan 1999《The Estimation of Causal Effects from "
  "Observational Data》（Annual Review of Sociology），自动检索按标题匹配到了 "
  "*Federated* Estimation of Causal Effects from Observational Data（联邦学习，完全无关），"
  "相似度 0.93 却匹配错误 —— 已删除文件并标为付费期刊。")
w("- **[55] 一个是「改名」而不是「找不到」。** 原引用写 Causalbench，arXiv 上的正式标题是 "
  "**CausalBN-Bench**（作者一致：Yu Zhou, Xingyu Wu, Jibin Wu, Liang Feng, Kay Chen Tan），"
  "注意不要和另一篇同名的单细胞 CausalBench 混淆。")
w("")
w("---")
w("")
w("## 四、复现方式")
w("")
w("```bash")
w("# 重新抓一遍（已存在的会跳过）")
w("python fetch_refs.py")
w("")
w("# 重新生成这张索引表")
w("python make_refs_index.py")
w("```")
w("")
w("`papers/refs.json` 里存了每条的完整元数据（原始引用串、标题、年份、arXiv 编号、匹配分数、文件名）。")
w("**匹配分数低于 0.8 的建议人工核一眼**，自动检索偶尔会撞到同名的另一篇。")
w("")

io.open(os.path.join(PAPERS, "README.md"), "w", encoding="utf-8").write("\n".join(out))
print("已生成 papers/README.md（%d 行）" % len(out))
print("PDF: %d 篇，合计 %.1f MB" % (n_pdf, MB))

low = [r for r in rows if str(r.get("source", "")).startswith("search:") and float(r["source"].split(":")[1]) < 0.8]
if low:
    print("\n需要人工核对的低分匹配：")
    for r in low:
        print("  [%2d] %.2f  %s" % (r["ref"], float(r["source"].split(":")[1]), r["title"][:70]))
