# Research Digest

**ClearAgent: Agentic Binary Analysis for Effective Vulnerability Detection**  
Domain: security · security · Logic Type: System Architecture

## 1. Research Problem & Objective

**Background:** 静态二进制层面的漏洞检测对缺乏源代码的 COTS 软件安全至关重要。传统静态二进制分析依赖二进制翻译和静态分析，在处理复杂真实世界二进制时存在可扩展性和精度问题。近期基于 LLM 的漏洞检测方法虽然涌现，但仍面临幻觉、代码属性获取不准和指导不足等问题。

**Gap:** 现有静态分析器受限于不可精确的二进制翻译、难以处理复杂运行时语义以及路径爆炸等分析瓶颈；现有二进制分析 LLM agent 使用的代码表示既不“分析器友好”也不“LLM 友好”，缺乏上下文管理和有效引导。

**Objective:** 提出 ClearAgent，一个带有新型二进制接口的 agentic 二进制分析框架，使 LLM 能在汇编、LLVM IR 和伪 C 代码之间协同分析，并通过上下文感知的探索策略高效发现并验证二进制漏洞。


**Core Claims:**

- [C1] ClearAgent 通过统一的二进制接口和 LLVM IR 为中心的多表示支持，实现了同时对 LLM 友好和分析器友好的二进制语义理解。

- [C2] ClearAgent 的上下文管理和阶段化探索策略可以有效引导 LLM 在大规模二进制中进行函数级和基本块级的系统探索，从而定位潜在漏洞点。

- [C3] ClearAgent 能够对候选漏洞位置自动构造输入并生成含 PoC 的漏洞报告，从而对漏洞存在性进行一定程度的验证，并在 NYU CTF Benchmark 与一个 IoT 固件上展示出有前景的效果。

## 2. Method Pipeline

**Module Components:**
1. **通用 LLM 引擎** `[M2]`  
  *In: 系统提示词和当前上下文, Binary Interface 工具描述, 上下文管理器返回的探索轨迹与摘要 · Out: 对 Query/Recover 等工具的函数调用请求, 对二进制语义的解释与推理结果, 下一步探索和分析决策, 最终漏洞报告和 PoC 草稿*  
  Mechanism: 使用 GPT-4、Claude 等通用大模型理解汇编、LLVM IR、伪 C 代码和 DOT 图，通过函数调用模式驱动二进制接口工具并执行链式推理。
2. **Context Manager** `[M9]`  
  *In: LLM 通过 Binary Language Server 得到的函数和基本块信息, 历史 Query/Recover 调用轨迹, 阶段化探索策略的状态 · Out: 当前调用图路径上的函数序列, 当前 CFG 上的基本块序列, 浓缩后的探索摘要和上下文视图*  
  Mechanism: 以调用图和控制流图为骨架记录探索轨迹，对已访问函数和基本块进行总结，利用“经验驱动”策略帮助 LLM 选择下一步分析目标并缓解上下文长度限制。
3. **漏洞报告与 PoC 生成模块** `[M11]`  
  *In: LLM 对潜在漏洞的分析结果, 系统工具层生成和执行 PoC 的反馈, 上下文管理器提供的调用路径与数据流信息 · Out: 结构化漏洞报告, 可触发漏洞的具体输入或 PoC 代码, 对漏洞存在性的验证结论*  
  Mechanism: 根据 LLM 推理与外部工具执行结果，组织形成最终的漏洞描述、位置、触发条件和 PoC，从而对漏洞进行实证验证。

**Algorithm Components:**
4. **静态翻译与反编译流水线** `[M4]`  
  *In: 原始二进制文件 · Out: 汇编代码, LLVM IR 表示, 伪 C 代码*  
  Mechanism: 将二进制反汇编为汇编，再转换为 LLVM IR，并在需要时对 IR 进行反编译生成伪 C 代码，形成多层次可分析表示。
5. **静态分析与语义注释模块** `[M8]`  
  *In: LLVM IR 表示, Binary Database 中的结构化程序信息 · Out: 指针分析/points-to 关系, 污点标记与数据流信息, 附着在 IR 与伪 C 上的语义元数据*  
  Mechanism: 在 LLVM IR 上执行高效的静态分析算法，生成 points-to 关系和污点信息，并将这些元数据附加到中间表示以增强可分析性。

**Data Components:**
6. **System Prompt 与 Exploration Strategy** `[M1]`  
  *In: 目标二进制信息, 预期 CWE 类型, 策略配置（DFS/BFS、前向/后向、分阶段策略） · Out: 聚合后的系统提示词, 链式思维形式的探索计划*  
  Mechanism: 将问题描述与接口规范和探索策略组合成 LLM 的系统指令，并用 Chain-of-Thought 明示分阶段搜索与分析步骤。
7. **Binary Database** `[M3]`  
  *In: 输入二进制文件, 来自静态翻译器的汇编与 LLVM IR · Out: 持久化的汇编代码表示, LLVM IR 表示, 按需生成的伪 C 代码, 跨二进制的索引与元数据*  
  Mechanism: 对加载的多个二进制执行静态翻译并存储汇编和 LLVM IR，按需触发反编译生成伪 C，实现跨二进制联合分析的数据后端。

**Tool Components:**
8. **Binary Language Server** `[M5]`  
  *In: LLM 的函数调用请求, Binary Database 中的多种代码表示及其映射关系 · Out: Query/Recover 工具的返回结果, 函数/基本块/全局变量的语义元数据, 跨表示的映射信息（汇编 ↔ IR ↔ 伪 C）*  
  Mechanism: 实现二进制接口的服务端逻辑，围绕 LLVM IR 执行静态分析和元数据查询，并维护三种表示之间的映射以支持低层与高层分析。
