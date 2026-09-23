# GraphLocator 论文 Tab.2 全量数据

> 数据来源：论文 Table 2（PDF 第 12 页）。已用脚本逐条核对，每行 12 个数值。
> **SL** = 预测集合完全覆盖 GT 的比例；**REC** = 召回率；**PRE** = 精确率；**F1** = 调和平均。
> 加粗 = 本文方法。**SWERank 两列数值相同**——它是无基座模型的 embedding 方法，论文把同一组数印在两个模型下面。

## 一、数据集与 baseline 一览

| 数据集 | 语言 | issue 数 | 仓库数 | 参与评测的 baseline |
| --- | --- | ---: | ---: | --- |
| SWE-bench Lite | Python | 300 | 11 | SWERank-Small / SWERank-Large / Agentless / LocAgent / CoSIL |
| LocBench | Python | 559 | 164 | SWERank-Small / SWERank-Large / Agentless / LocAgent / CoSIL |
| Multi-SWE-bench | Java | 128 | 9 | Agentless / CoSIL（SWERank 与 LocAgent 是 Python 专属，不参与） |

合计 **987** 个 issue。全部实验基于 `gpt-4o-2024-1120` 与 `claude-3-5-sonnet-20241022`，贪心解码（temperature = 0）。

## 二、Baseline 清单（共 5 个）

| Baseline | 论文引用 | 类别 | 规模 / 做法 | 开源地址 |
| --- | --- | --- | --- | --- |
| SWERank-Small | [31] | embedding-based | SWERankEmbed-Small **137M** 检索 + SWERankLLM-Small **7B** 重排，取 top-10 | `SalesforceAIResearch/SweRank` |
| SWERank-Large | [31] | embedding-based | SWERankEmbed-Large **7B** + SWERankLLM-Large **32B**，取 top-10 | 同上 |
| Agentless | [45] | LLM · procedural | 文件 → 类 → 函数逐层 LLM 排序取 top-N；Java 版用 MagentLess | `OpenAutoCoder/Agentless` |
| LocAgent | [6] | LLM · agentic | 解析代码库建异构图 + 稀疏索引，agent 工具检索 | `gersteinlab/LocAgent` |
| CoSIL | [11] | LLM · agentic | 模块图 + 函数调用图，迭代搜索 + 剪枝 | `ZhonghaoJiang/CoSIL` |
| **GraphLocator** | 本文 | LLM · 混合工作流 | RDFS 建图 + agentic 症状定位 + CIG 因果溯因 | `oceaneLIU/GraphLocator` |

另外两个只用作**下游修复框架**（不是定位 baseline）：Agentless [45]、Trae Agent [37]（`bytedance/trae-agent`）。

---

## 三、完整数值

### SWE-bench Lite

