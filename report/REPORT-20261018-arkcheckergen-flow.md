# 从一句中文到能跑的 Checker：ArkCheckerGen 流程拆解

拉的是 `wxx9/ArkCheckerGen`，HEAD 停在 `b25869a`（2026-10-18 拉取，比上次看的版本多了「周报提交」和「模版修复」两批）。本文只谈流程逻辑，不谈怎么装环境——那个看仓库自带的《使用说明书》更省事。

我关心的问题其实很具体：一个静态检查工具，凭什么把「检查 calloc 之后又 memset 重复清零」这种话，变成一段能在 ArkAnalyzer 的 Scene 上跑出报告的 TypeScript。看完代码，我的结论是——它没有真的"生成"什么，它做的是一连串**收窄**：先把人话收窄成一个分类，再把分类收窄成五个候选，把候选收窄成能编译的源码，最后靠一轮"对代码"的比较收窄成一个答案。每一层都在扔掉可能性，而工程质量全在"扔的时候有没有留下证据"。

## 一条命令到底跑了什么

```
npm start -- -q "检查 calloc 分配后又使用 memset 进行重复清零的代码"
```

`src/index.ts` 干的事少得可怜：解析参数、把 query 丢进 `invokeArkCheckerGen`、从返回的 state 里抠出 `selectedChecker`，然后写两个文件——`output/selection/checker.ts` 和 `result.json`。真正的活都在那张图里。

有个细节值得注意：`index.ts` 是先 `await import("./runner.ts")` 才 import 图相关模块的。注释写得很直白——必须先初始化配置，因为图里的节点在模块加载时就会创建 LLM 客户端。这种"import 顺序即初始化顺序"的写法在 ESM 里挺脆的，`runner.ts` 里那套 `graphLock` / `graphPromise` / `process.chdir` 的补丁，多半就是被这个坑逼出来的。

![选择流程图](assets/arkcheckergen-flow/01-pipeline.png)

图里只有两处条件边，都在 `graph.ts` 里写死：

- `routeAfterCompletion`：`needRetryRetrieval` 为假就直接去选，为真且重试计数 < 1 就回检索，否则去生成。
- `routeAfterSelection`：没选出东西、又还允许重试，才回检索。

重试计数只在 `checkerRetrievalNode` 里加，所以最多走到 1。两条回边各走一次，不会打转。这点比大多数 agent 图克制——很多实现会允许"再想想"，然后死在循环里。

## 节点逐个过

### 输入：真的什么都没做

`inputProcessingNode` 取最后一条消息、`trim()`、塞回 `userInput`。注释还留着"未来可以加敏感词过滤"。它存在的唯一意义是给图一个统一入口。

### 意图识别：一个很长的 prompt 和五次重试

`intent_recognition` 是第一个真干活的节点，也是我读得最久的一个。它让 LLM 输出一个固定形状的 JSON：`behavior`（大类/小类/标签）、`target`（文件、符号、行号范围、API、类型、变量）、`unresolved`（说不清的字段）、`details`（否定、仅限之类）。

几个不那么显然的处理：

分类表是硬编码在 `src/model/intent.ts` 里的，7 个大类 102 个小类，而且文件末尾有一段断言——数量对不上就直接抛错。这等于把"分类体系"当成编译期常量，改模板库必须同步改代码。粗暴，但有效，至少不会出现"模板库 201 套但分类表只认识 198 套"这种沉默的错误。

模型经常不按字段名来。`normalizeTaxonomyBehavior` 接受 `categoryId`、`categoryName`、`bigCategory`、`category`、`category_id`、`big_category`、`sceneName` 七八种写法，还会从 `category-5.10` 这种标签里反推小类。更狠的是：如果模型给的小类和它自己给的大类不属于同一支，代码直接信小类、从表里重算大类。这种"信更具体的那个"的取舍在整份代码里反复出现。

解析失败会重试，最多 5 次，每次都把上一轮的原始输出截 300 字写进日志。5 次全挂就返回空 Intent，流程继续跑——后面的检索还能靠原话兜底。这个降级设计是对的，一个意图节点不该让整个工具挂掉。

### 知识检索：一个已经死了的节点

`knowledge_retrieval` 里是一个写死的字典，四个 key 查表，查不到返回"未找到相关知识"。而且这四个 key（`checker_request`、`knowledge_query` 之类）跟 intent 里那套 `category-*` 标签根本对不上——所以它实际上永远返回"未找到"。

