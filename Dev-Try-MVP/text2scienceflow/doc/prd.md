# PRD - 强逻辑性图生成统一 Pipeline

## 1. 背景与目标
本项目已有两条主要生图/结构化流程：
- `AutoFigure-Edit`：文本→图→SAM占位→SVG→抠图回填，优势在“视觉一致性”和SVG可编辑性。
- `ppt`：解析/布局→内容识别→PPT/draw.io 输出，优势在“结构一致性”和多格式产出。

目标是构建一个**强逻辑性、可解释、可回溯**的新 pipeline，以“SVG”为主产物，逻辑结构主要从文本抽取，**完全自动**运行，同时**保留可插拔的人为干预接口**。

## 2. 目标用户与使用场景
- 论文/报告作者：从方法文本快速生成高可编辑、结构清晰的技术图。
- 研究助理/产品/工程：需要PPT/draw.io/SVG多格式统一版本，便于迭代修改。

## 3. 核心原则
1. **逻辑优先**：结构先于视觉。
2. **SVG优先**：SVG 为主输出，其它格式由 SVG/结构派生。
3. **可回溯**：每一步产出可保存、可复用、可人工修正。
4. **自动化**：默认端到端自动；在关键步骤提供人工介入入口。
5. **表达准确**：模板是可选的，视觉不能扭曲逻辑关系。

## 4. 新 Pipeline 总览（V1）
> 逻辑层 → 布局层 → 渲染层 → 多格式导出

1. **文本理解与结构抽取（Logic Graph）**
   - 输入：method text / paper text
   - 输出：`logic_graph.json`
   - 内容：节点、关系、顺序、层级、关键语义（输入/输出/模块/流程）

2. **视觉草图生成（Draft Figure）**
   - 输入：`logic_graph.json` + style config
   - 输出：`figure.png`
   - 说明：先基于结构生成“具象化布局”的图像，为后续布局抽取提供稳定参考
   - 强逻辑草图策略：草图必须严格体现“逻辑骨架”（节点、关系、顺序、依赖），不允许增删步骤

3. **图像到布局（Layout Plan）**
   - 输入：`figure.png`（必要时结合 `logic_graph.json` 进行校验）
   - 输出：`layout_plan.json`
   - 内容：布局类型、分区、节点bbox、连线锚点、层级排序

4. **SAM 子图定位 + 占位符构建**
   - 输入：`figure.png`
   - 输出：`boxlib.json` + `samed.png`
   - 说明：定位图标区域与占位符标签（<AF>xx）

5. **SVG 模板生成（Template SVG）**
   - 输入：`figure.png` + `samed.png` + `boxlib.json`
   - 输出：`template.svg`
   - 要求：保持尺寸、文字、箭头样式一致；图标区域为占位符

6. **SVG 优化（对齐与修复）**
   - 输入：`template.svg` + 原图对比
   - 输出：`optimized_template.svg`
   - 说明：多轮优化，减少位置/样式偏差

7. **内容层注入（Icons & Text Assets）**
   - 输入：`optimized_template.svg` + icon 抠图
   - 输出：`final.svg`
   - 说明：图标占位替换为真实图标，文本为可编辑 SVG 文本

8. **多格式导出**
   - 输入：`final.svg` + `layout_plan.json`
   - 输出：`final.pptx` / `diagram.drawio` / `final_preview.png`

## 4.1 逻辑优先的布局策略（模板可选）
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
