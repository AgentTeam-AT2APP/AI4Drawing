# Research Digest

**ClearAgent: Agentic Binary Analysis for Effective Vulnerability Detection**  
Domain: security · security · Logic Type: System Architecture

## 1. Research Problem & Objective

**Background:** 静态二进制漏洞检测对无法获取源代码的 COTS 软件安全至关重要，现有方法主要依赖二进制翻译和静态分析。

**Gap:** 传统静态二进制分析在复杂真实世界二进制上因翻译不可精确、语义难以推理和静态分析本身的路径爆炸等问题而难以扩展；现有 LLM/agent 方案又受限于幻觉、代码语义表示不友好以及缺乏足够的引导与上下文管理。

**Objective:** 提出一个新的 agentic 二进制分析框架 ClearAgent，通过为 LLM 提供友好的二进制接口和上下文感知的探索策略，实现对二进制漏洞的有效发现和基于具体输入的验证。


**Core Claims:**

- [C1] ClearAgent 通过同时提供面向分析器和面向 LLM 的多格式二进制表示及工具，能够更有效地理解二进制代码语义并进行漏洞定位。 *(supported by: R1)*

- [C2] ClearAgent 的上下文感知探索与策略管理可以在大规模二进制上稳定推进分析流程，避免 LLM 在探索过程中卡死或丧失关键信息。 *(supported by: R1)*

- [C3] 在 NYU CTF Benchmark 和一个 IoT 固件上的初步评估表明，ClearAgent 在二进制漏洞检测上具有有前景的实用潜力。 *(supported by: R1)*

## 2. Method Pipeline

**Module Components:**
1. **ClearAgent Agent Controller** `[M1]`  
  *In: 系统提示（问题描述与接口规格）, 探索策略配置, 用户指定的目标二进制与 CWE 类型, LLM 输出和工具调用结果 · Out: 对 Binary Interface 工具的调用请求, 对系统工具（编辑器、终端等）的调用请求, 最终漏洞报告及 PoC 脚本*  
  Mechanism: 基于链式思维提示和策略配置，驱动 LLM 反复调用接口工具进行二进制探索与漏洞分析。
2. **Binary Language Server** `[M4]`  
  *In: 来自 LLM 的 Query 和 Recover 工具调用请求, Binary Database 中的多格式二进制表示 · Out: 函数签名、函数体、调用者/被调用者信息, 基本块体、前驱/后继信息, 全局变量的值、类型、引用与相关字符串, 类型恢复与命名恢复结果, 函数与基本块摘要*  
  Mechanism: 实现 Binary Interface 的工具端，围绕 LLVM IR 为主表示执行静态分析，附加指针分析与污点标记等语义元数据，并在汇编/IR/伪 C 之间保持映射。
3. **Context Manager** `[M6]`  
  *In: Binary Language Server 返回的函数和基本块信息, ClearAgent 在分析过程中的工具调用历史与摘要, 调用图和控制流图信息 · Out: 当前探索轨迹（函数级与基本块级）, 上下文压缩与摘要后的历史信息, 供 LLM 使用的上下文提示与反思信息*  
  Mechanism: 沿调用图和 CFG 记录并管理探索轨迹，对历史进行摘要以适配 LLM 上下文长度，帮助 Agent 在大规模二进制上进行上下文感知的决策与自我反思。
4. **LLM Reasoning Core** `[M9]`  
  *In: 系统提示与问题描述, Binary Interface 工具返回的代码与元数据, Context Manager 提供的上下文与探索轨迹, Exploration Strategy Engine 的策略提示 · Out: 对 Binary Interface 和系统工具的函数调用序列, 对代码片段和语义的自然语言分析, 候选漏洞点与验证计划, 最终带 PoC 的漏洞报告*  
  Mechanism: 使用通用大模型（如 GPT-4、Claude）对多格式代码与图结构进行理解，结合链式思维和工具调用能力进行迭代推理与行动。

**Algorithm Components:**
5. **Exploration Strategy Engine** `[M2]`  
  *In: 系统提示中的问题描述和期望 CWE 类型, 当前分析上下文与探索轨迹, 策略类型（DFS/BFS、前向/后向等） · Out: 下一步工具调用计划, 阶段化探索策略（分阶段指定原则性策略）*  
  Mechanism: 采用分阶段的 DFS/BFS、前向/后向等原则性策略，通过提示注入指导 LLM 以经验化策略在调用图和 CFG 上进行探索。
