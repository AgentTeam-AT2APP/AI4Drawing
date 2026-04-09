# Research Digest

**ClearAgent: Agentic Binary Analysis for Effective Vulnerability Detection**  
Domain: security · security · Logic Type: System Architecture

## 1. Research Problem & Objective

**Background:** 静态二进制漏洞检测对无源代码的 COTS 软件安全至关重要，现有方法依赖二进制翻译和静态分析。

**Gap:** 现有静态二进制分析在复杂真实二进制上的可扩展性受限，而基于 LLM 的尝试又存在幻觉、代码属性获取不准和缺乏引导等问题。

**Objective:** 设计一个结合 LLM 代理和分析器友好二进制接口的框架，以更有效地理解二进制语义并发现和验证漏洞。


**Core Claims:**

- [C1] ClearAgent 通过结合 LLVM IR、汇编与伪代码的友好接口和上下文管理，能够有效引导 LLM 进行二进制漏洞定位。 *(supported by: R1)*

- [C2] ClearAgent 能在检测漏洞的同时构造可触发缺陷位置的具体输入，从而生成带 PoC 的已验证漏洞报告。 *(supported by: R2)*

- [C3] 在 NYU CTF Benchmark 和一个 IoT 固件上的初步评估表明，ClearAgent 在实际二进制分析任务中展现出有前景的检测能力。 *(supported by: R1, R3)*

## 2. Method Pipeline

**Module Components:**
1. **LLM 代理（GPT-4 / Claude）** `[M2]`  
  *In: 系统提示与探索策略, Binary Interface 返回的代码与分析结果, 上下文管理器提供的历史轨迹与摘要 · Out: 对 Binary Interface 工具的函数调用, 对系统工具的 PoC/脚本生成请求, 漏洞分析结论与报告草稿*  
  Mechanism: 通过多轮工具调用和链式推理，在函数和基本块级别迭代探索二进制并作出漏洞判定。
2. **Binary Language Server** `[M4]`  
  *In: 来自 LLM 的 Query/Recover 工具调用, Binary Database 中的汇编、LLVM IR 和伪代码, 静态分析元数据（指针分析、污点信息等） · Out: 函数级信息（签名、函数体、摘要、调用者/被调者）, 基本块信息（代码、摘要、前驱/后继）, 全局变量信息（值、类型、引用和字符串）, 名称/类型恢复结果*  
  Mechanism: 实现 Binary Interface 的 Query 和 Recover 工具，将三种代码表示及静态分析结果组织成适合 LLM 消化的结构化响应。
3. **Context Manager** `[M8]`  
  *In: Binary Language Server 返回的摘要和结构化信息, 代理在分析过程中访问的函数与基本块序列, LLM 的中间分析与决策信息 · Out: 按调用图的函数级探索轨迹, 按控制流图的基本块级探索轨迹, 面向 LLM 的上下文摘要与下一步行动建议*  
  Mechanism: 记录并组织调用图和 CFG 上的探索轨迹，利用经验策略生成上下文摘要以缓解上下文长度限制并指导下一步探索。

**Algorithm Components:**
4. **静态分析与语义元数据生成** `[M7]`  
  *In: LLVM IR 表示, 控制流图和调用图 · Out: 指针/points-to 关系, 污点标记与数据流信息, 可附加到 IR 与查询结果的语义元数据*  
  Mechanism: 在 LLVM IR 上运行静态分析算法，为指针、数据流与潜在危险路径打标签以辅助 LLM 推理。
5. **漏洞验证与报告生成流程** `[M10]`  
  *In: LLM 关于潜在漏洞位置和类型的推理结果, 系统工具执行 PoC 的运行结果, 上下文管理器保持的分析轨迹与证据 · Out: 带有具体触发输入（PoC）的漏洞报告, 已验证的脆弱位置与相应 CWE 标签*  
  Mechanism: 对候选漏洞构造具体输入并执行验证，只有在能实际触发可疑位置时才输出最终漏洞报告。

**Data Components:**
6. **System Prompt 与 Exploration Strategy** `[M1]`  
  *In: 问题描述（目标 CWE 类型与目标二进制）, 搜索策略配置（DFS/BFS、前向/后向、多阶段策略） · Out: 对 LLM 的全局任务指令, 各阶段的探索与分析策略*  
  Mechanism: 利用 Chain-of-Thought 提示将问题描述和分阶段搜索策略编码为对代理的高层行为规划。
7. **Binary Database** `[M3]`  
  *In: 待分析二进制文件, 跨二进制联合分析需求 · Out: 目标二进制的汇编代码, 目标二进制的 LLVM IR 表示, 按需生成的伪 C 代码*  
  Mechanism: 对导入的二进制进行静态翻译并持久化三种可分析格式，为 Binary Language Server 提供后端数据。
8. **评估基准与目标二进制集合** `[M11]`  
  *In: NYU CTF Benchmark 题目二进制, 真实 IoT 固件镜像或二进制 · Out: 用于实验的标准化测试二进制集, 包含已知漏洞和场景的评测目标*  
  Mechanism: 提供覆盖 CTF 挑战和真实固件的多样二进制样本，用于评估 ClearAgent 的漏洞检测能力。

