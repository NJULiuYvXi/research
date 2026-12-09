# 

SWE\-CI（2026，仅预印本）​

commit\-to\-commit 的 CI 循环评测：按原生提交顺序逐个 commit 推进，每步暴露 ground\-truth 测试做回归检查，双 agent 协议。SWE\-Milestone 对它的批评：单 commit 粒度太细，大量琐碎改动（格式、文案）不构成有意义的功能单元。



SWE\-Milestone（原 EvoClaw，ICML 2026）

DeepCommit 从真实 commit 历史重建里程碑级 DAG，agent 在同一仓库上按依赖顺序连续实现里程碑，F2P/P2P 自动评分。定位是“功能内聚 \+ 真实时间依赖”的中间粒度——比 commit 粗、比 release 细。


SWE-Chain（NeurIPS 2026，CUHK）​
链式发布级升级：9 个真实 Python 包（pytest、flask、urllib3、poetry、xarray…）12 条升级链、155 个版本过渡、1,660 个任务。核心设定是agent 上一步产出的代码就是下一步的起点——早期引入的 bug 会滚到后续版本。规格用 DecompSynth 管道从 release notes + 代码 diff 合成（干净、可实现）。最强配置 Claude Opus 4.7 也只有 60.8% 解决率。

SlopCodeBench（NeurIPS 2026）​

不考“功能对不对”，考代码是否越写越烂：agent 在从零搭的代码库上连续接需求，测结构侵蚀和啰嗦漂移（verbosity drift）。之前给你细讲过。



SWE\-Marathon（NeurIPS 评测与数据集分会，Abundant AI）​

马拉松级超长任务：只有 20 个任务，但每个要跑数小时、平均消耗 2720 万 token——Rust 写 C 编译器、Rust 重写 Kubernetes 控制面、克隆 Slack/Excel、ML 后训练等四类。亮点是防 reward hacking 的多层验证（隐藏测试 \+ 网络隔离 \+ 对抗审计），因为任务越长 agent 越爱钻空子。首发时最强配置 pass@1 不到 30%。



# 三个phase

### Phase 1 · 预处理（纯规则，无 agent）—— 已完成



collect：从 GitHub 抓原始数据——main 分支 commit、PR、issues、releases（产物在 preprocessed/ 的 raw\_data 和 jsonl）；

源码过滤：按 yaml 剔除 docs、测试、i18n 等非源码 commit，剩 85 个有效 main commit；

commit DAG：还原 commit 先后与父子关系，生成 commit\_dag\.json；

Code Maat\-\-\-\-\-\-（**Code Maat 是一个独立的开源软件演化分析工具（Adam Tornhill 写的，出自他《Your Code as a Crime Scene》那本书的方法论），核心思路：不看代码本身，只挖 git 历史——谁在什么时间改了哪些文件、改了多少）** \+ 符号：Java 跑出 churn/hotspot/coupling 度量；ast\-grep \-\-\-\-\-\-\-\-**（ast\-grep 是一个 Rust 写的、基于 AST 的代码搜索工具（命令行名 sg，npm 包装叫 @ast\-grep/cli，你当时装的 v0\.51\.3）。和 grep 用正则匹配文本不同，它先用 tree\-sitter 把源码解析成语法树再查找——所以它能区分“函数定义”、“函数调用”、“字符串里碰巧同名的文本”，而不是碰字面。）**对每个 commit 提取变更符号（你 82/85 成功）。这些给 Phase 2 的 agent 当“证据材料”。

### Phase 2 · 里程碑 DAG 构建（Claude Code agent，4 个 stage）—— 已完成



stage1 种子发现：agent 找出“新功能核心 commit”作种子；

stage2 合并扩展：把相关 commit 归到种子周围，形成里程碑草案；

stage3 依赖推断：判断谁必须先做，生成依赖边；

stage4 平衡拆分：过大里程碑按 CV（你 final\_cv=0\.784）拆成 M\{n\}\_sub\-XX，保证无环、100% 覆盖。

产出：milestones\.csv（21 个）\+ dependencies\.csv（13 条边）。这一步是唯一依赖 LLM 的环节，也是你假 SHA 问题的源头——agent 输出的 SHA 必须真实存在于仓库。

### Phase 3 · 环境解析（agent \+ Docker/Colima）—— 停在 testbed 构建



base 镜像：为起始版本搭可运行的 Docker 环境（你已 PASS，3\.53GB）；

testbed 构建：按 milestones\.csv 把仓库重放到每个里程碑的 start/end 状态（你卡在这：8 个假 SHA 导致 checkout 失败）；

测试收集与分类：在 start/end 两个状态各跑一遍测试，得出 F2P（原来挂→现在过，核心验收标准）和 P2P（原来过→必须保持过，防回归）；

flaky 过滤：剔除不稳定测试，保证评分可信。











