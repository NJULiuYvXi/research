"""GraphLocator 环境自检（WSL / Linux 版）。

用法：
    ./run.sh ../utils/linux/verify_env.py
    # 或者
    PYTHONPATH=<code_root> .venv/bin/python verify_env.py
"""
import os
import sys
import tempfile
import textwrap
import traceback

OK = "  [PASS] "
NO = "  [FAIL] "


def check(name):
    def deco(fn):
        def wrapper():
            try:
                info = fn()
                print(OK + name + ((" -> " + str(info)) if info else ""))
                return True
            except Exception as e:
                print(NO + name + " -> " + type(e).__name__ + ": " + str(e))
                traceback.print_exc(limit=3)
                return False
        wrapper.__name__ = fn.__name__
        return wrapper
    return deco


@check("python 版本 / 平台")
def t_platform():
    import platform
    return "Python " + platform.python_version() + " on " + sys.platform + " " + platform.machine()


@check("导入 tree_sitter (py-tree-sitter)")
def t_ts():
    import tree_sitter
    return "OK"


@check("定位官方 tree-sitter 语言库（Linux 原生，无需补丁）")
def t_libpath():
    from rdfs.dependency_graph.graph_generator.tree_sitter_generator.load_lib import get_builtin_lib_path
    p = get_builtin_lib_path()
    assert p.exists(), "库文件不存在: " + str(p)
    return str(p.name) + " (" + str(round(p.stat().st_size / 1048576, 2)) + " MB)"


@check("用 Language(path, name) 加载 python / java 语法")
def t_lang():
    from tree_sitter import Language as TS_Language
    from rdfs.dependency_graph.graph_generator.tree_sitter_generator.load_lib import get_builtin_lib_path
    lib = str(get_builtin_lib_path().absolute())
    got = []
    for name in ("python", "java"):
        lang = TS_Language(lib, name)
        got.append(name + "?" + str(lang is not None))
    return ", ".join(got)


@check("真实解析一段 Python 代码（Parser + Query）")
def t_parse():
    from tree_sitter import Parser, Language as TS_Language
    from rdfs.dependency_graph.graph_generator.tree_sitter_generator.load_lib import get_builtin_lib_path
    src = textwrap.dedent('''
        import os

        class Foo:
            def __init__(self, x):
                self.x = x

            def bar(self):
                return helper(self.x)

        def helper(v):
            return v * 2
    ''')
    p = Parser()
    lang = TS_Language(str(get_builtin_lib_path().absolute()), "python")
    p.set_language(lang)
    tree = p.parse(src.encode())
    q = lang.query("""
        (function_definition name: (identifier) @func)
        (class_definition name: (identifier) @cls)
    """)
    caps = q.captures(tree.root_node)
    if isinstance(caps, dict):
        names = [n.text.decode() for n in caps.get("func", [])] + [n.text.decode() for n in caps.get("cls", [])]
    else:
        names = [n.text.decode() for n, _ in caps]
    assert "helper" in names and "Foo" in names, "捕获结果异常: " + str(names)
    return "captured " + str(sorted(set(names)))


@check("构建 RDFS：Repository + construct_dependency_graph 端到端")
def t_rdfs():
    from rdfs.dependency_graph import construct_dependency_graph, Repository
    from rdfs.dependency_graph.graph_generator import GraphGeneratorType
    from rdfs.dependency_graph.models.language import Language

    d = tempfile.mkdtemp(prefix="gl_smoke_")
    with open(os.path.join(d, "a.py"), "w", encoding="utf-8") as f:
        f.write("import b\n\nclass A:\n    def m(self):\n        return b.helper(1)\n")
    with open(os.path.join(d, "b.py"), "w", encoding="utf-8") as f:
        f.write("def helper(x):\n    return x + 1\n")

    repo = Repository(d, Language.Python)
    g = construct_dependency_graph(repo, GraphGeneratorType.TREE_SITTER, Language.Python)
    nxg = g.graph if hasattr(g, "graph") else g
    return str(nxg.number_of_nodes()) + " nodes / " + str(nxg.number_of_edges()) + " edges"


@check("导入 litellm（LLM 调用层）")
def t_litellm():
    import litellm
    return "litellm " + getattr(litellm, "__version__", "?")


@check("导入评测脚本 eval_metric（依赖 torch）")
def t_eval_metric():
    import torch
    import eval_metric
    return "torch " + torch.__version__ + (" (CUDA " + torch.version.cuda + ")" if torch.version.cuda else " (CPU)")


@check("数据集文件是否齐全")
def t_datasets():
    # 定位代码根（含 graphlocator.py 的目录；兼容 ./src/ 与 ./code/ 布局）
    here = os.path.dirname(os.path.abspath(__file__))
    while here != os.path.dirname(here):
        if os.path.isfile(os.path.join(here, "graphlocator.py")):
            break
        if os.path.isfile(os.path.join(here, "src", "graphlocator.py")):
            here = os.path.join(here, "src")
            break
        here = os.path.dirname(here)
    want = ["swe_bench_lite.jsonl", "locbench.jsonl", "multi_swe_bench_java.jsonl",
            "swe_bench_lite_gt_entities_3levels.json",
            "locbench_gt_entities_3levels.json",
            "multi_swe_bench_java_gt_entities_3levels.json"]
    missing = [w for w in want if not os.path.exists(os.path.join(here, "datasets", w))]
    assert not missing, "缺少: " + str(missing)
    return "6/6 齐全（无需联网下载 HuggingFace）"


@check("API Key 环境变量是否已设置")
def t_keys():
    have = [k for k in ("OPENAI_API_KEY", "ANTHROPIC_API_KEY") if os.environ.get(k)]
    if not have:
        return "未设置（只影响真正调用 LLM；建图/RDFS 不需要）"
    return "已设置: " + ", ".join(have)


if __name__ == "__main__":
    print("=" * 64)
    print("GraphLocator 环境自检 (WSL / Linux)")
    print("=" * 64)
    results = [f() for f in (t_platform, t_ts, t_libpath, t_lang, t_parse, t_rdfs,
                             t_litellm, t_eval_metric, t_datasets, t_keys)]
    print("=" * 64)
    print("通过 %d / %d" % (sum(results), len(results)))
    sys.exit(0 if all(results) else 1)