它唯一的下游是 `checker_generate`，而生成分支在 105 个案例里一次都没走过（我扫了 `results.jsonl`，`template` 字段带 `generated/` 前缀的是 0 条）。所以这个节点目前是纯粹的图装饰。留着当扩展点没问题，但它占了一次状态写入、一次日志、一段读代码的时间，我觉得不如删掉，需要的时候再加。

### 检索：五路召回 + 排名融合

![检索流程](assets/arkcheckergen-flow/02-retrieval.png)

`findSimilarModelsMulti` 一次把 200 套模板全过一遍，走五条路：

分类族（按 intent 的大类/小类取模板，先分档再按词法排序，权重 1）、词法（原 query 一路权重 2，"关键词+显式对象"拼出的第二视图权重 0.75）、SentenceTransformer 语义路（权重 2）、CodeBERT（0.5）、UniXcoder（1）。

融合用的是 RRF，`score += w / (60 + rank + 1)`。选这个而不是加权原始分是对的——三路嵌入模型的分数分布根本不可比，一个模型给 0.92 另一个给 0.31 说明不了谁更相关，但名次是可比的。代码里甚至留了一句注释解释这件事。

还有两个不那么显眼但挺关键的设计：

一是**保留额度**。融合完之后不是直接取 top-k，而是先给分类族和语义路各留 `ceil(k/3)` 个位置。不这么做的话，语义路一旦在某类查询上特别自信，就会把分类精准命中的模板挤出去。

二是 `resolveQueryFamily` 里那段带注释的"认错"。旧版本会丢掉 intent 给出的小类，只用词法重算，结果经常锁不上小类；现在改成"小类属于同一大类就直接信它，词法只用来补兄弟小类"。注释里写了实测依据（intent 命名正确小类的频率大约是词法重算的两倍）。这种把"我为什么这么改"写进代码注释的习惯，在这个仓库里挺常见，读起来省事很多。

### 补全：只提取用户明说的，其余一律留默认

`checker_completion` 对每个候选并行跑一次 LLM，让它输出 `slotValues` 和 `evidence`。规矩定得很死：

- 没有明确指定的槽位不输出，程序保留模板默认值；
- 每个非默认值必须配一段用户原文，而且这个值必须真的出现在那段原文里；
- 槽位类型必须对得上（`number` / `boolean` / `string`），类型不对直接判失败；
- 补完还有 `<{id}>` 残留就算失败。

我本来以为这就是个普通的填表环节，直到看到 `canonicalMethodScope`。用户说"检查移动赋值运算符"的时候，模板里那个 `TARGET_FUNCTION_NAME` 槽位其实要的是 ArkAnalyzer 里的 `operator=`；说"拷贝构造函数"要的是 `constructor`。代码用正则认出这两种说法再规范化，同时还防着另一种误用——用户说的其实是"检查赋值表达式"，那就不能填 `operator=`，因为那是调用点不是函数声明。`parseExplicitSlotValues` 里那一串 `if`，几乎每一条都对应一次踩过的坑。

`applyScanScopeDefaults` 也挺实在：如果模板有 `TARGET_FILE_NAME` 槽位、用户没指定、而目标文件恰好只有一个，就自动填上。多个文件就不填——注释解释了原因，单个标量槽位表达不了多文件范围，那个范围该由执行层管。

补全失败的判定很粗暴：`candidates.length === 0 || (candidates - completed) / candidates > 0.7`。也就是说 5 个候选挂 4 个才回退重试，挂 3 个就直接进选择。这个阈值我没在代码或文档里找到依据，看起来是拍的。

### 选择：整条链上唯一真正做判断的地方

![能力比较](assets/arkcheckergen-flow/03-ranking.png)

`MechanismRanker.rankByMechanism` 是这份代码里最厚的一块（444 行），也是我认为最值得借鉴的部分。它分六段：

**需求抽取**：先把 query 拆成 operation / mechanism / reportObject / explicitScope / essentialChecks / unknowns。关键是 `mechanism` 和 `essentialChecks` 必须逐字出现在原 query 里，抽不出来整次作废——宁可没有需求摘要，也不接受模型自己"总结"出来的需求。这个限制很反直觉，但想想就明白：一旦允许改写，后面所有"引文核验"就失去锚点了。

**初评**：候选三个一批，输入只有场景名、usage、槽位定义，加上 `predicate`。`predicate` 是 `PredicateSource` 从 `collectFindings` 出发，用 TypeScript AST 把可达的函数和类声明全抽出来拼成的代码；文件路径类槽位的初始化值会被替换成 `null`（避免把本地路径喂给模型），整体截断到 22000 字符。模型对每个候选只回一个 verdict（supported / partial / uncertain / missing_core / conflict）加一个 0~1 分。

