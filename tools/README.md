# tools/ — 辅助工具（非项目源码）

本目录存放**为整理资料 / 复现环境而写的辅助脚本**。

> 目录分工：
> - `src/` —— 项目源码（当前：GraphLocator 复现环境）
> - `utils/` —— **团队后续开发的代码**（公共模块 / 工具）
> - `tools/` —— 本目录：资料管理、文档生成、环境搭建这类**辅助脚本**

| 文件 | 作用 |
| --- | --- |
| `fetch_refs.py` | 按 arXiv API 批量下载论文引用（产出 `papers/*.pdf` 与 `refs.json`） |
| `patch_refs.py` | 对自动下载结果做人工校正（补漏、修错配、换官方免费源） |
| `make_refs_index.py` | 由 `papers/refs.json` 生成 `papers/README.md` 索引表 |
| `collect_compared_papers.py` | 从对比文档里挑出实际引用的论文，复制到 `papers/compared/` |
| `make_innovation_html.py` | 生成 `docs/GraphLocator/GraphLocator_创新点与可借鉴思路.html` |
| `env_run.bat` | Windows 运行入口（设置 PYTHONPATH、加载 `keys.bat`、切到 `src`） |
| `keys.bat.example` | Windows 的 API Key 模板（复制为 `keys.bat` 后填写） |
| `requirements-noheavy.txt` | 去掉 torch / tree_sitter 的依赖清单 |
| `linux/` | Ubuntu 环境脚本（`setup_ubuntu.sh`、`run.sh`、`verify_env.py` 等） |
| `ts_build/` | Windows tree-sitter 语言库构建工程 |

> 这些脚本都按「从自身位置向上找到仓库根」定位路径，整体移动目录后仍可正常运行。