stage1 · 种子发现（Milestone Seed Discovery）​



任务：从 85 个 commit 里挑出 \< 20 个“里程碑种子”——大功能的起点 commit；

喂的数据：main\_commits\.jsonl（标注了每个 commit 的 DAG 层级/入度/出度/祖先/后代数，prompt 里反复强调"YOU MUST READ THIS FILE COMPLETELY"）、Code Maat 分析、可按需查询的 PR/issues；

判断信号：语义（commit message）\+ 结构（后代多=影响大→优先）\+ churn（改动量）；

输出：milestone\_seeds\.jsonl，每个种子必须给 confidence\_score、六选一的 milestone\_type（breaking\_change / major\_feature / platform\_support / security\_fix / architectural\_refactor / dependency\_update）、rationale（必须引用 DAG 指标）。

stage2 · 里程碑合并（Consolidation，主 agent 编排器）​



任务：把种子变成完整里程碑，分三个 Phase：

分组：按语义相似、文件重叠、DAG 拓扑把种子聚成 2\~5 个一组，并行发 subagent（所以有那份 subagent prompt）；

流式合并：subagent 的扩写提案边回边收，解决冲突、合并过小里程碑；

迭代验证：校验 commit 覆盖 100%、分区不重叠、路径完整，不过就迭代修；

输出：里程碑草案 milestones\.csv \+ seed\_groups\.json。你日志里那个 seed\_group\_analysis 找不到 的 warning 就发生在这阶段。

stage3 · 依赖推断（DAG Dependency Validation）​



任务：对候选依赖边做代码级验证，两条线：该补的边补上（Strong/Weak/INVALID 三档）、已有的边定强度（Strong/Weak）；

硬约定：方向语义 source → target 表示 target 依赖 source；来自 commit DAG 的推断边默认视为正确，agent 只做验证和分级；

流程：主 agent 定候选池 → subagent 并行（给它们的工具：按 commit 看文件、搜定义、跨 commit 对比）逐边查代码证据 → 主 agent 复核 → 终检无环；

原则：Code\-First（以代码证据为准，不看 commit message 猜）、保守验证、只留直接依赖；

输出：dependencies\.csv（13 条）。

stage4 · 平衡拆分（DAG Balancing）​



任务：全局优化——让所有里程碑的 src\_loc 变异系数 CV \< 1\.0（你跑出的 final\_cv=0\.784 就是达标结果），三阶段迭代：

主 agent 全局分析，找出过大/过小里程碑；

subagent 并行拆分大 commit；

主 agent 重组：拆大的（M\{n\}\_sub\-XX 命名）、并小的、验证 CV，不达标再来一轮；

细规则很多：比如每个里程碑最多一个 integration\_test\_commit、拆分时外部依赖不能盲目继承、跳过纯文档里程碑——你 Phase 3 卡住的 8 个假 SHA 正是 stage4 拆分阶段写出的 M3\_sub\-\* / M6\_sub\-\* 行，agent 在这里“创作”了不存在的 commit SHA，而 prompt 并没有强制它逐个校验 SHA 真实性。





Phase 1 产物

```Plain Text
/Users/s/Documents/DeepCommit/DATA/github_data/preprocessed/github_spec-kit_v1.3.0_v1.4.8/
```

![image\.png](图片和附件/deepcommit-image-5.png)



![image\.png](图片和附件/deepcommit-image-1.png)

Stage 1 · 种子发现（Seed Discovery）

目标：从所有 commit 里找出"里程碑种子"——即开启一个新开发主题的那个 commit，而不是增量修补。



输入：main\_commits\.jsonl（每个 commit 带 DAG 统计）\+ codemaat\_analysis\.json，按需查 PR/issue/release。



agent 做 LLM\-as\-Judge，用三类信号综合判断，没有硬编码规则：



DAG 拓扑：descendants\_count（有多少后续 commit 依赖它，越高影响越大）、layer（拓扑层，越低越基础）、in/out\_degree

语义：commit message、PR 标题（找 breaking/security/enhancement 标签）、文件变更

演化模式：Code Maat 的 hotspot（高频修改文件）、entity churn（新功能 additions≫deletions，重构则约等于）、temporal churn（活动尖峰）

挑出 \<20 个种子，每个打上类型（major\_feature / breaking\_change / platform\_support / security\_fix / architectural\_refactor / dependency\_update）和置信度。



输出：milestone\_seeds\.jsonl。你的结果里 milestone\_seed\_db8c812\_1 这类 ID 就是这一阶段定的。



Stage 2 · 里程碑合并（Milestone Consolidation）

目标：把种子扩展成完整的里程碑集合，且满足每个 commit 恰好属于一个里程碑（100% 覆盖、无重叠）。



输入：stage1 的种子 \+ subgraphs/ \+ seed\_groups\_analysis\.json（这两个是预计算的种子共现关系）。