| 粒度 | 方法 | GPT-4o SL | GPT-4o REC | GPT-4o PRE | GPT-4o F1 | Claude SL | Claude REC | Claude PRE | Claude F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 文件级 File | SWERank-Small | 80.67 | 80.67 | 27.84 | 38.55 | 80.67 | 80.67 | 27.84 | 38.55 |
| 文件级 File | SWERank-Large | 84.33 | 84.33 | 29.85 | 41.28 | 84.33 | 84.33 | 29.85 | 41.28 |
| 文件级 File | Agentless | 77.00 | 77.00 | 25.67 | 38.50 | 80.00 | 80.00 | 26.67 | 40.00 |
| 文件级 File | LocAgent | 82.67 | 82.67 | 26.50 | 37.95 | 84.33 | 84.33 | 29.79 | 41.15 |
| 文件级 File | CoSIL | 61.67 | 61.67 | 12.49 | 20.77 | 82.33 | 82.33 | 16.91 | 28.03 |
| 文件级 File | **GraphLocator** | 83.67 | 83.67 | 48.90 | 56.76 | 89.33 | 89.33 | 45.81 | 55.17 |
| 模块级 Module | SWERank-Small | 75.11 | 76.00 | 22.48 | 32.96 | 75.11 | 76.00 | 22.48 | 32.96 |
| 模块级 Module | SWERank-Large | 78.67 | 79.78 | 26.27 | 36.72 | 78.67 | 79.78 | 26.27 | 36.72 |
| 模块级 Module | Agentless | 66.67 | 67.33 | 28.70 | 38.08 | 71.56 | 72.52 | 37.15 | 46.28 |
| 模块级 Module | LocAgent | 64.89 | 65.63 | 10.64 | 17.15 | 72.44 | 73.93 | 6.55 | 10.87 |
| 模块级 Module | CoSIL | 60.44 | 61.41 | 29.79 | 37.81 | 74.67 | 75.63 | 34.31 | 44.86 |
| 模块级 Module | **GraphLocator** | 70.67 | 71.78 | 41.01 | 47.83 | 80.44 | 81.78 | 38.63 | 46.82 |
| 函数级 Function | SWERank-Small | 51.26 | 52.44 | 6.06 | 10.73 | 51.26 | 52.44 | 6.06 | 10.73 |
| 函数级 Function | SWERank-Large | 55.23 | 56.50 | 6.57 | 11.61 | 55.23 | 56.50 | 6.57 | 11.61 |
| 函数级 Function | Agentless | 53.43 | 55.72 | 14.44 | 20.70 | 37.91 | 40.01 | 18.75 | 23.27 |
| 函数级 Function | LocAgent | 51.99 | 54.48 | 7.24 | 12.28 | 58.48 | 61.94 | 5.01 | 8.60 |
| 函数级 Function | CoSIL | 46.21 | 48.35 | 11.37 | 18.05 | 59.21 | 62.27 | 15.94 | 24.69 |
| 函数级 Function | **GraphLocator** | 60.65 | 63.18 | 20.82 | 27.29 | 70.76 | 73.23 | 20.51 | 27.73 |

### LocBench

| 粒度 | 方法 | GPT-4o SL | GPT-4o REC | GPT-4o PRE | GPT-4o F1 | Claude SL | Claude REC | Claude PRE | Claude F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 文件级 File | SWERank-Small | 75.85 | 81.17 | 30.65 | 40.51 | 75.85 | 81.17 | 30.65 | 40.51 |
| 文件级 File | SWERank-Large | 78.35 | 83.19 | 33.29 | 43.18 | 78.35 | 83.19 | 33.29 | 43.18 |
| 文件级 File | Agentless | 67.98 | 72.95 | 28.50 | 39.67 | 74.24 | 79.19 | 30.92 | 43.03 |
| 文件级 File | LocAgent | 74.06 | 78.86 | 28.21 | 38.54 | 83.36 | 88.19 | 33.00 | 44.40 |
| 文件级 File | CoSIL | 56.71 | 60.75 | 15.83 | 23.88 | 67.62 | 71.33 | 18.18 | 27.87 |
| 文件级 File | **GraphLocator** | 75.49 | 79.06 | 47.34 | 53.67 | 84.97 | 88.42 | 48.13 | 55.73 |
| 模块级 Module | SWERank-Small | 68.17 | 73.61 | 26.50 | 35.29 | 68.17 | 73.61 | 26.50 | 35.29 |
| 模块级 Module | SWERank-Large | 70.43 | 75.65 | 26.31 | 35.79 | 70.43 | 75.65 | 26.31 | 35.79 |
| 模块级 Module | Agentless | 59.65 | 65.10 | 33.87 | 40.82 | 65.41 | 70.40 | 40.65 | 47.47 |
| 模块级 Module | LocAgent | 59.15 | 65.02 | 11.14 | 17.38 | 63.91 | 70.38 | 7.90 | 12.61 |
| 模块级 Module | CoSIL | 47.87 | 52.89 | 35.11 | 38.84 | 59.90 | 64.64 | 38.17 | 44.42 |
| 模块级 Module | **GraphLocator** | 60.40 | 65.38 | 42.49 | 46.41 | 74.44 | 80.27 | 43.68 | 49.98 |
| 函数级 Function | SWERank-Small | 37.52 | 43.47 | 7.63 | 12.03 | 37.52 | 43.47 | 7.63 | 12.03 |
| 函数级 Function | SWERank-Large | 38.42 | 44.98 | 7.88 | 12.45 | 38.42 | 44.98 | 7.88 | 12.45 |
| 函数级 Function | Agentless | 44.88 | 53.90 | 20.06 | 25.07 | 32.50 | 40.19 | 22.94 | 25.73 |
| 函数级 Function | LocAgent | 43.99 | 53.96 | 9.82 | 14.53 | 50.45 | 61.19 | 6.80 | 10.50 |
| 函数级 Function | CoSIL | 39.50 | 46.06 | 15.68 | 21.29 | 45.60 | 53.94 | 20.13 | 26.31 |
| 函数级 Function | **GraphLocator** | 46.32 | 54.06 | 25.92 | 29.36 | 60.32 | 69.39 | 28.86 | 33.35 |

