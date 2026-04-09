# Research Digest

**ClearAgent: Agentic Binary Analysis for Effective Vulnerability Detection**  
Domain: security · security · Logic Type: System Architecture

## 1. Research Problem & Objective

**Background:** 静态二进制分析是检测二进制文件漏洞的有效技术，但传统方法存在局限性，且直接利用大语言模型进行二进制漏洞检测也不准确，现有二进制分析代理也有不足。

**Gap:** 传统方法受二进制翻译和静态分析的固有局限，难以扩展到复杂的真实世界二进制文件；直接用大语言模型存在幻觉、代码属性检索不准确和缺乏指导的问题；现有二进制分析代理的二进制代码表示不友好，且大语言模型自我反思能力有限。

**Objective:** 设计一个新的代理式二进制分析框架ClearAgent，提供LLM友好和分析器友好的工具，以促进对二进制代码语义的理解和有效漏洞检测。


**Core Claims:**

- [C1] ClearAgent能有效检测二进制文件中的漏洞 *(supported by: R1)*

## 2. Method Pipeline

**Module Components:**
1. **ClearAgent框架** `[M1]`  
  *In: 系统提示, 探索策略 · Out: 验证后的漏洞报告及PoC*  
  Mechanism: 配置系统提示和探索策略，LLM通过迭代调用二进制接口工具进行分析，最终生成报告。
2. **Binary Language Server** `[M4]`  
  *In: LLM的函数调用请求 · Out: 查询结果, 恢复结果*  
  Mechanism: 提供Query和Recover工具，处理LLM的函数调用。
3. **Context Manager** `[M5]`  
  *In: 分析摘要, 探索轨迹 · Out: 指导信息*  
  Mechanism: 记录分析摘要和探索轨迹，为LLM的下一步行动提供指导。

**Data Components:**
4. **Binary Database** `[M3]`  
  *In: 二进制文件 · Out: 汇编代码, LLVM IR, 伪C代码*  
  Mechanism: 存储分析过的二进制文件，将二进制文件静态转换为汇编代码和LLVM IR，按需将LLVM IR反编译为伪C代码。

**Tool Components:**
5. **LLM** `[M2]`  
  *In: 二进制接口输出 · Out: 分析结果*  
  Mechanism: 理解接口输出，支持函数调用，通过迭代交互进行分析。

**Key Relationships:**
- ClearAgent框架 `--[control]-->` LLM — *配置与调用*
- LLM `--[dependency]-->` Binary Language Server — *函数调用请求*
- Binary Language Server `--[feedback]-->` LLM — *查询与恢复结果*
- Binary Language Server `--[dependency]-->` Binary Database — *数据查询*
- Binary Language Server `--[dependency]-->` Context Manager — *记录摘要与轨迹*
- Context Manager `--[control]-->` LLM — *行动指导*
- LLM `--[feedback]-->` ClearAgent框架 — *分析结果*

## 3. Evidence & Conclusions

**Setup:** 在NYU CTF基准和一个物联网固件上进行初步评估。
**Metrics:** 漏洞检测准确率

**Key Results:**
- [R1] **漏洞检测准确率**: 待补充

## 4. Limitations & Scope
- 论文未提及评估的具体细节和更多实际场景的测试情况