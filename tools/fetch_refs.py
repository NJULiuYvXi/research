# -*- coding: utf-8 -*-
"""
把 GraphLocator 论文（arXiv:2512.22469）引用的 55 篇参考文献尽量下载下来。

策略：
  1. 参考文献里已经写明 arXiv 编号的 -> 直接按编号下载
  2. 其余的 -> 用 arXiv API 按标题检索，标题相似度达标才下
  3. 查不到的（书 / 付费期刊 / 工具）-> 记进报告，附 DOI 或官方链接

产物：
  papers/*.pdf          PDF 本体，命名 NN_slug.pdf
  papers/refs.json      每条文献的完整元数据与下载状态
  papers/README.md      索引表
"""
import http.client
import json
import io
import os
import re
import ssl
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from difflib import SequenceMatcher

import certifi

_HERE = os.path.dirname(os.path.abspath(__file__))
# 脚本位于 tools/ 下：向上找含 sources/ 的仓库根
BASE = _HERE
while BASE != os.path.dirname(BASE) and not os.path.isdir(os.path.join(BASE, "sources")):
    BASE = os.path.dirname(BASE)
PAPERS = os.path.join(BASE, "sources", "papers")
os.makedirs(PAPERS, exist_ok=True)

CTX = ssl.create_default_context(cafile=certifi.where())
UA = "Mozilla/5.0 (compatible; refs-fetcher/1.0; +mailto:noreply@example.com)"
ATOM = "{http://www.w3.org/2005/Atom}"

API_SLEEP = 3.0          # arXiv API 礼貌间隔
PDF_SLEEP = 1.0


def fetch(url, timeout=60, tries=3):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
                return r.read()
        except Exception as e:
            last = e
            time.sleep(2 + 2 * i)
    raise last


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").lower()
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def similar(a, b):
    a, b = norm(a), norm(b)
    if not a or not b:
        return 0.0
    seq = SequenceMatcher(None, a, b).ratio()
    wa, wb = set(a.split()), set(b.split())
    jac = len(wa & wb) / max(1, len(wa | wb))
    return max(seq, jac)


STOP = {"a", "an", "the", "of", "on", "in", "for", "and", "to", "with", "from", "via", "is", "are"}


def slug(text, maxlen=48):
    s = norm(text)
    words = [w for w in s.split() if w not in STOP][:8]
    s = "-".join(words)[:maxlen].strip("-")
    return s or "paper"


def arxiv_search(title):
    """按标题检索 arXiv，返回最匹配的一条 entry（或 None）。"""
    q = 'ti:"%s"' % re.sub(r'"', " ", title)
    url = ("https://export.arxiv.org/api/query?search_query="
           + urllib.parse.quote(q) + "&start=0&max_results=5")
    try:
        raw = fetch(url, timeout=45)
    except Exception as e:
        return None, "api-error:%s" % type(e).__name__
    try:
        root = ET.fromstring(raw)
    except Exception as e:
        return None, "xml-error:%s" % type(e).__name__
    best, best_score = None, 0.0
    for e in root.findall(ATOM + "entry"):
        t = " ".join((e.findtext(ATOM + "title") or "").split())
        sc = similar(title, t)
        if sc > best_score:
            best, best_score = e, sc
    if best is not None and best_score >= 0.70:
        return {
            "title": " ".join((best.findtext(ATOM + "title") or "").split()),
            "id": (best.findtext(ATOM + "id") or "").rstrip("/").split("/")[-1],
            "published": (best.findtext(ATOM + "published") or "")[:10],
            "authors": [a.findtext(ATOM + "name") for a in best.findall(ATOM + "author")],
            "score": round(best_score, 3),
        }, "ok(%.2f)" % best_score
    return None, "no-match(best=%.2f)" % best_score


def download_pdf(arxiv_id, path):
    url = "https://arxiv.org/pdf/%s" % arxiv_id
    try:
        data = fetch(url, timeout=120)
    except Exception as e:
        return False, "pdf-error:%s" % type(e).__name__
    if not data.startswith(b"%PDF"):
        return False, "not-a-pdf"
    with open(path, "wb") as f:
        f.write(data)
    return True, "%d KB" % (len(data) // 1024)


def main():
    items = json.load(io.open(os.path.join(PAPERS, "refs_raw.json"), encoding="utf-8"))
    out = []

    for n, body in items:
        rec = {"ref": n, "raw": body[:400]}

        # --- 标题 ---
        m = re.search(r"\b(19|20)\d{2}\b\.\s*(.+)", body)
        rest = m.group(2) if m else body
        title = re.split(
            r"\.\s+(?:In |Proceedings|arXiv|Advances|Transactions|Journal|Findings|"
            r"Association|Annual|The |CoRR|Cambridge|Wiley|IEEE|ACM|Commun|Comput|"
            r"Empirical|Applied|Statistics|Conference|International|Workshop|"
            r"USENIX|NeurIPS|ICLR|ICML|AAAI|IJCAI|SIGSOFT|FSE|ICSE|ASE)", rest, maxsplit=1)[0]
        title = title.strip().rstrip(".")
        rec["title"] = title
        yr = re.search(r"\b((?:19|20)\d{2})\b", body)
        rec["year"] = yr.group(1) if yr else ""

        # --- 已有 arXiv 编号 ---
        ids = re.findall(r"arXiv[:\s]*(\d{4}\.\d{4,5})(?:v\d+)?", body, re.I)
        if ids:
            rec["arxiv"] = ids[0]
            rec["source"] = "explicit"
        else:
            meta, note = arxiv_search(title)
            time.sleep(API_SLEEP)
            if meta:
                rec["arxiv"] = meta["id"]
                rec["source"] = "search:" + str(meta["score"])
                rec["arxiv_title"] = meta["title"]
                rec["arxiv_published"] = meta["published"]
            else:
                rec["source"] = "not-found"
                rec["note"] = note

        # --- 下载 ---
        if rec.get("arxiv"):
            fn = "%02d_%s.pdf" % (n, slug(rec["title"]))
            path = os.path.join(PAPERS, fn)
            if os.path.exists(path) and os.path.getsize(path) > 20000:
                rec["file"] = fn
                rec["status"] = "exists"
            else:
                ok, info = download_pdf(rec["arxiv"], path)
                time.sleep(PDF_SLEEP)
                if ok:
                    rec["file"] = fn
                    rec["status"] = "downloaded"
                    rec["size"] = info
                else:
                    rec["status"] = "download-failed"
                    rec["note"] = info
        else:
            rec["status"] = "no-arxiv"

        out.append(rec)
        print("[%2d] %-14s %s" % (n, rec["status"], title[:78]), flush=True)

    with io.open(os.path.join(PAPERS, "refs.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)

    ok = sum(1 for r in out if r["status"] in ("downloaded", "exists"))
    print("\n完成：%d / %d 篇有 PDF" % (ok, len(out)))


if __name__ == "__main__":
    main()
