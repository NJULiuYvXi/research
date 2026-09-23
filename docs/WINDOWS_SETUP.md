> ⚠️ **路径说明（2026-09-23 仓库重组后）**
> 本文件记录的是重组**之前**的操作过程，文中旧路径请按下表对照：
>
> | 文中旧路径 | 现在的位置 |
> | --- | --- |
> | `code/` | `src/` |
> | `env_run.bat` / `keys.bat.example` | `tools/` 下 |
> | `linux/` | `tools/linux/` |
> | `ts_build/` | `tools/ts_build/` |
> | `papers_compared/` | `sources/papers/compared/` |
> | 顶层的精读/分析 `*.html`、`*.md` | `docs/GraphLocator/` 下 |
> | 顶层 `fetch_refs.py` 等脚本 | `tools/` 下 |

# GraphLocator 在 Windows 上跑起来 —— 环境配置说明

> 本文档记录本机（Windows / 无管理员权限）的环境配置结果与踩坑过程。
> 目标是让原版**只支持 Linux / macOS** 的 GraphLocator 代码在本机能真正跑起来。

> [!NOTE]
> **WSL / Ubuntu 路线见 [`README.md`](README.md) 与 [`linux/SETUP.md`](linux/SETUP.md)。**
> 那才是官方支持的路线（零代码改动、48 种语言全支持）。本文档是"不依赖 WSL 的 Windows 原生方案"。
> 两套环境互不冲突，可以共存。

---

## 一、结论速览

| 项目 | 结果 |
| --- | --- |
| Python 解释器 | 3.13.12（WorkBuddy 托管版） |
| 虚拟环境 | `C:\Users\a\.workbuddy\binaries\python\envs\graphlocator` |
| 依赖安装 | `requirements.txt` 里 **100 个包全部装好** |
| `tree_sitter` | 0.20.4 —— 官方没有 cp313 轮子，**本机用 MSVC 14.29 从源码编译安装成功** |
| tree-sitter 语言库 | 官方只发 Linux `.so` / macOS `.dylib`，**本机自建 `languages-win-x86_64.dll`** |
| 自检结果 | **9 / 9 全部通过**（含 RDFS 建图端到端测试） |
| 还缺什么 | 只有 **API Key**（真正调 LLM 时才需要） |

---

## 二、原版为什么在 Windows 上跑不起来

两个硬伤，都在 `tree-sitter` 这一环：

### 硬伤 1：语言库没有 Windows 版本

`rdfs/dependency_graph/lib/` 里只有三份文件：

```
languages-linux-x86_64.so      63 MB
languages-darwin-x86_64.dylib  64 MB
languages-darwin-arm64.dylib   67 MB     ← 没有 languages-win-x86_64.dll
```

而 `load_lib.py` 的原始逻辑是：

```python
def get_builtin_lib_path(parent_dir: Path = TS_LIB_PATH) -> Path:
    if sys.platform.startswith("linux"):
        lib_path = parent_dir / "languages-linux-x86_64.so"
    elif sys.platform == "darwin":
        ...
    else:
        raise RuntimeError("Unsupported platform: " + sys.platform)   # ← Windows 死在这里
    return lib_path
```

Windows 会直接掉进 `else`，抛 `RuntimeError: Unsupported platform: win32`。
**连 `import rdfs` 都过不去。**

### 硬伤 2：`tree_sitter==0.20.4` 没有 Python 3.13 的轮子

这个版本是 2023 年的，PyPI 上只到 cp311 的预编译包。
Python 3.13 只能拿 sdist 源码包自己编 —— 而在 Windows 上编译 C 扩展需要 MSVC 就位。

---

## 三、我们怎么解决的

### 3.1 自建 Windows 语言库（`ts_build/build_ts_dll.bat`）

