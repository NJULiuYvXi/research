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