**引文核验**：这一步是纯程序。`codeEvidence` 必须是该候选 predicate 的子串，`queryEvidence` 必须是原 query 的子串，对不上就 `evidenceVerified = false`。模型返回的 `evidenceVerified`、`exclusionReason`、`capabilityStatus` 会被 `clean()` 直接丢掉——这三个字段的解释权只在代码手里。

**复核**：只有"可疑"的候选（引文有问题、关系不是 same、范围偏宽、有 conflict、有 unknown）才会进第二轮，而且只给一次机会。复核 prompt 里对 conflict 和 missing_core 各加了一条举证要求：conflict 得先试着构造"两边同时成立"的场景，构造得出来就降级；missing_core 必须举出一个"会走到报告分支但不满足需求"的反例。举不出来就不算数。

**定级**：`finalizeAssessment` 把证据状态折算成结论。没核实过的 matched 一律降成 unknown，`supported` 要求 operation 和 mechanism 都 matched/partial 且都核实过，确认冲突直接排除，剩下的分数封顶 0.45。

**联合排序**：合格候选交给模型排全序，但要求它为前两名逐字引用各自的 `operationCode` 和 `mechanismCode`。引文借了别的候选的代码、或者漏了候选，整个排序作废，退回 `initial_fallback`（按初评分排）。

`checkerSelectionNode` 在拿到这些评估之后又加了几条规则：`configuredTypeFilter` 检查 `TARGET_TYPE_NAME` 槽位是否被实例化成一个在 query 里出现过的字符串字面量；小类完全一致的候选在分差 0.05 以内时优先；最后才用检索分做 tie-break。还有一个兜底——如果所有候选评估都报错了，就按检索分取第一个，别让整个流程空手而归。

### 兜底生成：基本走不到

`checker_generate` 只在"候选全挂"时触发，而 200 套模板里绝大多数槽位都有默认值，补全几乎不会全挂。它要求生成结果能过 TypeScript 语法检查、必须有 `collectFindings(scene: Scene)`、`scene_name` 必须在分类表里，然后复用同一套补全逻辑。设计是完整的，只是目前没被验证过——这算一个隐患：一条从没跑过的路径，等真需要的时候大概率是坏的。

## 状态是怎么一路长出来的

图的状态字段不少，但真正贯穿全程的其实就几个。我把它们什么时候被写、被谁读列一下，比看代码快：

| 字段 | 谁写 | 谁读 | 备注 |
|---|---|---|---|
| `userInput` | input | 几乎所有节点 | 一直是原话，从不被改写 |
| `intent` | intent_recognition | retrieval、completion、selection | 失败时是空 Intent，不是 null |
| `availableCheckers` | checker_retrieval | completion | 重试时与旧候选合并去重 |
| `retrievalEvidence` | checker_retrieval | selection（tie-break、分类归属） | 带 sourcePath 和分类号 |
| `completedCheckers` | completion、generate | selection | 只有无 `<{id}>` 残留的才算数 |
| `queryRequirements` | selection（内部） | selection 自己 | 同一个 query 只抽一次，重试时复用 |
| `mechanismRankings` | selection | selection（重试时当缓存） | 带 assessmentKey，命中就跳过重算 |
| `selectedChecker` | selection | output、index | completion 每次会先清成 null |

那个 `assessmentKey` 的设计值得单说：它是 `sha256(["capability-v6.5", query, template, meta, slots, Checker])`。重试检索时，只要模板和补全结果没变，评估结果直接复用。这等于给最贵的那一步加了个内容寻址缓存，省下来的钱不少。

## 验证那半条链

![验证链路](assets/arkcheckergen-flow/04-validation.png)

`npm run validate` 走的是另一套代码（`validation_pipeline/`），但它不重写选择逻辑——`run_validation.ts` 直接 `import` 上面那套 `invokeArkCheckerGen`，拿回选中的 Checker 之后才交给执行层。这个分层很干净：选择阶段完全不知道答案在哪，执行阶段才碰 oracle。

执行层是 TypeScript 通过 JSON-lines 跟一个常驻的 Python 进程对话（`docker_candidate_runner.py`）。用常驻进程而不是每个案例起一个，是为了复用已经建好的 Scene——建一次 Scene 要跑 clang 拿 `compile_commands.json`、再走 ArkAnalyzer 的 C++ 前端做 AST，这个开销按案例算的话，105 个案例能跑到天亮。