agent 做什么：主 agent itself 跑三阶段：



分组：用 LLM 判断把种子分成 2\-5 个一组，依据是 DAG 共现（最强信号）\> 文件重叠 \> 语义主题。然后并行启动子 agent，每组一个，让它们各自扩展出该组的里程碑提案。

流式集成：子 agent 结果一回来就并入全局集合，解决冲突（同一 commit 被多个提案认领）、合并过小的里程碑。

迭代校验：调用 MCP 工具 analyze\_commit\_coverage 检查 100% 覆盖、validate\_milestone\_partitioning 检查无重叠无环、analyze\_milestone\_conflicts 检查路径完整性，不通过就修，反复到全绿。

输出：milestones\.csv（初版）\+ seed\_groups\.json \+ dependency\_proposals\.csv（顺手记录的候选依赖边）。



Stage 3 · 依赖推断（Dependency Inference）

目标：确定里程碑之间的依赖 DAG——谁必须先完成，谁才能开始。



方向约定：source → target 表示 target 依赖 source。



输入：stage2 的里程碑表 \+ 候选依赖边 \+ 预筛选的高潜候选 \+ commit DAG。



agent 做什么：这里有个关键设计——代码优先。它派 5\-10 个子 agent 并行，直接读 git 仓库在对应 commit 的真实代码来判定：



验证候选边：三选一 Strong / Weak / INVALID（不确定时倾向 INVALID，宁可少连边）

给已推断边定强度：Strong 或 Weak

每条边打两个标签：



维度        取值

类型        FUNC（target 调用 source 的 API/继承）、NFR（版本递进、安全约束等非功能关系）、TEXT（只是改了 source 的代码但不使用其功能）

强度        Strong（上游缺失会阻塞下游执行）、Weak（独立也能跑，只是有耦合）

最后主 agent 复核证据、去重、跑 DAG 无环校验。



输出：dependencies\.csv。你的结果里那条 milestone\_seed\_224002b\_2 → M6\_sub\-02 FUNC Strong 就是典型——子任务调用了只有源里程碑才定义的方法。



Stage 4 · 里程碑平衡（Milestone Balancing）

目标：让所有里程碑的大小均匀——用源码行数 src\_loc 的变异系数 CV 衡量，要求 CV \< 1\.0。



为什么重要：SWE\-bench 类评测要求每个任务工作量相近，否则里程碑大小差异太大没办法公平比较 agent 表现。



输入：stage2/3 的里程碑表和依赖表。



agent 做什么：迭代式三阶段优化（可能跑多轮）：



全局分析：调用 identify\_imbalances\.py 脚本算出 CV 和极端大的里程碑。若 CV 已 \<1\.0 直接结束。对超大里程碑（\>50 commit 或 \>5 倍均值）强制启动深度分析子 agent。

并行 commit 拆分：子 agent 在独立 worktree 上把单个巨大的 commit 拆成多个小 commit（生成 patch \+ METADATA\.json），便于下一步重新分组。

全局重组：把过大的里程碑拆成子里程碑（M\{n\}\_sub\-01 格式）、把过小的合并、重映射依赖边、跑 DAG 无环校验、重算 CV。终止条件：CV\<1\.0 成功 / 达到最大轮次 / CV 不再改善则警告退出。

输出：更新后的 milestones\.csv \+ dependencies\.csv \+ milestone\_balancing\_report\.json。你的结果 final\_cv=0\.784, status=SUCCESS 就是这一步达到目标了——M3\_sub\-01、M6\_sub\-04 这些子里程碑就是拆分产物。





Phase 3 = 环境解析（Env Resolution）​：变成可以实际运行、可以自动评分的执行环境。前两个阶段回答“该做什么任务”，Phase 3 回答“在什么环境里做、怎么验收”。



三步：



1. base 镜像（起点环境）​

让 agent 给仓库起始版本（v1\.3\.0）搭一个能跑起来的 Docker 环境：装依赖、能编译、能跑测试。你这里已完成——base\-temp:latest 3\.53GB，validation\_result\.json 全 PASS。



2. testbed 构建（重放历史）​

按 milestones\.csv 把源仓库重放成“每个里程碑开工前”和“完工后”两种代码状态：每个里程碑 checkout 到它的 start 状态、按依赖顺序 cherry\-pick 它的 commits，形成 DAG 上每个节点的独立 testbed。你卡死在这一步——M6\_sub\-01 checkout 时发现 SHA 不存在。



3. 测试收集与分类（评分依据）​

对每个里程碑：在 start/end 两个状态各跑一遍测试，对比结果，把每个测试分类成：





![image\.png](图片和附件/deepcommit-image-2.png)

![image\.png](图片和附件/deepcommit-image-4.png)

![image\.png](图片和附件/deepcommit-image-3.png)



