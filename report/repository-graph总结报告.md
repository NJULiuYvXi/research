# 用图结构增强 LLM Agent 的代码仓库理解

下文可视化 11 篇论文的图结构。基础示例中，`api.py` 里的 `checkout()` 调用 `pricing.py` 里的 `price()`，后者使用全局变量 `ROUNDING`。部分图为说明论文中的关系类型扩展了这个示例。

**图例**：实线表示图中保存的关系。虚线表示检索、推断或把图交给模型的步骤。图仅展示各论文最有代表性的关系，可在支持 Mermaid 的 Markdown 查看器中渲染。

## 论文图结构对照

| 论文&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | 图结构与代表性区别 |
|---|---|
| **LocAgent**<br>ACL&nbsp;2025 | **节点** 目录、文件、类、函数<br>**边** 包含、导入、调用、继承<br>**代表性区别** 以**函数或类实体**为单位。节点可通过完整实体 ID 定位，工具可读取源码、路径和行号。 [论文](https://aclanthology.org/2025.acl-long.426.pdf) |
| **SpIDER**<br>EMNLP&nbsp;2026 | **节点** 目录、文件、类、函数<br>**边** 包含、导入、调用、继承<br>**代表性区别** 沿用 **LocAgent 的图 schema**，扩展到多种语言。实验主要用包含边和调用边补充向量检索的候选。 [论文 §4](https://aclanthology.org/2026.emnlp-main.1938.pdf) |
| **SeeRepo**<br>ASE&nbsp;2026 | **节点** 文件、类、函数等代码实体<br>**边** 包含、导入、调用、继承<br>**代表性区别** 图结构与 LocAgent 接近。主要变化是把局部子图**渲染成图像**给 Agent。 [论文 §2.2、§3.2](https://arxiv.org/html/2606.14061v4) |
| **RepoGraph**<br>ICLR&nbsp;2025 | **节点** 被选中的代码行，分为定义 `def` 和引用 `ref`<br>**边** `contain` 表示代码位置的归属，`invoke` 连接定义与引用位置<br>**代表性区别** **保留调用点**。同一函数在两行被调用，两处可各自成为节点。 [论文图 2、§3.1](https://proceedings.iclr.cc/paper_files/paper/2025/file/4a4a3c197deac042461c677219efd36c-Paper-Conference.pdf) |
| **CodexGraph**<br>NAACL&nbsp;2025 | **节点** 模块、类、函数、方法、字段、全局变量<br>**边** `CONTAINS`、`INHERITS`、`HAS_METHOD`、`HAS_FIELD`、`USES`<br>**代表性区别** **字段和全局变量是独立节点**。`USES` 连接函数或方法与字段或全局变量，论文的 schema 没有单独的函数调用边。 [论文 §3.1、附录 A.1](https://aclanthology.org/2025.naacl-long.7.pdf) |
| **CGM**<br>NeurIPS&nbsp;2025 | **节点** 仓库、包、源码文件、文本文件、类、函数、属性<br>**边** 包含、调用、导入、继承，以及 Java 的接口实现<br>**代表性区别** **节点带对应的源码片段和行号范围**。节点内容进入模型的输入向量，边的邻接关系用于构造注意力掩码。 [论文 §3–4、附录 B](https://proceedings.neurips.cc/paper_files/paper/2025/file/178ae4ba29022eb7bf509c2e27bc8ab8-Paper-Conference.pdf) |
| **GraphLocator**<br>FSE&nbsp;2026 | **节点** 仓库图里是目录、文件、类、方法等实体。因果图里是**关联到源码的子问题**<br>**边** 仓库图记录成员、导入、使用、继承和实现。因果图记录**推断出的原因 → 结果**<br>**代表性区别** 同一个函数可以关联到某个子问题。代码依赖提供搜索线索，因果边表达 LLM 对当前故障的解释。 [论文 §2–3](https://arxiv.org/html/2512.22469#S2) |
| **RepoMem**<br>ICLR&nbsp;2026 | **节点** 代码图沿用 LocAgent，另外检索历史提交、关联 issue 和文件功能摘要<br>**边** 代码图的边沿用 LocAgent<br>**代表性区别** 新增的是**可检索的历史和摘要**。论文把它们作为额外的记忆来源。 [论文 §3](https://arxiv.org/html/2510.01003) |
| **CodeAnchor**<br>ISSTA&nbsp;2026 | **节点** 静态分析涉及函数、类、文件和配置项等实体<br>**边** 调用、继承、导入、包含、数据依赖及配置使用等<br>**代表性区别** 把这些关系写成**源码旁的注释**。例如，函数旁直接列出调用者，Agent 读文件时就能看到。 [论文 §4](https://arxiv.org/html/2606.26979) |
| **GraphCoder**<br>ASE&nbsp;2024 | **节点** 代码语句<br>**边** 控制流、控制依赖、数据依赖<br>**代表性区别** 能表达**函数内部**的逻辑，例如某个 `if` 控制的赋值语句，以及 `return` 使用的值来自哪条语句。 [ASE 论文页](https://conf.researchr.org/details/ase-2024/ase-2024-research/46/GraphCoder-Enhancing-Repository-Level-Code-Completion-via-Coarse-to-fine-Retrieval-B) |
| **RepoAtlas**<br>2026&nbsp;预印本 | **节点** 底图有模块、类、可调用实体和变量。局部视图还可以有**聚合节点**<br>**边** 包含、继承、调用、导入、重写和符号使用等<br>**代表性区别** 节点带限定名、签名（若有）和精确源码位置。随探索变化的是**当前选中的节点、边和聚合粒度**。 [论文 §3](https://arxiv.org/html/2609.16936v1#S3) |

## 1. LocAgent · ACL 2025

**函数是节点，调用是边。** Agent 可以从 `checkout()` 沿调用边去找 `price()`，也可以反向查调用者。 [论文 §3.1–3.2](https://aclanthology.org/2025.acl-long.426.pdf)

```mermaid
flowchart LR
    A["api.py"] -->|contain| B["checkout()"]
    A -->|import| C["price()"]
    B -->|invoke| C
    D["pricing.py"] -->|contain| C
    E["Agent"] -.->|指定边类型、方向和跳数| B
```

### 原始 Issue：Django 用户名校验允许末尾换行

原始 Issue 是 **Django Ticket #30257**，标题是 **“UsernameValidator allows trailing newline in usernames”**（用户名校验器允许用户名以换行符结尾）。它对应 SWE-bench 题目 `django__django-11099`。 [原始 Issue](https://code.djangoproject.com/ticket/30257) · [修复 PR #11099](https://github.com/django/django/pull/11099)

提报人指出，`ASCIIUsernameValidator` 和 `UnicodeUsernameValidator` 都用了 `r'^[\w.@+-]+$'`。Python 正则里的 `$` 可以匹配到末尾换行符**之前**，所以 `"alice\n"` 这样的用户名也会通过校验。原帖建议用 `r'\A[\w.@+-]+\Z'`，要求匹配到字符串的真正末尾。最终补丁保留了开头的 `^`，把两个校验器末尾的 `$` 都改成了 `\Z`。

LocAgent 的任务是：从「用户名末尾带换行却通过校验」这个现象，定位到**两个类中需要修改的代码**。原始 Issue 已经点名 `ASCIIUsernameValidator` 和 `UnicodeUsernameValidator`，还给出了可疑正则 `r'^[\w.@+-]+$'`。例如，`"alice\n"` 应该被拒绝，但 `$` 可以匹配在末尾换行符之前，导致它通过校验。 [Django Issue #30257](https://code.djangoproject.com/ticket/30257)

### LocAgent 的定位步骤

```mermaid
flowchart LR
    F["django/contrib/auth/validators.py"]
    F -->|contains| A["ASCIIUsernameValidator"]
    F -->|contains| U["UnicodeUsernameValidator"]
    A -->|inherits| R["RegexValidator<br/>django/core/validators.py"]
    U -->|inherits| R
```

1. **`SearchEntity` 找入口。** 用 Issue 点名的两个类搜索，定位到 `django/contrib/auth/validators.py`。
2. **`TraverseGraph` 确认关系。** 顺着 `inherits` 边看到两个类共用 `RegexValidator`。这样就能分别检查子类配置的匹配规则和基类执行校验的逻辑。
3. **`RetrieveEntity` 读源码，确定修改点。** 两个子类都各自定义了以 `$` 结尾的用户名正则，所以定位结果是**同一个文件里的两个类**。参考补丁把这两处的 `$` 改成 `\Z`。 [LocAgent §3.2](https://aclanthology.org/2025.acl-long.426.pdf#page=5) · [Django 参考补丁](https://github.com/django/django/pull/11099/files)

这题里，**关键词搜索已经能找到目标文件，图遍历主要帮助确认修改范围**：两个子类各自配置规则，基类提供共用的校验逻辑。论文图 7 确实展示了从 `validators.py` 遍历到 `ASCIIUsernameValidator` 和 `RegexValidator`。

## 2. SpIDER · EMNLP 2026

**先用向量找入口，再沿图补候选。** 即使 `price()` 和 issue 的文字相似度不高，只要检索命中的 `checkout()` 调用了它，它就有机会进入候选集。 [论文 §4](https://aclanthology.org/2026.emnlp-main.1938.pdf)

```mermaid
flowchart LR
    Q["Issue"] -.->|向量检索| A["checkout()<br/>检索种子"]
    A -->|invoke| B["price()<br/>扩展出的候选"]
    C["api.py"] -->|contain| A
    C -->|contain| D["apply_coupon()<br/>同文件候选"]
    B -.-> E["固定预算下筛选"]
    D -.-> E
```

**SpIDER 用图把向量排名靠后、但和高分函数有结构联系的候选提进 Top-K。** 向量检索先找到与 issue 描述最相似的函数，图再帮它找到这些函数的邻居。两者最有用的配合是：**issue 点名了一个函数，真正要改的却是它旁边的另一个函数。** [SpIDER 论文图 1、§4.2](https://aclanthology.org/2026.emnlp-main.1938.pdf#page=5)

### 论文实例：BERT 分词器漏掉了文本清理

在 Transformers #5749 中，问题是 `BasicTokenizer._clean_text()` 没有被调用。**向量检索把 `_clean_text()` 排在前面，但漏掉了真正要改的 `BasicTokenizer.tokenize()`**。补丁要在 `tokenize()` 里加回对 `_clean_text()` 的调用。SpIDER 从 `_clean_text()` 出发，沿包含关系回到类，再找到同类的 `tokenize()`。这个例子尤其能说明包含边的价值：修复前，目标调用本身就是缺失的。 [SpIDER 附录 A.12](https://aclanthology.org/2026.emnlp-main.1938.pdf#page=33) · [Transformers 修复 PR](https://github.com/huggingface/transformers/pull/5749)

```mermaid
flowchart LR
    Q["问题：文本清理函数没有被调用"]
    Q -.->|向量检索命中| A["_clean_text()<br/>高分种子"]
    B["BasicTokenizer 类"] -->|contains| A
    B -->|contains| C["tokenize()<br/>参考补丁修改的函数"]
    C -.->|通过筛选后提升| D["最终 Top-K"]
```

图的实线是原有的 `contains` 边。遍历时从 `_clean_text()` **反向走一跳**到 `BasicTokenizer`，再**正向走一跳**到 `tokenize()`。两个本来没有直接调用边的方法，就这样成了两跳邻居。

### 从 Top-K 到最终候选的四步

| 步骤 | SpIDER 做的事 |
|---|---|
| **1. 向量排序，选种子** | 对仓库里的函数按与 issue 的向量相似度排序。前 **K** 个是基线结果，更靠前的 **C** 个用作扩图种子。 |
| **2. 沿图找邻居** | 从种子做最多 **d** 跳的 BFS。沿 `contains` 可以找到同类或同文件的函数。采用 `invokes` 的实验还可以找到跨文件的调用邻居。 |
| **3. 两次筛选** | 先取「图上可达的邻居」与「向量排名前 **N** 的较宽候选池」的交集，再让 LLM 根据 **issue 和候选源码**判断该函数是否相关。 |
| **4. 换入新候选** | 保留种子，以及已在 Top-K 内且通过筛选的候选。每纳入一个原 Top-K 没有的新函数，就从剩余原候选中移出一个排名最低的函数。最终仍返回 **K 个函数**。 |

例如，假设最终只允许返回 **20** 个函数，`tokenize()` 在向量排序里是第 **42** 名。只要它在较宽的 Top-N 池里、能从种子走到、又通过 LLM 筛选，就有机会换进前 20。**这里固定的是返回的函数数量**，扩图和筛选仍有额外计算开销。图也可能带来噪声，误选的邻居会挤掉原本正确的候选。 [论文 §4.2、命题 4.1](https://aclanthology.org/2026.emnlp-main.1938.pdf#page=5) · [附录 A.12](https://aclanthology.org/2026.emnlp-main.1938.pdf#page=33)

和刚才的 **LocAgent** 对照，**LocAgent 让 LLM 根据每轮发现选择下一个起点、边类型和跳数；SpIDER 由检索器按预设规则扩图，再请 LLM 筛选候选。** 两者的底层图结构相近，决定「下一步看什么」的机制不同。 [LocAgent §3.2](https://aclanthology.org/2025.acl-long.426.pdf#page=5) · [SpIDER §4.2](https://aclanthology.org/2026.emnlp-main.1938.pdf#page=5)

## 3. SeeRepo · ASE 2026

**把查询到的局部图画给模型看。** Agent 用图像了解依赖和层级，用文本读取函数体。 [论文 §2.2、§3.2](https://arxiv.org/html/2606.14061v4)

```mermaid
flowchart LR
    subgraph G["查询命中的局部图"]
        direction TB
        A["api.py"] -->|contains| B["checkout()"]
        B -->|invokes| C["price()"]
    end
    G -.->|渲染| P["子图 PNG"]
    P -.-> M["多模态 Agent"]
    T["price() 源码"] -.->|文本工具| M
```

## 4. RepoGraph · ICLR 2025

**定义行和引用行分别做节点。** 如果两处都调用了 `price()`，两处调用位置可以分别出现。按论文 §3.1 的方向，`invoke` 从被引用的定义连到引用位置。 [论文图 2、§3](https://proceedings.iclr.cc/paper_files/paper/2025/file/4a4a3c197deac042461c677219efd36c-Paper-Conference.pdf)

```mermaid
flowchart LR
    A["api.py:10<br/>def checkout()"] -->|contain| B["api.py:11<br/>price() 的引用"]
    C["pricing.py:24<br/>def price()"] -->|invoke| B
    C -->|invoke| D["preview.py:8<br/>price() 的引用"]
    Q["搜索 price"] -.->|取局部邻域| C
```

**RepoGraph（ICLR 2025）把代码行上的定义和引用连成图，让 Agent 查到一个符号的定义位置和具体调用位置。** 它的基本单位是**代码位置**。同一个函数在两行被调用，就可以对应两个引用节点。 [论文图 2、§3.1](https://proceedings.iclr.cc/paper_files/paper/2025/file/4a4a3c197deac042461c677219efd36c-Paper-Conference.pdf#page=4)

### 论文例子：Astropy 的 `Model`

论文图 2 用 `astropy/modeling/core.py` 示意构图。`Model` 的定义行是一个 `def` 节点，`prepare_inputs()` 的定义行是另一个 `def` 节点。而 `prepare_inputs()` 里调用 `_validate_input_units()` 的那一行，是一个 `ref` 节点。 [论文图 2](https://proceedings.iclr.cc/paper_files/paper/2025/file/4a4a3c197deac042461c677219efd36c-Paper-Conference.pdf#page=4)

```mermaid
flowchart LR
    A["def · class Model"] -->|contain| B["def · prepare_inputs()"]
    B -->|contain| C["ref · self._validate_input_units() 的调用行"]
    D["def · _validate_input_units()"] -->|invoke| C
```

图里的 `invoke` 按论文定义从**被引用的定义**指向**具体引用行**。因此，`prepare_inputs()` 是调用者，而图显式保留了它函数体内的**调用位置**。 [论文 §3.1](https://proceedings.iclr.cc/paper_files/paper/2025/file/4a4a3c197deac042461c677219efd36c-Paper-Conference.pdf#page=5)

论文给出的 `Model` 节点包含**符号名、文件路径、定义行号、`def` 类型、`class` 类别和方法信息**。节点指向类的定义位置。Agent 搜索符号后，`search_repograph` 会取周围的 *k* 跳子图，把其中的关系和位置信息展成**普通文本**返回。Agent 据此选择要打开的文件和要读取的源码片段。

## 5. CodexGraph · NAACL 2025

**字段和全局变量也能独立查询。** 例如，Agent 可以查询类的方法，以及方法使用的字段或全局变量。这里的 `USES` 采用论文 schema 中的字段／全局变量用法。 [论文图 2、附录 A.1](https://aclanthology.org/2025.naacl-long.7.pdf)

```mermaid
flowchart LR
    A["MODULE<br/>pricing"] -->|CONTAINS| B["CLASS<br/>PriceCalculator"]
    B -->|HAS_METHOD| C["METHOD<br/>price()"]
    B -->|HAS_FIELD| D["FIELD<br/>currency"]
    C -->|USES| E["GLOBAL_VARIABLE<br/>ROUNDING"]
    Q["Agent"] -.->|Cypher 查询| C
```

## 6. CGM · NeurIPS 2025

**图的内容和结构分别进入模型。** 节点里的源码编码成 node token，子图的邻接关系用于构造注意力掩码。 [论文图 2、§4.1](https://proceedings.neurips.cc/paper_files/paper/2025/file/178ae4ba29022eb7bf509c2e27bc8ab8-Paper-Conference.pdf)

```mermaid
flowchart LR
    subgraph G["检索到的代码子图"]
        direction TB
        A["api.py"] -->|contains| B["checkout()"]
        B -->|calls| C["price()"]
    end
    G -.->|编码节点源码| T["Node tokens"]
    G -.->|读取边关系| H["邻接矩阵 → 注意力掩码"]
    T -.-> L["LLM 解码器"]
    H -.-> L
```

**CGM（Code Graph Model，NeurIPS 2025）把仓库图接进了 LLM 的注意力机制。** 节点里的源码被编码成 **节点 token**，节点之间的边被转成 **注意力掩码**。这样，仓库图既参与检索，也约束模型每一层中可直接交换信息的节点。 [论文图 2、§4.1](https://proceedings.neurips.cc/paper_files/paper/2025/file/178ae4ba29022eb7bf509c2e27bc8ab8-Paper-Conference.pdf#page=5)

### 论文实例：还是 Astropy 的 `separability_matrix()`

CGM 和前面讲过的 **GraphLocator** 用了同一个 Astropy 问题示例：嵌套的 `CompoundModel` 得到了错误的可分离性矩阵。在 CGM 论文的架构图里，系统先从 issue 提取 `separability_matrix` 等线索，在仓库图里找到相关节点并扩展成局部子图，再对候选文件重排。**子图和选中文件的文本一起交给 CGM 生成补丁。** [CGM 论文图 2](https://proceedings.neurips.cc/paper_files/paper/2025/file/178ae4ba29022eb7bf509c2e27bc8ab8-Paper-Conference.pdf#page=5) · [Astropy 原始 Issue](https://github.com/astropy/astropy/issues/12906)

```mermaid
flowchart LR
    Q["Astropy issue"] --> R["检索相关子图<br/>重排候选文件"]
    R --> G["仓库子图"]
    R --> T["Issue 与选中文件的文本"]

    G -->|节点的源码或注释| E["CodeT5+ 编码器 → 适配器"]
    E --> N["节点 token"]
    G -->|节点之间的边| M["邻接矩阵 → 图注意力掩码"]

    N --> L["LLM 解码器"]
    M -->|约束节点 token 之间的注意力| L
    T --> L
    L --> P["生成补丁"]
```

假设子图里有 `separable.py —包含→ separability_matrix()`，以及 `separability_matrix() —调用→ _separable()`。这些边让相邻的节点 token 可以在一层内直接交换信息。隔开的节点可以通过中间节点、跨多层传递信息。图掩码只替换**节点 token 彼此之间**的注意力规则，普通文本仍按原有规则处理。模型用 LoRA 适配这套输入。 [论文 §4.1–4.2](https://proceedings.neurips.cc/paper_files/paper/2025/file/178ae4ba29022eb7bf509c2e27bc8ab8-Paper-Conference.pdf#page=6)

### 节点源码的 token 压缩

**选中节点的源码会先被分词，但不会逐个塞进大模型解码器。** CGM 把节点源码按最多 **512 个普通 token** 切块，用 CodeT5+ 编码，再经适配器把**每块压成 1 个节点 token**。这里的节点 token 是一个向量，在解码器里占一个输入位置。 [论文 §4.1](https://proceedings.neurips.cc/paper_files/paper/2025/file/178ae4ba29022eb7bf509c2e27bc8ab8-Paper-Conference.pdf#page=5)

举个例子，一个函数的源码分词后有 **1,300 token**：

```text
源码分块           512 + 512 + 276 token
CodeT5+ 编码       分别处理这 3 块
LLM 解码器         接收 3 个节点 token
```

**所以它主要靠两步控制上下文体积。** 先从全仓库检索相关子图，再压缩子图中的源码。编码器仍然要处理那 1,300 个 token，压缩也可能丢掉源码细节。为支持精确修改，CGM 还会把重排后选中的文件以**普通文本**传给解码器，这部分仍按常规方式占用上下文。

### 训练策略（论文 §4.2）

1. **子图重建预训练（Graph-to-Code）**。从仓库图随机抽取局部子图，让模型重建对应的源码文本。通过限制子图节点数，将目标输出控制在 8,000 token 以内。构造目标文本时，先放置仓库和包等高层节点，再对文件做拓扑排序，最后按行号排列文件内的类和函数。
2. **带噪声的微调（Noisy Fine-tuning）**。用真实的 issue–补丁对训练模型生成补丁。输入包括代码子图和文本提示。文本提示指出参考补丁实际修改的文件，子图由这些文件、其下游节点及一跳邻居组成。作者在 10% 的提示里加入无关文件，在另 10% 的提示里省略至少一个真实目标文件，让模型适应检索结果中可能出现的误报和遗漏。

![CGM 论文 §4.2 Training Strategies 原文截图](assets/cgm-training-strategies.png)

### CGM 的训练子图

**CGM 训练时看到的是一张「每个节点都带源码」的局部仓库图。** 节点可以是包、文件、类、函数或属性。`contains` 边组成目录和代码层级，`calls`、`imports`、继承等边把有依赖的实体连起来。预训练和微调用的是**同一种图**，区别在于**子图的选取方式和训练目标**。 [论文 §3、§4.2、附录 B](https://proceedings.neurips.cc/paper_files/paper/2025/file/178ae4ba29022eb7bf509c2e27bc8ab8-Paper-Conference.pdf)

#### 1. 预训练：随机抽子图，让模型重建源码

假设从一个结账仓库里抽到下面这块。`checkout()` 和 `price()` 节点各自带对应的函数源码，文件节点保留自身内容，子节点已有的源码会从父节点中去掉，避免重复。 [论文 §3、§4.2](https://proceedings.neurips.cc/paper_files/paper/2025/file/178ae4ba29022eb7bf509c2e27bc8ab8-Paper-Conference.pdf#page=6)

```mermaid
flowchart TB
    P["包 shop/"] -->|contains| A["文件 api.py"]
    P -->|contains| B["文件 pricing.py"]
    A -->|contains| C["函数 checkout()"]
    B -->|contains| D["函数 price()"]
    A -->|imports| D
    C -->|calls| D
```

模型的**输入**是子图中的节点向量和边关系，**训练目标**是把这些节点对应的源码还原成一段有序文本。论文通过限制采样节点数量，把**目标输出**控制在 **8,000 token 以下**。这个上限指要重建的源码文本。 [论文 §4.1–4.2](https://proceedings.neurips.cc/paper_files/paper/2025/file/178ae4ba29022eb7bf509c2e27bc8ab8-Paper-Conference.pdf#page=6)

#### 2. 微调：围绕真实修改文件取子图，让模型生成补丁

假设 issue 是「结账金额舍入错误」，参考补丁只改了 `pricing.py`。构造这条训练样本时，就以 **`pricing.py` 为中心**，纳入它的下游节点和仓库图里的一跳邻居。下面只画几条代表性关系。 [论文 §4.2](https://proceedings.neurips.cc/paper_files/paper/2025/file/178ae4ba29022eb7bf509c2e27bc8ab8-Paper-Conference.pdf#page=6)

```mermaid
flowchart LR
    A["api.py<br/>邻居文件"] -->|imports| B["pricing.py<br/>参考补丁修改的文件"]
    B -->|contains| C["price()"]
    B -->|contains| D["round_amount()"]
    C -->|calls| D
```

这次模型的**输入**是子图加上 issue 和候选修改文件的文本提示，**训练目标**是真实补丁。为了模拟推理时检索会找错或漏掉文件，作者在 **10%** 的提示里加了无关文件，在另 **10%** 的提示里漏掉至少一个真实目标文件。论文描述的这两种噪声加在**文本提示的文件列表**上。 [论文 §4.2](https://proceedings.neurips.cc/paper_files/paper/2025/file/178ae4ba29022eb7bf509c2e27bc8ab8-Paper-Conference.pdf#page=6)

## 7. GraphLocator · FSE 2026

**在仓库图上找证据，为当前 issue 建假设。** `checkout()` 调用 `price()` 提供了调查路径。Agent 在另一张图上组织可能导致总价偏差一分钱的因果链，供后续验证。 [FSE 论文页](https://conf.researchr.org/details/fse-2026/fse-2026-research-papers/130/GraphLocator-Graph-guided-Causal-Reasoning-for-Issue-Localization)

```mermaid
flowchart LR
    subgraph G["仓库结构"]
        direction TB
        A["checkout()"] -->|调用| B["price()"]
    end
    subgraph I["当前 issue 的因果图"]
        direction TB
        C["price() 提前舍入"] -.->|推断导致| D["checkout() 总价偏低"]
    end
    B -.->|检查源码后形成假设| C
```

**GraphLocator（FSE 2026）用两张图定位 bug：仓库图记录代码实体之间的关系，因果图记录这些实体上的问题与用户所见症状之间的因果关系。** Agent 从报告点名的函数出发，沿仓库图检查相关代码，再把能解释症状的线索写进当前 issue 的因果图。 [FSE 论文页](https://conf.researchr.org/details/fse-2026/fse-2026-research-papers/130/GraphLocator-Graph-guided-Causal-Reasoning-for-Issue-Localization) · [论文 §2–3](https://arxiv.org/html/2512.22469#S2)

### 1. 因果图里存什么

| 内容 | 含义 | Astropy 例子 |
|---|---|---|
| **节点** | 用自然语言描述一个子问题 | 「右侧模型已经算出的可分离性矩阵被覆盖」 |
| **源码映射** | 把子问题关联到仓库图里的具体代码实体 | 这条子问题关联到 `astropy/modeling/separable.py` 里的 `_cstack()` |
| **有向边** | 表示一个子问题可能导致另一个子问题 | 「右侧矩阵被覆盖」→「嵌套模型内部的独立关系丢失」 |
| **边的分数** | LLM 根据当前代码和上下文估计因果关系成立的可能性 | |

### 论文实例：Astropy 的嵌套模型矩阵算错了

用户发现，把两个独立的线性模型先组合成 `cm`，再计算 `separability_matrix(Pix2Sky_TAN() & cm)`，矩阵就把这两个本来独立的线性模型标成了相互依赖。报告点名的是公开函数 `separability_matrix()`，实际修补的是内部函数 **`_cstack()`**。 [原始 Issue #12906](https://github.com/astropy/astropy/issues/12906) · [修复 PR #12907](https://github.com/astropy/astropy/pull/12907/files)

```mermaid
flowchart TB
    subgraph R["仓库图 RDFS · 静态结构"]
        direction LR
        F["separable.py"] -->|包含| A["separability_matrix()"]
        F -->|包含| B["_cstack()"]
    end

    subgraph C["当前 Issue 的因果图 CIG · 简化示意"]
        direction LR
        X["根因：右侧子矩阵被填成全 1"] -.->|推断导致| Y["中间问题：嵌套模型内部的独立关系丢失"]
        Y -.->|推断导致| Z["症状：输出矩阵把独立模型标成相互依赖"]
    end

    B -.->|根因对应的代码| X
    A -.->|症状对应的代码| Z
```

GraphLocator **从右往左排查，从左往右记录因果**。它先用 `search_vertex` 或 `search_edge` 找到症状对应的代码，再沿仓库图查看邻居及源码。LLM 评估邻居对当前子问题的解释能力，并给推断出的因果边打分，据此安排下一轮的排查顺序。

## 8. RepoMem · ICLR 2026

**代码图记录当前依赖，历史记忆提供以往改动的线索。** LocAgent 的图继续负责导航，提交和文件摘要通过额外工具检索。 [论文 §3](https://openreview.net/pdf?id=8yjWLJy2eX)

```mermaid
flowchart LR
    A["checkout()"] -->|invoke| B["price()"]
    Q["定位 Agent"] -.->|图导航| A
    Q -.->|检索历史提交| H["曾修改舍入逻辑的提交<br/>提交说明与 diff"]
    Q -.->|检索功能摘要| S["pricing.py<br/>计价与舍入规则"]
```

**RepoMem（ICLR 2026）给 LocAgent 加了两种可检索的仓库记忆。** 代码图展示当前的代码关系，历史提交提供类似问题的修改位置，文件摘要概括模块职责。三种线索可以一起用来缩小搜索范围。 [ICLR 论文](https://proceedings.iclr.cc/paper_files/paper/2026/hash/b4c06f095368497f3ac19422efef8133-Abstract-Conference.html)

| Agent 的检索入口   | 查到的内容                                |
| -------------- | ------------------------------------ |
| **代码图**        | 沿用 LocAgent 的仓库图，查文件、类、函数及其依赖，然后读源码。 |
| **历史提交（情景记忆）** | 搜提交说明，再查看相关提交的 diff 和关联 issue。       |
| **文件摘要（语义记忆）** | 根据提交历史找出经常修改的文件，提前为这些文件生成可搜索的功能摘要。   |

### 论文例子：Django 生成的迁移文件漏了 import

用户看到生成的迁移文件里有 `models.Model`，却没有导入 `models`，运行时就报 `NameError`。论文图 2 中，**LocAgent 找到了迁移和序列化相关代码，但没走到实际要改的 `TypeSerializer.serialize()`**。作者用这个案例展示了两种记忆提供的额外线索。 [论文图 2](https://arxiv.org/html/2510.01003#S1) · [Django 修复 PR #14580](https://github.com/django/django/pull/14580/files)

```mermaid
flowchart TB
    Q["Issue：迁移文件用了 models.Model，却漏了 import"]
    Q --> G["代码图：追踪迁移生成和序列化路径"]
    Q --> H["历史提交：搜索 migration、import"]
    Q --> S["文件摘要：定位负责序列化和导入的模块"]

    H --> H1["以前的导入和序列化改动涉及 serializer.py"]
    S --> S1["serializer.py 负责把对象转成源码，并提供所需导入"]

    G -.-> T["优先检查 django/db/migrations/serializer.py"]
    H1 -.-> T
    S1 -.-> T
    T --> F["TypeSerializer.serialize()<br/>核对 models.Model 分支返回的导入集合"]
```

**记忆帮助 Agent 确定优先检查的位置。** 在这个例子里，错误出现在生成的迁移文件中，但缺失的导入来自序列化函数。历史提交和文件摘要把 Agent 的注意力引向 `serializer.py`，再通过源码定位漏报导入的分支。上图是线索汇合的示意，论文图 2 展示的是 LocAgent 的失败轨迹及可用的历史线索。

## 9. CodeAnchor · ISSTA 2026

**把离线算好的关系写到源码旁边。** Agent 打开 `price()` 就能看到调用者提示，再用原有的搜索和读文件工具查 `checkout()`。 [论文 §4](https://arxiv.org/html/2606.26979)

```mermaid
flowchart LR
    A["checkout()"] -->|静态分析发现调用| B["price()"]
    B -.->|生成行内结构注释| T["pricing.py<br/>调用者 checkout()<br/>def price()"]
    R["Agent 读取 pricing.py"] -.->|读到调用者提示| T
    T -.->|跳到调用者源码| C["api.py 中的 checkout()"]
```

## 10. GraphCoder · ASE 2024

**把函数内部的语句也建成图。** 控制流描述执行顺序，控制依赖把语句与控制它的条件相连，数据依赖把值的产生和使用位置相连。系统用这种局部结构检索相似代码。 [ASE 论文页](https://conf.researchr.org/details/ase-2024/ase-2024-research/46/GraphCoder-Enhancing-Repository-Level-Code-Completion-via-Coarse-to-fine-Retrieval-B)

```mermaid
flowchart LR
    A["if has_coupon"] -->|控制流：真分支| B["total = discounted_price()"]
    A -->|控制依赖| B
    B -->|控制流| C["return total"]
    B -->|数据依赖：total| C
    C -.->|用局部语句子图检索| D["仓库中结构相似的片段"]
```

---

## 11. RepoAtlas · 2026 年预印本

**RepoAtlas 随着 Agent 收集新证据，更新交给它的仓库局部视图。** 底层代码图预先构建，记录文件、类和函数等实体及其结构关系。定位时，Agent 同时看到依赖关系图和带精确源码位置的文本索引。开始编辑后，视图切换为聚焦修改范围及其结构影响的文本。 [论文 §4](https://arxiv.org/html/2609.16936v1#S4)

1. **选图（Select）**。结合 issue 描述和 Agent 当前的探索状态，从仓库图里选出预算内最相关的子图。
2. **呈现（Project）**。把同一子图呈现为互补的两种信息。图像展示层级和依赖路径，文本索引保留符号名、签名和源码位置。
3. **刷新（Refresh）**。根据文件读取、代码修改和测试反馈评估当前视图的覆盖范围。探索范围发生实质变化时重新选图和呈现，已有视图仍覆盖相关证据时就复用。 [论文 §4.2–4.4](https://arxiv.org/html/2609.16936v1#S4)

```mermaid
flowchart TD
    G["预先构建的仓库代码图"] --> S["按预算选择相关子图"]
    I["Issue 描述"] --> S
    E["当前探索状态"] --> S
    S --> V["定位阶段：依赖图像 + 源码索引"]
    V --> A["Agent 读文件、改代码、运行测试"]
    A --> R{"现有视图覆盖相关证据"}
    R -->|是| V
    R -->|否，更新探索状态后重新选图| E
    A -->|进入编辑阶段| T["聚焦修改范围和结构影响的文本视图"]
```

**与 SeeRepo 的区别**在于视图的更新方式。SeeRepo 由 Agent 指定节点、边类型和深度来查询子图。RepoAtlas 维护一份随任务推进的当前视图，也能在新证据改变探索范围时主动刷新。下文的 SymPy 案例展示了这一变化。初始视图帮助 Agent 区分四个同名入口，刷新后则聚焦到需要修改的内部函数及其依赖邻域。 [论文 §2、§5.4](https://arxiv.org/html/2609.16936v1#S5.SS4)

---

[SymPy Issue #8695](https://github.com/sympy/sympy/issues/8695) 的标题是 **“sqf and sqf_list output is not consistant”**（原文拼写）。正文很短，用两个 `sqf_list()` 的例子对比输出行为。

**第一个例子，提报人认为有问题。**

```python
sqf_list((x**2 + 1) * (x - 1)**2 * (x - 2)**3 * (x - 3)**3)
# 实际输出
(1, [(x**2 + 1, 1), (x - 1, 2), (x - 3, 3), (x - 2, 3)])
```

提报人指出，重数为 3 的两项应该合并成一项 `(x**2 - 5*x + 6, 3)`，因为 `(x - 2) * (x - 3) = x**2 - 5*x + 6`。

**第二个例子，提报人认为是正确的。**

```python
sqf_list(x**5 - 2*x**4 - 2*x**3 + 4*x**2 + x - 2)
# 实际输出
(1, [(x - 2, 1), (x**2 - 1, 2)])
```

这里重数为 2 的因子已经合在 `(x**2 - 1, 2)` 里。**原帖给了输入、实际输出和预期的合并规则，没有提供源码路径、内部函数名或堆栈。** 这就是 RepoAtlas 案例中 Agent 需要自己定位的部分。 [Issue 原文](https://github.com/sympy/sympy/issues/8695) · [RepoAtlas 案例](https://arxiv.org/html/2609.16936v1#S5.SS4)

---

这道题是修复 SymPy 的**平方自由分解**函数 `sqf_list()`：**重数相同的因子应该先相乘，再作为一项返回。** 我前面把编号叫成了 issue。准确地说，`sympy__sympy-18698` 是 SWE-bench 的题目 ID，对应修复 **PR #18698**，原始 bug 是 **Issue #8695**。 [原始 Issue](https://github.com/sympy/sympy/issues/8695) · [修复 PR](https://github.com/sympy/sympy/pull/18698)

给定多项式：

\[
(x^2+1)(x-1)^2(x-2)^3(x-3)^3
\]

| | `sqf_list()` 返回的因子列表（省略外层系数 `1`） |
|---|---|
| **修复前** | `[(x² + 1, 1), (x − 1, 2), (x − 3, 3), (x − 2, 3)]` |
| **预期** | `[(x² + 1, 1), (x − 1, 2), (x² − 5x + 6, 3)]` |

`(x−2)` 和 `(x−3)` 都出现了三次，所以应合并成 \(\big((x-2)(x-3)\big)^3=(x^2-5x+6)^3\)。两种写法展开后是同一个多项式，**bug 在于返回结果没有按重数归组**。 [修复前后示例](https://github.com/sympy/sympy/pull/18698)

对 RepoAtlas 来说，题目的定位难点是：**报告只点名 `sqf_list()`，真正要改的是调用链下游的 `_symbolic_factor_list()`**。Agent 得先找到正确的公开入口，再顺着调用链找到负责归组的内部函数。 [RepoAtlas 案例分析](https://arxiv.org/html/2609.16936v1#S5.SS4)

---

## RepoAtlas 的仓库结构图：刷新前 vs. 刷新后

以论文中的 **SymPy #18698** 为例。方框是文件或代码实体，箭头是包含或调用关系。下面按论文图 3 简化，保留了用于区分同名函数的源码位置和通往修复目标的调用链。 [论文图 3（第 7 页）](https://arxiv.org/pdf/2609.16936#page=7)

### 刷新前：一个名字，四个候选

```mermaid
flowchart TB
    P["sympy.polys"] --> A["polytools.py"]
    P --> B["polyclasses.py"]
    P --> C["rings.py"]

    A -->|包含| A1["sqf_list()<br/>第 6204 行 · 模块级入口"]
    A -->|包含| A2["sqf_list()<br/>第 3210 行"]
    B -->|包含| B1["sqf_list()<br/>第 784 行"]
    C -->|包含| C1["sqf_list()<br/>第 2457 行"]

    style A1 stroke:#2563eb,stroke-width:3px
```

四个节点都叫 `sqf_list`。**文件归属和行号**让 Agent 能区分候选，先打开 `polytools.py:6204` 的公共入口。

### 刷新后：从入口收窄到修复目标

```mermaid
flowchart LR
    subgraph P["polytools.py"]
        direction LR
        A["sqf_list()<br/>公共入口"] -->|调用| B["_generic_factor_list()<br/>中间函数"]
        B -->|调用| C["_symbolic_factor_list()<br/>修复目标"]
    end

    style C stroke:#2563eb,stroke-width:3px
```

上图只画了论文确认的**主调用链**。第 15 步刷新后的实际视图有 **12 个节点**，还展示了 `_symbolic_factor_list` 周围的调用者、被调用者和其他依赖。前一张图靠**文件归属**消歧，后一张图靠**调用邻域**组织修复上下文。 [论文 §5.4、图 3(c)](https://arxiv.org/html/2609.16936v1#S5.SS4)
