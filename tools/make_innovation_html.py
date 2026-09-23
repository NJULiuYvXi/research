# -*- coding: utf-8 -*-
"""
把 GraphLocator_创新点与可借鉴思路.md 的内容生成为单文件 HTML
（复用 GraphLocator_论文精读.html 的样式，视觉风格保持一致）
"""
import io
import os
import re

_HERE = os.path.dirname(os.path.abspath(__file__))
# 脚本位于 tools/ 下：向上找含 sources/ 的仓库根
BASE = _HERE
while BASE != os.path.dirname(BASE) and not os.path.isdir(os.path.join(BASE, "sources")):
    BASE = os.path.dirname(BASE)
SRC = os.path.join(BASE, "docs", "GraphLocator", "GraphLocator_论文精读.html")
OUT = os.path.join(BASE, "docs", "GraphLocator", "GraphLocator_创新点与可借鉴思路.html")

style = re.search(r"<style>.*?</style>", io.open(SRC, encoding="utf-8").read(), re.S).group(0)

TOC = [
    ("s1", "1 · 一句话讲清它的创新"),
    ("s2", "2 · 七条真实差异"),
    ("s3", "3 · 可借鉴清单"),
    ("s4", "4 · 反向借鉴：前作有它没有的"),
    ("s5", "5 · 三个后续方向"),
    ("s6", "6 · 结论的依据"),
]

toc_html = "\n".join('    <a href="#%s">%s</a>' % (a, b) for a, b in TOC)

