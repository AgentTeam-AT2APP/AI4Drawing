# roadmap_generator v3 — 科研重逻辑模式架构

## 1. 系统定位

v3 在现有系统中新增 `research` 分支，与 `fund`（默认）路径并存。两条路径共享输入层（TextExtractor）、风格层（StyleProcessor）和图像生成层（NanobananaGenerator），仅在**逻辑提取与 Prompt 构建**阶段分叉。

- `fund` 路径（默认）：面向基金本子，偏叙事与布局，走 `FlexibleRoadmap` 或 `text_only` 改写
- `research` 路径（v3 新增）：面向科研论文/技术报告，强调逻辑链完整性，走 `ResearchLogic` 提取 + 双产物输出

---

## 2. 整体数据流

```mermaid
flowchart TD
    INPUT["输入文件\ntxt / PDF / DOCX"]
    TE["TextExtractor\n文本读取与清洗"]
    MODE{"--mode\n参数"}

    subgraph fund_path [fund 路径（默认）]
        TP_TEXT["text_only 模式\nStructuredTextRewriter\n3级 LLM 改写压缩"]
        TP_JSON["JSON 模式\nStructuredExtractor\nextract_flexible()\nFlexibleRoadmap"]
        PB_FUND["FlexiblePromptBuilder\nor TextOnlyPromptBuilder"]
    end

    subgraph research_path [research 路径（v3 新增）]
        RL_PROMPT["build_research_logic_prompt()\n科研专用 Prompt"]
        RL_EXTRACT["StructuredExtractor\nextract_research_logic()\nResearchLogic JSON"]
        RL_VALIDATE["ResearchValidator\n引用完整性 / 主链 / claim-evidence"]
        RL_DIGEST["ResearchDigestBuilder\n生成 research_digest.md"]
        PB_RESEARCH["ResearchPromptBuilder\n（Phase 3）"]
    end

    STYLE["StyleProcessor\n风格处理\n（共用）"]
    NANO["NanobananaGenerator\n图像生成\n（共用）"]

    OUTPUT_JSON["research_logic.json"]
    OUTPUT_DIGEST["research_digest.md"]
    OUTPUT_IMG["generated_diagram.png"]

    INPUT --> TE
    TE --> MODE
    MODE -->|"--mode fund"| fund_path
    MODE -->|"--mode research"| research_path

    RL_PROMPT --> RL_EXTRACT
    RL_EXTRACT --> RL_VALIDATE
    RL_VALIDATE --> RL_DIGEST
    RL_DIGEST --> OUTPUT_DIGEST
    RL_EXTRACT --> OUTPUT_JSON

    RL_VALIDATE --> PB_RESEARCH
    fund_path --> STYLE
    PB_RESEARCH --> STYLE

    STYLE --> NANO
    NANO --> OUTPUT_IMG
```

---

## 3. 新增模块详解

### 3.1 `build_research_logic_prompt()`

- 位置：`extractors/prompts.py`
- 功能：构建科研专用提取 Prompt，提取重点从"版式结构"切换为"科研论证链条"
- 核心提取对象：
  - `problem`：研究背景、gap、目标
  - `claims`：核心假设与主张（含 supported_by 引用）
  - `components`：模块/算法/数据/协议/工具链（含 inputs/outputs/mechanism）
  - `relations`：因果/依赖/控制/反馈/验证关系（含语义标签）
  - `evaluation`：实验设置、指标、基线、结论
  - `limitations`：边界条件与失效场景
- Prompt 结构：系统指令 + 少样本示例 + 原文 + 约束（字段完整性 + 关系闭环 + 术语一致）

### 3.2 `extract_research_logic()`

- 位置：`extractors/structured_extractor.py`（在 `StructuredExtractor` 类中追加方法）
- 返回：`ResearchLogic` 对象
- 流程：
  1. 调用 `build_research_logic_prompt()` 构建 Prompt
  2. LLM 调用（支持 curl fallback，与 `extract_flexible()` 相同机制）
  3. JSON 解析
  4. Pydantic 验证 `ResearchLogic`
  5. 后处理：填充缺失字段、术语归一、`consistency_checks` 写入
- 与 `extract_flexible()` 完全独立，不互相调用

### 3.3 `ResearchLogic` Schema

- 位置：`extractors/schemas.py`（追加在现有 `FlexibleRoadmap` 之后）
- 顶层字段：

| 字段 | 类型 | 说明 |
|---|---|---|
| `meta` | `ResearchMeta` | 标题、领域、逻辑类型 |
| `problem` | `ResearchProblem` | 背景、gap、目标 |
| `claims` | `List[ResearchClaim]` | 核心主张，含 supported_by 引用 |
| `components` | `List[ResearchComponent]` | 系统实体，含 inputs/outputs/mechanism/sub_steps |
| `relations` | `List[ResearchRelation]` | 有语义的有向关系 |
| `evaluation` | `ResearchEvaluation` | 实验设置、指标、基线、结论 |
| `limitations` | `List[str]` | 边界条件与约束 |
| `consistency_checks` | `ConsistencyChecks` | 自动写入的校验结果 |

