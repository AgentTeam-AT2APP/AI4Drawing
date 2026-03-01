# PRD - 强逻辑性图生成统一 Pipeline

## 1. 背景与目标
本项目已有两条主要生图/结构化流程：
- `AutoFigure-Edit`：文本→图→SAM占位→SVG→抠图回填，优势在“视觉一致性”和SVG可编辑性。
- `ppt`：解析/布局→内容识别→PPT/draw.io 输出，优势在“结构一致性”和多格式产出。

目标是构建一个**强逻辑性、可解释、可回溯**的新 pipeline：**V1 以 AI 生图（PNG）为主产物**，**V2 再扩展到 SVG 可编辑与多格式导出**。逻辑结构主要从文本抽取，**完全自动**运行，同时**保留可插拔的人为干预接口**。

## 2. 目标用户与使用场景
- 论文/报告作者：从方法文本快速生成高可编辑、结构清晰的技术图。
- 研究助理/产品/工程：需要PPT/draw.io/SVG多格式统一版本，便于迭代修改。

## 3. 核心原则
1. **逻辑优先**：结构先于视觉。
2. **图像优先（V1）**：PNG 为主输出；SVG 为 V2 目标，其它格式由 SVG/结构派生。
3. **可回溯**：每一步产出可保存、可复用、可人工修正。
4. **自动化**：默认端到端自动；在关键步骤提供人工介入入口。
5. **表达准确**：模板是可选的，视觉不能扭曲逻辑关系。

## 4. 新 Pipeline 总览（V1：AI 生图）
> 用户输入 → 本地预处理 → 结构化提取 → 风格处理 → 约束 Prompt → 生图

1. **用户输入**
   - 输入：method text / paper text
   - 可选：用户自定义风格（自然语言或枚举风格）

2. **本地文本预处理**
   - 清洗、去噪、截断、段落化（确保 LLM 提取稳定）
   - 输出：`method_text_clean`

3. **结构化提取（Logic Graph）**
   - 输入：`method_text_clean`
   - 使用提取 Prompt 进行**逻辑化结构化抽取**
   - 输出：`roadmap.json`（阶段/分组/条目/连接）

4. **风格处理（分情况）**
   - **用户传入风格**：将风格整理为清晰的“风格描述块”
   - **用户未传入风格**：使用默认风格描述块

5. **约束 Prompt 生成**
   - 输入：`roadmap.json` + 风格描述块（必要时附简短文本摘要）
   - 输出：`generation_prompt.txt`

6. **生图模型**
   - 输入：`generation_prompt.txt`（包含结构化结果与风格约束，可附关键文本摘要）
   - 输出：`generated_diagram.png`

7. **可选中间产物（可回溯/可人工修正）**
   - `roadmap.json` / `generation_prompt.txt` / `style_block.txt`

## 4.1 逻辑优先的布局策略（模板可选）
> 以下内容为 V2（SVG/布局）规划，不影响 V1 AI 生图流程。
强调“逻辑符合”而非“固定结构”。布局模板是可选项：
- **默认策略**：从 `logic_graph.json` 推导布局（逻辑驱动）
- **可选模板**：当需要特定风格时启用，例如“三栏+主线总结”模板

### 可选模板示例：三栏结构 + 底部主线
该模板用于强化“问题-过程-解决”的逻辑闭环，但并非固定结构：
- 左栏：背景/痛点（列表式）
- 中栏：过程/方法（分阶段）
- 右栏：解决/应用（编号式）
- 底部：主线总结句（闭环语义）

> 说明：模板仅作为“视觉组织方式”，不替代逻辑抽取与结构约束。

## 4.2 逻辑驱动的布局风格选择
目标不是“模仿固定模板”，而是**直观表达文本逻辑**。因此布局风格应由逻辑类型自动决定：
- **模块/系统交互类**：优先使用“中心辐射/模块联动”布局（适合表现模块关系、数据流、依赖）
- **阶段/方法流程类**：优先使用“阶段链路/分步推进”布局（适合表现研究流程、方法步骤）
- **混合结构**：分区化布局（顶部流程+底部模块或左右结构+中部流程）

要求：
- 视觉结构必须完整呈现“逻辑节点+关系”
- 模板仅用于组织信息，不允许改变逻辑依赖

## 5. 人工干预接口（必须保留）
以下节点允许人工修改后继续下游流程：
- `logic_graph.json`（结构修正）
- `layout_plan.json`（布局修正）
- `boxlib.json`（图标区域修正）
- `template.svg`（结构/文本修正）

人工修改后的文件应优先于自动生成结果被加载。

## 6. 与现有代码的映射
### 6.1 AutoFigure-Edit 复用点
- 文本→图：`autofigure2.py` 中图生成
- SAM3 检测：`segment_with_sam3(...)`
- SVG 生成/优化：`generate_svg_with_llm(...)` + `optimize_svg_with_llm(...)`
- 抠图与回填：`icons/` 与 `final.svg` 生成逻辑

### 6.2 ppt 流程复用点
- 结构化布局与PPT输出：`wf_paper2figure_with_sam.py`
- draw.io 导出：`drawio_exporter.py`

## 7. V1 关键技术约束
1. **坐标统一**：layout_plan 使用像素坐标；SVG viewBox 与像素尺寸一致。
2. **逻辑与布局绑定**：每个逻辑节点必须映射到一个 layout item。
3. **SVG 是唯一“真源”**：PPT/draw.io 均从 SVG/结构派生，不再单独生成。
4. **容错与回退**：SAM/OCR 失败时至少保证模板+文字可输出。
5. **草图逻辑约束**：草图生成必须遵循逻辑骨架，不可凭视觉风格改变逻辑结构。

## 11. 草图生成提示词（强逻辑版草案）
用于替换现有“纯风格”提示词，先约束逻辑，再允许风格发挥。

**无参考图版本（建议）**
```text
You are to generate a draft figure that strictly reflects the logical structure of the method text.

Step 1: Extract the logical structure from the method text:
- key stages/steps
- key modules/entities
- dependencies/flow direction
- inputs/outputs

Step 2: Draw a figure that visualizes this structure.
Rules:
- Do NOT invent steps or relations.
- Preserve ordering and dependency.
- Use clear flow arrows to show direction.
- Keep the layout readable and logically grouped.

Method text:
"""
{method_text}
"""
```

**有参考图版本（建议）**
```text
You should imitate the visual style of the reference image, but the layout must be strictly based on the extracted logical structure.
Do NOT change logic relations or step ordering to match the style.
```

## 8. 里程碑（建议）
1. 逻辑结构抽取 → layout_plan 输出（文本驱动）
2. layout_plan 驱动 SVG 生成并可回填 icon
3. SVG → PPT/draw.io 统一导出
4. 质量回归：与现有 clearagent_rmbg 输出对比

## 9. 验收标准（MVP）
- 输入一段方法文本，输出 `final.svg`（可编辑）
- `final.svg` 与 `figure.png` 视觉一致，图标可替换
- 同时输出 `final.pptx` 与 `diagram.drawio`
- 中间文件可被人工修改并继续运行

## 10. 开发优先级
1. **逻辑抽取→布局规划**（新能力）
2. **SVG主链路稳定**（现有能力整合）
3. **PPT/draw.io 导出一致性**（统一输出）
