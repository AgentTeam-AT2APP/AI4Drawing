# roadmap_generator 迭代计划

## 历史版本背景

### v1（2025 Q4）— 三列固定模板

- 核心 schema：`Roadmap / Stage / CenterColumn / ColumnItems`
- 布局强制 left / center / right 三列，每阶段固定结构
- 面向基金本子叙事，适合"研究背景 - 研究内容 - 研究方法"的标准写法
- 局限：无法适应非三列结构，复杂技术文档提取效果差

### v2（2026 Q1）— FlexibleRoadmap + text_only 默认

- 核心 schema：`FlexibleRoadmap`，支持 6 种 `structure_type`（linear_flow / layered / parallel / three_column / radial / matrix / custom）
- 新增 `text_only` 模式（`StructuredTextRewriter` 3 级改写），成为 CLI 默认路径
- 风格与结构完全解耦，9 维度 17 键风格体系
- 局限：JSON 提取侧仍以"版式布局"为导向，科研逻辑链提取能力弱

---

## v3（2026 Q1）— 科研重逻辑模式

### 目标

在现有 `--no-text-only` JSON 路径上新增 `--mode research` 分支，面向科研论文/技术报告，输出"可校验逻辑骨架 + 重逻辑文字精要"的双产物。

### 详细说明

见 [architecture.md](./architecture.md) 和 [implementation.md](./implementation.md)。

---

## v3 任务追踪

状态说明：`[ ]` pending · `[~]` in_progress · `[x]` done

### Phase 1 — MVP（schema + extractor + CLI 最小接入）

- [x] 定义 `ResearchLogic` 及全部子模型（`extractors/schemas.py`）
- [x] 实现 `build_research_logic_prompt()`（`extractors/prompts.py`）
- [x] 实现 `extract_research_logic()`（`extractors/structured_extractor.py`）
- [x] CLI 增加 `--mode fund|research` 参数与分流逻辑（`cli.py`）
- [x] 验收：3 份科研文本稳定提取，无 Pydantic 校验错误，`research_logic.json` 正常落盘（ClearAgent PDF 验证通过，All validation checks passed）

### Phase 2 — 质量提升（校验 + 精要输出）

- [x] 实现 `validate_reference_integrity()`（`extractors/validators.py`）
- [x] 实现 `validate_main_chain()`（`extractors/validators.py`）
- [x] 实现 `validate_claim_evidence()`（`extractors/validators.py`）
- [x] 新建 `research_digest_builder.py`，实现 `ResearchDigestBuilder`
- [x] CLI 接入双产物输出（`research_logic.json` + `research_digest.md`）
- [x] 验收：ClearAgent PDF 产出 research_digest.md（9.4 KB），11 组件 + 13 关系 + 3 条局限完整提取，精要文本可人工直接阅读

### Phase 3 — 图生成对齐（ResearchPromptBuilder）

- [x] 新增 `ResearchPromptBuilder`（`prompt_builder.py`）
- [x] 连接线语义控制（`relation_type` 标签：control / dependency / verification / feedback）
- [x] CLI 接入 `ResearchPromptBuilder`（`--mode research` 下自动使用）
- [x] 对照样图进行图文一致性评估：ClearAgent 图文结构完全一致，11 节点颜色按类型区分，13 条语义箭头全部带标签，system_architecture 中心布局正确
- [x] 验收：图与 digest 结构无冲突，因果/验证路径在图中清晰可辨（2026-03-20 通过）

---

## v3.1（2026-03-20）— 关键词框表达优化（research mode）

### 目标

将 research 模式图中的节点文本从长段描述改为关键词小框，提升科研架构图的扫描效率与语义清晰度。

### 完成项

- [x] `ResearchPromptBuilder` 增加关键词压缩与文本预算策略（2-4 关键词，节点三行模板）
- [x] 关系标签短语化（`控制/反馈/验证/依赖/因果`），并对长标签截断
- [x] CLI 增加参数并透传：
  - `--node-text-mode full|keyword`（默认 `keyword`）
  - `--max-keywords`（默认 `4`）
  - `--max-node-chars`（默认 `28`）
- [x] ClearAgent 回归验证通过，输出目录：`outputs_research_clearagent_kw/`

### 结果对比（ClearAgent）

- 旧图：`outputs_research_clearagent/generated_diagram.png`（节点内部长句较多）
- 新图：`outputs_research_clearagent_kw/generated_diagram.png`（关键词块明显增加）
- 新 Prompt：`outputs_research_clearagent_kw/generation_prompt.txt`

### 问题

- 子框关键词由 `prompt_builder._extract_sub_boxes()` 做文本分词产出，导致关键词无语义（如 `[GPT] --> [4] --> [Claude]`）
- 内部关系一律线性化，千篇一律 sequential 链条
- 为了表示而表示，缺乏真正的逻辑表达

---

## v3.2（2026-03-20）— 子框语义提取上移至 LLM 层

### 目标

将子框内容的提取从 prompt_builder 的文本分词层上移到 LLM 提取层（ResearchLogic schema），让 LLM 在阅读论文时直接产出每个组件的内部逻辑步骤（`sub_steps`），prompt_builder 只做透传。

### 核心改动

1. Schema 层：`ResearchComponent` 新增 `sub_steps: List[SubStep]`，每个 SubStep 包含 `label`（2-6 字短标签）和 `relation_to_next`（sequential / parallel / branch / merge）
2. Prompt 层：在 `build_research_logic_prompt()` 的 schema 文档、提取规则和 few-shot 示例中引导 LLM 产出 `sub_steps`
3. Prompt Builder 层：删除 `_extract_sub_boxes()` / `_is_sequential()`，改为直接透传 `comp.sub_steps`

### 任务追踪

- [x] 更新 `doc/PLAN.md`：新增 v3.2 节
- [x] 更新 `doc/architecture.md`：Schema 表格追加 sub_steps，ResearchPromptBuilder 描述更新
- [x] `extractors/schemas.py`：新增 `SubStepRelation` 枚举、`SubStep` 模型，`ResearchComponent` 加 `sub_steps` 字段
- [x] `extractors/prompts.py`：更新 schema 文档、提取规则和 few-shot 示例
- [x] `prompt_builder.py`：删除 `_extract_sub_boxes` / `_is_sequential`，keyword 分支改为透传 `sub_steps`
- [x] 回归验证：ClearAgent PDF 重新生成，检查子框语义和关系多样化（2026-03-20）

### 不改动

- `structured_extractor.py`：Pydantic 自动解析新增字段
- `validators.py`：sub_steps 无需跨组件校验
- `research_digest_builder.py`：digest 输出格式不变
- `cli.py`：CLI 参数不变

---

## 更新约定

- 每完成一个任务，将对应的 `[ ]` 改为 `[x]`
- 进行中的任务改为 `[~]`
- 若发现需要拆分或新增任务，在对应 Phase 下追加条目并注明日期
- 重大变更（接口变动、方案调整）同步更新 `architecture.md`
