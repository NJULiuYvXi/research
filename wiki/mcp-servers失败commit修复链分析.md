# modelcontextprotocol/servers 失败 commit 修复链分析

> 扫描范围：主线最近 120 个 commit（2026-11-18 ~ 2026-11-27）
> 方法：对每个 commit 查询 GitHub Actions check-runs 结论，标记 failure / timed_out / startup_failure，再追踪后续修复直到恢复绿色
> 数据：6 个失败 commit / 120（失败率 5%），全部集中在 Windows runner
> 关联：TrailBench 的"失败 → 修复 → 转绿"实例构造方法；与 spec-kit 链中 `.extensionignore` 的"Windows 反斜杠路径"考察点呼应

## 一、链 A：memory server 的 Windows 锁测试竞态（11-18 → 11-27，跨度 9 天）

### 失败段（3 个 commit，同一个 check：`Test memory (Windows):failure`）

| commit | 日期 | 说明 | 改动 |
|---|---|---|---|
| `77d1bf3fea` | 11-18 | Merge PR #5628（git junction 防逃逸） | 改的是 git server，却撞上 memory 失败 |
| `640a8c3177` | 11-18 | Merge PR #5614（CI 重命名） | 纯 CI 配置 |
| `9db3591f84` | 11-18 | Merge origin → registry-entries | changeset 合并 |

三个失败 commit 的自身改动都与 memory 无关——说明不是某个 PR 引入的回归，而是 **既有的 file-lock 测试在 Windows 上存在竞态**，被当天的合并潮放大暴露。

### 修复第一波：修产品代码（`src/memory/index.ts`）

- `7e0a6c4685` **fix(memory): keep retrying a lock put-back that Windows refuses for a moment**（PR #5637）
  Windows 会短暂拒绝锁的 put-back（lock 被替换后句柄尚未释放），修复为带窗口的重试
- `7a1511cd2e` **fix(memory): bound a lock put-back by the guard's age and fail it plainly**
  给 put-back 加年龄上界，超限后明确失败而不是无限等
- `8b63551728` Merge PR #5637 → **CI 转绿**

### 修复第二波：修测试语义（9 天后补刀）

- `53afb97437` **test(memory): count a real Windows refusal of the lock put-back as a retry, not a failure**（PR #5684）
  承认"Windows 拒绝一次 put-back"是合法平台行为，测试中计为 retry 而非 failure
- `5de8459a2c` Merge PR #5684 → 稳定绿

### 链 A 模式总结

先修代码（增加重试窗口）→ CI 绿 → 9 天后同类失败仍出现 → 修改测试断言语义（把平台现实编码进测试）。是"产品修复"与"测试修复"分工的典型样本。

## 二、链 B：git server GHSA 安全修复引发 Windows 测试回归（11-27，一天闭环）

### 背景

11-27 一天合并 6 个 GHSA 安全修复 PR（`.git` 目录逃逸、alternates 并发竞态等），其中两个安全修复的直接提交跑挂了 CI。

### 失败段

| commit | 说明 | 失败 check |
|---|---|---|
| `fbf22da3d8` | fix(git): GHSA-3whj-m8jj-x97q —— `--repository` 根可经 `.git` 文件重定向到其他仓库 | Test git (Windows) |
| `a2ae0ae677` | fix(git): GHSA-5pwg-5xfw-x322 —— 并发 alternates 重写可读仓库外对象 | **Coverage git + Test git + Windows 三连挂**（最重） |
| `00abeccf37` | fix(git): linked worktree 按解析后路径链接对象 | Test git (Windows) |

### 修复段（全部是测试断言的跨平台修正）

- `f5fa4cae3d` test(git): 用路径语义比较记录的 root（`test_root_git_dir.py`）
- `0697ac0c50` Merge PR #5673 → GHSA-3whj 落地，绿
- `3a9143021c` test(git): marker blob 在所有平台统一写 **LF 行尾**（`test_alternates_race.py`）
- `eb9c526b84` test(git): alternates 条目按**字节**比较（而非按行/编码）
- `b85db8a8c7` Merge PR #5677 → GHSA-5pwg 落地，绿

### 链 B 模式总结

安全修复改变了路径/对象的表示方式（resolved path、bytes），测试里旧的字符串/文本比较随之失效——修复方式是逐个把断言升级为平台无关语义：路径比较、字节比较、统一行尾。

## 三、方法论观察

1. **失败集中度**：6 个失败全部来自 Windows runner，没有一个是"逻辑写错被测试抓住"的经典场景。该仓库当前的失败模式几乎完全是跨平台文件系统差异（锁拒绝、路径表示、行尾、编码比较）。
2. **最长的修复链跨 9 天**，中间穿插大量无关合并；根治靠一个专门的 `test(memory)` commit——说明"转绿"不等于"修完"，需要观察后续是否复发。
3. **安全修复与 CI 失败共生**：改路径安全语义的 commit 天然容易破坏跨平台断言，修复链里"安全本体"与"测试适配"是两拨 commit，适合拆成两阶段任务。

## 四、TrailBench 风格实例草案（可直接落成任务描述）

**实例 A（链 A，F2P = `Test memory (Windows)` 中 file-lock 相关用例）**
- base：`77d1bf3fea`（失败态）
- 变更请求：memory server 的锁归还（put-back）在 Windows 上会被系统短暂拒绝，导致锁丢失与测试失败。要求：(1) 产品代码对 Windows 的瞬时拒绝做有界重试，超界明确失败；(2) 测试把合法的平台拒绝计为 retry 而非 failure。
- 考察点：理解文件锁在 Windows（ LockFileEx 语义）与 POSIX（flock）上的差异；区分"产品缺陷"与"测试语义缺陷"两类修法。
- 难点：两处修复分属 `src/memory/index.ts` 与 `__tests__/file-lock.test.ts`，改对一半 CI 仍红。

**实例 B（链 B，F2P = `Test git (Windows)` + `Coverage git`）**
- base：`a2ae0ae677`（三连挂）
- 变更请求：并发场景下 alternates 测试在 Windows 上间歇失败。要求：测试的 marker blob 统一 LF 行尾、alternates 条目按字节比较、root 断言用路径语义。
- 考察点：行尾/编码/路径在跨平台测试中的表示；修的是测试，但必须与安全修复（resolved path 链接）的语义对齐。
- 难点：三个测试文件需要同时修正，漏一个 check 仍红。

> 若落成正式实例：gold patch 可直接取修复段 commit 序列的合并 diff（A：`7e0a6c4685 + 7a1511cd2e + 53afb97437`；B：`f5fa4cae3d + 3a9143021c + eb9c526b84`），test_patch 从修复段新增的测试改动中提取。注意 P2P 需剔除 `Test memory (Windows)` 中已知 flaky 的其余用例，或在 Windows runner 上做双轮一致性校验。