6. **Static Analysis Augmentations** `[M7]`  
  *In: LLVM IR 表示, Binary Database 中的函数与全局数据, 分析配置（如是否执行指针分析、污点分析等） · Out: 指针关系（points-to）元数据, 污点标记和数据流信息, 附加在 IR 上的语义标签供 LLM 查询*  
  Mechanism: 在 LLVM IR 上运行静态分析算法（如指针分析和污点分析），并将结果作为语义元数据附着在 IR 上，以便通过接口工具暴露给 LLM。

**Data Components:**
7. **Binary Database** `[M3]`  
  *In: 原始二进制文件, 静态翻译生成的汇编代码, 静态翻译生成的 LLVM IR, 按需生成的伪 C 代码 · Out: 函数及基本块级别的汇编、LLVM IR 和伪 C 表示, 跨表示的映射关系, 跨二进制的联合分析视图*  
  Mechanism: 持久化多个二进制的多种可分析表示，并维护它们之间的一一映射，为后续静态分析与 LLM 查询提供基础。

**Tool Components:**
8. **Binary Interface Tool Set** `[M5]`  
  *In: LLM 的函数调用参数（要查询的函数、基本块或全局变量）, 名称或类型恢复请求, 摘要生成请求 · Out: Query 工具返回的结构化代码视图和语义信息, Recover 工具返回的名称和类型补全结果, 函数/基本块级别语义摘要*  
  Mechanism: 对 Binary Language Server 暴露 Query 与 Recover 等工具，将低层静态分析能力和多格式代码片段以 LLM 可消费的结构化形式提供给 Agent。
9. **External System Tools** `[M8]`  
  *In: Agent 生成的命令或脚本, 配置文件路径与关键字, 网络或文件系统访问请求 · Out: PoC 脚本文件与执行结果, 对配置和环境的搜索结果, 用于验证漏洞的具体输入或运行日志*  
  Mechanism: 提供文本编辑、终端、文件系统和网络访问等通用工具，使 ClearAgent 能够编写并运行 PoC、检索环境信息，从而构造触发漏洞的具体输入。

**Key Relationships:**
- Binary Database `--[dependency]-->` Binary Language Server — *多格式二进制表示与元数据*
- Binary Language Server `--[dependency]-->` Binary Interface Tool Set — *工具实现支撑接口能力*
- Static Analysis Augmentations `--[dependency]-->` Binary Language Server — *静态分析语义元数据*
- ClearAgent Agent Controller `--[control]-->` LLM Reasoning Core — *系统提示与目标任务*
- Exploration Strategy Engine `--[control]-->` LLM Reasoning Core — *探索策略与阶段规划*
- LLM Reasoning Core `--[control]-->` Binary Interface Tool Set — *Query/Recover 工具调用*
- Binary Interface Tool Set `--[feedback]-->` Context Manager — *代码信息与摘要记录到上下文*
- Context Manager `--[dependency]-->` LLM Reasoning Core — *上下文与探索轨迹供推理使用*
- LLM Reasoning Core `--[control]-->` External System Tools — *PoC 构造与执行命令*
- External System Tools `--[feedback]-->` LLM Reasoning Core — *PoC 执行结果与运行时行为*
- External System Tools `--[verification]-->` ClearAgent Agent Controller — *漏洞触发与 PoC 级验证*

## 3. Evidence & Conclusions

**Setup:** 在 NYU CTF Benchmark 以及一个真实 IoT 固件上运行 ClearAgent，加载目标二进制到 Binary Database，通过预设 CWE 类型和系统提示启动 Agent，使用 GPT-4 / Claude 作为 LLM 核心，在启用 Binary Interface 工具和上下文管理的情况下执行多轮分析直至生成 PoC 级漏洞报告。
**Metrics:** 发现的真实漏洞数量, 成功生成 PoC 的漏洞比例, 在基准数据集上的任务完成情况
**Baselines:** 传统静态二进制分析工具, 基于 LLM 的非 agent 化二进制分析方案, 现有二进制分析 Agent（如 EnIGMA, IDA-Pro-MCP）

**Key Results:**
- [R1] **综合漏洞检测性能与可行性**: 在 NYU CTF Benchmark 和一个 IoT 固件上的初步实验表明，ClearAgent 能够在多个目标上定位可触发的漏洞并生成 PoC，展示出相对于现有方法的有前景潜力。

## 4. Limitations & Scope
- 当前评估规模有限，仅在 NYU CTF Benchmark 和一个 IoT 固件上进行了初步实验，尚不足以全面证明在大规模多样化真实软件上的泛化能力。
- 系统依赖于通用大模型的推理与上下文长度能力，如模型产生幻觉或上下文截断仍可能影响分析质量。
- 静态分析和翻译步骤本身仍受二进制信息缺失与不可精确问题制约，可能导致 IR 或伪 C 表示与真实行为存在偏差，从而影响后续推理。