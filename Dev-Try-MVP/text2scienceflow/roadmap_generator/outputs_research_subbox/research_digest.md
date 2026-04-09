# Research Digest

**ClearAgent: Agentic Binary Analysis for Effective Vulnerability Detection**  
Domain: security · security · Logic Type: System Architecture

## 1. Research Problem & Objective

**Background:** 静态二进制级漏洞检测对于在无法获得源代码的 COTS 软件安全至关重要。现有静态二进制分析一般通过翻译为中间表示并使用静态分析器或反编译供人工审查。

**Gap:** 传统静态二进制分析受二进制翻译不可判定性、复杂运行时语义以及静态分析本身（路径爆炸、有限上下文）限制，难以扩展到复杂真实二进制；基于 LLM 的现有方法又存在幻觉、属性提取不准和指导不足，且现有代理框架的二进制表示既不利于分析器也不利于 LLM。

**Objective:** 提出 ClearAgent 这一新的 agentic 二进制分析框架，提供同时对 LLM 与分析器友好的二进制接口和上下文管理策略，实现对真实世界二进制的有效漏洞定位与验证。


**Core Claims:**

- [C1] ClearAgent 通过统一的多格式二进制接口和上下文感知的代理策略，可以更有效地理解二进制语义并定位潜在漏洞，相比仅使用反汇编或伪 C 代码的代理具有更强的分析能力。 *(supported by: R1)*

- [C2] ClearAgent 能在候选漏洞点自动构造可触发缺陷的具体输入，从而验证漏洞的实际可利用性并生成带 PoC 的漏洞报告。 *(supported by: R2)*

- [C3] 在 NYU CTF Benchmark 和一个 IoT 固件上的初步实验表明，ClearAgent 在真实二进制分析任务中具有可行性和潜在优势。 *(supported by: R1, R2)*

## 2. Method Pipeline

**Module Components:**
1. **General-purpose LLMs with Tool Calling** `[M2]`  
  *In: 系统提示与探索策略, Binary Interface 工具说明, Binary Language Server 返回的代码/分析结果, Context Manager 提供的上下文轨迹 · Out: 对 Query 与 Recover 等工具的函数调用请求, 下一步探索决策（函数/基本块/全局变量）, 候选漏洞描述与利用思路, 对系统工具的调用以生成 PoC 和报告*  
  Mechanism: 基于 GPT-4、Claude 等通用 LLM，利用函数调用能力解析多种格式输出，并通过多轮交互进行 agent 式规划与反思。
2. **Static Analysis Engine & Metadata Annotator** `[M5]`  
  *In: 存储在 Binary Database 中的 LLVM IR, 分析配置（如敏感源、汇点定义） · Out: 指针别名与 points-to 关系元数据, 污点传播标记和数据流信息, 调用图和控制流图结构信息*  
  Mechanism: 在 LLVM IR 上高效执行静态分析算法，为指针、污点和结构信息打标签，以支持后续精细漏洞推理。
3. **Binary Language Server** `[M6]`  
  *In: LLM 发起的 Query/Recover 工具调用参数, Binary Database 中的多格式代码表示, Static Analysis Engine 生成的元数据 · Out: 函数级信息（签名、函数体、摘要、调用者/被调者）, 基本块信息（指令体、摘要、前驱/后继）, 全局变量信息（值、类型、引用位置、相关字符串）, 名称与类型恢复结果, 函数/基本块级自动摘要*  
  Mechanism: 实现 Query 与 Recover 等接口，在汇编、LLVM IR 和伪 C 之间保持精确映射，并附加指针与污点元数据，为 LLM 提供统一的可查询视图。
4. **Context Manager** `[M7]`  
  *In: Binary Language Server 返回的函数和基本块信息, LLM 的探索行为与历史工具调用记录 · Out: 按调用图记录的函数级探索轨迹, 按 CFG 记录的基本块级探索轨迹, 供 LLM 反思的上下文摘要与状态视图*  
  Mechanism: 围绕调用图和控制流图记录分析路径与摘要，结合经验策略实现上下文感知调度和自反思，以缓解上下文长度限制和迷路问题。

**Data Components:**
5. **System Prompt & Exploration Strategy** `[M1]`  
  *In: 问题描述（期望 CWE 类型、目标二进制）, 探索原则（DFS/BFS、前向/后向）, 分阶段顶层策略描述 · Out: LLM 的目标任务与分阶段推理指导, 对工具调用顺序的高层约束*  
  Mechanism: 使用链式思维提示对探索策略进行自然语言描述，将全局问题、阶段划分和遍历策略编码进系统提示。