### Multi-SWE-bench (Java)

| 粒度 | 方法 | GPT-4o SL | GPT-4o REC | GPT-4o PRE | GPT-4o F1 | Claude SL | Claude REC | Claude PRE | Claude F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 文件级 File | Agentless | 57.26 | 66.89 | 29.56 | 39.01 | 58.87 | 69.18 | 34.64 | 43.63 |
| 文件级 File | CoSIL | 50.00 | 57.68 | 18.36 | 25.94 | 58.87 | 65.70 | 20.40 | 29.25 |
| 文件级 File | **GraphLocator** | 64.52 | 71.03 | 48.20 | 51.73 | 70.16 | 76.03 | 43.26 | 48.50 |
| 模块级 Module | Agentless | 47.58 | 59.61 | 28.86 | 36.18 | 49.19 | 62.00 | 32.60 | 39.96 |
| 模块级 Module | CoSIL | 43.55 | 52.12 | 33.95 | 37.40 | 45.97 | 55.62 | 32.90 | 37.43 |
| 模块级 Module | **GraphLocator** | 54.03 | 64.69 | 46.40 | 47.19 | 58.87 | 70.44 | 42.10 | 46.32 |
| 函数级 Function | Agentless | 34.82 | 48.71 | 16.10 | 21.09 | 25.00 | 33.11 | 19.72 | 21.06 |
| 函数级 Function | CoSIL | 36.61 | 44.02 | 15.68 | 20.99 | 31.25 | 42.05 | 17.40 | 21.69 |
| 函数级 Function | **GraphLocator** | 39.29 | 51.51 | 21.30 | 24.65 | 46.43 | 60.13 | 24.56 | 26.64 |

---

## 四、对照 §1 那句「过半定位不到」

论文引言原文：

> ...even **state-of-the-art large language models (LLMs) and frameworks** [39, 45, 47] **fail to localize the file to be changed over half of the issues** in recent benchmarks [50].

- **`recent benchmarks` 用的是复数，但只引了 [50] 一个。**
  [50] = **Multi-SWE-bench: A Multilingual Benchmark for Issue Resolving**（arXiv:2504.02605），
  是**多语言**基准（Java / TypeScript / JavaScript / Go / Rust / C / C++ / PHP 等）。
  论文 §5.1 里一直写作「Multi-SWE-bench **Java**」，说明本文只用了它的 **Java 子集**（128 issue / 9 repo）。
- **第三条的表里，没有任何一个方法的文件级 SL 低于 50%**：
  - SWE-bench Lite 文件级 SL：**61.67%–84.33%**（基线），GraphLocator 最高 89.33%（Claude-3.5）
  - LocBench 文件级 SL：基线 56.71%–83.36%，GraphLocator 84.97%（Claude-3.5）
  - Multi-SWE-bench Java 文件级 SL：基线 **50.00%–58.87%**，GraphLocator 70.16%（Claude-3.5）
- **所以那个「过半」数字，本文的实验根本没法对照验证**，因为：
  1. 它引的框架是 [39] OpenHands、[45] Agentless、[47] SWE-Agent，
     而本文自己选的 5 个基线是 SWERank-Small / SWERank-Large / Agentless / LocAgent / CoSIL ——**只有 Agentless 重叠**；
  2. 它指的是 [50] 的**全语言版本**，本文只测了其中的 Java 子集。
  **方法集合不同 + 基准范围不同，两者不是同一个实验。**
- **准确读法**：这句话应理解为「在 Multi-SWE-bench 全语言版本上，用 OpenHands / Agentless / SWE-Agent 测评时，
  文件级定位成功率不足 50%」。具体数字要去 [50] 原文查。
- 另外注意：**SWE-bench Lite 只包含单文件 issue**，所以那一栏 SL 与 REC 数值相同。
