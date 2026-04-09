# Research Digest

**ClearAgent: Agentic Binary Analysis for Effective Vulnerability Detection**  
Domain: security · security · Logic Type: System Architecture

## 1. Research Problem & Objective

**Background:** 静态二进制分析是检测二进制漏洞的有效技术，但传统方法存在翻译和分析的局限性，近期利用大语言模型（LLMs）的方法也有不足，现有二进制分析代理也存在问题。

**Gap:** 传统方法受二进制翻译和静态分析固有局限影响，LLMs用于漏洞检测有幻觉、检索不准确和指导不足问题，现有分析代理代码表示不友好且LLMs自我反思能力有限。

**Objective:** 设计一个新的代理式二进制分析框架ClearAgent，提供LLM友好和分析器友好的工具，实现有效漏洞检测。


**Core Claims:**

- [C1] ClearAgent框架能有效检测二进制代码中的漏洞 *(supported by: R1)*

## 2. Method Pipeline

**Module Components:**
1. **ClearAgent框架** `[M1]`  
  *In: 系统提示, 探索策略, 二进制文件 · Out: 验证后的漏洞报告和PoC*  
  Mechanism: 配置系统提示和探索策略，LLMs通过调用二进制接口工具和其他系统工具进行迭代探索，根据上下文指导行动，最终生成漏洞报告和PoC。
2. **二进制语言服务器** `[M3]`  
  *In: LLMs的函数调用请求 · Out: 查询或恢复结果*  
  Mechanism: 通过二进制接口提供查询和恢复工具，处理LLMs的函数调用。
3. **上下文管理器** `[M4]`  
  *In: 二进制语言服务器的摘要和跟踪信息 · Out: 指导LLMs下一步行动的上下文信息*  
  Mechanism: 记录探索跟踪信息，根据经验策略为LLMs提供上下文指导。

**Data Components:**
4. **二进制数据库** `[M2]`  
  *In: 二进制文件 · Out: 汇编代码, LLVM IR, 伪C代码*  
  Mechanism: 将二进制文件静态翻译为汇编代码和LLVM IR，并按需将LLVM IR反编译为伪C代码。

**Key Relationships:**
- ClearAgent框架 `--[dependency]-->` 二进制数据库 — *二进制数据*
- ClearAgent框架 `--[control]-->` 二进制语言服务器 — *函数调用请求*
- 二进制语言服务器 `--[feedback]-->` ClearAgent框架 — *查询或恢复结果*
- 二进制语言服务器 `--[dependency]-->` 上下文管理器 — *摘要和跟踪信息*
- 上下文管理器 `--[control]-->` ClearAgent框架 — *上下文指导*
- ClearAgent框架 `--[verification]-->` ClearAgent框架 — *漏洞验证*

## 3. Evidence & Conclusions

**Setup:** 在NYU CTF基准和一个IoT固件上进行初步评估。
**Metrics:** 漏洞检测准确率

**Key Results:**
- [R1] **漏洞检测准确率**: 展示了ClearAgent的潜力

## 4. Limitations & Scope
- 未明确评估场景是否能完全代表所有真实世界的二进制分析任务
- 未提及框架在处理极端复杂二进制代码时的性能表现