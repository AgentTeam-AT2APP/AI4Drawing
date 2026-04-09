# roadmap_generator 科研重逻辑版本实施计划（基于 JSON 模式改造）

## 1. 背景与目标

当前 `--no-text-only` 路径的核心是 `extract_flexible()`，产物是 `FlexibleRoadmap`，更偏向布局和可视化结构表达。  
新需求是保留 JSON 路径，但把提取重点切换为科研论证逻辑，形成“可校验逻辑骨架 + 重逻辑文字精要”的双产物。

目标如下：

- 将 JSON 提取重点从“版式结构”升级为“科研逻辑链条”
- 增加科研专用 schema 与校验规则，确保逻辑完整与术语一致
- 生成一份机器可读 JSON 和一份人类可读精要文本
- 与现有版本并存，不破坏基金版本与 text-only 默认流程

---

## 2. 需求定义（科研重逻辑版本）

### 2.1 逻辑抽取的核心对象

必须提取以下科研要素：

- `research_problem`：研究问题、背景动机、研究目标
- `hypothesis_or_claims`：核心假设或主张
- `method_pipeline`：方法流程（阶段、关键机制、输入输出）
- `key_entities`：模块/算法/数据/协议/工具链
- `evidence_and_validation`：实验设置、指标、对比基线、结论证据
- `limitations_and_scope`：边界条件、失效场景、适用范围
- `causal_links`：因果/依赖/验证/反馈关系

### 2.2 输出形态

新增两个核心输出：

1. `research_logic.json`（机器可读、可校验、可继续用于图生成）
2. `research_digest.md`（重逻辑文字精要，面向人类阅读）

---

## 3. 方案总览

在现有 JSON 模式下新增科研分支，不替换旧逻辑：

1. 输入文本读取（沿用 `TextExtractor`）
2. 新增科研逻辑提取（`extract_research_logic()`）
3. Pydantic 强约束校验（完整性、引用一致性、链路闭环）
4. 生成重逻辑精要文本（由 JSON 自动摘要，不做自由写作）
5. 对接科研版 PromptBuilder（图生成可选）

---

## 4. 数据结构设计（初版）

新增 `ResearchLogic` 顶层 schema（建议放在 `extractors/schemas.py` 或拆分新文件）：

- `meta`
  - `title`
  - `domain`
  - `logic_type`（例如：system_architecture / method_verification / protocol_upgrade）
- `problem`
  - `context`
  - `gap`
  - `objective`
- `claims[]`
  - `id`
  - `statement`
  - `supported_by`（evidence ids）
- `components[]`
  - `id`
  - `name`
  - `type`（module/algorithm/data/protocol/metric）
  - `inputs[]`
  - `outputs[]`
  - `mechanism`
- `relations[]`
  - `source_id`
  - `target_id`
  - `relation_type`（causal/dependency/control/feedback/verification）
  - `label`
- `evaluation`
  - `setup`
  - `metrics[]`
  - `baselines[]`
  - `results[]`
- `limitations[]`
- `consistency_checks`
  - `unresolved_terms[]`
  - `dangling_nodes[]`
  - `missing_evidence_claims[]`

强校验规则（必须）：

- `relations.source_id/target_id` 必须在 `components.id` 中存在
- `claims.supported_by` 必须引用有效 evidence/result
- 至少存在一条方法主链（problem -> method -> evaluation -> conclusion）
- 术语命名统一（同义词归一后不可重复定义）

---

## 5. 代码改造计划（最小侵入）

### 5.1 Extractor 层

- 在 `extractors/prompts.py` 新增科研提取 prompt 构建函数  
  - `build_research_logic_prompt(text, examples, constraints)`
- 在 `extractors/structured_extractor.py` 新增方法  
  - `extract_research_logic(text, ...) -> ResearchLogic`
- 保留 `extract_flexible()`，通过模式参数分流，不做破坏性修改

### 5.2 Schema 与校验层

- 新增 `ResearchLogic` 及子模型（Pydantic v2）
- 新增科研专用验证函数（可放 `extractors/validators.py`）
  - 引用完整性校验
  - 主链完整性校验
  - claim-evidence 对齐校验

### 5.3 输出层

- 新增 `research_digest_builder.py`（或并入现有 builder）
- 从 `research_logic.json` 自动生成：
  - 研究问题与目标（3-5 行）
  - 方法主链（编号步骤）
  - 证据与结论（指标+结果）
  - 边界与风险（限制条件）
- 落盘：
  - `outputs/.../research_logic.json`
  - `outputs/.../research_digest.md`

### 5.4 CLI/API 集成

CLI 增加参数（草案）：

- `--mode fund|research`（默认 `fund` 保持兼容）
- `--logic-profile strict|balanced`（严格逻辑/平衡表达）
- `--emit-digest`（默认开启）

分流策略：

- `mode=fund`：沿用现有 `extract_flexible()` 路径
- `mode=research`：走 `extract_research_logic()` 新路径

---

## 6. 分阶段实施

### Phase 1（MVP，1-2 天）

- 完成 schema + prompt + extractor 新方法
- 跑通单文档提取并产出 `research_logic.json`
- 增加最小 CLI 入口（`--mode research`）

验收：

- 至少 3 份科研文本可稳定提取
- 无结构性 JSON 校验错误

### Phase 2（质量提升，2-3 天）

- 增加 claim-evidence、主链、术语一致性校验
- 新增 `research_digest.md` 自动生成
- 加入失败回退策略（缺字段补齐/二次追问提取）

验收：

- 10 份文本上逻辑完整度明显优于 fund 模式
- 输出精要可被人工快速审阅使用

### Phase 3（图生成对齐，2-3 天）

- 新增科研版 PromptBuilder（可重用现有 style 流程）
- 控制图上连接线语义（控制/依赖/验证/反馈）
- 对照样图进行结构一致性评估

验收：

- 图文一致（digest 与图结构无冲突）
- 关键链路完整可追溯

---

## 7. 测试与评估计划

新增测试建议：

- `tests/test_research_schema.py`：schema 与 validator 单测
- `tests/test_research_extraction.py`：提取端到端测试
- `tests/test_research_digest.py`：精要生成稳定性测试

评估指标（建议）：

- `logic_completeness`：问题-方法-验证-结论链条完整率
- `evidence_alignment`：claim 与 evidence 对齐率
- `relation_precision`：关系类型标注准确率
- `term_consistency`：术语一致性得分

---

## 8. 风险与对策

- 风险：LLM 对长文本提取不稳定  
  对策：分块提取 + 合并校验 + 冲突消解

- 风险：关系类型过细导致误判  
  对策：先用 5 大关系类型，后续再细化

- 风险：与旧流程耦合过深  
  对策：新增路径独立实现，保留旧接口

---

## 9. 本轮建议的实现边界

本轮先做“科研重逻辑 JSON + 文字精要”，不立即追求复杂视觉模板：

- 先保证逻辑正确、输出稳定、可校验
- 图形侧先复用现有生成器，后续再做科研专用图模板

该边界可以在最短时间内验证方向，避免过早投入到样式细节。