6. **Binary Database** `[M3]`  
  *In: 原始二进制文件, 静态翻译配置与编译选项 · Out: 反汇编后的汇编代码, LLVM IR 表示, 按需生成的伪 C 代码, 跨二进制的代码与元数据视图*  
  Mechanism: 将导入的多个二进制静态翻译为汇编和 LLVM IR，并在需要时触发反编译，作为 Binary Interface 的持久化后端存储。

**Tool Components:**
7. **Static Binary Translator & Decompiler** `[M4]`  
  *In: 二进制指令流, 目标 ISA 与平台信息 · Out: 反汇编指令序列, LLVM IR 函数与基本块, 从 IR 反编译得到的伪 C 代码*  
  Mechanism: 采用现有静态翻译与反编译技术将二进制映射到结构化 LLVM IR，并在需要时生成伪 C 以供高层语义理解。
8. **System Tools for PoC and Reporting** `[M8]`  
  *In: LLM 生成的漏洞描述与利用思路, 目标固件或服务运行环境, 配置文件和外部文档 · Out: PoC 脚本与测试用例, 实际运行输出与崩溃/异常行为, 最终漏洞报告（含触发输入）*  
  Mechanism: 通过操作系统提供的文本编辑、文件系统、网络与终端工具执行 PoC、检查配置并收集运行时结果，以验证候选漏洞。

**Key Relationships:**
- System Prompt & Exploration Strategy `--[control]-->` General-purpose LLMs with Tool Calling — *系统提示与探索策略约束 LLM 行为*
- Binary Database `--[dependency]-->` Static Binary Translator & Decompiler — *提供原始二进制以生成多格式表示*
- Static Binary Translator & Decompiler `--[feedback]-->` Binary Database — *将汇编/IR/伪 C 存入数据库*
- Binary Database `--[dependency]-->` Static Analysis Engine & Metadata Annotator — *为静态分析提供 LLVM IR*
- Static Analysis Engine & Metadata Annotator `--[feedback]-->` Binary Database — *写回指针与污点等元数据*
- General-purpose LLMs with Tool Calling `--[control]-->` Binary Language Server — *发起 Query/Recover 调用*
- Binary Language Server `--[dependency]-->` Binary Database — *查询汇编、IR 与伪 C 表示*
- Binary Language Server `--[dependency]-->` Static Analysis Engine & Metadata Annotator — *获取 points-to 与污点元数据*
- Binary Language Server `--[feedback]-->` General-purpose LLMs with Tool Calling — *返回多格式代码与分析结果*
- Binary Language Server `--[feedback]-->` Context Manager — *记录摘要与探索轨迹*
- Context Manager `--[feedback]-->` General-purpose LLMs with Tool Calling — *提供上下文感知的探索状态与建议*
- General-purpose LLMs with Tool Calling `--[control]-->` System Tools for PoC and Reporting — *生成并执行 PoC 及报告相关系统调用*
- System Tools for PoC and Reporting `--[feedback]-->` General-purpose LLMs with Tool Calling — *返回 PoC 执行结果以确认漏洞*
- System Tools for PoC and Reporting `--[verification]-->` Binary Language Server — *用运行时结果验证基于静态接口的分析推断*

## 3. Evidence & Conclusions

**Setup:** 在 NYU CTF Benchmark 和一个真实 IoT 固件上运行 ClearAgent，使用 GPT-4/Claude 作为代理模型，通过 Binary Interface 对目标二进制进行自动探索与漏洞验证。
**Metrics:** 成功检测并验证的漏洞数量, 生成 PoC 的比例, 在复杂二进制上的分析可行性
**Baselines:** 仅使用反汇编与伪 C 的二进制分析代理, 传统静态二进制分析工具链

**Key Results:**
- [R1] **漏洞检测可行性**: 在 NYU CTF Benchmark 和 IoT 固件上能够完成端到端的自动二进制探索与候选漏洞定位，展示出对复杂真实目标的适用性。 (vs. 传统静态工具及仅基于反汇编/伪 C 的代理在同类任务上需要更多人工参与。)
- [R2] **漏洞验证能力**: 对于识别出的候选漏洞位置，ClearAgent 能够自动构造触发输入并生成 PoC 脚本，对部分目标成功复现异常行为并形成带 PoC 的漏洞报告。 (vs. 大多数现有 LLM 二进制分析工作停留在静态诊断阶段，缺乏系统化的 PoC 自动化生成。)

## 4. Limitations & Scope
- 当前评估仅在 NYU CTF Benchmark 和单个 IoT 固件上进行，尚未覆盖更大规模和多样化的工业级二进制。
- 依赖通用 LLM，在极大或高度混淆的二进制上仍可能受到上下文长度与推理稳定性的限制。
- 静态分析与翻译过程仍可能存在不精确之处，对最终漏洞结论带来影响，需要更多形式化验证或运行时监测补充。