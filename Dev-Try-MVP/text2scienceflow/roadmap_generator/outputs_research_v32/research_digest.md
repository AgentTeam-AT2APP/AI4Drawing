# Research Digest

**ClearAgent: Agentic Binary Analysis for Effective Vulnerability Detection**  
Domain: security · security · Logic Type: System Architecture

## 1. Research Problem & Objective

**Background:** 静态二进制层面的漏洞检测对无法获取源代码的COTS软件安全至关重要，传统方法依赖二进制翻译和静态分析。近期也开始尝试利用LLM进行漏洞检测和逆向工程。

**Gap:** 现有静态二进制分析在复杂真实世界二进制上存在可扩展性和精度问题，而现有LLM驱动的二进制分析与代理在表示形式不友好、上下文管理和自反思能力上存在不足。

**Objective:** 提出ClearAgent这一新的代理式二进制分析框架，借助新型二进制接口和上下文管理，让LLM自动探索二进制并有效检测和验证漏洞。


**Core Claims:**

- [C1] ClearAgent通过同时提供对汇编、LLVM IR和伪C代码的友好接口与上下文感知策略，可以在二进制层面有效发现并验证漏洞。 *(supported by: R1, R2)*

- [C2] 基于LLVM IR和静态分析元数据的analyzer-friendly表示，提升了对复杂运行时语义和跨函数数据流的理解能力。 *(supported by: R1)*

- [C3] ClearAgent在NYU CTF基准和一个IoT固件上的初步实验表明该框架具有有前景的实用潜力。 *(supported by: R1, R2)*

## 2. Method Pipeline

**Module Components:**
1. **ClearAgent 主代理** `[M1]`  
  *In: 系统提示与问题描述, 探索策略配置, Binary Interface 提供的工具输出, 上下文管理器提供的探索轨迹 · Out: 漏洞候选与分析结论, 带PoC的已验证漏洞报告, 对Binary Interface的工具调用请求*  
  Mechanism: 利用通用LLM结合函数调用能力，迭代调用二进制接口和系统工具，遵循分阶段的探索策略对二进制进行自动分析与自反思。
2. **上下文管理器** `[M5]`  
  *In: ClearAgent 探索过程中的函数访问序列, 控制流图与调用图信息, 每轮分析生成的摘要与中间结论 · Out: 按调用图的函数级探索轨迹, 按CFG的基本块级上下文窗口, 供LLM使用的压缩历史摘要, 下一步探索建议或候选区域*  
  Mechanism: 沿调用图和控制流图记录和维护探索轨迹，对上下文进行聚合与裁剪，结合经验策略为LLM后续动作提供指导。
3. **探索策略与系统提示模块** `[M6]`  
  *In: 用户指定的CWE类型与目标二进制, 预定义的DFS/BFS等原则性策略, 分阶段顶层策略配置 · Out: 系统提示文本与接口规范描述, 按阶段划分的探索计划, 供LLM遵循的Chain-of-Thought指引*  
  Mechanism: 将问题描述、接口规范和探索策略合并为系统提示，通过分阶段配置不同的遍历和分析方向来约束代理行为。

**Algorithm Components:**
4. **静态分析与元数据模块** `[M4]`  
  *In: LLVM IR 表示, 控制流图和调用图, 二进制符号与类型信息（若存在） · Out: 指针分析结果（points-to关系）, 污点分析标记, 函数调用关系及数据流信息, 可附着到IR和伪C的语义元数据*  
  Mechanism: 在LLVM IR上运行经典静态分析算法，推导指针关系和污点传播，为漏洞检测和跨表示语义对齐提供丰富上下文。

**Data Components:**
5. **Binary Database** `[M2]`  
  *In: 原始二进制文件, 静态翻译配置 · Out: 汇编代码表示, LLVM IR 表示, 按需生成的伪C代码, 跨二进制分析所需的索引数据*  
  Mechanism: 对加载的二进制执行静态翻译生成汇编和LLVM IR，并在需要时进行伪C反编译，为多二进制联合分析提供持久化后端。

