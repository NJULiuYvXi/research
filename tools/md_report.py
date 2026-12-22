#!/usr/bin/env python3
"""把 record.jsonl 转成人类可读的 Markdown 轨迹报告。

用法:
    python tools/md_report.py                      # 处理 results/ 下所有运行
    python tools/md_report.py <record.jsonl 路径>  # 只处理一个
输出: 同目录下的 trajectory_report.md
"""
import json
import sys
from pathlib import Path

RESULTS = Path(__file__).resolve().parent.parent / "results"

TOOL_LABEL = {
    "read": "📖 Read file",
    "edit": "✏️ Edit file",
    "write": "✏️ Write file",
    "bash": "⌨️ Run command",
    "grep": "🔍 Search",
    "glob": "📁 Find files",
    "todowrite": "📝 Update todo",
}


def fmt_tool(p, max_out=400):
    tool = (p.get("tool") or "?").lower()
    state = p.get("state") or {}
    inp = state.get("input") or {}
    out = (state.get("output") or "")
    label = TOOL_LABEL.get(tool, f"🔧 {tool}")
    lines = [label]
    if tool in ("read", "edit", "write"):
        lines.append(f"- 文件: `{inp.get('filePath', '')}`")
        if "offset" in inp:
            lines.append(f"- 起始行: {inp.get('offset')}")
    elif tool == "bash":
        cmd = str(inp.get("command", ""))
        lines.append(f"- 命令:\n\n```bash\n{cmd[:600]}\n```")
    elif tool == "grep":
        lines.append(f"- 模式: `{inp.get('pattern', '')}`")
    elif tool == "todowrite":
        todos = inp.get("todos") or []
        cur = [t.get("content", "")[:60] for t in todos if t.get("status") == "in_progress"]
        if cur:
            lines.append(f"- 进行中: {cur}")
    else:
        s = json.dumps(inp, ensure_ascii=False)
        lines.append(f"- 参数: `{s[:200]}`")
    if out:
        snippet = out.strip()[:max_out]
        lines.append(
            "<details><summary>输出（截断）</summary>\n\n"
            f"```\n{snippet}\n```\n\n</details>"
        )
    return "\n".join(lines)


def report_one(record_path: Path) -> Path:
    dd = record_path.parent
    md = [f"# Agent 轨迹报告 — {dd.parent.name} / {dd.name}\n"]

    # 总览：chain.json + eval.json
    chain_p = dd / "chain.json"
    meta = {}
    if chain_p.exists():
        cj = json.loads(chain_p.read_text())
        meta.update(
            model=cj.get("model"), provider=cj.get("provider"), agent=cj.get("agent"),
        )
        for st in cj.get("chain", []):
            meta.setdefault("steps", []).append(
                {
                    "step": f"{st.get('prev_version')} → {st.get('next_version')}",
                    "success": st.get("success"),
                    "elapsed": st.get("elapsed_seconds"),
                    "phases": [p.get("phase") for p in st.get("phases", [])],
                }
            )
    eval_p = dd / "eval.json"
    if eval_p.exists():
        e = json.loads(eval_p.read_text())
        st = (e.get("chain") or e.get("steps") or [{}])[0]
        c = st.get("classification", {})
        m = st.get("metrics", {})
        meta["eval"] = (
            f"recall {m.get('resolving', 0)*100:.0f}% "
            f"(resolved {c.get('tp')}, missed {c.get('fn')}, "
            f"regressed {c.get('fp')}, preserved {c.get('tn')})"
        )
    md.append("## 运行信息\n")
    for k, v in meta.items():
        md.append(f"- **{k}**: {v}")
    md.append("")

    # 逐 phase 的轨迹
    n_tool = n_text = 0
    for line in record_path.read_text().splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        md.append(
            f"\n---\n\n## 步骤 {rec.get('prev_version')} → {rec.get('next_version')}"
            f"  （events: {len(rec.get('events', []))}）\n"
        )
        for e in rec.get("events", []):
            p = e.get("part")
            if not isinstance(p, dict):
                continue
            t = p.get("type")
            if t == "text":
                txt = (p.get("text") or "").strip()
                if txt:
                    n_text += 1
                    md.append(f"\n**💬 模型叙述**\n\n> {txt}\n")
            elif t == "tool":
                n_tool += 1
                md.append(f"\n### [{n_tool}] {fmt_tool(p)}\n")
            elif t == "step-finish":
                tok = p.get("tokens") or {}
                if isinstance(tok, dict) and tok:
                    cache = tok.get("cache") or {}
                    md.append(
                        f"\n<sub>⏱ 本轮 tokens: in={tok.get('input', 0)} "
                        f"out={tok.get('output', 0)} "
                        f"cache_read={cache.get('read', 0)} "
                        f"cache_write={cache.get('write', 0)} "
                        f"reason={p.get('reason', '')}</sub>\n"
                    )
            # step-start / heartbeat 不输出（噪声）
    out_p = dd / "trajectory_report.md"
    out_p.write_text("\n".join(md), encoding="utf-8")
    return out_p


def main():
    targets = []
    if len(sys.argv) > 1:
        targets = [Path(sys.argv[1])]
    else:
        for p in sorted(RESULTS.glob("*/opencode-*/record.jsonl")):
            targets.append(p)
    made = 0
    for t in targets:
        if not t.exists():
            print(f"skip (missing): {t}")
            continue
        out = report_one(t)
        kb = out.stat().st_size // 1024
        print(f"{out.relative_to(RESULTS.parent.parent.parent)} ({kb} KB)")
        made += 1
    print(f"\n共生成 {made} 份报告")


if __name__ == "__main__":
    main()