仓库自带的语言库是用 [`py-tree-sitter-languages`](https://github.com/grantjenks/py-tree-sitter-languages)
批量构建的（见 `lib/repos.txt`，48 种语言）。
但 GraphLocator 的两个数据集只需要 **Python + Java**，所以只编这两种就够，DLL 只有 **1 MB**（对比 63 MB 的全量包）。

关键实现点：

1. **按 `repos.txt` 里锁定的 commit 拉源码**，保证 ABI 一致：
   - `tree-sitter-python` @ `0dee05ef958ba2eae88d1e65f24b33cad70d4367`
   - `tree-sitter-java`   @ `953abfc8bb3eb2f578e1f461edba4a9885f974b8`
   - 两者 `LANGUAGE_VERSION` 都是 **14**，正好落在 `tree_sitter 0.20.4` 运行时的支持范围（13–14）内。
2. **三个源文件分别编译成 .obj 再链接**。不能一条 `cl` 命令编三个文件：
   `tree-sitter-python/src/parser.c` 和 `tree-sitter-java/src/parser.c` 同名，
   都会产出 `parser.obj`，后者覆盖前者 → 链接报 `LNK2001: 无法解析的外部符号 tree_sitter_java`。
3. **用 `.def` 文件导出符号**。MSVC 默认不导出普通 C 函数，
   没有 `exports.def` 就找不到 `tree_sitter_python` / `tree_sitter_java`。

产物：`rdfs/dependency_graph/lib/languages-win-x86_64.dll`

```
EXPORTS
    tree_sitter_python
    tree_sitter_java
```

### 3.2 打补丁 `load_lib.py` 支持 win32

原版代码**用块注释完整保留**在文件里（没删），补丁用 `[LOCAL PATCH]` 标出：

```python
    # 原版没有 win32 分支，Windows 会直接落到最下面的 else，
    # 抛出 RuntimeError("Unsupported platform: win32") —— 也就是原版在 Windows 上
    # 连 import 都过不去。原始代码保留在下面作对照（块注释，未删除）：
    #
    #     else:
    #         raise RuntimeError("Unsupported platform: " + sys.platform)
    #
    elif sys.platform == "win32":
        if platform.machine().lower() in ("amd64", "x86_64"):
            lib_path = parent_dir / "languages-win-x86_64.dll"
        ...
```

### 3.3 源码编译安装 `tree_sitter==0.20.4`

`ts_build/install_tree_sitter.bat` 做三件事：

1. `call vcvars64.bat -vcvars_ver=14.29` —— 把 MSVC 编译器放进环境
2. `set DISTUTILS_USE_SDK=1` + `set MSSdk=1` —— 告诉 setuptools 复用已初始化的 SDK，别自己再去找
3. `pip install --no-build-isolation tree_sitter==0.20.4` —— 关掉构建隔离，让上面的环境生效

产出：`tree_sitter-0.20.4-cp313-cp313-win_amd64.whl`（本机现编现装，108 KB）

---

## 四、怎么用

### 4.1 配 API Key

复制 `keys.bat.example` 为 `keys.bat`，填上真实 key：

```bat
set "OPENAI_API_KEY=sk-..."
set "ANTHROPIC_API_KEY=sk-ant-..."
```

> 说明：原代码没有用 `dotenv`，只读进程环境变量（litellm 自动识别 `OPENAI_API_KEY` / `ANTHROPIC_API_KEY`）。
> `env_run.bat` 会自动 `call` 同目录下的 `keys.bat`，所以 key 只存在这个文件里，不会被写进代码。

### 4.2 跑命令

**在 `GraphLocator\` 目录下**（不是 `code\`）：

```bat
:: 自检
env_run.bat verify_env.py

:: 跑 SWE-bench Lite
env_run.bat code\graphlocator.py --dataset_name swe_bench_lite ^
    --dataset_language python --model_name gpt-4o-2024-11-20 ^
    --results_dir .\results\swe_bench_lite\gpt4o ^
    --repo_playground D:\repo_playground
```

`env_run.bat` 做的事情很简单：

```bat
set "PYTHONPATH=%ROOT%code;%PYTHONPATH%"     ← 让 import rdfs / search_agent 能解析
cd /d "%ROOT%code"                            ← 代码里用的是相对路径 ./datasets/...
"%PY%" %*                                     ← 用 venv 的 python 执行
```

也可以直接在 IDE 里指定解释器为
`C:\Users\a\.workbuddy\binaries\python\envs\graphlocator\Scripts\python.exe`，
并把**工作目录**设为 `GraphLocator\code`，同时把 `GraphLocator\code` 加进 `PYTHONPATH`。

### 4.3 直接跑的命令行形式（不走 .bat）

```bash
cd GraphLocator/code
export PYTHONPATH="C:/Users/a/WorkBuddy/2026-09-15-15-04-12/GraphLocator/code"
"C:/Users/a/.workbuddy/binaries/python/envs/graphlocator/Scripts/python.exe" graphlocator.py --help
```

---

## 五、`--repo_playground` 是干什么的（很重要的一个坑）

`graphlocator.py` 每处理一个 issue 就会：

1. `git clone` 对应的 GitHub 仓库到 `--repo_playground/<repo_name>`
2. `git checkout <base_commit>`

也就是说：**它会持续往这个目录里下载几十上百个开源仓库**，跑完整套数据集后体积轻松到几十 GB。
请**务必指向一个空间充足的绝对路径**（本机 C 盘还有 770 GB 空闲，`D:\repo_playground` 之类的也可以）。

另外目录名**不要带空格**，因为代码是直接拼字符串传给 `subprocess` 的。

---

## 六、自检脚本逐项含义

```
[PASS] python 版本 / 平台                      Python 3.13.12 on win32 AMD64
[PASS] 导入 tree_sitter (py-tree-sitter)       包本身可用
[PASS] 定位 tree-sitter 语言库                 load_lib 的 Windows 补丁生效，能拿到 dll
[PASS] 用 Language(path, name) 加载语法        python / java 两个符号都能加载
[PASS] 真实解析一段 Python 代码                Parser + Query 能正确捕获类和函数
[PASS] 构建 RDFS 端到端                        构造出 6 nodes / 5 edges 的依赖图
[PASS] 导入 litellm                            LLM 调用层可用
[PASS] API Key 环境变量                        未设置时只影响调模型，不影响建图
```

第 6 项是**最关键的一项**：它真的调用了 `construct_dependency_graph()`，
走完了 `tree-sitter 加载 → AST 解析 → 实体抽取 → 边构建` 的完整链路。
这一项过了，说明 Windows 移植是真正成功的，不只是 import 没报错。

---

## 七、已知限制

1. **只有 Python + Java 两种语法**。
   `Language` 枚举里还有 `c_sharp / kotlin / javascript / typescript / php / ruby / c / cpp / go / swift / rust / lua / bash / r`，
   这些语言的符号在这个 1 MB 的小 DLL 里**不存在**。
   如果之后要跑这些语言的仓库，需要往 `ts_build/build_ts_dll.bat` 里加对应 grammar 的 `parser.c`（和 `scanner.c`），
   并在 `exports.def` 里追加 `tree_sitter_<name>`。
   论文的实验范围只有 Python 和 Java，所以不影响复现。

2. **`torch` 装的是 CPU 版**（`torch 2.7.1+cpu`，216 MB，已装好）。
   `eval_metric.py` 只用到 `from torch import Tensor` 做返回类型标注，完全不涉及张量运算，
   CPU 版足够（PyPI 上默认那个 2.5 GB 的 CUDA 版纯属浪费）。
   安装命令用的是官方 CPU 源：`pip install torch==2.7.1 --index-url https://download.pytorch.org/whl/cpu`。

3. **`--dataset_language` 的 README 笔误**：官方 README 里跑 Multi-SWE-bench Java 的命令写的是
   `--dataset_language python`，应改成 `java`。

4. **没有验证过完整跑一个 issue**（需要 API Key，会产生真实费用）。
   环境层面已经全部就绪，`graphlocator.py --help` 能正常执行说明整条 import 链路是通的。

---

## 八、目录说明（本次新增的文件）

```
GraphLocator\
├─ code\                            ← 官方仓库克隆（含 1 处补丁 + 1 个新增 dll）
│   └─ rdfs\dependency_graph\
│       ├─ lib\languages-win-x86_64.dll           ★ 新增：自建语言库
│       └─ ...\tree_sitter_generator\load_lib.py  ★ 修改：加 win32 分支
├─ ts_build\                        ← 语言库构建工程
│   ├─ tree-sitter-python\          ← 源码 @ 官方锁定 commit
│   ├─ tree-sitter-java\            ← 源码 @ 官方锁定 commit
│   ├─ obj\                         ← 中间产物（可删）
│   ├─ exports.def                  ← 导出符号表
│   ├─ build_ts_dll.bat             ← 一键重建 dll
│   └─ install_tree_sitter.bat      ← 一键重装 tree_sitter
├─ env_run.bat                      ← 统一入口（推荐用它跑一切）
├─ keys.bat.example                 ← API Key 模板（复制成 keys.bat）
├─ requirements-noheavy.txt         ← 去掉 torch/tree_sitter 的依赖清单
└─ code\verify_env.py               ← 环境自检（放在 code\ 下，因为 env_run.bat 会 chdir 到 code\）
```

如果要**彻底重来**，按这个顺序：

```bat
cd GraphLocator\ts_build
build_ts_dll.bat                    :: 重建 dll
install_tree_sitter.bat             :: 重装 tree_sitter
copy languages-win-x86_64.dll ..\code\rdfs\dependency_graph\lib\
cd ..
env_run.bat verify_env.py           :: 自检
```

### 怎么确认"我到底改了什么"

`git -C code status --short` 现在只会显示三行，非常干净：

```
 M rdfs/dependency_graph/graph_generator/tree_sitter_generator/load_lib.py   ← 唯一的代码改动
?? rdfs/dependency_graph/lib/languages-win-x86_64.dll                        ← 新增的语言库
?? verify_env.py                                                             ← 新增的自检脚本
```

> 小提示：这个仓库**把 `__pycache__/*.pyc` 也提交进版本库了**（作者的操作，不太规范），
> 所以一跑代码 `git status` 就会出现几十行 ".pyc 被修改" 的噪音。
> 我在 `code/.git/info/exclude` 里加了本地忽略规则（`__pycache__/`、`*.pyc`、`repo_skeleton/`、`results/`），
> **只影响本机的 git 显示，不会修改仓库内容，也不会被提交**。
> 如果哪天要往上提 PR，记得把这个 exclude 里 "不想带上" 的东西自己核对一遍。

---

## 九、踩过的坑（给未来的自己）

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| `RuntimeError: Unsupported platform: win32` | 原版没有 win32 分支 | 打补丁 + 自建 dll |
| `LNK4042: 对象被多次指定` + `LNK2001: 无法解析的外部符号 tree_sitter_java` | 两个 `parser.c` 同名，都生成 `parser.obj` 互相覆盖 | 分三次 `cl /c /Fo:obj\xx.obj` 再 `link` |
| `error LNK2001` 找不到 `tree_sitter_python` | MSVC 默认不导出 C 函数 | 加 `exports.def` |
| cmd 报 `此时不应有 \Microsoft。` | `.bat` 里 `if (...)` 括号块内的 `echo %VAR%`，而 `%VAR%` 含 `(x86)`，`)` 提前闭合了括号 | **不要在括号块里 echo 含 `)` 的变量**，改用 `goto :label` |
| `cmd //c xx.bat` 只是打开了一个交互式 cmd | Git Bash 的 MSYS 路径转换吃掉了 `/c` | 用 `subprocess.run([r'C:\Windows\System32\cmd.exe','/c','xx.bat'])` |
| MSVC 输出乱码 | 控制台代码页是 GBK | 在 bat 里加 `set "VSLANG=1033"` 强制英文报错 |
| `No matching distribution found for tree_sitter==0.20.4` | 该版本没有 cp313 轮子 | 装 sdist 自己编（`--no-build-isolation` + vcvars） |
