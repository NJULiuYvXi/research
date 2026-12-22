# swe-chain 实验产出

目录结构完全对应上游 CUHK-ARISE/SWE-Chain 仓库的布局，但**只包含本人实验产生的数据**；上游作者的代码、脚本、提示词模板、LICENSE 等文件一律未上传（空目录以 .gitkeep 占位）。

## 有内容的部分（本人实验产出）

- `results/flask_2.0.0_to_2.3.3/opencode-openrouter-anthropic-claude-haiku-5.5/` — Flask 基准实验：chain.json、record/live_log jsonl（含 pretty 副本）、record_summary.json、eval.json（recall 0.66% / precision 100%）、replay_curr/prev_results.jsonl
- `metadata/spec-kit_1.0.0_to_1.0.4/` — 自建 spec-kit 链五步流水线产物：各版本 changelog tasks、differences/（版本间 diff）、synthetic/（matching/synthesis/completing 三阶段产出）
- `oracle/spec-kit_1.0.0_to_1.0.4/` — 自建链的 oracle 测试结果
- `data/spec-kit_1.0.0_to_1.0.4_specs_chain.jsonl` — 最终链文件（+pretty 副本、+ spec-kit_specs/ 分步 Markdown）
- `dockerfiles/spec-kit.Dockerfile` — 本人编写的 spec-kit 构建环境

## 空目录说明（仅保留结构，内容为上游作者文件，未上传）

`__pycache__/ agent/ evaluation/ fetchers/ generate/ parsers/ prompts/ synthetic/ validation/`

## 复现环境说明（本地改动，未上传文件内容）

- `packages.yaml` 追加 spec-kit 条目（source: github, repo: github/spec-kit, chain 1.0.0→1.5.0）
- `fetchers/package.py` 新增 get_available_versions_github()（git ls-remote 解析 tag）
- `fetchers/changelog_fetcher.py` 新增 fetch_spec_kit_changelog()（解析 CHANGELOG.md 的 `## [x.y.z]` 标题）
- `validation/utils.py` 测试收集改用 `pytest -o addopts= --collect-only -q`
- `agent/claudecode.py` 透传 ANTHROPIC_AUTH_TOKEN/BASE_URL

实验 agent：OpenCode CLI + OpenRouter，模型 anthropic/claude-haiku-5.5。

## Triple-run 重复实验（2026-12-21 补充上传）

同一道单步题用相同配置（opencode + OpenRouter + anthropic/claude-haiku-5.5, effort high）连跑 3 次的方差实验，另含手动复现与 opus 对照：

- `results/triple_flask_2.1.2_to_2.1.3_run{1,2,3}/` — recall 0/6 ×3，零回归（其中 run1 为空补丁"摆烂"运行）
- `results/triple_jinja2_2.9.2_to_2.9.3_run{1,2,3}/` — recall 0/4、4/4、4/4（双峰行为：一次摆烂、两次满分）
- `results/triple_urllib3_2.2.0_to_2.2.1_run{1,2,3}/` — recall 0/2 ×3；注意 urllib3 套件有约 22 条环境性失败（dummyserver 代理时序），eval 的 fp 计数需按空补丁基线剔除
- `results/flask_2.1.2_to_2.1.3/` — 手动复现：haiku 与 **opus-5.5** 对照，两者均 recall 0/6 且失败集合与 triple 基线逐条相同（test_cli.py 6 条）→ 该题对两代模型都是结构性困难
- `results/flask_2.1.2_to_2.1.3_silent/` — 未开 SWECHAIN_VERBOSE 的重复运行（数据等价）
- `results/flask_2.1.0_to_2.1.1{,_demo1}/` — verbose 输出功能演示（一次通过，hidden check 474/478）
- `results/triple_run.log` / `triple_eval.log` — 运行与评测流水日志

环境备注：urllib3 镜像构建曾因 Debian 11 (bullseye) EOL 失败，已将 `dockerfiles/urllib3.Dockerfile` 基础镜像改为 `python:3.10-slim-bookworm`（Python 仍 3.10）。单步链抽取与 oracle 软链接方法见 `data/single/`（未上传，方法记录于此）。
