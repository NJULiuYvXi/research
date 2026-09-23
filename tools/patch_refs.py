# -*- coding: utf-8 -*-
"""
对 fetch_refs.py 的自动结果做人工校正：

  1. 三篇其实有 arXiv 版本、但自动检索没命中的 -> 补下
      [7]  2506.21215   Unveiling Causal Reasoning in LLMs: Reality or Mirage?
      [17] 2403.09606   Large Language Models and Causal Inference in Collaboration
      [38] 2103.02582   D'ya like DAGs? A Survey on Structure Learning and Causal Discovery
  2. 一处 URL 格式错误（老式 arXiv 编号带 archive 前缀）-> 重下
      [32] cmp-lg/9610005   Learning string edit distance
  3. 一处自动检索的**误匹配** -> 删掉错误 PDF，改标为付费期刊
      [42] 原引用是 Winship & Morgan 1999 (Annual Review of Sociology)，
          被错配成 "Federated Estimation of Causal Effects..."（联邦学习，完全无关）
  4. 三篇不在 arXiv 但有官方免费 PDF -> 直接从官方站点取
      [33] Spirtes & Zhang 2016，Applied Informatics（SpringerOpen，开放获取）
      [26] Pearl 2009，Causal Inference in Statistics: An Overview（作者主页）
      [29] Pearl 2019，The Seven Tools of Causal Inference（作者主页）
"""
import io
import json
import os
import re
import ssl
import time
import urllib.request

import certifi

_HERE = os.path.dirname(os.path.abspath(__file__))
# 脚本位于 tools/ 下：向上找含 sources/ 的仓库根
BASE = _HERE
while BASE != os.path.dirname(BASE) and not os.path.isdir(os.path.join(BASE, "sources")):
    BASE = os.path.dirname(BASE)
PAPERS = os.path.join(BASE, "sources", "papers")
CTX = ssl.create_default_context(cafile=certifi.where())
UA = "Mozilla/5.0 (compatible; refs-fetcher/1.0)"

STOP = {"a", "an", "the", "of", "on", "in", "for", "and", "to", "with", "from", "via", "is", "are"}


def slug(text, maxlen=48):
    s = re.sub(r"[^a-z0-9 ]+", " ", (text or "").lower())
    s = re.sub(r"\s+", " ", s).strip()
    words = [w for w in s.split() if w not in STOP][:8]
    return ("-".join(words)[:maxlen].strip("-")) or "paper"


def get(url, timeout=120):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
        return r.read()


# ref -> (arxiv_id 或 None, 直接 PDF URL 或 None, 说明)
FIX = {
    7:  ("2506.21215", None, "自动检索未命中，人工补上"),
    17: ("2403.09606", None, "自动检索未命中，人工补上"),
    38: ("2103.02582", None, "自动检索未命中，人工补上"),
    32: ("cmp-lg/9610005", None, "老式 arXiv 编号需带 archive 前缀，重下"),
    33: (None, "https://applied-informatics-j.springeropen.com/counter/pdf/10.1186/s40535-016-0018-x",
         "Applied Informatics 是开放获取期刊，从官方站点取"),
    26: (None, None,
         "Statistics Surveys 是开放获取，官方 PDF 在 Project Euclid，"
         "但该站有反爬（脚本拿到的是一段 HTML 挑战页），需手动点链接下载："
         "https://doi.org/10.1214/09-SS057"),
    29: (None, "http://ftp.cs.ucla.edu/pub/stat_ser/r481.pdf",
         "Pearl 本人主页提供的免费版"),
    28: (None, "http://ftp.cs.ucla.edu/pub/stat_ser/r346-jmlr-reprint.pdf",
         "对应 Pearl 的 UCLA 技术报告 R-346（JMLR W&CP 版），作者主页免费提供"),
    55: ("2404.06349", None,
         "注意：这篇论文后来改名了。原引用写的是 Causalbench，arXiv 上的正式标题是 "
         "CausalBN-Bench（作者一致：Yu Zhou, Xingyu Wu, ... Kay Chen Tan），不是另一篇同名的单细胞 CausalBench。"),
}

# 需要撤下的错误下载
RETRACT = {
    42: ("Annual Review of Sociology 是付费期刊，"
         "原引用 Winship & Morgan 1999 被自动检索错配成了无关的联邦学习论文，已删除错误文件"),
}

rows = json.load(io.open(os.path.join(PAPERS, "refs.json"), encoding="utf-8"))
byref = {r["ref"]: r for r in rows}

# ---- 1. 撤下错误文件 ----
for n, note in RETRACT.items():
    r = byref.get(n)
    if not r:
        continue
    if r.get("file"):
        p = os.path.join(PAPERS, r["file"])
        if os.path.exists(p):
            os.remove(p)
            print("[%2d] 已删除错误文件 %s" % (n, r["file"]))
    r.pop("file", None)
    r.pop("arxiv", None)
    r.pop("arxiv_title", None)
    r["status"] = "no-free"
    r["note"] = note
    r["source"] = "retracted-wrong-match"

# ---- 2. 补下 / 重下 ----
for n, (aid, direct, note) in FIX.items():
    r = byref.get(n)
    if not r:
        continue
    fn = "%02d_%s.pdf" % (n, slug(r["title"]))
    path = os.path.join(PAPERS, fn)

    # 老文件如果名字不同，先清掉
    for old in os.listdir(PAPERS):
        if old.startswith("%02d_" % n) and old.endswith(".pdf") and old != fn:
            os.remove(os.path.join(PAPERS, old))
            print("[%2d] 清理旧文件 %s" % (n, old))

    # 26 这条没有可直接抓的 URL，只往 refs.json 里写说明
    if direct is None and aid is None:
        r["status"] = "no-free"
        r["note"] = note
        r["source"] = "manual"
        print("[%2d] 无法自动抓取，已改为人工说明" % n)
        continue

    url = direct if direct else ("https://arxiv.org/pdf/%s" % aid)
    try:
        data = get(url)
    except Exception as e:
        print("[%2d] 下载失败 %s: %s" % (n, url, type(e).__name__))
        r["status"] = "download-failed"
        r["note"] = note
        r["source"] = "manual"
        continue

    if not data.startswith(b"%PDF"):
        print("[%2d] 返回的不是 PDF: %s" % (n, url))
        r["status"] = "download-failed"
        r["note"] = note + "（返回内容不是 PDF）"
        r["source"] = "manual"
        continue

    with open(path, "wb") as f:
        f.write(data)
    r["file"] = fn
    r["status"] = "downloaded"
    r["size"] = "%d KB" % (len(data) // 1024)
    r["note"] = note
    r["source"] = "manual"
    if aid:
        r["arxiv"] = aid
    r["url"] = url
    print("[%2d] 已下载 %s  (%s)" % (n, fn, r["size"]))
    time.sleep(1)

rows.sort(key=lambda r: r["ref"])
with io.open(os.path.join(PAPERS, "refs.json"), "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=1)

ok = sum(1 for r in rows if r["status"] in ("downloaded", "exists"))
print("\n校正后：%d / %d 篇有 PDF" % (ok, len(rows)))
