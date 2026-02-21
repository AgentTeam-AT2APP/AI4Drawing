# paper2figure 与 AutoFigure-Edit 工作流程详解

> 文档时间: 2026-02-20
> 对比两个现有系统的工作原理，为 logicflow 提供参考

---

## 一、paper2figure (ppt workflow) 流程

### 📍 **入口文件**
`ppt/dataflow_agent/workflow/wf_paper2figure_with_sam.py`

### 🎯 **核心目标**
从**已有的论文 PDF** 生成**带标注的 PPT 学术图**

---

### 📊 **完整流程（7个步骤）**

```
PDF 论文
  ↓
【1. paper_idea_extractor】← 提取论文核心贡献
  ↓ state.paper_idea
【2. figure_desc_generator】← LLM 生成图的描述提示词
  ↓ state.agent_results["figure_desc_generator"]["fig_desc"]
【3. figure_generator】← 文生图模型生成两张图
  ├─ figure.png (带内容的完整图)
  └─ layout.png (空框模板图，用于 SAM)
  ↓
【4. figure_layout_sam】← SAM 分割 layout.png 得到背景框架
  ↓ state.layout_items (每个框 = EMF 文件)
【5. figure_mask_generator】← MinerU 解析 figure.png 得到内容层
  ↓ state.fig_mask (文字 + 图标)
【6. figure_icon_bg_remover】← RMBG-2.0 去除图标背景
  ↓ state.fig_mask[].img_path (透明背景图标)
【7. figure_ppt_generation】← 组合生成三页 PPT
  ├─ 第1页: layout EMF + 内容文字/图标
  ├─ 第2页: 仅 layout EMF（调试用）
  └─ 第3页: 原图 PNG 铺满整页
```

---

### 🔍 **详细步骤解析**

#### **步骤 1: paper_idea_extractor**
```python
# 输入: PDF 文件路径
# 工具: PyPDF2 + fitz (PyMuPDF)
# 输出: state.paper_idea (论文核心贡献文字描述)

# 实现:
1. 读取 PDF metadata 的 title
2. 提取前 10 页的文本 (Abstract + Introduction)
3. 控制在 12000 字符内 (避免超长)
4. 调用 LLM Agent (graph_agent) 总结核心贡献
```