BODY = r"""
<header class="hero">
  <div class="wrap">
    <div class="tagrow">
      <span class="tag b">对标 44 篇引用原文</span>
      <span class="tag p">逐条比对</span>
      <span class="tag o">含反向借鉴</span>
      <a class="tag" href="GraphLocator_论文精读.html" style="text-decoration:none">← 配套：16 节论文精读页</a>
      <span class="tag">arXiv:2512.22469</span>
    </div>
    <h1>GraphLocator 的创新点与可借鉴思路
      <span class="sub">把「找相似」换成「找因果」—— 七条差异、两张借鉴清单，以及那些<b>它反而没有</b>的好东西</span>
    </h1>
    <div class="meta">
      <b>输入</b>：论文全文（<code>paper_raw.txt</code>）＋ 已下载的 44 篇引用文献（<code>papers/</code>）<br>
      <b>写法</b>：把「论文自己声称的创新」和「跟具体前作逐条对比后我判断的真正差异」<b>分开写</b>，
      并补一份<b>反向借鉴清单</b>
    </div>
    <div class="hero-note">
      <b>一句话结论：</b>用图表示仓库、用优先级队列调度、用 LLM 做推理 —— <b>这些没有一样是它首创的</b>。
      真正新的是<b>改变任务的形状</b>：把「一次性排序」变成「在图上逐步分解」，
      并把「一个 Issue 要改好几处」显式建模成一张因果图。
    </div>
    <div class="kpi">
      <div class="k"><div class="n">7 条</div><div class="l">逐维度的真实差异<br>（论文自己没这么拆）</div></div>
      <div class="k"><div class="n p">7 条</div><div class="l">反向借鉴<br>前作有、它没有</div></div>
      <div class="k"><div class="n g">3 个</div><div class="l">我认为最值钱的<br>后续方向</div></div>
    </div>
  </div>
</header>

<div class="shell">
  <nav class="toc">
__TOC__
  </nav>

  <main>

<!-- ============ 1 ============ -->
<section id="s1">
  <h2><span class="num">1</span>一句话讲清它的创新</h2>
  <p class="lead">前作全在回答「仓库里哪段代码<b>和这个 Issue 像</b>」；它换成了「哪段代码<b>导致</b>了这个 Issue」。</p>

  <figure>
    <svg viewBox="0 0 1080 400" role="img" aria-label="找相似与找因果两种路线的对比">
      <defs>
        <marker id="a1" markerWidth="9" markerHeight="9" refX="7" refY="3" orient="auto">
          <path d="M0,0 L7,3 L0,6 z" fill="#8b95a8"/>
        </marker>
        <marker id="a2" markerWidth="9" markerHeight="9" refX="7" refY="3" orient="auto">
          <path d="M0,0 L7,3 L0,6 z" fill="#2f6df6"/>
        </marker>
        <marker id="a3" markerWidth="9" markerHeight="9" refX="7" refY="3" orient="auto">
          <path d="M0,0 L7,3 L0,6 z" fill="#7350e8"/>
        </marker>
      </defs>

      <rect x="8" y="8" width="518" height="384" rx="14" fill="#fbfcfe" stroke="#e2e6ee"/>
      <text x="32" y="44" font-size="15.5" font-weight="700" fill="#131722">(a) 前作：找相似</text>
      <text x="32" y="66" font-size="12.5" fill="#5d6675">embedding 检索 / 相关性排序 / agentic 图上逛</text>

      <rect x="32" y="90" width="196" height="48" rx="9" fill="#fff" stroke="#e2e6ee"/>
      <text x="130" y="120" font-size="13.5" fill="#131722" text-anchor="middle">Issue 描述</text>

      <path d="M232 114 L266 114" stroke="#8b95a8" stroke-width="1.5" marker-end="url(#a1)" fill="none"/>

      <rect x="272" y="90" width="222" height="48" rx="9" fill="#fff" stroke="#e2e6ee"/>
      <text x="383" y="112" font-size="13.5" fill="#131722" text-anchor="middle">相似度 / 相关性打分</text>
      <text x="383" y="129" font-size="11.5" fill="#98a0b0" text-anchor="middle">cosine · Levenshtein · relevance score</text>

      <path d="M383 142 L383 168" stroke="#8b95a8" stroke-width="1.5" marker-end="url(#a1)" fill="none"/>

      <rect x="32" y="172" width="462" height="92" rx="9" fill="#eef0f5" stroke="#e2e6ee"/>
      <text x="52" y="198" font-size="12.5" font-weight="700" fill="#5d6675">一次性输出 top-k</text>
      <text x="52" y="222" font-size="13" fill="#131722" font-family="monospace">{ 文件A, 类B, 函数C, 函数D }</text>
      <text x="52" y="246" font-size="12.5" fill="#98a0b0">没有「谁导致谁」的信息，也没有「为什么是它」</text>

      <text x="32" y="298" font-size="13" fill="#9c2020" font-weight="700">症状→病因错配</text>
      <text x="32" y="318" font-size="12.5" fill="#5d6675">描述里只有现象，真凶在几跳之外 → 靠多跳检索碰运气</text>
      <text x="32" y="346" font-size="13" fill="#9c2020" font-weight="700">一对多错配</text>
      <text x="32" y="366" font-size="12.5" fill="#5d6675">要改好几处且互相依赖 → 没有显式建模</text>

      <rect x="554" y="8" width="518" height="384" rx="14" fill="#fbfcfe" stroke="#e2e6ee"/>
      <text x="578" y="44" font-size="15.5" font-weight="700" fill="#131722">(b) GraphLocator：找因果</text>
      <text x="578" y="66" font-size="12.5" fill="#5d6675">在 RDFS 上定位症状，再沿着 ψ 逐跳展开因果链</text>

      <rect x="578" y="90" width="150" height="46" rx="9" fill="#fff" stroke="#e2e6ee"/>
      <text x="653" y="118" font-size="13" fill="#131722" text-anchor="middle">Issue 描述</text>
      <path d="M732 113 L758 113" stroke="#2f6df6" stroke-width="1.5" marker-end="url(#a2)" fill="none"/>
      <text x="745" y="103" font-size="10.5" fill="#2f6df6" text-anchor="middle">症状</text>

      <rect x="764" y="90" width="160" height="46" rx="9" fill="#eaf0ff" stroke="#cddcff"/>
      <text x="844" y="112" font-size="13" fill="#1f4fd0" text-anchor="middle">① 症状顶点</text>
      <text x="844" y="128" font-size="11" fill="#5d6675" text-anchor="middle">Phase I 定位到</text>

      <path d="M844 140 L844 164" stroke="#7350e8" stroke-width="1.5" marker-end="url(#a3)" fill="none"/>

      <rect x="764" y="168" width="160" height="52" rx="9" fill="#f0ecff" stroke="#ddd3ff"/>
      <text x="844" y="190" font-size="13" fill="#5a37d6" text-anchor="middle">② 子问题 A</text>
      <text x="844" y="208" font-size="11" fill="#5d6675" text-anchor="middle" font-family="monospace">φ: _cstack</text>

      <path d="M928 194 L958 194" stroke="#7350e8" stroke-width="1.5" marker-end="url(#a3)" fill="none"/>
      <text x="943" y="184" font-size="10.5" fill="#7350e8" text-anchor="middle">ψ=.9</text>

      <rect x="962" y="168" width="102" height="52" rx="9" fill="#f0ecff" stroke="#ddd3ff"/>
      <text x="1013" y="190" font-size="12.5" fill="#5a37d6" text-anchor="middle">③ 根因</text>
      <text x="1013" y="207" font-size="9.5" fill="#5d6675" text-anchor="middle" font-family="monospace">CompoundModel</text>

      <path d="M844 224 L844 248" stroke="#7350e8" stroke-width="1.5" marker-end="url(#a3)" fill="none" stroke-dasharray="4 3"/>
      <rect x="764" y="252" width="160" height="52" rx="9" fill="#f0ecff" stroke="#ddd3ff"/>
      <text x="844" y="274" font-size="13" fill="#5a37d6" text-anchor="middle">④ 另一个子问题</text>
      <text x="844" y="292" font-size="11" fill="#5d6675" text-anchor="middle" font-family="monospace">φ: separability_matrix</text>

      <rect x="578" y="322" width="482" height="54" rx="9" fill="#e6f7ef" stroke="#bfe9d5"/>
      <text x="596" y="344" font-size="13" fill="#0a6b43" font-weight="700">关键：节点不是代码，是「子问题」</text>
      <text x="596" y="364" font-size="12.5" fill="#0a6b43">每个子问题各自接地 φ 到自己的代码 → 一对多自然被覆盖</text>
    </svg>
    <figcaption>两条路线的根本差别：<b>左边是「一个排序问题」，右边是「一个分解问题」</b>。
    右图里的圆点是子问题，方括号里是它接地的代码 —— 图长完了，答案就是所有 φ 的并集。</figcaption>
  </figure>

  <p>论文把「语义鸿沟」具体化成<b>两种错配</b>，这是全文骨架，也是它区别于所有前作的<b>问题定义方式</b>：</p>

  <div class="tw">
    <table>
      <thead><tr><th>错配</th><th>含义</th><th>前作怎么处理</th><th>GraphLocator 怎么处理</th></tr></thead>
      <tbody>
        <tr>
          <td><b>症状→病因</b></td>
          <td style="white-space:normal">Issue 描述的是<b>现象</b>，不是<b>原因</b></td>
          <td style="white-space:normal">无显式处理；靠多跳检索「碰运气」</td>
          <td style="white-space:normal">CIG 上的多跳因果链：症状 → 中间解释 → 根因</td>
        </tr>
        <tr>
          <td><b>一对多</b></td>
          <td style="white-space:normal">一个 Issue 对应<b>多个互相依赖</b>的待改点</td>
          <td style="white-space:normal">基本没有显式建模</td>
          <td style="white-space:normal">拆成「子问题」节点，各自接地，visited 集合自然覆盖</td>
        </tr>
      </tbody>
    </table>
  </div>
</section>

<!-- ============ 2 ============ -->
<section id="s2">
  <h2><span class="num">2</span>七条真实差异</h2>
  <p class="lead">先给一张「原创性光谱」，把七条按<b>我的判断</b>摆在从「前作已有」到「真正原创」的轴上。</p>

  <figure>
    <svg viewBox="0 0 1080 340" role="img" aria-label="七个维度的原创性光谱">
      <defs>
        <linearGradient id="axis" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0%" stop-color="#c9cfdb"/>
          <stop offset="100%" stop-color="#2f6df6"/>
        </linearGradient>
      </defs>
      <rect x="8" y="8" width="1064" height="324" rx="14" fill="#fbfcfe" stroke="#e2e6ee"/>

      <text x="40" y="46" font-size="15" font-weight="700" fill="#131722">七个维度的原创性定位</text>
      <text x="40" y="68" font-size="12.5" fill="#5d6675">横轴 = 我的主观判断：左边是「前作已有」，右边是「真正原创」</text>

      <rect x="70" y="196" width="950" height="8" rx="4" fill="url(#axis)"/>
      <text x="70" y="230" font-size="12.5" fill="#98a0b0">前作已有</text>
      <text x="1020" y="230" font-size="12.5" fill="#2f6df6" text-anchor="end" font-weight="700">真正原创</text>

      <!-- 点 1：优先队列 0.13 -->
      <circle cx="193" cy="200" r="7" fill="#d93535"/>
      <path d="M193 193 L193 150" stroke="#d93535" stroke-width="1" stroke-dasharray="3 3"/>
      <text x="193" y="142" font-size="13" fill="#9c2020" text-anchor="middle" font-weight="700">③ 优先队列调度</text>
      <text x="193" y="126" font-size="11.5" fill="#5d6675" text-anchor="middle">OrcaLoca 已有 priority scheduling</text>

      <!-- 点 2：决策/执行分离 0.28 -->
      <circle cx="336" cy="200" r="7" fill="#e2600c"/>
      <path d="M336 207 L336 262" stroke="#e2600c" stroke-width="1" stroke-dasharray="3 3"/>
      <text x="336" y="280" font-size="13" fill="#a34407" text-anchor="middle" font-weight="700">⑦ 决策/执行分离</text>
      <text x="336" y="296" font-size="11.5" fill="#5d6675" text-anchor="middle">agent 设计里的常规做法</text>

      <!-- 点 3：分层约束 0.47 -->
      <circle cx="517" cy="200" r="7" fill="#e2600c"/>
      <path d="M517 193 L517 150" stroke="#e2600c" stroke-width="1" stroke-dasharray="3 3"/>
      <text x="517" y="142" font-size="13" fill="#a34407" text-anchor="middle" font-weight="700">① 边类型严格分层</text>
      <text x="517" y="126" font-size="11.5" fill="#5d6675" text-anchor="middle">图表示不新，分层约束新</text>

      <!-- 点 4：动态因果图 0.66 -->
      <circle cx="697" cy="200" r="7" fill="#7350e8"/>
      <path d="M697 207 L697 262" stroke="#7350e8" stroke-width="1" stroke-dasharray="3 3"/>
      <text x="697" y="280" font-size="13" fill="#5a37d6" text-anchor="middle" font-weight="700">② 动态生成因果图</text>
      <text x="697" y="296" font-size="11.5" fill="#5d6675" text-anchor="middle">[19] 做过静态因果过滤，动态长图是新的</text>

      <!-- 点 5：任务形状 0.84 -->
      <circle cx="872" cy="200" r="7" fill="#0c9a5f"/>
      <path d="M872 193 L872 150" stroke="#0c9a5f" stroke-width="1" stroke-dasharray="3 3"/>
      <text x="872" y="142" font-size="13" fill="#0a6b43" text-anchor="middle" font-weight="700">④ 改变任务的形状</text>
      <text x="872" y="126" font-size="11.5" fill="#5d6675" text-anchor="middle">从「排序」变成「分解」</text>

      <!-- 点 6-7：方法学 0.95 -->
      <circle cx="962" cy="200" r="7" fill="#0c9a5f"/>
      <circle cx="1004" cy="200" r="7" fill="#0c9a5f"/>
      <path d="M962 207 L962 262" stroke="#0c9a5f" stroke-width="1" stroke-dasharray="3 3"/>
      <path d="M1004 207 L1004 262" stroke="#0c9a5f" stroke-width="1" stroke-dasharray="3 3"/>
      <text x="983" y="280" font-size="13" fill="#0a6b43" text-anchor="middle" font-weight="700">⑤⑥ 评测方法学</text>
      <text x="983" y="296" font-size="11.5" fill="#5d6675" text-anchor="middle">难度分桶 + 中间产物独立评估</text>

      <text x="40" y="318" font-size="12" fill="#98a0b0">绿 = 方法学层面的贡献（最容易被忽略、也最容易抄走） · 紫 = 方法本身 · 橙红 = 沿用了前作的做法</text>
    </svg>
    <figcaption>一句话：<b>它最强的地方不在「用了因果」这个点子，而在「怎么把这件事做成、证明它有用」</b>。
    右边的绿点（难度分桶评测、中间产物独立评估）是别人最该学的部分。</figcaption>
  </figure>

  <h3>① 仓库图的表示：层间 / 层内边严格分离</h3>
  <p><b>对标</b>：LocAgent [6]、RepoGraph [25]、CoSIL [11]、LingmaAgent [21]</p>
  <p>先说清楚 —— <b>「用图表示仓库」这件事本身早就不新了</b>：</p>
  <div class="tw">
    <table>
      <thead><tr><th>前作</th><th>图是什么</th><th>缺点（本文视角）</th></tr></thead>
      <tbody>
        <tr><td><b>LocAgent</b> [6]</td><td style="white-space:normal">有向异构图，节点 = 文件/类/函数<br>边 = imports / invocations / inheritance</td><td style="white-space:normal">边类型是<b>混着放的</b>，没有分层维度</td></tr>
        <tr><td><b>RepoGraph</b> [25]</td><td style="white-space:normal">定义-引用关系图，行级细粒度</td><td style="white-space:normal">是 <b>plug-in</b>，本身不做定位</td></tr>
        <tr><td><b>CoSIL</b> [11]</td><td style="white-space:normal">模块调用图 + 函数调用图，<b>动态构造</b></td><td style="white-space:normal">图是「用完即弃」的，不承载推理</td></tr>
        <tr><td><b>LingmaAgent</b> [21]</td><td style="white-space:normal">知识图谱（压缩仓库信息）+ MCTS 探索</td><td style="white-space:normal">建图成本高，全量构建</td></tr>
      </tbody>
    </table>
  </div>
  <p><b>RDFS 有两个我没在前作里见过的设计约束：</b></p>
  <div class="call b">
    <span class="ic">① 四层 + 边类型严格分层</span>
    <p>Package/Crate → Module → Class/Interface/Enum/Structure → Field/Method/Function，
    而跨层边<b>只有 <code>HasMember</code> 一种</b>，所有依赖关系（UsedBy / ImportedBy / ExtendedBy / ImplementedBy）
    <b>只能在层内存在</b>。</p>
    <p style="margin-top:8px">这条约束的价值：<b>它把「导航」和「推理」分开了</b>。跨层跳跃是确定性一步（谁属于谁），
    层内跳转才需要判断（谁依赖谁）。agent 因此有了一个清晰的搜索语法，而不是在一堆混杂的边里瞎逛。</p>
  </div>
  <div class="call b">
    <span class="ic">② 懒加载</span>
    <p>骨架（HasMember 层级）在处理 issue 前建好，层内依赖边<b>等 agent 真的访问到某个文件时才补</b>
    （<code>incremental_add_dependency()</code>）。</p>
    <p style="margin-top:8px"><b>对工程的价值是独立成立的</b> —— 大仓库全量建图的成本被摊到「真正被访问到的部分」。
    论文 Fig.8 专门证明了图构建时间随仓库规模的增长可接受，这本身就是个可复用的论证角度。</p>
  </div>
  <p class="note">⚠️ +19.49% 召回里有多少来自「四层约束」、多少来自「懒加载」，论文没拆开。这算一个遗留缺口。</p>

  <h3>② 因果建模：整篇论文真正的差异点</h3>
  <p><b>对标</b>：OrcaLoca [49]、CoSIL [11]、LocAgent [6]（全部是「相关性」派）</p>
  <p>论文 §7 对这批前作的定性非常准（<b>译</b>）：</p>
  <div class="call o">
    <span class="ic">论文对前作的定性</span>
    <p>「基于 agentic 的图方法虽然增强了结构感知，但它们<b>仍依赖表层的相关性</b>、
    <b>缺乏对因果关系的显式建模</b>，也无法有效捕捉互相依赖的代码实体。」</p>
  </div>
  <div class="orig">
    While agentic graph-based approaches enhance structural awareness, they still rely on <b>superficial relevance</b>, <b>lack explicit modeling of causality</b>, and fail to effectively capture interdependent code entities.
  </div>
  <span class="src">— §7 Related Work，论文第 18 页</span>

  <p>CIG 的形式化是五元组 <code>(X, Y, R, φ, ψ)</code>：</p>
  <div class="tw">
    <table>
      <thead><tr><th>符号</th><th>含义</th><th>类比 SCM（结构因果模型）</th></tr></thead>
      <tbody>
        <tr><td><b>X</b></td><td>子问题顶点</td><td>因果变量</td></tr>
        <tr><td><b>Y</b></td><td>因果依赖边</td><td>变量间的因果作用</td></tr>
        <tr><td><b>R</b></td><td>因果强度的概率分布</td><td>结构方程</td></tr>
        <tr><td><b>φ</b></td><td>把顶点接地到仓库代码实体</td><td>观测映射</td></tr>
        <tr><td><b>ψ</b></td><td>边的因果强度（LLM 估的概率）</td><td>条件效应参数</td></tr>
      </tbody>
    </table>
  </div>

  <div class="call r">
    <span class="ic">必须说清的三件事，否则会误判它的贡献</span>
    <p><b>1. ψ 不是统计意义上验证过的因果效应</b>，是 LLM 直接估的。论文自己就说
    <i>"we do not require strict statistical validation of causal effects; instead, the causal structure serves as an
    interpretable hypothesis space"</i> —— 它要的是<b>结构性</b>，不是因果性。代码实现更简化：
    论文写 <code>Ψ(x) = 1 − ∏(1 − ψ)</code>，实现里是 <code>max([出边的 weight])</code>。</p>
    <p style="margin-top:8px"><b>2. 「用因果边引导 LLM 推理」这个想法本身不是它首创。</b>
    被引的 [19] <i>Causal Graphs Meet Thoughts</i> 已经做过<b>几乎同一件事</b>：
    过滤知识图谱以突出因果边、让检索对齐 CoT、多阶段路径改进，在医疗问答上拿到 10% 绝对提升。</p>
    <p style="margin-top:8px"><b>3. 「让 LLM 给因果边打分」的可靠性有专门的质疑文献。</b>
    [18] <i>Can LLMs Build Causal Graphs?</i> 的结论是 LLM 对<b>措辞、上下文和 prompt 极其脆弱</b>；
    [55] CausalBN-Bench 更直接：<b>在 &gt;50 节点的因果网络上，LLM 显著落后于传统因果发现算法</b>。</p>
  </div>

  <div class="call g">
    <span class="ic">所以真正的创新应该这样表述</span>
    <p><b>不是在 SE 里首次「用」因果图，而是首次「动态地长出」一张因果图</b> ——
    [19] 是在<b>给定的</b>知识图谱上做因果过滤；GraphLocator 是<b>在推理过程中把图本身一步步建出来</b>，
    而且这张图的节点不是代码，而是「子问题」。</p>
  </div>

  <div class="call b">
    <span class="ic">最值得学的一条</span>
    <p><b>用一个「弱版」的成熟理论当脚手架，不必严谨但必须有结构。</b>
    SCM 在这里的作用不是做因果推断，而是给 LLM 一个<b>不会乱扩的约束框架</b>。</p>
    <p style="margin-top:8px">消融数据正好证明这一点：去掉 CIG 引导后，函数级
    <b>精确率从 25.91% 崩到 16.40%</b>（F1 掉到 21.50）—— 掉得最狠的是<b>精确率</b>而不是召回率，
    说明 CIG 的真实作用是<b>限制搜索范围</b>，而不是「提升推理能力」。</p>
  </div>

  <h3>③ 搜索策略：优先级队列不新，新的是打分的依据</h3>
  <p><b>对标</b>：OrcaLoca [49]（最接近）、CoSIL [11]、Agentless [45]</p>
  <p>这里要<b>给 OrcaLoca 正名</b> —— 对照下来它是最接近 GraphLocator 的前作：</p>
  <div class="tw">
    <table>
      <thead><tr><th></th><th>OrcaLoca [49]</th><th>GraphLocator</th></tr></thead>
      <tbody>
        <tr><td><b>调度机制</b></td><td><b>priority-based scheduling</b></td><td><b>优先队列</b></td></tr>
        <tr><td><b>优先级来自</b></td><td>action 的 <b>relevance score</b>（相关性）</td><td>因果概率 <b>ψ</b>（弱因果）</td></tr>
        <tr><td><b>上下文控制</b></td><td><b>distance-aware context pruning</b></td><td>✗ 没有（只按 ψ 排序，不控制给多少上下文）</td></tr>
        <tr><td><b>动作分解</b></td><td>action decomposition + relevance scoring</td><td>子问题拆解</td></tr>
        <tr><td><b>函数级结果</b></td><td>match 65.33%</td><td>SL 70.76% / REC 73.23%</td></tr>
      </tbody>
    </table>
  </div>
  <p><b>所以「优先级队列」这个机制本身并不新</b>，新的是<b>给队列打分的那个信号</b>：
  OrcaLoca 打「相关性」，GraphLocator 打「因果强度」。</p>

  <div class="call o">
    <span class="ic">一个诚实的观察（也是最容易出成果的缺口）</span>
    <p>论文的消融把「优先队列」和「CIG 引导」分开做了：</p>
    <div class="tw" style="margin:12px 0">
      <table>
        <thead><tr><th>配置</th><th>函数级 F1</th><th>掉了多少</th></tr></thead>
        <tbody>
          <tr class="hl"><td>完整 GraphLocator</td><td>30.91</td><td>—</td></tr>
          <tr><td>w/o priority queue（换 FIFO）</td><td>29.54</td><td>−1.37</td></tr>
          <tr><td>w/o CIG guidance（去因果结构）</td><td>21.50</td><td><b>−9.41</b></td></tr>
        </tbody>
      </table>
    </div>
    <p>队列机制贡献有限（−1.37），<b>真正值钱的是 CIG 引导</b>（−9.41）。
    但论文<b>没有单独消融「ψ 这个信号本身」</b> —— 比如把 ψ 换成随机数、或换成单纯的相似度分数，会怎样？</p>
    <p style="margin-top:8px"><b>这是整篇论文里最该补的一个实验，也是复现 + 延伸最容易出成果的切口。</b></p>
  </div>

  <p><b>CoSIL 的两阶段 vs GraphLocator 的两阶段</b>，形似而神不同：</p>
  <div class="tw">
    <table>
      <thead><tr><th></th><th>CoSIL [11]</th><th>GraphLocator</th></tr></thead>
      <tbody>
        <tr><td><b>Phase 1</b></td><td style="white-space:normal"><b>文件级广度</b>：动态模块调用图上宽搜</td><td style="white-space:normal"><b>症状顶点定位</b>：在 RDFS 上找 Issue 提到的位置</td></tr>
        <tr><td><b>Phase 2</b></td><td style="white-space:normal"><b>函数级深度</b>：扩展函数调用图 + 剪枝</td><td style="white-space:normal"><b>因果展开</b>：按 ψ 展开子问题，写 CIG</td></tr>
        <tr><td><b>组织逻辑</b></td><td style="white-space:normal">粒度从粗到细</td><td style="white-space:normal"><b>角色从「症状」到「病因」</b></td></tr>
      </tbody>
    </table>
  </div>
  <p>CoSIL 的两阶段是<b>同一个目标的两个粒度</b>；GraphLocator 的两阶段是<b>同一个问题的两种角色</b>。
  这个差别决定了后者能处理「描述里根本没有根因线索」的情况。</p>

  <h3>④ 问题解耦 / 一对多：把任务拆成图上的节点</h3>
  <p><b>对标</b>：全部前作</p>
  <p>这一条我认为是<b>最被低估的创新</b>，因为它不显眼，但改变了问题的形式。</p>
  <div class="call g">
    <span class="ic">两种做法</span>
    <p><b>前作</b>：在图上找一个<b>答案集合</b> → 一个排序问题。<br>
    <b>本文</b>：把任务本身拆成图上的<b>节点</b> → 一个分解问题。</p>
    <p style="margin-top:8px">CIG 的节点不是代码，是<b>子问题</b>（「Recursive Model Traversal Issues」这种自然语言描述），
    每个子问题通过 φ 接地到一组代码实体。</p>
  </div>
  <p><b>为什么这解决了「一对多」</b>：优先队列保证每个子问题都被<b>独立展开</b>，
  新子问题各自接地到自己的代码，visited 集合自然覆盖多个互相依赖的实体。
  论文管这个过程叫 <b>dynamic issue disentangling（动态问题解耦）</b>。</p>
  <div class="call b">
    <span class="ic">可以借鉴</span>
    <p>当任务天然是「一对多」、而现有方法都当「一对多排序」做时，
    <b>改变任务的表示形式</b>（从「排序」变成「分解」）比改进排序算法更有效。</p>
    <p style="margin-top:8px">这个思路可以平移到很多地方：多跳问答、多文件重构、多约束满足……</p>
  </div>

  <h3>⑤ 评测方法学：难度分桶 + 量化下游价值</h3>
  <p><b>对标</b>：所有只报总体指标的论文</p>
  <p>这是我认为 GraphLocator 在<b>方法学上最值得抄</b>的两个动作。</p>

  <h4>动作一：定义难度维度，按难度分桶报结果（RQ2）</h4>
  <p>论文定义了两个<b>可以纯静态计算</b>的难度量：</p>
  <ul>
    <li><b>symptom-to-cause distance</b>：从 Issue 提到的节点（用 Claude-3.5 抽关键词 → 精确名映射到 RDFS 节点）
      到所有 GT 函数，在 RDFS 上要走几跳。公式 <code>d(T,C) = max_{t∈T} min_{c∈C} d(t,c)</code></li>
    <li><b># involved functions</b>：GT 里要改几个函数</li>
  </ul>
  <p>然后在「难度↑」的每个桶里比所有方法。结果：<b>难度越大，GraphLocator 相对优势越大</b>。</p>
  <div class="call b">
    <span class="ic">这一招为什么值钱</span>
    <p>它证明<b>增益来自机制本身，而不是某个数据集的运气</b>。任何方法论文都可以加这一段，成本低、说服力强。</p>
    <p style="margin-top:8px">更好的地方在于：这两个难度量<b>都是可以纯静态计算的</b>，不需要额外标注。</p>
  </div>

  <h4>动作二：把中间产物当资产单独评估（§6.1）</h4>
  <p>不只报定位指标，还把定位结果接进真实的修复框架，并且做了一组<b>只差「喂不喂 CIG 结构」</b>的对照实验：</p>
  <div class="tw">
    <table>
      <thead>
        <tr><th>下游框架</th><th>数据集</th><th>框架原生</th><th>+GL<br>（w/o struct.）</th><th>+GL<br>（w/ struct.）</th></tr>
      </thead>
      <tbody>
        <tr><td><b>Agentless</b></td><td>SWE-bench Lite</td><td class="num-c">25.33</td><td class="num-c">26.33<br><span class="small">+3.95%</span></td><td class="num-c"><b>28.67</b><br><span class="small">+13.19%</span></td></tr>
        <tr><td><b>Trae Agent</b></td><td>SWE-bench Lite</td><td class="num-c">25.00</td><td class="num-c">29.00<br><span class="small">+16.00%</span></td><td class="num-c"><b>30.67</b><br><span class="small">+22.68%</span></td></tr>
        <tr><td><b>Agentless</b></td><td>Multi-SWE-bench Java</td><td class="num-c">8.59</td><td class="num-c">13.28<br><span class="small">+54.60%</span></td><td class="num-c"><b>14.06</b><br><span class="small">+63.68%</span></td></tr>
        <tr><td><b>Trae Agent</b></td><td>Multi-SWE-bench Java</td><td class="num-c">20.31</td><td class="num-c">22.65<br><span class="small">+11.52%</span></td><td class="num-c"><b>23.44</b><br><span class="small">+15.41%</span></td></tr>
      </tbody>
    </table>
  </div>
  <p class="cap">两次实验的定位结果<b>完全相同</b>（File SL 89.33 / Func SL 70.76），唯一差别是 prompt 里有没有因果结构。</p>

  <div class="call g">
    <span class="ic">三个结论</span>
    <p><b>1. 四个组合里 <code>w/ struct.</code> 全部 ≥ <code>w/o struct.</code></b> —— 这是「CIG 结构本身值钱」的直接证据。</p>
    <p style="margin-top:8px"><b>2. agentic 框架受益更大</b>：Trae Agent +22.68%，Agentless 只有 +13.19%。
    agentic 工作流更善于利用 prompt 里的线索自主探索。</p>
    <p style="margin-top:8px"><b>3. 绝对增益有限</b>：SWE-bench Lite 上最好也就 30.67%，离「修好」还很远。
    作者很坦诚：<i>"Knowing where to change is not enough; it is also essential to know how to change it."</i></p>
  </div>

  <div class="call r">
    <span class="ic">⚠️ 28.74% 这个数字要小心引用</span>
    <p>摘要和贡献列表里写的「CIG 带来 <b>28.74% 的相对提升</b>」—— <b>它不是表里任何一个具体数字</b>。</p>
    <p style="margin-top:8px">核对上表四个 <code>w/ struct.</code> 行，相对提升分别是
    <b>+13.19%</b>、<b>+22.68%</b>、<b>+63.68%</b>、<b>+15.41%</b>，四者平均 =
    <b>(13.19 + 22.68 + 63.68 + 15.41) / 4 = 28.74</b>。</p>
    <p style="margin-top:8px">但论文的措辞是 <i>"yields the <b>highest</b> relative improvement, resulting in a 28.74% increase"</i> ——
    既不是最高（Java+Agentless 那格是 <b>+63.68%</b>），也没说明这是<b>平均值</b>。引用时别当成单次实验的结果。</p>
  </div>

  <div class="call o">
    <span class="ic">同一张表里还有个被轻描淡写的反例（我觉得很值钱）</span>
    <p><b>Multi-SWE-bench Java 上，Trae Agent 接 CoSIL 的定位后解决率是 ↓30.77%</b> ——
    从 20.31 掉到 14.06，<b>负的</b>。</p>
    <p style="margin-top:8px">CoSIL 的 File SL（58.87）明明比 Trae Agent 原生（51.61）<b>更高</b>，
    喂进去却把结果带坏了。论文的解释是它精确率太差（31.25 的召回配很差的准确），噪声把下游带偏了。</p>
    <p style="margin-top:8px"><b>这条反例的价值</b>：它说明 <b>「定位指标高 ≠ 对下游有用」</b>。
    如果你在做中间模块，光优化自己的指标可能反而害了下游 ——
    <b>报一组「接进真实下游」的实验，比在自家指标上多刷两个点更有说服力</b>。</p>
  </div>

  <h3>⑥ 工程实现：把「决策」和「执行」分离</h3>
  <p><b>对标</b>：SWE-agent [47] 的 ACI 设计</p>
  <p>Phase I 里，<b>LLM 只做决策，执行全是确定性代码</b>：</p>
  <div class="tw">
    <table>
      <thead><tr><th>步骤</th><th>谁做</th><th>做什么</th></tr></thead>
      <tbody>
        <tr><td>① 生成工具调用</td><td><span class="pill b">LLM</span></td><td style="white-space:normal">决定下一个搜什么、用什么参数</td></tr>
        <tr><td>② 执行工具</td><td><span class="pill g">确定性代码</span></td><td style="white-space:normal">遍历图节点做名字/类型匹配；匹配不到用 <b>Levenshtein 编辑距离</b>取 top-5</td></tr>
        <tr><td>③ 语义过滤</td><td><span class="pill b">LLM</span></td><td style="white-space:normal">判断候选是不是病因（且仅当候选数 ≥ top_k 时才触发）</td></tr>
        <tr><td>④ 补依赖边</td><td><span class="pill g">确定性代码</span></td><td style="white-space:normal">静态分析，懒加载</td></tr>
      </tbody>
    </table>
  </div>
  <p>注意 ② 里的模糊匹配是 <code>Levenshtein / max(len)</code>，<b>不是 embedding，不花 token</b>。
  这跟「用向量检索」那条路（SweRank [31]、CoRNStack [35]）是两种哲学：
  一个是<b>便宜的精确 + 编辑距离</b>，一个是<b>贵的语义召回</b>。</p>
  <div class="call b">
    <span class="ic">可以借鉴</span>
    <p>agent 系统里，<b>能写成确定性代码的部分就别交给模型</b>。既省钱又稳定，
    还能让模型把注意力集中在真正需要判断的地方。
    GraphLocator 的 token 消耗比 LocAgent 少 32.3%（Claude-3.5 下），一部分就来自这里。</p>
  </div>
  <div class="call r">
    <span class="ic">⚠️ 但有一条反面借鉴</span>
    <p>它的「工具调用」实现方式是 <b>让 LLM 写一段 Python 代码字符串，再丢进 IPython 的
    <code>TerminalInteractiveShell</code> 里 <code>run_cell()</code> 执行</b>
    （见 <code>utils/execute_search.py</code> 与 <code>utils/action.py</code> 的 <code>IPythonRunCellAction</code>）。</p>
    <p style="margin-top:8px"><b>模型生成的代码被真实执行，没有沙箱、没有白名单。</b>
    对比 SWE-agent [47] 专门设计的 ACI（Agent-Computer Interface）—— 给 agent 造受约束的工具界面，
    GraphLocator 这里明显更糙。<b>如果要把这套东西接不可信输入，这是必须改的地方。</b></p>
  </div>
</section>

<!-- ============ 3 ============ -->
<section id="s3">
  <h2><span class="num">3</span>可借鉴清单</h2>
  <p class="lead">前面是「它做了什么」，这里是「我能拿走什么」—— 分成做研究和做系统两栏。</p>

  <h3>A. 做研究时（方法学层面）</h3>
  <div class="tw">
    <table>
      <thead><tr><th>#</th><th>思路</th><th>具体怎么做</th><th>出处</th></tr></thead>
      <tbody>
        <tr>
          <td><b>1</b></td><td><b>先诊断失败模式，再设计方法</b></td>
          <td style="white-space:normal">不要一上来想「加个什么模块」。先回答「现有方法具体在<b>哪两种</b>情况下失败」，
          方法自然就出来了。两种 mismatch 就是全文骨架</td>
          <td>§1</td>
        </tr>
        <tr>
          <td><b>2</b></td><td><b>借一个「弱版」的成熟理论当脚手架</b></td>
          <td style="white-space:normal">用 SCM 类比引入 CIG，<b>不追求严谨</b>，只要结构。
          关键是让方法有个能站住的理论名词</td>
          <td>§4</td>
        </tr>
        <tr>
          <td><b>3</b></td><td><b>按难度分桶评测</b></td>
          <td style="white-space:normal">定义 1–2 个可静态计算的难度量，在每个难度桶里比所有方法。
          证明增益来自机制而非数据集</td>
          <td>§5.2</td>
        </tr>
        <tr>
          <td><b>4</b></td><td><b>把中间产物单独评估</b></td>
          <td style="white-space:normal">同一份输出，加 / 不加你的中间表示，下游表现差多少。
          最好设计成「只差一个变量」的对照</td>
          <td>§6.1</td>
        </tr>
        <tr>
          <td><b>5</b></td><td><b>消融要消到「机制」而不是「组件」</b></td>
          <td style="white-space:normal">「去掉 CIG 引导 → <b>精确率</b>从 25.91 崩到 16.40」比「F1 掉 9 个点」有信息量得多
          —— 它告诉读者机制到底在起什么作用</td>
          <td>§5.3</td>
        </tr>
        <tr>
          <td><b>6</b></td><td><b>诚实暴露自家方法的简化</b></td>
          <td style="white-space:normal">论文承认 ψ 不是统计验证的因果效应、明确排除最新模型以降低数据泄漏风险。
          这种坦白反而提高可信度</td>
          <td>§4 / §6.2</td>
        </tr>
        <tr>
          <td><b>7</b></td><td><b>把待证的东西留成「缺口」</b></td>
          <td style="white-space:normal">本文没单独消融 ψ 信号本身（换随机数 / 相似度会怎样），这是个现成的研究缺口</td>
          <td>—</td>
        </tr>
      </tbody>
    </table>
  </div>

  <h3>B. 做系统时（工程层面）</h3>
  <div class="tw">
    <table>
      <thead><tr><th>#</th><th>思路</th><th>为什么值钱</th></tr></thead>
      <tbody>
        <tr><td><b>1</b></td><td><b>懒加载</b></td><td style="white-space:normal">把昂贵计算推迟到「真的访问到」。大仓库全量建图 vs 按需补边，差的是能不能跑起来</td></tr>
        <tr><td><b>2</b></td><td><b>「决策」与「执行」分离</b></td><td style="white-space:normal">模型只决定查什么，图查询 / 编辑距离 / 静态分析全用确定性代码。省钱 + 稳定</td></tr>
        <tr><td><b>3</b></td><td><b>结构约束代替语义过滤</b></td><td style="white-space:normal">给 LLM 一张地图 + 一条「下一个该看哪」的规则，比让它自由逛便宜得多</td></tr>
        <tr><td><b>4</b></td><td><b>两阶段用不同策略</b></td><td style="white-space:normal">Phase I 发散（广撒网捞候选）、Phase II 收敛（一次只盯一个子问题往深处挖）。别用一个策略硬扛两种需求</td></tr>
        <tr><td><b>5</b></td><td><b>优先级队列 + 弱排序信号</b></td><td style="white-space:normal">论文原话：<i>"they provide a useful <b>relative measure</b>"</i>。
        <b>不需要分数准，只需要排序对</b> —— 这个心态能省掉大量标定工作</td></tr>
        <tr><td><b>6</b></td><td><b>中间产物设计成可复用资产</b></td><td style="white-space:normal">CIG 既能摊平成定位结果（<code>convert_results</code>），又能序列化成 Mermaid 喂下游（<code>networkx_to_mermaid</code>）。同一份数据结构，两个出口</td></tr>
        <tr><td><b>7</b></td><td><b>改变任务的「形状」</b></td><td style="white-space:normal">当任务天然一对多时，从「排序问题」改成「分解问题」，比优化排序器有效</td></tr>
      </tbody>
    </table>
  </div>
</section>

<!-- ============ 4 ============ -->
<section id="s4">
  <h2><span class="num">4</span>反向借鉴：这些前作有、它没有</h2>
  <p class="lead">这部分我<b>比创新点更看重</b> —— 上面 44 篇里，有几样东西明显值得反过来学。</p>

  <div class="tw">
    <table>
      <thead><tr><th>前作</th><th>它有而 GraphLocator 没有的</th><th>为什么值得补</th></tr></thead>
      <tbody>
        <tr>
          <td><b>RepoGraph</b> [25]</td>
          <td style="white-space:normal"><b>插件式设计</b>。它不自己做定位，而是插进 4 种现有方法
          （两条技术路线各两种），全部带来提升</td>
          <td style="white-space:normal">GraphLocator 是<b>单体</b>：想验证它的思路只能整体替换。
          如果把 RDFS+CIG 做成能插到 LocAgent / SWE-agent 里的模块，适用面和说服力都会大不一样</td>
        </tr>
        <tr>
          <td><b>SweRank</b> [31]</td>
          <td style="white-space:normal"><b>可训练的小模型</b>（Embed-Small 137M + LLM-Small 7B），
          无 API 成本、延迟低；还有 SWELOC 数据集</td>
          <td style="white-space:normal">GraphLocator <b>完全依赖闭源 LLM</b>。
          而且在 SWE-bench Lite 的<b>文件级 SL</b> 上，SWERank-Large 是 84.33%，只比 GraphLocator 的 89.33% 低 5 个点
          —— 便宜得多</td>
        </tr>
        <tr>
          <td><b>OrcaLoca</b> [49]</td>
          <td style="white-space:normal"><b>distance-aware context pruning</b>（按距离剪上下文）</td>
          <td style="white-space:normal">GraphLocator 只按 ψ 排序展开，<b>没有显式控制「给 LLM 看多少上下文」</b>。
          长上下文是高成本 + 高噪声的来源</td>
        </tr>
        <tr>
          <td><b>SWE-agent</b> [47]</td>
          <td style="white-space:normal"><b>ACI（Agent-Computer Interface）</b>：专门为 agent 设计工具界面，
          并系统研究了界面设计对性能的影响</td>
          <td style="white-space:normal">GraphLocator 用 IPython 裸执行模型生成的代码，<b>既不安全也没做界面设计</b></td>
        </tr>
        <tr>
          <td><b>Trae Agent</b> [37]</td>
          <td style="white-space:normal"><b>测试时扩展 / 集成推理</b>：generation + pruning + selection 三个模块，
          探索大集成空间</td>
          <td style="white-space:normal">GraphLocator 是单次贪心运行，没有多次采样投票。
          LLM 估 ψ 有随机性，集成可能直接带来提升</td>
        </tr>
        <tr>
          <td><b>LingmaAgent</b> [21]</td>
          <td style="white-space:normal"><b>MCTS（蒙特卡洛树搜索）</b> 探索整仓库 + 顶层知识图谱压缩</td>
          <td style="white-space:normal">GraphLocator 是<b>贪心优先队列</b>，一旦展开错了<b>无法回溯</b>。
          MCTS 能回溯，代价是更贵 —— 这是个明确的 trade-off 轴</td>
        </tr>
        <tr>
          <td><b>Agentless</b> [45]</td>
          <td style="white-space:normal"><b>极简主义与成本意识</b>：三阶段固定流程、不做 agent，
          $0.70/issue，SWE-bench Lite 32.00%</td>
          <td style="white-space:normal">GraphLocator 比它贵（论文自己承认
          <i>"consumes more tokens than Agentless and CoSIL"</i>）。
          <b>什么时候结构推理的收益不值这个钱</b>，是个没被回答的问题</td>
        </tr>
      </tbody>
    </table>
  </div>

  <div class="call r">
    <span class="ic">还有一个来自引用文献的「直接质疑」</span>
    <p>被引的 CausalBN-Bench [55] 的结论是：</p>
    <p style="margin-top:8px;font-size:15.5px"><b>「在 &gt;50 节点的因果网络上，LLM 显著落后于传统因果发现算法。」</b></p>
    <p style="margin-top:8px">而 GraphLocator 的 CIG 正是<b>完全由 LLM 估的</b>。
    论文设了 <code>max_turn = 20</code> 的上限，恰好把 CIG 的规模<b>隐式限制在小图上</b>。</p>
    <p style="margin-top:8px"><b>如果仓库 / Issue 复杂到需要 50+ 个子问题节点，这套方法的可靠性没有被验证过</b> ——
    而且按 [55] 的结论，越大的图上 LLM 越不可靠。这是个<b>理论上限</b>问题，也是我认为最值得作为后续工作的切入点。</p>
  </div>
</section>

<!-- ============ 5 ============ -->
<section id="s5">
  <h2><span class="num">5</span>如果要继续做，三个最值钱的方向</h2>
  <p class="lead">都是「论文自己留了口子」或者「前作证明了可行但本文没做」的地方。</p>

  <div class="grid2" style="display:grid;grid-template-columns:1fr;gap:16px;margin:20px 0">
    <div class="call b">
      <span class="ic">① 给 ψ 加校准</span>
      <p><b>正面回应 CausalBN-Bench 的质疑</b></p>
      <p style="margin-top:8px"><b>现状</b>：ψ 完全由 LLM 直接估，且<b>从没被单独消融过</b>。</p>
      <p><b>做法</b>：LLM 只负责<i>提出候选边</i>，强度用一个可计算的信号校准（调用链距离、共变更频率 [54]、
      embedding 相似度 [35] 等），做一次集成或回归。</p>
      <p><b>好处</b>：既回应了「大图上 LLM 不可靠」，又能把成本从「每轮一次 LLM 调用」降下来。</p>
    </div>

    <div class="call p" style="background:var(--purple-soft);border-color:#ddd3ff;color:#3f22a8">
      <span class="ic" style="background:var(--purple);color:#fff">② CIG 的搜索强度升级</span>
      <p><b>对齐 LingmaAgent 的 MCTS</b></p>
      <p style="margin-top:8px"><b>现状</b>：贪心优先队列，<b>展开错了不能回头</b>。</p>
      <p><b>做法</b>：在 CIG 上做 MCTS / beam search，允许回溯；把 ψ 当作 rollout 的先验。</p>
      <p><b>好处</b>：这是「搜索强度」这个维度上唯一还没被 GraphLocator 吃掉的空间，
      而且 [21] 已经证明了 MCTS 在整仓库探索上有效。</p>
    </div>

    <div class="call g">
      <span class="ic">③ 把 RDFS+CIG 做成插件</span>
      <p><b>对齐 RepoGraph 的可迁移性</b></p>
      <p style="margin-top:8px"><b>现状</b>：单体实现，只有 <code>graphlocator.py</code> 一个入口。</p>
      <p><b>做法</b>：抽出「RDFS 构建」和「CIG 发现」两个独立接口，插进 LocAgent / OrcaLoca / SWE-agent。</p>
      <p><b>好处</b>：[25] RepoGraph 靠这一招把论文的适用面从「一个方法」扩到「一类方法」，
      是<b>性价比最高的一篇论文形态</b>。</p>
    </div>
  </div>
</section>

<!-- ============ 6 ============ -->
<section id="s6">
  <h2><span class="num">6</span>结论的依据</h2>
  <p class="lead">每一条判断的出处，方便你自己核对（也可以推翻我）。</p>

  <div class="tw">
    <table>
      <thead><tr><th>结论</th><th>依据</th></tr></thead>
      <tbody>
        <tr><td style="white-space:normal">两种 mismatch 的定义与骨架地位</td><td style="white-space:normal">论文 Abstract + §1</td></tr>
        <tr><td style="white-space:normal">RDFS 四层结构、边类型、懒加载</td><td style="white-space:normal">论文 Fig.3 + §4.1 + 代码 <code>rdfs/dependency_graph/</code></td></tr>
        <tr><td style="white-space:normal">CIG 五元组 (X,Y,R,φ,ψ)</td><td style="white-space:normal">论文 §4.2 定义 3</td></tr>
        <tr><td style="white-space:normal">ψ 非统计验证 / 只作假设空间</td><td style="white-space:normal">论文 §4.2 原文</td></tr>
        <tr><td style="white-space:normal">Ψ 公式在代码里被简化成 max</td><td style="white-space:normal">代码 <code>causal_agent.py</code> 第 126–131 行</td></tr>
        <tr><td style="white-space:normal">消融数字（30.91 / 29.54 / 21.50 / 25.91→16.40）</td><td style="white-space:normal">论文 §5.3 + Tab.4/5</td></tr>
        <tr><td style="white-space:normal">symptom-to-cause distance 定义</td><td style="white-space:normal">论文 §5.2.1</td></tr>
        <tr><td style="white-space:normal">下游解决率四组数字</td><td style="white-space:normal">论文 §6.1 + <b>Tab.5</b></td></tr>
        <tr><td style="white-space:normal">token 节省 32.3%</td><td style="white-space:normal">论文 §5.4.2</td></tr>
        <tr><td style="white-space:normal">各前作的核心机制</td><td style="white-space:normal">已下载的 44 篇 PDF 原文摘要（见 <code>papers/</code>）</td></tr>
        <tr><td style="white-space:normal">「用因果图引导 LLM 推理」已有先例</td><td style="white-space:normal">[19] <i>Causal Graphs Meet Thoughts</i>（arXiv:2501.14892）摘要</td></tr>
        <tr><td style="white-space:normal">LLM 建因果图脆弱 / 大图上落后</td><td style="white-space:normal">[18]（arXiv:2303.05279）、[55] CausalBN-Bench（arXiv:2404.06349）</td></tr>
        <tr><td style="white-space:normal">OrcaLoca 已有 priority scheduling</td><td style="white-space:normal">[49]（arXiv:2502.00350）摘要</td></tr>
        <tr><td style="white-space:normal">RepoGraph 是插件、插进 4 种方法</td><td style="white-space:normal">[25]（arXiv:2410.14684）摘要</td></tr>
        <tr><td style="white-space:normal">LingmaAgent 用 MCTS</td><td style="white-space:normal">[21]（arXiv:2406.01422）摘要</td></tr>
      </tbody>
    </table>
  </div>

  <div class="call o">
    <span class="ic">免责声明</span>
    <p>「原创性光谱」那一张图上的位置是<b>我的主观判断</b>，不是论文或任何文献的说法。
    如果你有不同看法，欢迎直接推翻 —— 表格里的数字和引文都是可以逐条核对的。</p>
  </div>
</section>

  </main>
</div>

<footer>
  <div class="wrap">
    <p><b>GraphLocator 创新点与可借鉴思路</b><br>
    基于论文 <i>GraphLocator: Graph-guided Causal Reasoning for Issue Localization</i>（arXiv:2512.22469）
    与 44 篇被引文献原文整理。</p>
    <p class="small">引用约定：<span class="ql en">PAPER ORIGINAL</span> 灰底框内为论文<b>英文逐字原文</b>；
    标「（译）」的引号内容为中文翻译，<b>不是原话</b>；无标记的文字是我的归纳与评价。</p>
    <p class="small">配套文件：
    <a href="GraphLocator_论文精读.html"><b>GraphLocator_论文精读.html</b></a>（16 节论文讲解，含方法细节与全部实验数据）·
    <code>GraphLocator_创新点与可借鉴思路.md</code>（本页的 Markdown 版） ·
    <code>table2_full_data.md</code>（Tab.2 全量数据） ·
    <code>papers/</code>（44 篇参考文献 PDF + 索引表）。</p>
  </div>
</footer>
</body>
</html>
"""

html = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>GraphLocator 创新点与可借鉴思路</title>
%s
</head>
<body>
%s
""" % (style, BODY.replace("__TOC__", toc_html))

io.open(OUT, "w", encoding="utf-8").write(html)
print("已生成 %s" % os.path.basename(OUT))
print("长度 %d 字符 | section %d | table %d | svg %d"
      % (len(html), html.count("<section"), html.count("<table>"), html.count("<svg")))