- `ResearchRelation.relation_type` 枚举：`causal / dependency / control / feedback / verification`
- `ResearchComponent.type` 枚举：`module / algorithm / data / protocol / metric / tool`
- `ResearchComponent.sub_steps`：`List[SubStep]`，每个 SubStep 包含：
  - `label: str`（max 8 字符，2-6 字短标签，由 LLM 从 mechanism 中提炼）
  - `relation_to_next: Optional[SubStepRelation]`（`sequential / parallel / branch / merge`，最后一个为 None）
  - 每个组件 2-4 个 sub_steps，表达组件内部的核心处理步骤或概念关系
  - v3.2 新增，`default_factory=list` 向后兼容旧 JSON
- `ResearchMeta.logic_type` 枚举：`system_architecture / method_verification / protocol_upgrade / experimental_pipeline / survey_taxonomy`

强校验规则（Pydantic validator + 独立校验器）：
- `relations.source_id / target_id` 必须存在于 `components.id`
- `claims.supported_by` 中的每个 id 必须引用有效 `evaluation.results` 条目
- 至少存在一条从 `problem` 触达 `evaluation` 的主链（间接推导）
- `components.id` 全局唯一

### 3.4 `ResearchValidator`

- 位置：`extractors/validators.py`（追加函数）
- 三项独立校验：
  - `validate_reference_integrity(logic)`：relations 节点 id 引用完整性
  - `validate_main_chain(logic)`：problem → component → evaluation 主链完整性
  - `validate_claim_evidence(logic)`：claims.supported_by 与 evaluation.results 对齐
- 均返回 `ValidationResult(ok: bool, issues: List[str])`，不抛异常，由 extractor 决定是否终止

### 3.5 `ResearchDigestBuilder`

- 位置：新建 `research_digest_builder.py`
- 功能：从 `ResearchLogic` 对象自动生成结构化精要文本
- 输出 `research_digest.md` 包含四节：
  1. 研究问题与目标（context + gap + objective）
  2. 方法主链（编号步骤，每步含机制简述）
  3. 证据与结论（指标 + baseline + 核心结果）
  4. 边界与风险（limitations）
- 不做自由生成，直接从 JSON 字段拼装，保证与 `research_logic.json` 完全一致

### 3.6 `ResearchPromptBuilder`（Phase 3 + v3.2 更新）

- 位置：`prompt_builder.py`（追加类）
- 功能：将 `ResearchLogic` + 风格描述转换为图像生成 Prompt
- 与 `FlexiblePromptBuilder` 的核心差异：
  - 连接线强制携带 `relation_type` 语义标签
  - 布局倾向中心总线型（system_architecture）或线性流（method_verification）
- 节点渲染（v3.2 更新 -- keyword 模式）：
  - 每个节点渲染为 CONTAINER BOX，标题栏 + 内部子框
  - 子框数据**直接透传** `comp.sub_steps`（由 LLM 在提取阶段产出），不再做文本分词
  - 按 `relation_to_next` 值选择连接符号：`-->` (sequential) / 空格 (parallel) / `-?>` (branch) / `<--` (merge)
  - 若 `sub_steps` 为空（兼容旧数据），回退到 `_to_keywords()` 分词逻辑

---

## 4. CLI 参数变化

| 参数 | 变化 |
|---|---|
| `--mode fund` | 默认，走现有路径，完全兼容旧行为 |
| `--mode research` | 新增，走 `extract_research_logic()` 路径 |
| `--logic-profile strict\|balanced` | research 模式下控制校验严格程度（Phase 2）|
| `--emit-digest` | research 模式下默认开启，输出 `research_digest.md` |

`--no-text-only` 在 `--mode research` 下自动生效（research 模式不支持 text_only 路径）。

---

## 5. 输出文件对比

| 文件 | fund 模式 | research 模式 |
|---|---|---|
| `roadmap_structure.json` | FlexibleRoadmap JSON | 不生成 |
| `structured_text.txt` | text_only 模式下生成 | 不生成 |
| `research_logic.json` | 不生成 | ResearchLogic JSON |
| `research_digest.md` | 不生成 | 科研重逻辑精要文本 |
| `style_description.txt` | 生成 | 生成（共用） |
| `generation_prompt.txt` | 生成 | 生成（共用） |
| `generated_diagram.png` | 生成 | 生成（共用） |

---

## 6. 模块依赖关系

```mermaid
flowchart LR
    cli["cli.py"]
    te["TextExtractor"]
    se["StructuredExtractor"]
    schemas["extractors/schemas.py\nResearchLogic + FlexibleRoadmap"]
    prompts["extractors/prompts.py\nbuild_research_logic_prompt()"]
    validators["extractors/validators.py\nResearchValidator"]
    digest["research_digest_builder.py\nResearchDigestBuilder"]
    pb["prompt_builder.py\nResearchPromptBuilder"]
    style["style/StyleProcessor"]
    nano["NanobananaGenerator"]

    cli --> te
    cli --> se
    se --> prompts
    se --> schemas
    se --> validators
    cli --> digest
    cli --> pb
    cli --> style
    cli --> nano
    digest --> schemas
    pb --> schemas
    validators --> schemas
```

---

## 7. 隔离原则

- 新增代码全部为追加，不修改任何现有函数签名
- `--mode fund` 默认值保证旧用法零迁移成本
- `ResearchLogic` 与 `FlexibleRoadmap` 是独立 Pydantic 模型，无继承关系
- 如果 research 模式提取失败，不回退到 fund 模式，而是报错退出（逻辑严格性优先）