**代码位置**: [wf_paper2figure_with_sam.py:115-168](../../../ppt/dataflow_agent/workflow/wf_paper2figure_with_sam.py#L115-L168)

**关键设计**:
- ✅ 只提取前 10 页（不是全文），避免过长
- ✅ max_chars = 12000（比 logicflow 的 1000 大 12 倍）
- ✅ 用 graph_agent 而不是直接 prompt，允许多轮推理

---

#### **步骤 2: figure_desc_generator**
```python
# 输入: state.paper_idea (论文贡献)
# 工具: react_agent + LLM
# 输出: fig_desc (图的生成提示词)

# 实现:
1. 基于 paper_idea，调用 react_agent 生成图的描述
2. 描述包含: 应该有哪些模块、如何组织、箭头关系
3. 输出格式自由，由 LLM 决定
```

**代码位置**: [wf_paper2figure_with_sam.py:170-181](../../../ppt/dataflow_agent/workflow/wf_paper2figure_with_sam.py#L170-L181)

**与 logicflow 的对比**:
| 维度 | paper2figure | logicflow |
|------|-------------|-----------|
| 输入 | paper_idea (自由文本) | method_text (截断到 1000 字符) |
| 输出格式 | 自由文本描述 | 强制 JSON (nodes+edges) |
| 输出用途 | 给文生图模型 | 给后续布局 |
| LLM 类型 | react_agent (可多轮) | 单次 completion |

---

#### **步骤 3: figure_generator**
```python
# 输入: fig_desc (图的描述)
# 工具: 文生图 API (如 FLUX, Stable Diffusion)
# 输出:
#   - fig_draft_path (figure.png, 带内容)
#   - fig_layout_path (layout.png, 空框模板)

# 实现:
1. 第一次生成: 用 fig_desc 生成完整图 (figure.png)
2. 第二次编辑: 用固定 prompt 去除内容，只保留框架
   TEMPLATE_EDIT_PROMPT:
   "Keep only the outermost rectangles and arrows.
    Remove all inner content including title, subtitles, icons.
    Keep the layout exactly the same.
    Output a description of an empty template."
3. 保存两张图到 result_path
```

**代码位置**: [wf_paper2figure_with_sam.py:183-255](../../../ppt/dataflow_agent/workflow/wf_paper2figure_with_sam.py#L183-L255)

**关键设计**:
- 📸 **两次生图**: 先生成完整图，再编辑成空框
- 🎯 **目的分离**: figure.png 用于内容提取，layout.png 用于框架检测
- ⚠️ **fallback**: 如果编辑失败（某些模型不支持 edit），直接复用 figure.png

---

#### **步骤 4: figure_layout_sam (背景框架层)**
```python
# 输入: fig_layout_path (空框模板图)
# 工具: SAM (Segment Anything Model)
# 输出: state.layout_items (每个框 = EMF 文件 + bbox)

# 实现:
1. 优先调用远程 SAM 服务器 (localhost:8020)
2. 失败则回退到本地 SAM (sam_b.pt checkpoint)
3. 过滤参数:
   - min_area = 200
   - iou_threshold = 0.2
   - top_k = 15
4. 对每个检测到的框:
   - 裁剪 PNG 小图
   - 转换为 SVG (raster_to_svg)
   - 再转为 EMF (svg_to_emf) ← PPT 可以插入 EMF 保持矢量
5. 记录 bbox_px (像素坐标)
```

**代码位置**: [wf_paper2figure_with_sam.py:257-399](../../../ppt/dataflow_agent/workflow/wf_paper2figure_with_sam.py#L257-L399)

**SAM 参数对比**:
| 参数 | paper2figure | logicflow (新加) |
|------|-------------|-----------------|
| min_area | 200 | 200 (相同) |
| iou_threshold | 0.2 | 0.3 |
| top_k | 15 | 20 |
| nms_by | "mask" | "bbox" |

**关键设计**:
- 🎨 **PNG → SVG → EMF**: PPT 里 EMF 是矢量格式，缩放不失真
- 📐 **bbox 归一化 [0,1] → 像素坐标**: 显式转换避免坐标系混乱
- ⚠️ **严格模式**: SAM 失败直接报错，不允许跳过

---

#### **步骤 5: figure_mask_generator (内容层)**
```python
# 输入: fig_draft_path (带内容的完整图)
# 工具: MinerU (文档解析模型，HTTP API)
# 输出: state.fig_mask (文字块 + 图标块)

# 实现:
1. 调用 MinerU HTTP API (localhost:8010) 解析图像
2. 递归处理: 如果检测到的元素少于 details 阈值，则:
   - 用 SAM layout_items 切出每个布局块
   - 对每个块单独再跑一次 MinerU
   - 将子块的坐标映射回整图坐标系
3. 区分元素类型:
   - type="title" or "text" → 文字块
   - 其他 (image/table/diagram) → 图标块
4. 图标块: 从原图裁剪出小图保存
```

**代码位置**: [wf_paper2figure_with_sam.py:401-723](../../../ppt/dataflow_agent/workflow/wf_paper2figure_with_sam.py#L401-L723)

**MinerU 分层处理**:
```
figure.png
  ↓ MinerU 第一次解析
若元素 ≤ details → 用 SAM layout 切块
  ↓
layout_block_1.png, layout_block_2.png, ...
  ↓ 对每个块单独跑 MinerU
sub_element_1, sub_element_2, ...
  ↓ 坐标映射回整图
fig_mask[i].bbox = [gx1, gy1, gx2, gy2]
```

**关键设计**:
- 🔄 **递归解析**: 粗检测 → 切块 → 细检测，提高识别率
- 📏 **坐标映射**: 子块归一化坐标 → 子块像素 → 整图像素（三次转换）
- 🎯 **元素区分**: 文字用 text_element，图用 裁剪 PNG

---

#### **步骤 6: figure_icon_bg_remover**
```python
# 输入: fig_mask 中 type="image" 的图标
# 工具: RMBG-2.0 (背景去除模型)
# 输出: 透明背景 PNG

# 实现:
1. 遍历 fig_mask 中所有 image/table 元素
2. 调用 local_tool_for_bg_remove (RMBG-2.0)
3. 覆盖原 img_path
4. 显式释放 GPU 显存 (free_bg_rm_model)
```

**代码位置**: [wf_paper2figure_with_sam.py:725-764](../../../ppt/dataflow_agent/workflow/wf_paper2figure_with_sam.py#L725-L764)

**关键设计**:
- 🎨 透明背景图标更适合 PPT 排版
- 💾 显存管理: 用完立即释放模型

---

#### **步骤 7: figure_ppt_generation (组合输出)**
```python
# 输入:
#   - layout_items (背景框架 EMF)
#   - fig_mask (内容文字 + 图标)
# 工具: python-pptx
# 输出: 3 页 PPT

# 第 1 页: 完整组合页
#   1) 先画 layout EMF 背景框
#   2) 再画 fig_mask 文字和图标
#
# 第 2 页: 仅 EMF 调试页
#   只画 layout EMF，检查 SAM 框架
#
# 第 3 页: 原图页
#   直接铺满 figure.png
```

**代码位置**: [wf_paper2figure_with_sam.py:766-970](../../../ppt/dataflow_agent/workflow/wf_paper2figure_with_sam.py#L766-L970)

**坐标系统一**:
```python
# 所有坐标都用 pixels_to_inches() 转换
left_in = pixels_to_inches(x1)
top_in = pixels_to_inches(y1)
width_in = pixels_to_inches(x2 - x1)
height_in = pixels_to_inches(y2 - y1)

slide.shapes.add_picture(emf_path, Inches(left_in), Inches(top_in), ...)
```

---

## 二、AutoFigure-Edit 流程

### 📍 **入口文件**
`AutoFigure-Edit/autofigure2.py`

### 🎯 **核心目标**
从**论文方法文本**生成**可编辑的 SVG 学术图**

---

### 📊 **完整流程（6个主要步骤 + 3个优化步骤）**

```
方法文本 (Method Text)
  ↓
【1. 图像生成】← Gemini/FLUX 生成学术风格图
  ↓ figure.png
【2. SAM3 分割】← 用 text prompt 检测图中的模块
  ├─ 支持多个 prompts: "icon,diagram,arrow"
  ├─ 合并重叠框 (merge_threshold=0.9)
  └─ 生成灰色占位符图 + boxlib.json
  ↓ samed.png + boxlib.json
【3. 图标裁剪 + 去背景】← RMBG-2.0 处理每个框
  ↓ icons/icon_AF01_nobg.png, ...
【4. SVG 模板生成】← 多模态 LLM (Gemini) 看图生成 SVG
  ↓ template.svg
【4.5 SVG 语法验证】← lxml 解析，LLM 修复错误
  ↓ validated template.svg
【4.6 SVG 优化】← LLM 对齐占位符位置和样式 (可选)
  ↓ optimized_template.svg
【4.7 坐标对齐】← 比较图和 SVG 尺寸，计算缩放因子
【5. 图标替换】← 按序号匹配，透明 PNG 替换 SVG 占位符
  ↓ final.svg
```

---

### 🔍 **详细步骤解析**

#### **步骤 1: 图像生成**
```python
# 输入: method_text (论文方法描述)
# 工具: Gemini / FLUX / SiliconFlow 文生图 API
# 输出: figure.png

# prompt 策略:
academic_style_prompt = f"""
Generate a scientific workflow diagram based on this method:

{method_text}

Requirements:
- Academic style with clean boxes and arrows
- Clear module boundaries
- Minimal text labels
- High visual contrast
"""
```

**关键设计**:
- 📝 直接用原始方法文本，不做逻辑抽取
- 🎨 依赖 LLM 的理解能力生成合理布局
- ⚠️ 质量高度依赖文生图模型的能力

---

#### **步骤 2: SAM3 分割（核心创新）**
```python
# 输入: figure.png
# 工具: SAM3 (Segment Anything Model 3, 支持 text prompt)
# 输出:
#   - samed.png (灰色占位符图)
#   - boxlib.json (框坐标 + 序号)

# SAM3 三种后端:
1. local: 本地 SAM3 模型 (需要 sam3 python 包)
2. fal: fal.ai API (https://fal.ai/models/sam3)
3. roboflow: Roboflow API

# 多 prompt 检测:
prompts = ["icon", "diagram", "arrow", "chart"]
for prompt in prompts:
    boxes = sam3.segment(image, text_prompt=prompt)
    all_boxes.extend(boxes)

# Box 合并 (去重):
for box1, box2 in all_pairs(all_boxes):
    iou = intersection_area / min(area1, area2)
    if iou > merge_threshold:
        merge(box1, box2)
```

**占位符渲染**:
```python
# 在 samed.png 上画:
1. 灰色填充 (#808080)
2. 黑色边框 (width=3)
3. 白色居中序号 "<AF>01", "<AF>02", ...
```

**代码位置**: [autofigure2.py:1495-1700](../../../AutoFigure-Edit/autofigure2.py#L1495-L1700)

**与 ultralytics SAM 的区别**:
| 特性 | SAM3 (AutoFigure) | ultralytics SAM (logicflow) |
|------|-------------------|----------------------------|
| 输入 | text prompt ("icon") | 自动分割 (无 prompt) |
| 语义理解 | ✅ 能理解"检测所有图标" | ❌ 无语义，纯视觉分割 |
| 多 prompt | ✅ 支持逗号分隔 | ❌ 不支持 |
| API 支持 | ✅ fal / roboflow | ❌ 仅本地 |

---

#### **步骤 3: 图标裁剪 + 去背景**
```python
# 输入: boxlib.json + figure.png
# 工具: RMBG-2.0
# 输出: icons/icon_AF01_nobg.png, ...

# 实现:
for i, box in enumerate(boxlib["boxes"]):
    x1, y1, x2, y2 = box["x1"], box["y1"], box["x2"], box["y2"]

    # 1. 裁剪
    icon = figure.crop((x1, y1, x2, y2))

    # 2. 去背景
    icon_nobg = rmbg_model(icon)

    # 3. 保存
    icon_nobg.save(f"icons/icon_AF{i+1:02d}_nobg.png")
```

**关键设计**:
- 🎯 按 boxlib 坐标精确裁剪
- 🎨 透明背景适合 SVG 嵌入

---

#### **步骤 4: SVG 模板生成（多模态 LLM）**
```python
# 输入:
#   - samed.png (带序号的占位符图)
#   - boxlib.json (框坐标)
# 工具: Gemini / GPT-4V (视觉多模态 LLM)
# 输出: template.svg

# prompt 策略:
prompt = f"""
You are viewing an image with gray placeholder boxes labeled <AF>01, <AF>02, etc.

Your task:
1. Generate a complete SVG that EXACTLY replicates the layout
2. For each placeholder, draw a gray rectangle with the SAME position and size
3. Add the <AF>XX label in white text, centered
4. Preserve all arrows and connections you see

Coordinate reference (for accuracy):
{json.dumps(boxlib, indent=2)}

Output ONLY valid SVG code, no explanations.
"""

# API 调用:
response = gemini.generate_content([prompt, samed_image])
svg_code = extract_svg_code(response.text)
```

**代码位置**: [autofigure2.py:1900-2017](../../../AutoFigure-Edit/autofigure2.py#L1900-L2017)

**关键设计**:
- 👁️ **视觉理解**: LLM 看图，理解布局和连线
- 📐 **坐标辅助**: 同时给 boxlib 坐标提高精度
- 🎨 **风格一致**: SVG 占位符样式与 samed.png 一致

---

#### **步骤 4.5: SVG 语法验证 + LLM 修复**
```python
# 工具: lxml (XML parser) + LLM
# 输出: 合法的 SVG

# 实现:
from lxml import etree

valid, errors = validate_svg_syntax(svg_code)
if not valid:
    # 调用 LLM 修复
    fixed_svg = llm.fix_svg(svg_code, errors)
    # 最多重试 3 次
```

**代码位置**: [autofigure2.py:2044-2150](../../../AutoFigure-Edit/autofigure2.py#L2044-L2150)

---

#### **步骤 4.6: SVG 优化（可选，迭代对齐）**
```python
# 工具: LLM
# 目标: 对齐占位符位置和样式

# 实现:
for iteration in range(optimize_iterations):
    comparison_prompt = f"""
    Compare the original placeholder image with the SVG rendering.
    Adjust the SVG to better match:
    - Box positions
    - Box sizes
    - Arrow positions
    - Text alignment

    Return the improved SVG code.
    """

    optimized_svg = llm.optimize(current_svg, samed_image)
    current_svg = optimized_svg
```

**代码位置**: [autofigure2.py:2150-2300 (推测)](../../../AutoFigure-Edit/autofigure2.py)

**关键设计**:
- 🔄 迭代改进，每次比较 samed.png 和当前 SVG
- ⚙️ 可通过 `--optimize_iterations N` 控制次数（0=跳过）

---

#### **步骤 4.7: 坐标系对齐**
```python
# 比较 figure.png 和 SVG 的尺寸
figure_width, figure_height = 1024, 768
svg_width, svg_height = extract_svg_viewbox(svg_code)

scale_x = figure_width / svg_width
scale_y = figure_height / svg_height

# 用于后续图标替换时的坐标转换
```

---

#### **步骤 5: 图标替换**
```python
# 输入:
#   - template.svg (带占位符)
#   - icons/*.png (透明背景图标)
# 输出: final.svg

# 实现:
# 方法 1: 替换 <rect> 为 <image>
for i, placeholder in enumerate(svg_placeholders):
    x, y, width, height = placeholder.bbox
    icon_path = f"icons/icon_AF{i+1:02d}_nobg.png"

    # 用 <image> 替换 <rect>
    new_element = f'<image x="{x}" y="{y}" width="{width}" height="{height}" href="{icon_path}" />'
    svg_code = svg_code.replace(placeholder_element, new_element)

# 方法 2: 嵌入 base64
icon_base64 = base64.encode(icon_png)
href = f"data:image/png;base64,{icon_base64}"
```

**关键设计**:
- 🎯 按序号一对一匹配: <AF>01 → icon_AF01_nobg.png
- 📦 base64 嵌入可选（单文件分发）

---

## 三、两个系统的核心差异

### 对比表

| 维度 | paper2figure (ppt) | AutoFigure-Edit | logicflow (当前) |
|------|-------------------|-----------------|------------------|
| **输入** | PDF 论文 | 方法文本 | 方法文本 |
| **逻辑抽取** | ❌ 不做 | ❌ 不做 | ✅ 做了（但质量差） |
| **图生成方式** | LLM 文生图 | LLM 文生图 | LLM 文生图 |
| **框检测** | SAM (auto) | SAM3 (text prompt) | SAM (auto) / OpenCV |
| **坐标匹配** | ❌ 不需要（两层分离） | 按序号 <AF>01 | ❌ 按索引（错误） |
| **关系/连线** | ❌ 无 | ✅ LLM 视觉理解 | ❌ 无（edges 未使用） |
| **输出格式** | PPT (3页) | SVG | SVG + PPT + draw.io |
| **内容层** | MinerU 提取 | 透明图标替换 | ❌ 无 |
| **质量保证** | SAM 严格模式 | SVG 语法验证 + 迭代优化 | ❌ 无校验 |

---

### 关键设计理念

#### **paper2figure: 双层分离**
```
背景层 (layout EMF) ← SAM 从空框图提取
    +
内容层 (fig_mask)   ← MinerU 从完整图提取
    ↓
    组合到 PPT
```
**优势**:
- 不需要匹配节点和框（两层独立）
- 框架 + 内容分别处理，互不干扰

**劣势**:
- 无逻辑结构（只是视觉重现）
- 无法编辑箭头关系

---

#### **AutoFigure: 视觉理解 + 序号对齐**
```
figure.png
    ↓ SAM3 text prompt
灰色占位符图 (<AF>01, <AF>02, ...)
    ↓ 多模态 LLM 看图
SVG (保持占位符序号)
    ↓ 按序号替换
final.svg (透明图标嵌入)
```
**优势**:
- SVG 可编辑（箭头、位置、样式）
- LLM 视觉理解能识别箭头关系
- 序号对齐简单可靠

**劣势**:
- 依赖多模态 LLM（成本高）
- 无逻辑结构校验（LLM 可能理解错）

---

#### **logicflow (当前): 断路的流水线**
```
logic_graph (nodes + edges) ← LLM 抽取
    ↓ ❌ 未传递给生图
figure.png ← LLM 自由创作
    ↓ SAM 检测
20 个框 ← ❌ 与 4 个节点无法对齐
    ↓ 按索引强行匹配
错乱的标签
    ↓ ❌ edges 从未使用
无箭头的 SVG/PPT
```
**问题**:
- logic_graph 和图生成断路
- 框和节点匹配靠运气
- edges 从未流通

---

## 四、对 logicflow 的启示

### 🎯 **应该学习什么**

#### **从 paper2figure 学**:
1. **输入长度**: `max_chars=12000`（不是 1000）
2. **双层分离**: 背景框架 + 内容层分开处理
3. **坐标统一**: 全部用像素 → 英寸的规则
4. **严格模式**: SAM 失败报错，不允许跳过
5. **递归细化**: MinerU 粗检测 → 切块 → 细检测

#### **从 AutoFigure 学**:
1. **SAM3 text prompt**: "icon,diagram,arrow" 语义检测
2. **多模态 LLM**: 让 LLM 看图理解箭头关系
3. **SVG 验证**: lxml 解析 + LLM 修复
4. **迭代优化**: 对比图和 SVG，多轮改进
5. **序号对齐**: 简单可靠的匹配方式

---

### ⚠️ **不应该做什么**

1. ❌ **按索引匹配框和节点**（两者排序规则不同）
2. ❌ **截断输入到 1000 字符**（丢失上下文）
3. ❌ **限制输出到 400 token**（edges 放不下）
4. ❌ **忽略 edges**（核心目标是逻辑可视化）
5. ❌ **无质量校验**（问题不可见）

---

### 🚀 **推荐的新架构**

#### **方案 A: 混合架构（推荐）**
```
logic_graph (nodes + edges) ← LLM 抽取 (max_chars=8000, max_tokens=1500)
    ↓ 约束生图
figure.png ← 文生图 (prompt 包含节点数量和关系)
    ↓ SAM3 text prompt
框 + prompt 来源标记
    ↓ LLM 匹配
框 ↔ 节点 (语义对齐)
    ↓ 多模态 LLM 看图
SVG (包含 edges 的箭头)
    ↓
final.svg + PPT + draw.io
```

**关键改进**:
- ✅ logic_graph 约束生图（节点数量 + 关系）
- ✅ SAM3 语义检测
- ✅ LLM 语义匹配（不是索引）
- ✅ 多模态 LLM 识别箭头
- ✅ edges 流通到 SVG

---

#### **方案 B: 纯 SVG 生成（激进）**
```
logic_graph (nodes + edges) ← LLM 抽取
    ↓ 直接生成 SVG
SVG code ← LLM (不经过图像)
    ↓ 验证 + 优化
final.svg
    ↓ 渲染 + 导出
PNG + PPT + draw.io
```

**优势**:
- 跳过图像生成和检测环节
- 完全基于逻辑结构

**劣势**:
- LLM 生成的 SVG 可能不美观
- 需要多轮迭代优化

---

## 五、总结

### **paper2figure 的核心**
> "我不关心逻辑，我只要把 PDF 里的图漂亮地重现到 PPT"

**设计哲学**: 视觉重现 > 逻辑抽取

---

### **AutoFigure 的核心**
> "我让 LLM 看图理解，然后生成可编辑的 SVG"

**设计哲学**: 视觉理解 + 可编辑性

---

### **logicflow 应该是什么**
> "我从文本抽取逻辑结构，然后可视化成图"

**设计哲学**: 逻辑结构 > 视觉效果

**关键差异**: logicflow 的输入是**抽象的逻辑**，不是**具体的图**。

---

**报告完成日期**: 2026-02-20
**整理人**: Claude Code