评分口径是 `strictPass`：有报告、oracle 行全覆盖、且一条误报都没有。三选一不满足就不算过。这个标准比常见的 recall 严得多，但更接近真实使用体验——一个报了一堆无关行的检查器，工程师第二次就不用了。

## 跑出来的数

![分数分布](assets/arkcheckergen-flow/05-score.png)

仓库里带的那轮结果（2026-10-13）：86/105 = 81.9%，另外 18 例 no_hit、1 例误报。ct07 标准库语义 15/15 全中，ct05 动态内存 9/15 最差。

光看这个数说明不了什么，我另外从 `results.jsonl` 里抠了几个分布：

- **大类选对 103/105，小类选对 87/105。** 也就是说这套流程几乎不会"看错方向"，97% 的案例都落到了正确的大类里。
- **最终命中 86 例，小类选对 87 例。** 两个数字贴得这么近，说明成败基本在"有没有选到那一套模板"上，而不在后面的编译执行。
- **67/105 的案例走了扩展检索**（候选数 14 或 15），只有 38 例首轮 5 个候选就够用。`needRetryRetrieval` 那条 70% 的阈值，实际触发频率比想象中高得多。
- **单例平均耗时 143 秒，中位 131 秒**（4 并发，含 Docker 编译执行）。这个数字里 LLM 调用和编译各占多少我没拆，但按一个案例 10 次左右的调用量估算，模型那部分不会是小头。

我的解读是：这套系统的瓶颈**不在理解需求，也不在检索**，而在模板本身的能力边界。分类判断已经接近上限（97%），选模板的准确率（83%）和最终命中率（82%）几乎重合——中间那段编译执行没有额外损耗。想再往上走，靠调检索权重或者换更强的模型，收益会很有限；能动的只有模板质量，或者"一个模板覆盖不了的场景怎么用两个模板拼"。

## 我觉得有问题的地方

按严重程度排，都是主观判断：

**设计文档已经跟代码脱节。** `DESIGN.md` 里还写着"五维评估体系"（关键词匹配、意图匹配、槽位覆盖、质量、LLM 分），但代码里 `rankedCheckers` 的 `scores` 字段五个值有四个恒为 0，只剩 `llmScore` 有内容——五维加权早就被机制比较取代了。新人有很大概率照着旧文档去理解代码，然后一脸问号。

**70% 的补全失败阈值是拍的。** 5 个候选挂 3 个还照常往下走，意味着选择阶段可能只剩 2 个候选在比。这个阈值要么该按候选绝对数量算，要么该在候选不足时强制扩展一次，现在这个实现两头不靠。

**0.45 的封顶太硬。** 一个其实很贴切、只是引文没核实上的模板，会被压到 0.45 以下，然后稳定输给一个引文齐全但覆盖更窄的模板。这是"宁可错杀"的取向，在验收指标上是对的，在真实使用里可能会让人困惑——"明明这个更像"。

**排序只校验前两名。** 联合排序让模型给全序，但只要求前两名提供逐字引文。第三名往后等于没校验，模型完全可能按自己的偏好排。影响不大（只有第一名会被选中），但设计上不闭环。

**检索的权重是手调的，仓库里没有 ablation。** 2 / 0.5 / 1 / 1 这几个数看起来是试出来的，但没留下"试过什么、差多少"的记录。结合上面那个"检索被选择阶段架空"的判断，这块调优的性价比其实很低，但代码复杂度不低。

**一条从没跑过的生成路径。** 200 套模板覆盖了 105 个案例的全部需求，`checker_generate` 一次没触发过。它现在是一段没有测试、没有实战的代码，却在图里占着一个分支。

## 如果我来改

先做一件事：把检索那条链的复杂度砍掉一半。既然最终拍板的是机制比较，检索只需要保证"对的模板在候选集里"，不需要精确排序。现在的五路 + RRF + 保留额度 + 分档排序，是在解决一个已经被下游解决的问题。

然后改选择阶段的封顶逻辑，把 0.45 换成一个软惩罚（比如乘 0.7 而不是截断），让"贴切但证据不全"的模板还有机会赢。

最后删掉 `knowledge_retrieval`，或者把它接上真东西。一个永远返回"未找到"的节点，比没有这个节点更误导人。

---

*本文基于 `wxx9/ArkCheckerGen@b25869a`。文中所有数字来自仓库自带的 `output/validation/results.jsonl` 与 `summary.json`，未重新跑验证。*