9. **Query 工具集** `[M6]`  
  *In: 目标函数名或地址, 目标基本块标识, 全局变量标识 · Out: 函数签名、函数体、调用者/被调者列表、函数摘要, 基本块代码、摘要及前驱/后继信息, 全局变量值、类型、引用位置以及相关字符串信息*  
  Mechanism: 基于 LLVM IR 和辅助静态分析返回高结构化信息，如调用图、控制流图和变量引用，以支持 LLM 进行精细语义分析。
10. **Recover 工具集** `[M7]`  
  *In: 函数/局部变量/全局变量的当前表示或类型信息 · Out: 恢复后的函数名和变量名, 恢复或推断的类型信息*  
  Mechanism: 利用静态分析元数据和 LLM 提示，对无名符号进行命名恢复和类型推断，从而缩小二进制与高级语义之间的差距。
11. **系统工具层（文件/终端/网络等）** `[M10]`  
  *In: LLM 的操作请求, 候选漏洞位置及输入条件, PoC 代码草稿 · Out: PoC 脚本和测试用例, 配置文件和外部资源内容, 对二进制或环境的测试反馈（如运行结果）*  
  Mechanism: 通过操作系统提供的编辑、文件系统、网络与终端工具，支持 LLM 实现 PoC 编写、配置搜索及环境交互等辅助分析任务。

**Key Relationships:**
- 静态翻译与反编译流水线 `--[dependency]-->` Binary Database — *汇编与 LLVM IR 生成并写入数据库*
- Binary Database `--[dependency]-->` Binary Language Server — *提供多表示二进制数据*
- 静态分析与语义注释模块 `--[dependency]-->` Binary Language Server — *points-to 和污点元数据附加到 IR*
- System Prompt 与 Exploration Strategy `--[control]-->` 通用 LLM 引擎 — *系统提示与探索策略约束 LLM 行为*
- 通用 LLM 引擎 `--[control]-->` Binary Language Server — *通过函数调用驱动 Query/Recover 工具*
- Binary Language Server `--[control]-->` Query 工具集 — *转发函数/基本块/全局变量查询*
- Binary Language Server `--[control]-->` Recover 工具集 — *转发名称与类型恢复请求*
- Query 工具集 `--[feedback]-->` 通用 LLM 引擎 — *返回结构化代码与图信息*
- Recover 工具集 `--[feedback]-->` 通用 LLM 引擎 — *返回恢复的名称和类型信息*
- Binary Language Server `--[feedback]-->` Context Manager — *记录查询结果与探索轨迹*
- Context Manager `--[feedback]-->` 通用 LLM 引擎 — *提供上下文摘要与下一步建议*
- 通用 LLM 引擎 `--[control]-->` 系统工具层（文件/终端/网络等） — *发起 PoC 编写与环境操作请求*
- 系统工具层（文件/终端/网络等） `--[feedback]-->` 通用 LLM 引擎 — *返回 PoC 执行反馈与外部信息*
- 通用 LLM 引擎 `--[control]-->` 漏洞报告与 PoC 生成模块 — *触发漏洞报告与 PoC 的汇总生成*
- 系统工具层（文件/终端/网络等） `--[dependency]-->` 漏洞报告与 PoC 生成模块 — *提供 PoC 实验结果用于验证*
- 漏洞报告与 PoC 生成模块 `--[feedback]-->` 通用 LLM 引擎 — *反馈已验证漏洞信息以更新推理*
- Query 工具集 `--[dependency]-->` 漏洞报告与 PoC 生成模块 — *函数/基本块信息支撑漏洞定位与描述*
- Context Manager `--[dependency]-->` 漏洞报告与 PoC 生成模块 — *调用路径和 CFG 上下文用于构造攻击向量*
- 通用 LLM 引擎 `--[verification]-->` Binary Database — *基于数据库内容进行逻辑检查与漏洞搜索*
- 漏洞报告与 PoC 生成模块 `--[verification]-->` Binary Database — *通过 PoC 运行结果验证数据库中的代码是否存在漏洞*

## 3. Evidence & Conclusions

**Setup:** 作者计划在 NYU CTF Benchmark 以及一个 IoT 固件上对 ClearAgent 进行初步评估，用以测试其在真实与类真实场景下的二进制漏洞检测能力。
**Metrics:** 漏洞检测成功率, PoC 生成与验证成功数量, 分析时长与探索效率
**Baselines:** 传统静态二进制分析器, 现有二进制分析 LLM agent（如 EnIGMA、IDA-Pro-MCP）

**Key Results:**
- [R1] **整体效果**: 论文摘要中仅声称在 NYU CTF Benchmark 和一个 IoT 固件上展示出“有前景的潜力”，未给出具体数值。

## 4. Limitations & Scope
- 当前工作仅为初步评估，缺乏大规模真实工业二进制上的系统实验和量化对比结果。
- PoC 构造和漏洞验证依赖外部系统工具与运行环境，可能受环境配置和执行权限限制。
- 对复杂运行时语义和跨进程数据流的理解仍主要依赖静态分析与 LLM 推理，可能在高度动态场景下失效。
- LLM 的上下文长度与推理稳定性仍然是瓶颈，虽然引入上下文管理，但在极大规模项目上可能仍不充分。

## Consistency Notes
- Unresolved/inconsistent terms: Binary Language Server/Binary Interface/agentic tools 命名在文中略有交替使用，需要统一为 Binary Language Server 与其 Query/Recover 工具集