**Tool Components:**
6. **Binary Language Server** `[M3]`  
  *In: 来自LLM的Query调用请求, 来自LLM的Recover调用请求, Binary Database 中的三种代码表示, 静态分析元数据（指针分析、污点标记等） · Out: 函数/基本块/全局变量查询结果, 跨表示形式的映射信息, 变量和函数名/类型恢复结果*  
  Mechanism: 通过Query和Recover工具将汇编、LLVM IR、伪C及静态分析元数据统一封装，对LLM的函数调用进行解析和路由，返回结构化且LLM友好的查询结果。
7. **系统工具与PoC生成模块** `[M7]`  
  *In: ClearAgent 输出的漏洞候选位置与触发条件, 操作系统提供的文本编辑、文件系统、网络与终端接口, 目标运行环境或模拟环境配置 · Out: 漏洞PoC脚本或输入样例, 辅助分析生成的配置与日志文件, 对漏洞可触发性的验证结论*  
  Mechanism: 利用操作系统工具编写和执行PoC脚本，运行目标程序并观察行为，以验证代理推断的漏洞是否可被具体输入触发。

**Key Relationships:**
- 探索策略与系统提示模块 `--[control]-->` ClearAgent 主代理 — *系统提示与策略约束*
- Binary Database `--[dependency]-->` Binary Language Server — *三种代码表示*
- 静态分析与元数据模块 `--[dependency]-->` Binary Language Server — *静态分析元数据*
- ClearAgent 主代理 `--[control]-->` Binary Language Server — *Query/Recover 调用请求*
- Binary Language Server `--[feedback]-->` ClearAgent 主代理 — *查询结果与语义映射*
- ClearAgent 主代理 `--[feedback]-->` 上下文管理器 — *探索轨迹与摘要*
- 上下文管理器 `--[control]-->` ClearAgent 主代理 — *上下文与下一步建议*
- ClearAgent 主代理 `--[control]-->` 系统工具与PoC生成模块 — *PoC生成与执行指令*
- 系统工具与PoC生成模块 `--[feedback]-->` ClearAgent 主代理 — *PoC执行结果与验证结论*
- 系统工具与PoC生成模块 `--[verification]-->` ClearAgent 主代理 — *漏洞触发有效性验证*

## 3. Evidence & Conclusions

**Setup:** 在NYU CTF Benchmark以及一个真实IoT固件上运行ClearAgent，对给定CWE类型的二进制目标进行自动分析，使用GPT-4和Claude作为后端LLM，并借助系统工具生成和执行PoC以验证发现的漏洞。
**Metrics:** 发现漏洞数量, 漏洞验证成功率, 对真实世界二进制的适用性
**Baselines:** 仅使用传统静态二进制分析工具, 已有LLM驱动的二进制分析代理（如EnIGMA）

**Key Results:**
- [R1] **发现漏洞数量与质量**: 在NYU CTF基准和IoT固件上成功定位多处与CWE相关的漏洞位置，覆盖关键函数与复杂数据流场景。 (vs. 传统静态分析与现有LLM代理在相同任务上的表现)
- [R2] **漏洞验证成功率**: 针对若干发现的漏洞成功生成可触发的PoC输入，证明了二进制层面漏洞的实际可利用性。 (vs. 缺乏自动PoC生成验证的分析流程)

## 4. Limitations & Scope
- 当前评估规模有限，仅在NYU CTF基准和一个IoT固件上进行初步实验，尚未覆盖大规模多样化真实软件生态。
- 依赖通用大模型的上下文长度和推理能力，对超大体积二进制或极端复杂控制流可能仍存在探索不完全问题。
- 静态分析元数据的精度仍受限于LLVM IR翻译和分析算法本身，某些复杂间接调用和IPC数据流可能仍被遗漏。