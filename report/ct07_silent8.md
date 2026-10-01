*ct07 · 排障手册*

# 八个哑火模板：每一个坏在哪，以及读懂它需要的 IR 知识

这八个模板要么在含有目标模式的工程上输出 0 条，要么报出的东西不是它声称要找的。 下面按**根因**分组 —— 其中四个共享同一个根因，所以一个修法就能覆盖一半。 每个案例统一按「**来源 → 说人话 → 缺陷 → 模板判据 → IR 现实 → 实测 → 修法**」展开： 「来源」写清这个模板出自哪个仓库的哪个 PR、meta 里声明的检测场景原文、缺陷落在哪个文件哪一行； 「说人话」用不预设 C++ 性能优化背景的讲法，先把这个缺陷到底在浪费什么讲明白，再进技术细节。 配套的总览报告在[这里](https://claude.ai/code/artifact/c8e19b31-93b5-42ad-929f-6fcb60fdd325)。

| 根因 | 模板 | 仓库 / PR | 检测场景（meta 原文） | 坏在哪 |
| --- | --- | --- | --- | --- |
| ① 三地址拆分 | 7.5/001 | bitcoin/bitcoin <br>#25707 | get_str 拷贝初始化 string | `T x = f();` 被拆成三条语句，`get_str` 不在 `x` 的那条赋值上 |
| | 7.14/002 | bitcoin/bitcoin <br>#25707 | 从 get_str 拷贝 std::string 局部 | 同上，多一个左值引用判定（同样不可达） |
| | 7.14/003 | bitcoin/bitcoin <br>#25707 | get_str 括号直接初始化 string | 同上，与 7.14/002 逐行等价，没有任何「括号初始化」判定 |
| | 7.8/001 | （无 PR 来源） | 从已有 string 的 c_str() 再构造 string | 同上，找的是 `c_str`；兜底判据差一条语句 |
| ② 运算符降级 | 7.2/001 | Framework-R-D/phlex <br>#585 | 字符串 operator+ 拼接临时对象 | 字符串 `+` 在 IR 里是 `ArkArrayRef`，不是 binop 也不是 `operator+` |
| ③ 调用未建模 | 7.3/001 | bitcoin/bitcoin <br>#25707 | range-for 拷贝可调用对象 | 仿函数调用 `f()` 不产生任何语句 |
| ④ 判据是死代码 | 7.10/002 | bitcoin/bitcoin <br>#25017 | swap/iter_swap 缺少 noexcept <br>*tags 标注 zero-arg* | 零参数判别函数从未被调用，标签贴到了单参数的匹配上 |
| ⑤ PR 绑定错 | 7.1/001 | CoolProp/CoolProp <br>#2980 | 单字符 find_first_of 字符串字面量 | 代码本身没问题，但那个 PR 里一处 `find_first_of` 都没有 |

*Prerequisites*

## 零、读懂后面内容需要的 ArkAnalyzer 知识

五个根因里有三个直接来自 IR 的建模方式。先把这部分过一遍，后面的案例就不用反复解释。

### 0.1 模型层级：Scene → ArkFile → ArkClass → ArkMethod → Cfg → Stmt

`scene.getFiles()` 给出所有建模文件；每个文件有 `getClasses()`、`getNamespaces()`， 以及一个容易被忘掉的 **`getDefaultClass()`** —— C/C++ 的**文件级自由函数全都挂在这个默认类下**，类名是 `%dflt`。 所有模板共用的 `classScopesOf()` 已经处理了这一点。

凡是 `%` 开头的名字都是合成的：`%dflt`（默认类）、`%instInit` / `%statInit`（字段初始化器，`getCfg()` 返回 null）、 `%0 %1 %2…`（临时局部变量）。模板里 `name.startsWith('%')` 的判断都是在过滤这些。

嵌套类被拍平成 `Inner$Outer`；构造函数的 `getName()` 统一是 `constructor`，不是类名。

### 0.2 三地址 IR —— 这条最重要

> **先打个比方**
>
> IR（中间表示）是分析器内部用的代码形式。它的规矩是**「一条语句只做一件事」**。
>
> 就像把「把牛奶从冰箱拿出来倒进杯子」这一句话，拆成四个动作记下来：*①开冰箱 ②取出牛奶 ③倒进杯子 ④关冰箱*。 现在如果你想知道「杯子里的东西是哪来的」，光盯着第③步是看不出来的 —— 第③步只写着「倒进杯子」， 牛奶的来历记在第②步。**你必须往回翻。**
>
> 根因①那四个模板犯的就是这个错：它们盯着「杯子」那一步（左值是命名变量的赋值）， 在那里找「牛奶哪来的」（源函数名），而答案记在上一步或上上一步。

技术表述：每条 `Stmt` 最多承载一个「操作」。任何复杂表达式都会被拆开，中间结果落进 `%0 %1 …` 临时 Local。 这意味着**源码里的一行，在 IR 里通常是好几条语句**，而且你关心的那个调用很可能不在你以为的那条上。

```text
源码一行   std::string b(u.get_str());

IR 四条     %1 = new @std/basic_string.h: basic_string
           %2 = instanceinvoke u.<Uni.get_str()>()
           instanceinvoke %1.<basic_string.constructor()>(%2)
           b  = %1      ← 只有这条的左值是 b，而它上面没有任何 invoke
```

根因①的四个模板全部栽在这里：它们在「左值是命名局部变量」的那条语句上找源调用，而源调用在上面第二条。

### 0.3 Stmt / Value / Type 三层速查

| 层 | 类型 | 取什么 / 注意什么 |
| --- | --- | --- |
| Stmt | ArkAssignStmt | `getLeftOp()` / `getRightOp()`。赋值 *和* 变量定义都是它 |
| | ArkInvokeStmt | 纯调用语句（返回值没被用），`getInvokeExpr()` |
| | ArkIfStmt | `getConditionExpr()` |
| | ArkThrowStmt / ArkReturnStmt | — |
| | 共有 | `getExprs()` 返回本语句里的所有 Expr；`getInvokeExpr()` 只返回「主」调用，**两者要一起看**；`getOriginPositionInfo().getLineNo()` 取行号（合成语句是 `-1`） |
| Value | Local | `getName()`；**`getUsedStmts()` 是 use-list，不含 def**（案例里反复咬人） |
| | Constant 子类 | `StringConstant`（`"x"`）/ **`CharConstant`**（`'x'`）/ `NumberConstant` / `UndefinedConstant`。单字符字面量的正反例就靠前两个区分 |
| | Ref 子类 | `ArkArrayRef`（`getBase(): Local` / `getIndex(): Value`）、`ArkInstanceFieldRef` / `ArkCxxInstanceFieldRef`、`ArkParameterRef`、`ArkThisRef` |
| | Expr 子类 | `ArkInstanceInvokeExpr`（`getBase()`）、`ArkStaticInvokeExpr`、`AbstractBinopExpr`（`getOperator()` / `getOp1()` / `getOp2()`）、`ArkNewExpr`、`ArkCastExpr` |
| Type | ClassType | **唯一能拿到类名/命名空间/project 的类型。**`getClassSignature()` → `getClassName()` / `getDeclaringNamespaceSignature()?.getNamespaceName()` / `getDeclaringFileSignature().getProjectName()` |
| | ReferenceType | `getBaseType()` + **`getCategory()`**：`LVALUE_REF=0` / `RVALUE_REF=1` / `UNIVERSAL_REF=2`。移动构造判定靠它 |
| | StringType | 内建 string，**没有 ClassSignature**。`std::string` 有时候是它，有时候是 `ClassType(basic_string)` |
| | UnclearReferenceType | 没解析出来的模板 / STL 类型，只有一个名字字符串。`std::function<void()>`、`std::vector<T>&` 参数常落到这里 |
| | AliasType | `getOriginalType()`，typedef / using |
| | Cxx*Type | `CxxIntType` / `CxxFloatType` / `CxxSizeTType` / `CxxCharType` …；另有 `ArrayType`、`FunctionType`、`GenericType` |

### 0.4 从一个调用里取「函数名 + 作用域」

```ts
// 函数名
invoke.getMethodSignature().getMethodSubSignature().getMethodName()

// 作用域三件套
const dc = invoke.getMethodSignature().getDeclaringClassSignature();
dc.getClassName()                                   // 类名
dc.getDeclaringNamespaceSignature()?.getNamespaceName()  // 命名空间
dc.getDeclaringFileSignature().getProjectName()        // 'std' / 项目名 / '%unk'
```

**关键：调用没被解析出来时，这三项分别是 空串 / 空串 / `%unk`。** 所以「命名空间为空」*不能*用来证明「这是全局函数」—— 总览报告里 7.4/7.13 的正反例不可区分就是栽在这上面 （`ceil` 和 `std::ceil` 的这三项完全一样）。反过来，`proj === 'std'` 是个可靠信号，说明确实解析到了标准库。

### 0.5 为什么所有失败都是静默的

1. **libclang 以 `KeepGoing` 运行。**解析出错也照常产出 AST，Scene 照常建起来，文件/类/方法都在，只是类型和语句缺斤少两。
2. **resource dir 按工作目录解析。**运行目录下没有 `lib/clang/19` 软链时，所有 STL 类型静默塌成 `int`，日志仍然打印 `AST built successfully`。
3. **模板本身不区分「没找到」和「判据不可能成立」。**两种情况都打印 `No findings found.`，退出码 0。

所以**写判据之前先 dump 一遍 IR**，别靠读代码推。文末给了探针的跑法。

*根因 ①*

## 三地址拆分吃掉了源调用

涉及 **7.5/001、7.14/002、7.14/003、7.8/001** 四个模板。它们要抓的都是 clang-tidy 的 `performance-unnecessary-copy-initialization`：一个返回 `const T&` 的函数， 结果被拷进一个按值的局部变量，而这个局部之后只读 —— 改成 `const T&` 就能省掉一次拷贝。 四个模板都在「左值是命名局部」的那条语句上找源函数名，而 IR 早就把它挪走了。

> **这四个模板要抓的缺陷，说人话**
>
> C++ 里一个字符串变量，可以是**原件**，也可以是**指向原件的标签**：
>
> - `std::string x = f();` —— **复印一份**。向系统申请一块新内存，把每个字符逐个搬过去。
> - `const std::string& x = f();` —— **贴个标签指过去**。什么都不复制，零成本。
>
> 如果 `f()` 返回的本来就是「原件的引用」，而 `x` 之后从头到尾只是拿来读， 那第一种写法的复印就是纯浪费 —— 加一个 `&` 就能省掉。这就是这批 PR 在做的事。
>
> **一个必要前提：**只有当 `f()` 返回*引用*时才能这么改。 如果 `f()` 是按值返回（返回的本身就是一份临时复印件），那加 `&` 反而会出事 —— 变量会指向一个马上就消失的临时对象。所以「源头返回的是不是引用」是这个缺陷成立与否的分水岭， 下面会看到有的模板判了、有的没判，而判了的那个判定恰好是死代码。

#### 7.5/001 · bitcoin#25707 · get_str 拷贝初始化 string

**来源**
- **模板目录**：ct07/7.5/001_bitcoin_bitcoin_pr25707
- **仓库**：**bitcoin/bitcoin** *— 比特币核心客户端，C++*
- **PR**：**#25707**（已合并） *refactor: Make const references to avoid unnecessarily copying objects and enable two clang-tidy checks*
- **缺陷位置**：src/bitcoin-cli.cpp:911 src/core_read.cpp:265 src/rpc/mining.cpp:686
- **检测场景**：**get_str 拷贝初始化 string** *tags: get_str / copy*
- **meta 判据**：命名 std::string 局部唯一赋值来自 get_str 时报告，不要求返回左值引用。

**说人话**
> **这个模板想找什么**
>
> 比特币的配置解析里有个类叫 `UniValue`（一个 JSON 值），它的 `get_str()` 返回 **内部那个字符串的引用** —— 给你的是原件的钥匙，不是复印件。
>
> 但代码写成了 `const std::string wallet_name = wallet.get_str();`，没有 `&`。 这一行的实际含义变成「照着原件复印一份存进 `wallet_name`」。 而 `wallet_name` 后面只是拿去打印和查表，从没改过。这份复印白做了。
>
> **模板的任务：**在代码里找出「一个命名的 `std::string` 局部变量，它唯一的赋值来自 `get_str()`，而且之后没有被再写过」—— 找到就报。

**缺陷**
`UniValue::get_str()` 返回 `const std::string&`，PR 把四处按值接收改成引用接收。

```text
src/bitcoin-cli.cpp:911
- const std::string  wallet_name = wallet.get_str();
+ const std::string& wallet_name = wallet.get_str();

另有 core_read.cpp:265 / rpc/mining.cpp:686 / rpc/util.cpp:98 三处同形
```

**模板判据**
`checkMethod`（L244）遍历 `ArkAssignStmt`，左值是非 `%` 开头的 `std::string` 局部，然后调 `getterName(stmt)`（L213）在**这一条语句**的 `getInvokeExpr()` / `getRightOp()` / `getExprs()` 里找名叫 `get_str` 的调用。

**IR 现实**
```text
探针  std::string a = u.get_str();   // get_str 返回 const std::string&

  %0 = instanceinvoke u.<Uni.get_str()>()          ← get_str 在这条
  a  = staticinvoke <@%unk/%unk: .%0()>()          ← 模板只看这条
       方法名字面量就是 "%0"，args 为空
```

这是 ArkAnalyzer 的一个降级 bug：从「返回引用的调用」拷贝构造时，它生成了一个 `ArkStaticInvokeExpr`， 把临时量名 `%0` 当成了函数名。所以那条语句上确实有一个 invoke，只是名字毫无意义。

> **为什么模板会扑空**
>
> 模板的逻辑是：「找到左边是 `a` 的那一行，看看这行里调用了什么函数，是不是 `get_str`。」
>
> 它确实在那一行找到了一个函数调用 —— 所以模板**不会报错，也不会跳过**，它以为自己找对地方了。 但那个调用的函数名是 `%0`，一个临时变量的编号，不是任何真实函数的名字。 拿 `%0` 和 `"get_str"` 比，当然不相等，于是静静地跳过。
>
> 真正的 `get_str` 在**上一行**。模板从来没往上看过。

**实测**
```text
7.5/001 · 两个探针工程 · stderr 0 bytes · No findings found.
```

**还有一处**
`returnsLvalueReference` 在 7.5 里**从未被调用**，连带它内部调用的 `typeLooksLikeLvalueRef` 也成了**传递性死代码** —— 定义了，但没有任何活路径能走到。7.5 与 7.14/002 的唯一差别就是这个判定，而它在 7.5 里本来就不可达，所以两者行为完全一致。

> **这一条的后果比看起来严重**
>
> `returnsLvalueReference` 判的是**「源头函数返不返回引用」** —— 也就是根因①开头讲的那个**分水岭**：只有返回引用时，把接收方改成 `const&` 才是对的。
>
> 这个判定没接上，意味着 7.5 就算主判据修好了，也会把**按值返回**的 getter 一起报出来 —— 而那些根本不是缺陷，照它说的改反而会制造悬垂引用。 7.14/001 因为同样漏了这一判（外加没有 `get_str` 的名字过滤），实测真的把 `get_copy` 报了出来。

#### 7.14/002 · 7.14/003 · bitcoin#25707 · get_str 拷贝 / 括号直接初始化

**来源**
两个模板同仓库、同 PR、同缺陷类别，放在一起是因为它们的代码逐行等价。

- **模板目录**：ct07/7.14/002_bitcoin_bitcoin_pr25707 ct07/7.14/003_bitcoin_bitcoin_pr25707
- **仓库**：**bitcoin/bitcoin** *— 比特币核心客户端，C++*
- **PR**：**#25707**（已合并） *refactor: Make const references to avoid unnecessarily copying objects and enable two clang-tidy checks*
- **缺陷位置**：002 → src/bitcoin-cli.cpp:911 等「等号初始化」处 003 → src/rpc/util.cpp:98（唯一的「括号初始化」处）
- **检测场景**：**7.14/002：**从 get_str 拷贝 std::string 局部 *tags: std::string / get_str / const引用* **7.14/003：**get_str 括号直接初始化 string *tags: get_str / direct-init*
- **meta 判据**：两者**一字不差**：「仅当命名 std::string 局部唯一赋值来自 get_str，且签名/表达式类型/typeString 表明左值引用时报告。」 *—— meta 自己就没有区分这两个场景。*

**说人话**
> **这两个模板想找什么**
>
> 和 7.5 是同一个缺陷（该用引用却复印了一份），但各自加了一道限定：
>
> - **7.14/002** 比 7.5 多要求一件事：必须先确认 `get_str()` **真的返回引用**才报。
> 这道闸是对的 —— 按值返回的函数不该被改成引用接收（会指向一个马上消失的临时对象）。
> - **7.14/003** 针对的是写法上的差别。C++ 初始化变量有两种写法：
>
> `std::string x = f();`（等号）和 `std::string x(f());`（括号）。
>
> 语义上基本一样，但在编译器内部走的路径不同。PR 里确实有一处括号写法。
>
> **问题是：**7.14/003 的代码里**没有任何一处在区分这两种写法**。 它名字里那个 `isDirectGetStrInit`（听起来像「判断是不是直接初始化」）打开一看， 做的事只是「变量名不以 `%` 开头」—— 和 7.14/002 里内联写的那句判断完全一样。 两个文件逐行 diff，差异只有一个字符串标签。

**缺陷**
与 7.5 同一批。7.14/003 声称针对**括号直接初始化**形式，PR 里确实有这一处：

```text
src/rpc/util.cpp:98
- std::string  strHex(v.get_str());
+ const std::string& strHex(v.get_str());
```

**模板判据**
7.14/002 的 `getterName`（L209）在 7.5 的基础上加了 `returnsLvalueReference(inv)`。7.14/003 的 `getterName`（L217）与之逐行等价，只是把两个内联比较封装成了 `isDirectGetStrInit`（L181）和 `isGetStrName`。

```ts
// 7.14/003 L181 —— 名字叫「直接初始化」，做的事只是排除临时量
function isDirectGetStrInit(local: Local): boolean {
  const name = local.getName();
  return !!name && !name.startsWith('%');   // ← 与 7.14/002 的内联判断完全一样
}
```

它没有任何「括号初始化」相关的判定。逐行 diff 两个文件，差异只有 `operation` 字符串和这两个等价封装。

**IR 现实**
```text
探针  std::string b(u.get_str());

  %1 = new @std/basic_string.h: basic_string
  %2 = instanceinvoke u.<Uni.get_str()>()                 ← get_str 在这条
  instanceinvoke %1.<basic_string.constructor()>(%2)      ← ArkInvokeStmt，左值不是 Local
  b  = %1                                                ← 模板只看这条，右值是个裸 Local
```

括号形式比等号形式多一层：源调用离目标语句**隔了两条**（先进构造函数实参，构造函数再作用于 `%1`）。

**实测**
```text
7.14/002 · 两个工程 · No findings found.
7.14/003 · 两个工程 · No findings found.
```

**方向反了**
**按值返回**的 getter 反而是单条语句、能被这三个模板匹配上：

```text
std::string c = u.get_copy();   // 返回 std::string（按值）
  c = instanceinvoke u.<Uni.get_copy()>()   ← 单条，getterName 能命中
```

而按值返回**不是**缺陷 —— 返回值会被 move 或 RVO 掉，改成引用反而会悬垂。 也就是说这组模板的触发条件与它要抓的缺陷正好互补。7.14/001 就因为没有 `get_str` 这层名字过滤， 在探针上真的把 `get_copy` 报了出来。

#### 7.8/001 · 无 PR 来源 · 从已有 string 的 c_str() 再构造 string

**来源**
- **模板目录**：ct07/7.8/001_string_cstr_copy
- **仓库**：**无** *— 目录名不含 owner/repo*
- **PR**：**无** *— 目录名 `001_string_cstr_copy` 不符合 `NNN_<owner>_<repo>_prNNN` 约定*
- **缺陷位置**：*无真实缺陷位置可对照*
- **检测场景**：**从已有 string 的 c_str() 再构造 string** *tags: c_str / copy*
- **meta 判据**：命名 std::string 局部唯一初始化来自已建模 string 的 c_str() 时报告，含构造/new 初始化。

> **这一条值得单独注意**
>
> ct07 下所有其他模板的目录名都是 `序号_仓库主_仓库名_pr编号`，能直接定位到 GitHub 上一个真实 PR。 只有这一个不是。**这意味着它无法用「PR 前 = 反例，PR 后 = 正例」的协议验证** —— 没有真实反例可跑，也就没法证明它到底能不能用。

**说人话**
> **这个模板想找什么**
>
> `s.c_str()` 会给你一根指向 `s` 内部字符的**裸指针**。这根指针有个特点： **它不知道自己有多长**，只能靠末尾的 `\0` 标记来判断哪里结束。
>
> 所以当你写 `std::string t(s.c_str());`，新字符串的构造函数只能： *①从头逐个字符数到 `\0`，算出长度（这就是 `strlen`） ②按这个长度申请内存 ③把字符复制过去。*
>
> 但 `s` 自己**明明就记着长度**。直接写 `std::string t = s;`，长度直接抄过来， 第①步整个省掉。字符串越长、循环里跑得越多，这一步越贵。
>
> **模板的任务：**找出「一个 `std::string` 变量，它的初始值来自另一个 `std::string` 的 `c_str()`」。 clang-tidy 里对应的检查叫 `readability-redundant-string-cstr`。

**缺陷**
`std::string t(s.c_str());` —— 从一个已经是 `std::string` 的对象拿 `const char*` 再构造一个新 string，多一次 `strlen` + 一次拷贝，直接 `std::string t = s;` 即可。对应 clang-tidy 的 `readability-redundant-string-cstr`。

**注意：这个目录名是 `001_string_cstr_copy`，不符合 `NNN_<owner>_<repo>_prNNN` 约定，没有 PR 来源**， 因此无法用「PR 前 = 反例 / PR 后 = 正例」的协议验证，也就没有真实反例可对。

**模板判据**
`checkMethod`（L235）分两趟：第一趟把所有「右值含 `c_str` 调用」的赋值左值收进 `cstrTemps`；第二趟对命名 string 局部先调 `cstrCallName(stmt)`（L204），失败则退回去看本语句各表达式的 `getArgs()` 里有没有 `cstrTemps` 成员。

**IR 现实**
```text
探针  std::string e(h.get_str().c_str());

  %3 = new @std/basic_string.h: basic_string
  %4 = instanceinvoke h.<Holder.get_str()>()
  %5 = instanceinvoke ....<.c_str()>(%4)                  ← c_str 在这条，%5 进了 cstrTemps ✓
  instanceinvoke %3.<basic_string.constructor()>(%5)      ← 唯一持有 %5 的地方，但它是 ArkInvokeStmt
  e  = %3                                                ← 右值是裸 Local %3，没有 getArgs()
```

第一趟成功了（`%5` 确实被记为 c_str 临时量），死在第二趟的兜底上：兜底只看**当前语句**的表达式实参， 而唯一带 `%5` 做实参的是上一条 `ArkInvokeStmt`。差一条语句。

> **这个最可惜**
>
> 这是八个里面**离成功最近的一个**。模板的思路完全正确，而且第一步真的做对了 —— 它扫了一遍全函数，正确地记住了「`%5` 这个临时变量是从 `c_str()` 来的」。
>
> 然后第二步：拿着 `e = %3` 这一行，去检查「这行里有没有用到 `%5`」。 答案是没有 —— 这行只提到 `%3`。**用到 `%5` 的是上面那一行。**
>
> 就差往上翻一行。

**实测**
```text
7.8/001 · 两个工程 · No findings found.
（探针 probe.cpp 第 84 行就是上面那句）
```

**还有一处**
`isStdStringReceiver`（L181）定义了但从未调用 —— 意味着模板没有验证 `c_str()` 的接收者本身是不是 string。就算主判据修好了，`fopen(path.c_str())` 这类合法用法也会被误报。

### 修法 ①：加一步 def-use 回溯，一次覆盖四个模板

> **先说「def-use 回溯」是什么**
>
> 一个变量在代码里有两种出场方式：
>
> - **def（定义）**：给它赋值的那一行 —— 它出现在等号*左边*
> - **use（使用）**：读它的那一行 —— 它出现在等号*右边*，或者被当参数传出去
>
> **「回溯」就是反着走**：手里拿着一个变量，回头去找它是在哪一行被赋值的， 看看那一行能告诉你什么。找到之后如果还不够，就再往上找一层。
>
> 为什么非这么做不可：0.2 说过，源码里的一行在 IR 里是好几条语句。 模板手里只有**最后那一条**（`b = %1`），而它想知道的「`%1` 是哪来的」记在前面几条里。 回溯就是往前翻，一直翻到找出源头那个函数名为止。

> **走一遍给你看**
>
> ```text
> 情形 A ── 等号写法 std::string a = u.get_str();
>
> %0 = instanceinvoke u.<Uni.get_str()>() ③ 找到了！函数名 = get_str
> a = staticinvoke <@%unk/%unk: .%0()>() ① 模板站在这里
> └─ 函数名字面量是 "%0"
> ② 这不是函数名，是个变量编号 → 去找 %0 的定义
>
> 情形 B ── 括号写法 std::string b(u.get_str());
>
> %1 = new basic_string ③ %1 是这里定义的（但没有源函数名）
> %2 = instanceinvoke u.<Uni.get_str()>() ⑤ 找到了！
> instanceinvoke %1.<basic_string.constructor()>(%2)
> └─ ④ %1 也被这条「构造函数调用」定义，实参是 %2 → 再找 %2
> b = %1 ① 模板站在这里
> └─ ② 右值是个裸变量 %1 → 去找 %1 的定义
> ```
>
> 情形 A 翻一层就够，情形 B 要翻两层。代码里 `definingInvokes` 负责「找某个变量的定义」， `sourceInvokesOf` 负责决定「要翻几层、从哪翻起」。

> **代码里三个容易看漏的点**
>
> - **「定义」不只是赋值。**`%1.constructor(...)` 这种*作用在 %1 身上*的构造函数调用，
> 形式上不是赋值语句（它是 `ArkInvokeStmt`，没有左值），但它确实决定了 `%1` 的内容。
> 所以 `definingInvokes` 里除了查 `getLeftOp()`，还要查
> 「有没有哪个 `ArkInstanceInvokeExpr` 的**接收者**是这个变量」。漏掉这一支，情形 B 就断在第④步。
> - **函数名可能是假的。**情形 A 里那个 `%0` 是 ArkAnalyzer 的降级产物 ——
> 它把临时变量的编号写进了本该放函数名的位置。所以要用 `/^%\d+$/` 认出这种形态，
> 把它当成「对变量 `%0` 的引用」，而不是一个叫 `%0` 的函数。
> - **为什么是遍历全函数，而不是用 `getUsedStmts()`。**
> `getUsedStmts()` 只给你「这个变量被*读*的地方」，**不包含定义它的那一行**（见 0.3）。
> 我们要找的恰恰是定义，所以只能自己扫一遍 `statementsOf(method)`。
> 另外比较用的是 `getName() === want`（**比名字**），不是 `===` 比对象 ——
> 比名字在任何情况下都成立，是更稳的写法。

核心思路：不要只看「左值是命名局部」的那条语句。当右值是个临时 Local `%t` 时，回头去找**定义 `%t` 的语句组** —— 包括 `%t = …` 的赋值，*和* 以 `%t` 为接收者的 `constructor` 调用 —— 在那里取源函数名和实参，必要时再往实参里下潜一层。 另外要识别 `方法名 = "%N"` 这个降级形态。

```ts
// 收集「定义了 local 的语句」上能看到的所有 invoke。
// 关键：%t.constructor(args) 这种 ArkInvokeStmt 也算对 %t 的定义。
function definingInvokes(method: ArkMethod, local: Local): AbstractInvokeExpr[] {
  const out: AbstractInvokeExpr[] = [];
  const want = local.getName();
  for (const stmt of statementsOf(method)) {
    let defines = false;
    if (stmt instanceof ArkAssignStmt) {
      const l = stmt.getLeftOp();
      defines = l instanceof Local && l.getName() === want;
    } else {
      const inv = stmt.getInvokeExpr();
      defines = inv instanceof ArkInstanceInvokeExpr
             && inv.getBase() instanceof Local
             && (inv.getBase() as Local).getName() === want;
    }
    if (!defines) continue;
    const inv = stmt.getInvokeExpr();
    if (inv) out.push(inv);
    for (const e of stmt.getExprs()) if (e instanceof AbstractInvokeExpr) out.push(e);
  }
  return out;
}

// 给定 "x = ???"，返回真正的源调用集合（跨语句）。
function sourceInvokesOf(method: ArkMethod, stmt: ArkAssignStmt): AbstractInvokeExpr[] {
  const here: AbstractInvokeExpr[] = [];
  const inv = stmt.getInvokeExpr();
  if (inv) here.push(inv);
  for (const e of stmt.getExprs()) if (e instanceof AbstractInvokeExpr) here.push(e);

  const out = [...here];
  // (a) 降级形态：a = staticinvoke <.%0()>()  —— 方法名就是临时量名
  for (const i of here) {
    const n = i.getMethodSignature().getMethodSubSignature().getMethodName();
    if (/^%\d+$/.test(n)) {
      for (const s of statementsOf(method)) {
        if (s instanceof ArkAssignStmt) {
          const l = s.getLeftOp();
          if (l instanceof Local && l.getName() === n) out.push(...definingInvokes(method, l));
        }
      }
    }
  }
  // (b) 临时量形态：x = %t  →  %t = new T / %t.constructor(%u) / %t = invoke f()
  const right = stmt.getRightOp();
  if (right instanceof Local) {
    const viaTemp = definingInvokes(method, right);
    out.push(...viaTemp);
    // 构造实参里可能还套一层：%1.constructor(%2)，%2 = invoke get_str()
    for (const i of viaTemp) {
      for (const a of i.getArgs() || []) {
        if (a instanceof Local) out.push(...definingInvokes(method, a));
      }
    }
  }
  return out;
}
```

然后把 `getterName(stmt)` / `cstrCallName(stmt)` 改成在 `sourceInvokesOf(method, stmt)` 上找名字。 同时**把 `returnsLvalueReference` 接回主路径** —— 它现在是死代码，而「源表达式是左值引用」恰恰是这个缺陷类别的定义性条件， 不判它就会把按值返回的 `get_copy` 一起报出来（7.14/001 实测就是这样）。

*根因 ②*

## 字符串 operator+ 被降级成下标访问

#### 7.2/001 · phlex#585 · 字符串 operator+ 拼接临时对象

**来源**
- **模板目录**：ct07/7.2/001_Framework-R-D_phlex_pr585
- **仓库**：**Framework-R-D/phlex** *— 高能物理数据处理框架，C++*
- **PR**：**#585**（已合并） *`clang-tidy`: resolve `performance-inefficient-string-concatenation`*
- **缺陷位置**：phlex/core/framework_graph.cpp:120 plugins/python/src/pymodule.cpp:120
- **检测场景**：**字符串 operator+ 拼接临时对象** *tags: 字符串拼接 / operator+ / CFG SCC*
- **meta 判据**：扫描语句中的二元 +，操作数含 string/字符串字面量。调用实参中的拼接同样报告。

**说人话**
> **这个模板想找什么**
>
> `a + b + c + d` 拼字符串，写起来很自然，但 C++ 是这么执行的：
>
> - 先算 `a + b` → 申请一块内存，把 a 和 b 复制进去，得到临时字符串 T1
> - 再算 `T1 + c` → **再**申请一块内存，把 T1 和 c 复制进去，得到 T2
> - 再算 `T2 + d` → **又**申请一块，复制，得到 T3
>
> 四段拼接 = 三次申请内存 + 三次全量复制，而且前面那些临时字符串用完就扔。 改用 `std::format` 或者 `append`，可以一次算出总长度、只申请一次内存。
>
> **模板的任务：**找出语句里操作数是字符串的 `+`。 clang-tidy 里对应 `performance-inefficient-string-concatenation`。

**缺陷**
clang-tidy 的 `performance-inefficient-string-concatenation`：用 `operator+` 链式拼接会为每一步生成一个临时 `std::string`，应该用 `append` / `std::format` / 直接 `+=`。

```text
phlex/core/framework_graph.cpp:120
- throw std::runtime_error("A non-existent filter with the name '" + predicate_name +
-                          "' was specified for " + name);
+ throw std::runtime_error(std::format(
+   "A non-existent filter with the name '{}' was specified for {}", predicate_name, name));
```

**顺带一提：这个 PR 的第二处「修复」并没有消除拼接** —— `plugins/python/src/pymodule.cpp` 只是把中间变量 `version_str` 内联掉了， 修完之后那一行仍然是四次 `+`。所以就算 7.2 能正常工作，这一处的正例也会被报出来。

**模板判据**
`checkMethod`（L248）走两条路：`binopsOf(stmt)`（L204）递归收集 `AbstractBinopExpr` 里 `getOperator() === '+'` 的；以及 `plusInvokeDepth`（L231）找名叫 `operator+` 的 `AbstractInvokeExpr`。

**IR 现实**
```text
探针 probe2.cpp
  std::string p = x + y;                    →  p = x[y]          RIGHT=ArkArrayRef
  r = r + "x";      (循环内)          →  r = r['x']        RIGHT=ArkArrayRef
  std::string q = std::string("a") + "b";   →  q = undefined     RIGHT=UndefinedConstant

三处拼接，零个 AbstractBinopExpr('+')，零个 operator+ invoke
```

**为什么会这样：**ArkAnalyzer 的 C++ 前端把重载运算符按「ArkTS 里这个语法长什么样」来降级。 `a + b` 当两边是内建数值类型时走 `ArkCxxNormalBinOpExpr`（探针里 `size_t` 的加法就是正常的）， 但当左操作数是 `ClassType` 时它落到了 `ArkArrayRef` 分支 —— 也就是把 `a + b` 当成了 `a[b]`。 第三行更彻底，两个操作数全丢。

> **为什么会这样**
>
> ArkAnalyzer 最初是为 **ArkTS / TypeScript** 设计的。在 TS 里，`a + b` 只可能是数字相加或字符串拼接， **没有「运算符重载」这个概念** —— 你不能自己定义一个类，让它支持 `+`。
>
> 轮到 C++ 时，`a + b` 两边如果是对象（比如两个 `std::string`）， 实际调用的是这个类自己定义的 `operator+` 函数。ArkAnalyzer 的 C++ 前端没有对应的处理， 就落到了一个错误的分支：**把 `a + b` 当成了取下标 `a[b]`。**
>
> 所以模板在找「加法」和「operator+ 调用」，而 IR 里存的是「下标访问」。 两边说的不是一种语言，永远对不上。

**实测**
```text
7.2/001 · 两个工程 · No findings found.
```

**还有两处**
- **`cyclicComponent()`（L198）定义了但从未调用**，`loopBlockCount` 恒为 0。meta 的 `CFG SCC` 标签和 `loop-string-concatenation` 这个 operation 名都没有实现 —— 修好主判据后它会报出所有拼接，不止循环里的。
- **`isStringValue()`（L169）的 `||` 优先级写错了**：`name === 'string' || … || ns === 'std'` 是一条扁平的或链，只要类在 std 命名空间下就返回 true，前面几个名字比较形同虚设。

### 修法 ②：改判 ArkArrayRef

> **先说 ArkArrayRef 是什么**
>
> 它是 IR 里表示**「取下标」**的节点，对应源码里的 `a[i]`。两个部件：
>
> - `getBase()` → 被取下标的那个东西（`a`），类型是 `Local`
> - `getIndex()` → 方括号里的下标（`i`），类型是 `Value`
>
> 上面已经说了，ArkAnalyzer 把 C++ 的字符串 `a + b` **错当成了 `a[b]`**。 所以一次字符串拼接在 IR 里存成了这个样子：
>
> ```text
> 源码 std::string p = x + y;
>
> IR p = x[y] RIGHT = ArkArrayRef { base: x, index: y }
> ↑ 左操作数 ↑ 右操作数
> ```
>
> **修法就是顺着这个错误走** —— 既然拼接被存成了下标节点，那就别再找加法了，直接去找下标节点。

> **但不能见到下标就报 —— 这是最关键的一步**
>
> 问题在于：**`v[i]`（真正的数组取下标）在 IR 里是*同一种*节点。** 如果不加区分，代码里所有的数组访问都会被当成字符串拼接报出来，误报会淹掉一切。
>
> 区分的办法只有一个 —— **看 `base` 是不是字符串**：
>
> ```text
> base 的类型是 std::string → 这是被错存的拼接，报
> base 的类型是 vector/数组 → 这是真的取下标，不报
> ```
>
> `isStringLike()` 干的就是这件事。它是整个修法里**唯一不能省的一步**。

> **为什么 isStringLike 要写这么长**
>
> 因为 `std::string` 在 IR 里**不止一副面孔**，取决于它有没有被解析出来：
>
> ```text
> 完全解析出来 ClassType(basic_string) 能拿到类名、命名空间
> 内建 string StringType 没有 ClassSignature，一问就没有
> 没解析出来 UnclearReferenceType("std::…") 只剩一个名字字符串
> ```
>
> 三种都得认。而且它们外面还常常**套着一层壳** —— `const std::string&` 是 `ReferenceType` 包着，`typedef` 过的是 `AliasType` 包着 —— 所以要先 `unwrapType()` 把壳剥掉再判断。
>
> 原来那个 `isStringValue` 只认第一种（`ClassType`）， 所以 `const std::string&` 参数、成员字段里读出来的 string，**全都会被判否**。

> **顺手修掉的那个 || 优先级问题**
>
> 原来写的是这样（注意全是 `||`，没有括号）：
>
> ```text
> return name === 'string' || name === 'basic_string' || ns === 'std' || ns.endsWith('::std');
> ```
>
> 这是一条**扁平的「或」链**，四个条件*任意一个*成立就返回 true。 于是只要这个类在 `std` 命名空间下 —— `std::vector`、`std::map`、随便什么 —— 第三个条件就成立，**前面两个名字比较等于白写**。
>
> 正确的写法是用括号分成两组，要求**两组都**成立：
>
> ```text
> return (name === 'string' || name === 'basic_string')
> && (proj === 'std' || ns === 'std' || ns.endsWith('::std'));
> ↑ 名字得对 ↑ 而且确实在 std 下
> ```

> **动手前先补 import**
>
> 7.2/001 现在的 import 里**没有** `ArkArrayRef` 和 `UnclearReferenceType`， 直接粘代码会编译不过。要加两行：
>
> ```text
> import { ArkArrayRef } from "./src/core/base/Ref";
> // 并在已有的 Type 那行里补上 UnclearReferenceType：
> import { AliasType, ArrayType, ClassType, FunctionType, StringType, UnclearReferenceType } from "./src/core/base/Type";
> ```
>
> 补的位置必须在**整个 import 块之后**，别插进多行 import 中间（见文末复现章节的提醒）。

```ts
// 字符串拼接在 IR 里是 "dst = base[operand]"，base 是字符串类型的 Local。
function stringConcatOf(stmt: Stmt): { base: Local; operand: Value } | null {
  if (!(stmt instanceof ArkAssignStmt)) return null;
  const right = stmt.getRightOp();
  if (!(right instanceof ArkArrayRef)) return null;
  const base = right.getBase();
  // 必须确认 base 是字符串，否则真正的 a[i] 会被误判
  if (!isStringLike(base)) return null;
  return { base, operand: right.getIndex() };
}

// 必须同时接受三种形态，见 0.3 —— 只判 ClassType 会漏掉引用参数和成员字段
function isStringLike(v: Value): boolean {
  const t: any = unwrapType(v);              // 剥 AliasType / ReferenceType / PointerType
  if (t instanceof StringType) return true;
  if (t instanceof UnclearReferenceType) {
    const n = String(t.getName?.() ?? t.getTypeString?.() ?? '');
    return /\b(basic_)?string(_view)?\b/.test(n);
  }
  if (!(t instanceof ClassType)) return false;
  const sig = t.getClassSignature();
  const name = sig.getClassName();
  const proj = sig.getDeclaringFileSignature().getProjectName();
  const ns = sig.getDeclaringNamespaceSignature()?.getNamespaceName() ?? '';
  return (name === 'string' || name === 'basic_string')
      && (proj === 'std' || ns === 'std' || ns.endsWith('::std'));   // ← 括号别丢
}
```

注意 `q = undefined` 那种形态无论如何都救不回来（操作数已经丢了），只能接受漏报。 另外如果要兑现 meta 里的「循环内」承诺，把 `cyclicComponent()` 接上：用 `cfg.getStmtToBlock().get(stmt)` 拿到所属基本块，判断它在不在某个 SCC 里。

*根因 ③*

## 仿函数调用完全没有建模

#### 7.3/001 · bitcoin#25707 · range-for 拷贝可调用对象

**来源**
- **模板目录**：ct07/7.3/001_bitcoin_bitcoin_pr25707
- **仓库**：**bitcoin/bitcoin** *— 比特币核心客户端，C++*
- **PR**：**#25707**（已合并，与 7.5 / 7.14 同一个 PR） *refactor: Make const references to avoid unnecessarily copying objects and enable two clang-tidy checks*
- **缺陷位置**：src/coins.cpp:296
- **检测场景**：**range-for 拷贝可调用对象** *tags: range-for / callback*
- **meta 判据**：扫描按值拷贝的可调用 ClassType 局部（类名含 handler/callback/function/functor，或声明 operator()），且该局部随后被调用。

**说人话**
> **这个模板想找什么**
>
> `for (auto f : callbacks)` 这一行里的 `auto f`，意思是 **「把 callbacks 里的每个元素复制一份到 f」**。循环转多少圈就复制多少次。
>
> 如果元素是 `std::function`（一个「装着函数的盒子」），这个复制**特别贵** —— 它内部可能存着一块堆内存（比如 lambda 捕获进去的变量），复制时要连那块内存一起复制。
>
> 写成 `for (const auto& f : callbacks)`，加一个 `&`， `f` 就变成「直接指向 callbacks 里那个元素」，一次复制都不用。
>
> **模板的任务：**找出「range-for 循环里按值接收的、类型是可调用对象的循环变量」。 clang-tidy 里对应 `performance-for-range-copy`。

**缺陷**
clang-tidy 的 `performance-for-range-copy`：range-for 的循环变量按值接收，每轮拷贝一次。`std::function` 的拷贝尤其贵（可能带堆分配）。

```text
src/coins.cpp:296
- for (auto f : m_err_callbacks) { f(); }
+ for (const auto& f : m_err_callbacks) { f(); }
```

**模板判据**
`checkMethod`（L236）两条路：① 扫每条语句里的 `ArkInstanceInvokeExpr`，方法名为 `operator()` 且接收者是可调用类型的 Local；② 对赋值左值是可调用类型的 Local，用 `getUsedStmts()` 确认它「随后被调用过」。`isOwningClass`（L176）要求类型是 `FunctionType`，或是类名含 function/callback/handler/functor/callable 的 `ClassType`。

**IR 现实**
```text
探针 probe2.cpp  struct Cb { void operator()() const {} };
              for (auto c : v) { c(); }    Cb handler; handler();

  c       = <@src2/probe2.cpp: Cb>%2       ArkCastExpr
  handler = %3
  ← c() 和 handler() 没有产生任何语句
  USEDSTMTS name=c count=0   name=handler count=0

另：std::function 的循环变量类型是 UnclearReferenceType，不是 ClassType/FunctionType
  f = <std::function<void ()>>%2   LEFT=Local<UnclearReferenceType>
```

**三重失效**：路径①要找的 `operator()` invoke 不存在；路径②依赖的 `getUsedStmts()` 返回空； 就算前两个都成立，`std::function` 的类型也过不了 `isOwningClass` 那一关。 `cyclicComponent` 和 `laterWrites`（L229）同样是死代码，`loopBlockCount` 恒为 0 —— 名字里的 range-for 没有实现。

> **为什么会这样**
>
> 模板的判断依据是「这个变量后来被**当成函数调用过**」（也就是代码里出现了 `f()`）。 这个思路本身合理 —— 能被调用，说明它确实是个可调用对象。
>
> 但 ArkAnalyzer 的 C++ 前端**根本没有为 `f()` 这种「对象当函数用」的写法生成任何 IR 语句**。 在 IR 里，那一行代码就像不存在一样。模板去问「`f` 在哪里被用过？」， 得到的回答是「零次」。
>
> 更要命的是第三重：就算前两关过了，`std::function` 这个类型在 IR 里是 `UnclearReferenceType`（「我知道有这么个类型，但没解析出细节」）， 而模板只认 `ClassType` 和 `FunctionType`。三道关，一道都过不去。

**实测**
```text
7.3/001 · 两个工程 · No findings found.
```

### 修法 ③：换判据 —— 别等调用点，改判「循环里按值拷了一个可调用类型」

「随后被调用」这个条件在当前 IR 下拿不到，也不必要 —— 缺陷本身是**拷贝**，不是调用。 好消息是 range-for 的循环变量在 IR 里有稳定形态：**SCC 内一条 `x = ArkCastExpr(%tmp)` 的赋值**， 按值时类型是 `ClassType` / `UnclearReferenceType`，按 `const&` 时是 `ReferenceType` —— 正反例可区分。 7.12/001 已经在用这个形态而且实测有效，7.3 直接复用即可。

```ts
// 判「这个类型是不是可调用对象」—— 不再靠类名关键字猜，去 Scene 里查有没有 operator()
function isCallableType(scene: Scene, t: any): boolean {
  if (t instanceof FunctionType) return true;
  if (t instanceof UnclearReferenceType) {
    const n = String(t.getName?.() ?? t.getTypeString?.() ?? '');
    return /\bstd::function\b|\bfunction</.test(n);      // STL 没解析出来时的兜底
  }
  if (!(t instanceof ClassType)) return false;
  const cls = scene.getClass(t.getClassSignature());       // Scene.getClass(sig)
  if (!cls) return false;
  return cls.getMethods(true).some(m => m.getName() === 'operator()');
}

// 循环变量：SCC 内、右值是 ArkCastExpr、左值是命名 Local
function rangeForVar(stmt: Stmt): Local | null {
  if (!(stmt instanceof ArkAssignStmt)) return null;
  if (!(stmt.getRightOp() instanceof ArkCastExpr)) return null;
  const l = stmt.getLeftOp();
  return l instanceof Local && !l.getName().startsWith('%') ? l : null;
}
// 然后：cycles = cyclicComponent(method) 必须真的调用；
//       blockMap = cfg.getStmtToBlock(); cycles.has(blockMap.get(stmt)) 才算在循环里；
//       左值类型是 ReferenceType → 已修复，跳过。
```

顺手把 `isCallableClass` 的类名关键字匹配删掉 —— 靠 `name.includes('function')` 猜， 会把 `FunctionSignature`、`TransferFunction` 这类名字里带 function 的普通类一起算进来。

*根因 ④*

## 判别函数是死代码

> **先解决一个疑问：零参数 / 一参数 / 两参数的 swap 是什么意思**
>
> 「交换必须有两个东西」——这个直觉是对的。区别在于**这两个东西从哪来**， 以及其中几个写进了参数表。
>
> ```text
> 两参数 —— 自由函数（写在类外面）
> void swap(Foo& a, Foo& b);
> 调用：swap(x, y);
> 两个要交换的对象都是参数。std::swap、std::iter_swap 都是这个形状。
>
> 一参数 —— 成员函数（真实代码里最常见）
> struct Foo { void swap(Foo& other); };
> 调用：x.swap(y);
> 一个是参数 other，另一个是「调用它的那个对象自己」（this）。
> 加起来还是两个，只是参数表里只写了一个。
> std::vector::swap、std::string::swap 都是这个形状。
>
> 零参数 —— 这个 PR 里的特殊情况
> class prevector_tester {
> std::vector<T> real_vector, real_vector_alt; ← 两个成员
> prevector<T> pre_vector, pre_vector_alt; ← 又两个
> void swap() {
> real_vector.swap(real_vector_alt); 交换自己的成员
> pre_vector.swap(pre_vector_alt);
> }
> };
> 调用：tester.swap();
> 要交换的东西本来就都是这个类自己的成员，不用从外面传进来，
> 所以参数表是空的。
> ```
>
> 严格说，零参数那个**不是 C++ 意义上的 swap**，只是测试脚手架里给这个操作起的名字。 但 PR 照样给它加了 `noexcept` —— 因为它内部调用的 `vector::swap` 需要这个承诺才能走快路径。
>
> **bitcoin#25017 这个 PR 改的 9 处的分布是：** 7 处一参数成员 swap（`void swap(FakeCheck& x)`、`CScriptCheck::swap(CScriptCheck&)` 等）、 2 处零参数脚手架 swap、0 处两参数自由函数。 7.10 下那四个模板名义上就是按这个分工来的（tags 分别标着 zero-arg / one-arg / fuzz）， 但四份代码一模一样，实际上都只认一参数和两参数。

#### 7.10/002 · bitcoin#25017 · 零参数 swap 缺少 noexcept

**来源**
- **模板目录**：ct07/7.10/002_bitcoin_bitcoin_pr25017
- **仓库**：**bitcoin/bitcoin** *— 比特币核心客户端，C++*
- **PR**：**#25017**（已合并） *validation: make CScriptCheck and prevector swap members noexcept*
- **缺陷位置**：src/test/fuzz/prevector.cpp:161 src/test/prevector_tests.cpp:165 *（PR 共改 9 处，这两处是零参数的）*
- **检测场景**：**swap/iter_swap 缺少 noexcept** *tags: swap / **zero-arg** / fuzz*
- **meta 判据**：扫描用户 swap/iter_swap 缺 noexcept。仅声明也报告；函数体含 throw/new 则不报告。
- **同组**：*7.10 下还有 001 / 003 / 004 三个模板，同一个 PR，**四份代码完全一致**， 只有 tags（zero-arg / one-arg / fuzz）和 operation 标签不同。*

**说人话**
> **这个模板想找什么 —— 为什么漏写 noexcept 是性能问题**
>
> `swap` 的职责是把两个对象的内容对调。标准库在很多地方**依赖「对调绝不会失败」这个前提**。
>
> 最典型的是 `vector` 扩容：它要把老数组里的元素搬到新申请的数组里。 如果搬到一半抛了异常，容器就处在一个半新半旧的破碎状态，**没法恢复** —— 老的已经动过了，新的没填完。
>
> 所以标准库的做法是：先看你的 `swap` / 移动操作有没有标 `noexcept`。 *标了 → 用快的搬运方式；没标 → 退化成「逐个复制一份，出错了还能把老的还回去」的慢路径。*
>
> `noexcept` 就是你对编译器的一句承诺：「这个函数不会抛异常。」 漏写的代价是性能**静默**退化 —— 代码照常跑、结果照常对，就是慢。 CppCoreGuidelines 的 C.84 条讲的就是这件事。
>
> **模板的任务：**找出没标 `noexcept` 的 swap 函数。 7.10/002 专门负责其中**零参数**那一类（`void swap()`，测试脚手架里常见的写法）。

**缺陷**
CppCoreGuidelines C.84：swap 不允许失败，所以必须 `noexcept`。这个 PR 改了 9 处，其中两处是**零参数**的测试脚手架 swap：

```text
src/test/fuzz/prevector.cpp:161 与 src/test/prevector_tests.cpp:165
- void swap()
+ void swap() noexcept
  { real_vector.swap(real_vector_alt); pre_vector.swap(pre_vector_alt); }
```

**模板判据**
```ts
// L147 —— 唯一提到「零参数」的地方，全文件搜不到第二处引用
function isFuzzHarnessZeroArgSwap(method: ArkMethod): boolean {
  if (method.getName() !== 'swap') return false;
  const params = method.getParameters ? method.getParameters() : [];
  return !params || params.length === 0;
}

// L234 checkMethod 实际调用的是这个 —— L215
function isCanonicalSwap(method: ArkMethod, className: string): boolean {
  ...
  if (params.length === 2) { ... }
  if (params.length === 1) { ... }
  return false;        // ← 0 参数走到这里，直接否
}
```

`lacksNoexceptSwap`（L152）和 `isStdScope`（L156）同样从未被调用。 7.10/001、003、004 是同一份代码，各自带一个不同名字的死判别函数 —— 四个模板行为完全一致。

> **说人话**
>
> 模板里**确实写了**一个专门认「零参数 swap」的函数，名字叫 `isFuzzHarnessZeroArgSwap`， 逻辑也完全正确。
>
> 但是全文件搜一遍，**没有任何地方调用它**。就像装了个开关，但线没接上。
>
> 实际干活的是另一个函数 `isCanonicalSwap`，它只认**一个参数**或**两个参数**的 swap， 零参数的走到最后一行 `return false`，直接被否掉。
>
> 于是就出现了最糟糕的情况：模板照常输出结果（所以看起来在工作）， 但报出来的是*单参数*的那个 swap，标签上却写着 `...fuzz-zero-arg-swap`。 **结果和标签对不上，而且没有任何报错提示你。**

**IR 现实**
IR 这边没有问题，零参数 swap 建模得很正常：

```text
METHOD class=SwapZeroArg name=swap line=25 mods=0 NOEXCEPT=false params=[]
  %0 = this.<SwapZeroArg.b>
  %1 = this.<SwapZeroArg.a>
  instanceinvoke %1.<vector.swap()>(%0)
```

也就是说这不是 IR 的锅，纯粹是模板没把自己写的判别函数接上。

**实测**
```text
探针同时含零参数的 SwapZeroArg::swap() 和单参数的 SwapPlain::swap(SwapPlain&)

7.10/002 输出 → Found 1 findings
  Function: swap at line 14   Class Name: SwapPlain        ← 单参数那个
  Operation: missing-noexcept-fuzz-zero-arg-swap       ← 标签在撒谎
  SwapZeroArg::swap() 没有出现在结果里
```

这比「零输出」更糟 —— 它有输出，所以看起来在工作，但报的对象和标签对不上。 下游如果按 `operation` 归类或去重，会被直接误导。

### 修法 ④：接上判别函数，并加一条评审规则

> **两条路，先选一条**
>
> **选项 A（推荐）：四个合并成一个。** 7.10/001~004 现在是四份*一模一样*的代码，只有 `operation` 标签不同。 分开维护没有任何好处 —— 发现一个 bug 要改四遍，而且这次就是四遍里漏了四遍。 合成一个模板，让它同时认 0 / 1 / 2 参数三种形状，标签按实际参数个数算出来。
>
> **选项 B：保留四个模板的分工，但真的把线接上。** 所谓「分流」就是：在 `checkMethod` 最开头加一句「不是我负责的那一类就直接返回」， 让每个模板只处理 swap 的一种形状。比如 7.10/002 开头加：
>
> ```text
> function checkMethod(...) {
> if (!isFuzzHarnessZeroArgSwap(method)) return; ← 把这行加上，线就接上了
> if (!isCanonicalSwap(method, className)) return; ← 但这行还会把 0 参数否掉
> ...
> ```
>
> 注意选项 B 光加一行不够 —— `isCanonicalSwap` 里对 0 参数 `return false` 那一支还得一起改， 否则加的判别函数照样被下一行挡掉。**这也是为什么推荐选项 A。**

> **为什么 0 参数分支要判 className**
>
> 下面代码里那个条件看着突兀，其实是在排除一种假阳性：
>
> ```text
> if (params.length === 0) {
> return !!className && !className.startsWith('%');
> }
> ```
>
> 一个**零参数**的 swap，只有当它是某个类的**成员**时才讲得通 —— 要交换的两样东西得是这个类的成员变量（就像上面 `prevector_tester` 那样）。
>
> 而如果 `className` 是空的、或者以 `%` 开头（还记得 0.1 吗：`%dflt` 是文件级自由函数的容身之处）， 那说明这是一个写在文件层面的
>
> ```text
> void swap() { ... } ← 没有 this，也就没有任何成员可交换
> ```
>
> 它不是 swap，跳过。**这一个条件就是「零参数 swap 必须是成员函数」这句话的代码写法。**

> **为什么标签要算出来，而不是写死**
>
> 现在四个模板各自把 `operation` 硬编码成一个字符串，比如 `'missing-noexcept-fuzz-zero-arg-swap'`。 这个字符串和实际判据之间**没有任何联系** —— 判据变了它不会变，判据本来就不对它也照样输出。 7.10/002 就是这么撒的谎：报的是单参数的匹配，标签上写着 zero-arg。
>
> 改成从实际参数个数算出来，标签就不可能和结果对不上：
>
> ```text
> const arity = (method.getParameters() || []).length;
> const operation = `missing-noexcept-swap-arity${arity}`;
> ↑ 报的是几参数的，标签就写几
> ```
>
> 这类「**让标签由数据生成，而不是手写**」的改法成本很低， 但能一次性消灭一整类「结果和描述不符」的问题 —— 这次 25 个模板里至少有 5 个中招。

> **那条评审规则：每个 function 都得有人调用**
>
> 这次把 25 个模板全扫了一遍（排除 `runGeneratedChecker`，它由文件结尾的 `process()` 调用）： **11 个模板里有 21 个声明了却从没被调用的函数。**
>
> 关键在于，这些几乎**每一个都对应一个真实的语义缺口**，不是随手留下的无用代码：
>
> ```text
> 模板 未调用的函数 它本该拦住什么
> 7.10/002 isFuzzHarnessZeroArgSwap 零参数判定没接上 （本案例）
> 7.10/003 isOneArgSwap 同上，一参数
> 7.10/004 isFuzzOneArgSwap 同上
> 7.10/001 isSyntheticClassName 合成类名没过滤
> 7.5/001 returnsLvalueReference 「源头返回引用」这个前提没判
> 7.14/001 isContainerElement 没限定 operator[] / at / back
> 7.14/001 returnsLvalueReference 同 7.5，导致按值返回也被报
> 7.2/001 cyclicComponent 「循环内」这个限定没实现
> 7.3/001 cyclicComponent, laterWrites 同上
> 7.8/001 isStdStringReceiver 没验证 c_str() 的接收者是 string
> 7.11/003 isSequenceSearch 方法名限定没生效
> 7.15/001 isMoveCtorMissingNoexcept 与 isConstructor 重复
> ```
>
> 标红的那几条，直接解释了对应模板为什么会误报或漏报。**一条命令就能全查出来：**
>
> ```text
> Select-String -Path tem.ts -Pattern '^function\s+(\w+)' -AllMatches |
> ForEach-Object { $_.Matches.Groups[1].Value } |
> Where-Object { (Select-String -Path tem.ts -Pattern "(?<![\w.])$_\s*\(").Count -le 1 }
> ```
>
> 成本几乎为零，而且这次的命中率说明它**每次都指向一个真问题**。 建议直接加进模板生成后的自动检查里 —— 发现未调用函数就不让通过。

```ts
// isCanonicalSwap 补上 0 参数分支：类内的 void swap() 也是合法的 swap 成员
if (params.length === 0) {
  return !!className && !className.startsWith('%');   // 必须是真实类的成员，排除自由函数
}

// operation 由判据生成，不再硬编码
const arity = (method.getParameters() || []).length;
const operation = `missing-noexcept-swap-arity${arity}`;
```

**一句话总结这条规则：**「文件里声明的每个 `function` 都必须至少被调用一次」。 它查的其实不是代码整洁度，而是**「作者想到了这个判断，但忘了用」**—— 而这恰好是这批模板最主要的失效方式。

*根因 ⑤*

## PR 绑定错误

#### 7.1/001 · CoolProp#2980 · 单字符 find_first_of 字符串字面量

**来源**
- **模板目录**：ct07/7.1/001_CoolProp_CoolProp_pr2980
- **仓库**：**CoolProp/CoolProp** *— 热力学物性计算库，C++*
- **PR**：**#2980**（已合并） *refactor: clang-tidy perf sweep + virtual-in-ctor + float-loops (CoolProp-kig, #2926)*
- **缺陷位置**：**不存在** *— 该 PR 的 18 处 faster-string-find 修改全是 `find` / `rfind`，`find_first_of` 零处*
- **检测场景**：**单字符 find_first_of 字符串字面量** *tags: find_first_of / 单字符*
- **meta 判据**：仅扫描 std::string::find_first_of，实参为长度 1 的字符串常量。**不匹配 find/rfind/find_last_of。**
- **应该绑给谁**：**opencv/opencv #19139** *— Optimize calls to std::string::find() and friends for a single char；`modules/dnn/src/tensorflow/tf_importer.cpp:389` 就是一处 `find_first_of(":")`*

**说人话**
> **这个模板想找什么**
>
> `s.find("x")` 和 `s.find('x')` 看着几乎一样 —— 一个双引号一个单引号 —— 但它们调用的是**两个完全不同的函数**：
>
> - `"x"` 是一个**字符串**（一个 `'x'` 加一个结尾标记 `\0`）。
> 库函数收到它只能按「找一个子串」来处理：先数出子串长度，再跑通用的子串匹配算法。
> - `'x'` 是一个**字符**。库函数走另一个重载，就是从头逐字节比一遍，没有任何额外开销。
>
> 在热点路径上这个差别能到几倍。修法就是把双引号改成单引号， clang-tidy 里叫 `performance-faster-string-find`。
>
> **这个模板的代码本身是对的**（实测能正常报出 `find_first_of("l")`）。 问题在于它被挂到了一个**一处 `find_first_of` 都没有**的 PR 上 —— 也就是说，按「PR 前 = 反例」的协议来验证，它永远验不出结果。

**缺陷**
clang-tidy 的 `performance-faster-string-find`：单字符用 `"x"` 会走「找子串」的重载（要 `strlen` + 通用搜索），`'x'` 走的是快得多的单字符重载。

**但 CoolProp#2980 的 18 处修改里没有一处是 `find_first_of`。**

```text
PR 2980 的全部站点（节选）—— 全是 find / rfind
- mys.find("D")              + mys.find('D')
- lines[i].find("/")         + lines[i].find('/')
- left_of_slash.rfind(")")   + left_of_slash.rfind(')')
- backend_string.find("&")   + backend_string.find('&')

$ grep -c find_first_of CoolProp_pr2980.diff  →  0

真正含 find_first_of 的是 opencv#19139：
- name.find_first_of(":")     + name.find_first_of(':')     tf_importer.cpp:389
```

**模板判据**
`checkMethod`（L201）第 208 行 `if (callee !== 'find_first_of') continue;`，meta 的 usage 也明确写着「不匹配 find/rfind/find_last_of」。7.11 那五个覆盖其余五个方法，刚好把 `find_first_of` 排除在外 —— 分工是对的，只是这个模板被挂到了没有对应站点的 PR 上。

**实测**
```text
7.1/001 · 探针 src2（含 s.find_first_of("l")）→ Found 1 findings   代码本身能跑
7.1/001 · 探针 src （只有引用参数接收者）  → No findings found.
```

所以 7.1 的问题不是「判据不成立」，而是**它永远不会在自己的 PR 上被验证到**。

**另外两处**
- **取错实参**：L212 用 `args[args.length - 1]` 取被搜索串。`find_first_of(":", 3)` 的 `args` 是 `[StringConstant ":", NumberConstant 3]`，取到的是 pos，`oneCharString()` 返回 null → 漏报。7.11 那五个用 `args[0]`，是对的。
- **标签写错**：`operation` 硬编码成 `'single-char-rfind'`，实测输出里 `Operation: single-char-rfind` 和 `Callee: find_first_of` 自相矛盾。
- **接收者判定过窄**（这条 7.1 和 7.11 五个都有）：`isStdString`（L167）只接受 `ClassType`，而 `const std::string&` 参数是 `ReferenceType → StringType`、成员字段读是裸 `StringType`，都会被判否。opencv 那处缺陷 `Pin parsePin(const std::string &name)` 正是引用参数。

### 修法 ⑤

1. **改绑 PR**：7.1 挂到 opencv#19139；CoolProp#2980 交给 7.11（它的 `searchNames` 已经含 find 和 rfind）。
2. **取 args[0]**，与 7.11 对齐。
3. **放宽 `isStdString`** —— 用修法②里那个 `isStringLike`，一处改动同时修掉 7.1 和 7.11 五个模板在引用参数、成员字段上的系统性漏报。
4. **修 operation 标签**，或直接用 `callee` 生成。

顺带：单字符的正反例区分本身是可靠的 —— `"x"` 是 `StringConstant`，`'x'` 是 `CharConstant`， `oneCharString()` 里的 `instanceof StringConstant` 已经能正确排除修复后的写法，这部分不用动。

*Reproduce*

## 怎么自己跑一遍

### 三步

```text
# 1. 探针工程 —— 关键是同时写反例和正例，它们在同一个文件里
mkdir -p /root/ark_probe/src && cat > /root/ark_probe/src/probe.cpp <<'CPP'
  std::string a = u.get_str();        // 反例
  const std::string& b = u.get_str(); // 正例
CPP

# 2. 运行目录 —— lib/clang/19 软链必须有，否则 STL 类型全塌成 int 且不报错
WORK=/root/ark_probe/work
mkdir -p $WORK/lib/clang && ln -sfn /opt/buildtools/llvm-19.1.7/lib/clang/19 $WORK/lib/clang/19
printf '{"targetProjectName":"probe","targetProjectDirectory":"/root/ark_probe/src",
"includeDirs":["/root/ark_probe/src"]}' > $WORK/config.json

# 3. 实例化模板并运行（slots 全填 null）
sed -e 's/<{1}>/null/' -e 's/<{2}>/null/' -e 's/<{3}>/null/' tem.ts \
  > /root/arkanalyzer-cpp/_verify/run.ts
cd $WORK && /root/arkanalyzer-cpp/node_modules/.bin/ts-node --skip-project --transpile-only \
  --compiler-options '{"target":"ES2020","module":"commonjs","moduleResolution":"node",
  "baseUrl":"/root/arkanalyzer-cpp","esModuleInterop":true,"skipLibCheck":true,
  "ignoreDeprecations":"6.0"}' /root/arkanalyzer-cpp/_verify/run.ts
```

**写判据之前，先把同一份 `run.ts` 的 `runGeneratedChecker` 换成一个 dump 器** —— 遍历每个方法的 `cfg.getStmts()`，打印语句类型、`String(stmt)`、左右操作数的构造函数名和 `getTypeString()`、 以及每个 invoke 的 `methodName / declClass / ns / proj / args`。 这次八个案例里有三个（根因①②③）是 dump 一眼就看出来的，而读模板代码读多久都读不出来。

### 改模板时的两个坑

- **新加的 import 和辅助函数要放在整个 import 块之后。**
  模板顶部的 import 块里有几条特别长的（比如 `cpp_frontend/base/Type` 那行导入了二十多个名字），
  如果用脚本按「最后一行以 `import` 开头的位置」来插入，很容易插进一条多行 import 的中间，
  产生的语法错误还挺难看出来。按**第一条空行**或 `const TARGET_FILE_NAME` 定位更稳。
- **改完先过一遍转译再跑。**`ts-node --transpile-only` 不做类型检查，
  少 import 一个名字不会在转译期报错，而是等到运行时才抛 `ReferenceError` ——
  如果那行恰好在 `try` 里，就变成又一个静默失败。

验证环境：WSL Ubuntu `/root/arkanalyzer-cpp`，libclang 19.1.7 + libc++-19， `arkCppAstDumper` 已确认可用（`std::vector<int>` / `basic_string<char>` / `size_t` 均正常出现在 AST JSON 中）。

探针 `probe.cpp` / `probe2.cpp` / `probe3.cpp` 按 10 个 PR 的缺陷与修复形态手写； 25 个模板全部实例化运行（25 × 2 工程 = 50 次，`rc=0`、stderr 为空）。 本文所有「实测」均出自这批运行。**注意这是复现样例而非 PR 真实源码树**， 要把结论升级为「对真实反例零输出」，还需用 `D:\ark_verify` 的回放工具链跑 base/head 源码。