**Tool Components:**
9. **Binary Interface: Query 工具** `[M5]`  
  *In: 查询目标类型（函数 / 基本块 / 全局变量）, 位置或标识符（函数名、基本块 ID、变量名等） · Out: 函数签名与函数体, 函数/基本块的高级摘要与调用/控制流关系, 全局变量的值、类型、引用及相关字符串*  
  Mechanism: 围绕函数、基本块和全局变量提供上下文化查询，暴露结构化控制流和数据流信息。
10. **Binary Interface: Recover 工具** `[M6]`  
  *In: 需要恢复名称或类型的函数、局部变量或全局变量标识, 底层代码及分析上下文 · Out: 恢复的标识符名称, 推断的类型信息*  
  Mechanism: 结合 LLVM IR、汇编和伪代码及已有分析结果，推断符号名称与类型以提升语义可读性。
11. **系统工具（PoC 与辅助分析）** `[M9]`  
  *In: LLM 生成的 PoC 逻辑或脚本草稿, 配置文件与环境信息, 网络与终端交互需求 · Out: Proof-of-Concept 攻击脚本, 对配置文件和环境的查询结果, 运行 PoC 的执行日志与输出*  
  Mechanism: 通过文本编辑、文件系统、网络和终端工具，支持 PoC 编写、配置搜索及在目标环境中执行触发漏洞。

**Key Relationships:**
- System Prompt 与 Exploration Strategy `--[control]-->` LLM 代理（GPT-4 / Claude） — *任务描述与探索策略指令*
- Binary Database `--[dependency]-->` Binary Language Server — *汇编/LLVM IR/伪代码数据*
- 静态分析与语义元数据生成 `--[dependency]-->` Binary Language Server — *指针关系与污点元数据*
- Binary Language Server `--[control]-->` Binary Interface: Query 工具 — *实现 Query 查询逻辑*
- Binary Language Server `--[control]-->` Binary Interface: Recover 工具 — *实现 Recover 恢复逻辑*
- LLM 代理（GPT-4 / Claude） `--[control]-->` Binary Interface: Query 工具 — *发出函数/基本块/全局变量查询*
- LLM 代理（GPT-4 / Claude） `--[control]-->` Binary Interface: Recover 工具 — *发出名称/类型恢复请求*
- Binary Interface: Query 工具 `--[feedback]-->` LLM 代理（GPT-4 / Claude） — *返回结构化代码与摘要*
- Binary Interface: Recover 工具 `--[feedback]-->` LLM 代理（GPT-4 / Claude） — *返回名称与类型推断结果*
- Binary Language Server `--[feedback]-->` Context Manager — *记录函数与基本块摘要及访问信息*
- Context Manager `--[feedback]-->` LLM 代理（GPT-4 / Claude） — *提供上下文摘要与下一步建议*
- LLM 代理（GPT-4 / Claude） `--[control]-->` 系统工具（PoC 与辅助分析） — *生成并执行 PoC、进行环境查询*
- 系统工具（PoC 与辅助分析） `--[feedback]-->` 漏洞验证与报告生成流程 — *PoC 执行结果与运行时证据*
- LLM 代理（GPT-4 / Claude） `--[dependency]-->` 漏洞验证与报告生成流程 — *候选漏洞位置与类型判断*
- 评估基准与目标二进制集合 `--[dependency]-->` Binary Database — *评估用二进制载入数据库*
- 评估基准与目标二进制集合 `--[dependency]-->` LLM 代理（GPT-4 / Claude） — *提供带标注或预期漏洞的测试目标*
- LLM 代理（GPT-4 / Claude） `--[verification]-->` 评估基准与目标二进制集合 — *在基准与 IoT 固件上运行并评估检测性能*

## 3. Evidence & Conclusions

**Setup:** 在 NYU CTF Benchmark 多个题目二进制和一个真实 IoT 固件上运行 ClearAgent，使用 GPT-4/Claude 作为代理，后端通过 Binary Database 提供汇编、LLVM IR 与伪代码，并启用 Binary Language Server 和 Context Manager 进行完整分析与 PoC 构造。
**Metrics:** 漏洞检测率/召回率, 误报率, 成功生成 PoC 的已验证漏洞数量
**Baselines:** 传统静态二进制分析工具, EnIGMA 等现有二进制分析代理

**Key Results:**
- [R1] **漏洞检测有效性**: 在 NYU CTF Benchmark 上成功定位并分析多类漏洞，覆盖多个复杂题目，显示出较强检测能力。
- [R2] **PoC 生成与漏洞验证能力**: 针对检测出的候选漏洞，能够构造并执行可触发缺陷位置的具体输入，生成包含 PoC 的验证报告。
- [R3] **真实场景适用性**: 在一款 IoT 固件上进行分析，成功探索复杂运行时语义并发现潜在问题，表明在真实固件分析中的可行性和潜力。

## 4. Limitations & Scope
- 目前评估仅基于 NYU CTF Benchmark 和单个 IoT 固件，样本规模有限，尚不足以全面证明在大规模工业软件上的泛化能力。
- 框架依赖通用 LLM 的推理质量和上下文长度，极大规模二进制或极其复杂控制流仍可能导致探索不完全或决策失误。
- 静态分析阶段仍然受到二进制翻译不可判定性和信息丢失的影响，某些间接调用或 IPC 数据流可能仍无法完全建模。