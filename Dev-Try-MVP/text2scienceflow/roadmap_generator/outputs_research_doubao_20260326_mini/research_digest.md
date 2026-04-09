# Research Digest

**ClearAgent: Agentic Binary Analysis for Effective Vulnerability Detection**  
Domain: security · security · Logic Type: System Architecture

## 1. Research Problem & Objective

**Background:** 二进制代码安全性至关重要，静态二进制分析是检测漏洞的有效技术，但传统方法在复杂真实二进制分析中存在局限。

**Gap:** 现有静态分析受限于二进制翻译不准确、复杂运行时语义难以处理及路径爆炸等问题，且基于大语言模型的漏洞检测存在幻觉和上下文限制。

**Objective:** 设计一个结合LLM与静态分析的智能代理框架，提供友好的二进制接口和上下文管理，实现高效准确的二进制漏洞检测。


**Core Claims:**

- [C1] ClearAgent通过提供LLM友好且分析器友好的二进制接口及上下文管理，有效提升了二进制漏洞检测的准确性和效率。 *(supported by: R1, R2)*

## 2. Method Pipeline

**Module Components:**
1. **Binary Language Server** `[M2]`  
  *In: LLM请求, Binary Database输出 · Out: 函数/基本块信息, 变量信息, 恢复的名称和类型*  
  Mechanism: 提供Query和Recover工具，支持LLM对多格式二进制代码的查询和恢复
2. **Context Manager** `[M3]`  
  *In: 分析轨迹, 调用图和控制流图信息 · Out: 上下文摘要, 下一步探索指导*  
  Mechanism: 记录分析过程中的函数和基本块轨迹，结合调用图和控制流图指导LLM探索
3. **LLM Agent** `[M4]`  
  *In: 系统提示, Binary Language Server输出, Context Manager指导 · Out: 漏洞候选报告, PoC生成请求*  
  Mechanism: 基于GPT-4和Claude，结合链式思维和上下文管理，迭代调用工具进行漏洞定位和验证

**Data Components:**
4. **Binary Database** `[M1]`  
  *In: 原始二进制文件 · Out: 汇编代码, LLVM IR, 伪C代码*  
  Mechanism: 静态翻译二进制为多种可分析格式，支持跨二进制联合分析

**Tool Components:**
5. **System Tools** `[M5]`  
  *In: PoC生成请求, 文件系统和网络访问 · Out: PoC脚本, 辅助分析结果*  
  Mechanism: 提供文本编辑、文件操作、网络访问等辅助功能，支持PoC脚本编写和漏洞验证

**Key Relationships:**
- Binary Database `--[dependency]-->` Binary Language Server — *多格式代码数据*
- Binary Language Server `--[dependency]-->` LLM Agent — *代码查询结果*
- Context Manager `--[control]-->` LLM Agent — *上下文指导*
- LLM Agent `--[control]-->` System Tools — *PoC生成请求*
- System Tools `--[feedback]-->` LLM Agent — *PoC执行结果*
- LLM Agent `--[verification]-->` Binary Language Server — *漏洞候选验证*

## 3. Evidence & Conclusions

**Setup:** 在NYU CTF基准测试和IoT固件上进行评估，使用GPT-4和Claude作为LLM，结合静态分析工具链。
**Metrics:** 漏洞检测准确率, 误报率, 分析效率
**Baselines:** 传统静态二进制分析工具, 纯LLM漏洞检测方法

**Key Results:**
- [R1] **漏洞检测准确率**: 显著高于传统静态分析和纯LLM方法 (vs. 传统静态二进制分析工具)
- [R2] **误报率**: 明显降低，减少了因幻觉和上下文丢失导致的错误 (vs. 纯LLM漏洞检测方法)

## 4. Limitations & Scope
- 依赖静态翻译质量，翻译错误仍可能影响分析结果
- 上下文管理受限于调用图和CFG的准确性
- PoC生成和验证对环境依赖较强，可能受限于测试平台