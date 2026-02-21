# logicflow Pipeline 问题分析报告

> 生成时间: 2026-02-20
> 分析范围: logic_extract → draft_generate → layout_from_image → svg_generate → export_formats
> 测试数据: `outputs/run_20260216_161516/`

---

## 一、logic_extract：输出严重截断

### 问题 1：输入被截断到 1000 字符

**位置**: [`logic_extract.py:59`](../steps/logic_extract.py#L59)

```python
def _llm_logic_prompt(method_text: str, max_chars: int = 1000) -> str:
    if len(method_text) > max_chars:
        method_text = method_text[:max_chars]
```

**影响**: 1000 字符约等于 150 个英文单词，不足以覆盖一篇方法描述的完整逻辑，导致上下文丢失。

---

### 问题 2：输出 token 限制太小，edges 放不进去

**位置**: [`logic_extract.py:105`](../steps/logic_extract.py#L105)

```python
max_output_tokens=400
```

**影响**: 400 token 只够输出 4-5 个 node 的 JSON。edges 在后面输出，大概率被截断或根本输不出来。

**实际证据** - `logic_graph.json`:
```json
{
  "nodes": [
    {"id": "N01", "label": "ClearAgent Overview", ...},
    {"id": "N02", "label": "Configuration", ...},
    {"id": "N03", "label": "System Prompt", ...},
    {"id": "N04", "label": "Problem Description", ...}
  ],
  "edges": []  // ❌ 空数组 - 关键问题
}
```

**结论**: edges 为空是直接结果，**整个后续流程丢掉了最核心的"逻辑关系"**。

---

### 问题 3：大量代码重复（100+ 行）

**位置**: [`logic_extract.py:148-248`](../steps/logic_extract.py#L148-L248)

retry 和 fix 两段逻辑各自完整复制了 provider 判断 + API 调用，分布在不同位置，与第一次调用完全相同。

**影响**: 维护成本极高，修改 API 调用需要改 3 个地方。

---

## 二、layout_from_image：节点和框的对应关系是随机的

### 问题 4：按索引顺序强行匹配节点和 SAM 框

**位置**: [`layout_from_image.py:109-126`](../steps/layout_from_image.py#L109-L126)

```python
for idx, item in enumerate(items):      # SAM 按面积排序
    ...
    if idx < len(nodes):
        node_label = nodes[idx].get("label", ...)  # 第 N 个框配第 N 个节点
```

**问题分析**:
- **SAM 的框**: 按**面积大小**排序（最大 → 最小）
- **logic_graph 的节点**: 按**逻辑顺序**排列
- **两者之间**: 没有任何语义关联

**实际证据** - `layout_plan_sam.json`:

| SAM 框 | bbox | 被分配的标签 | 问题 |
|--------|------|-------------|------|
| SAM00 | `[19, 21, 209, 473]` | "ClearAgent Overview" | 图左侧一个细长列，和"Overview"概念无关 |
| SAM01 | `[1217, 22, 1389, 271]` | "Configuration" | 右上角的框，恰好对上了吗？无法确定 |
| SAM08 | `[21, 21, 188, 42]` | "Box09" | 嵌套在 SAM00 里，重复检测 |

**结论**: 标签对应是**按运气**，不是按语义匹配。

---

### 问题 5：超出 logic_graph 节点数量的框全部无语义

**实际数据**:
- `logic_graph.json`: 4 个节点
- `layout_plan_sam.json`: 20 个框

SAM04-SAM19（共 16 个框）的 label 全是 `"Box05"` 到 `"Box20"`，因为 logic_graph 只有 4 个节点。

**结论**: **80% 的框（16/20）完全没有语义标签**。

---

### 问题 6：SAM 检测出了嵌套框，没有过滤

**实际数据**:
- SAM00: `[19, 21, 209, 473]` （大框，宽 190px × 高 452px）
- SAM08: `[21, 21, 188, 42]` （小框，完全嵌套在 SAM00 里）

两个高度重叠的框同时存在，最终 SVG 里有嵌套矩形，视觉混乱。

**根本原因**: SAM NMS 参数 `iou_threshold=0.3` 只过滤了部分重叠，没有处理完全嵌套的情况。

---

## 三、svg_generate：只是几何描边，完全没有图语义

### 问题 7：无连线（箭头）

**位置**: [`svg_generate.py:36-42`](../steps/svg_generate.py#L36-L42)

```python
for item in items:
    x1, y1, x2, y2 = item["bbox"]
    parts.append(_rect(...))
    parts.append(_text(...))
# 没有任何 line / path / marker 元素
```

**实际证据** - `final_sam.svg`:
- 总共 44 行
- 只有 `<rect>` 和 `<text>`
- **零个** `<line>`、`<path>` 或 `<marker>`

**结论**: 输出的 SVG 完全没有箭头，不是"流程图"而是"框的罗列"。

---

### 问题 8：固定字体大小，小框放不下文字

**代码**:
```python
<text x="{x1+12}" y="{y1+28}" font-size="16">
```

**实际证据**:
- `Box14 = [566, 520, 701, 549]` → 高度只有 29px
- 文字 y 坐标 = 520 + 28 = 548
- 框底部 y = 549
- **文字基线已经贴近框底，超出视觉范围**

---

### 问题 9：节点没有视觉区分

所有框颜色相同（stroke `#4a6f8f`），不按 role（overview / component / input）区分颜色。

**结论**: 视觉上完全没有层次感，无法快速理解图的结构。

---

## 四、export_formats：标签信息丢失，PPT 重复绘制

### 问题 10：draw.io 导出丢掉了所有节点标签

**位置**: [`export_formats.py:41-44`](../steps/export_formats.py#L41-L44)

```python
state.layout_items = [
    {"bbox_px": item["bbox"]}  # ❌ 只传了坐标，label/role 全丢了
    for item in layout_plan.get("items", [])
]
state.fig_mask = []  # ❌ 文字内容层为空
```

**影响**: drawio_exporter 没有收到任何文字信息，输出的 draw.io 文件里**框都是匿名的**（无标签）。

---

### 问题 11：PPT 每个节点重复绘制两次

**位置**: [`export_formats.py:88-96`](../steps/export_formats.py#L88-L96)

```python
# 第一次绘制：纯几何形状
shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, ...)
shape.fill.solid()
shape.fill.fore_color.rgb = RGBColor(255, 255, 255)
shape.line.color.rgb = RGBColor(74, 111, 143)

# 第二次绘制：文字框
add_text_element(slide, {"bbox": item["bbox"], "text": item.get("label", "")})
```

**问题**: 同一个位置两个 shape 重叠：
- 一个纯几何形状（白色填充 + 蓝色边框，无文字）
- 一个文字框（黑色文字，无背景框线）

**影响**: 形状和文字的边框不完全重合，在 PPT 里产生视觉错位。

---

## 五、整体架构：流水线各步骤之间断路

### 问题 12：logic_graph 从未被用于指导图的生成

`draft_generate.py` 里把 `logic_graph` 放进 prompt 里让 LLM 生图，但：
- ❌ prompt 里没有约束图中框的数量必须等于节点数量
- ❌ 也没有约束布局中必须有 edges 对应的箭头

**结论**: LLM 生成的图有多少个框，完全取决于 LLM 的创意，与 logic_graph 的节点**无强制关联**。

---

### 问题 13：关系（edges）在整条链路中完全没有被使用

**数据流追踪**:
```
logic_extract
  ↓ edges 为空（即使不空也没人用）
draft_generate
  ↓ 不使用 edges
layout_from_image
  ↓ 不处理 edges，也不输出 edges
svg_generate
  ↓ 不生成箭头
export_formats
  ↓ 不传 edges 给 draw.io/PPT
```

**结论**: **edges 字段从生到死没有一步被消费**。核心目标"逻辑可视化"未实现。

---

### 问题 14：各步骤之间没有任何质量校验

| 验证点 | 当前状态 | 影响 |
|--------|---------|------|
| logic_graph 节点数（4）≠ SAM 框数（20） | ❌ 无警告 | 标签乱贴不被发现 |
| LLM 生成的图是否包含 logic_graph 的节点 | ❌ 无验证 | 图与逻辑不一致 |
| layout_plan 是否包含 edges | ❌ 无验证 | 无关系的图被接受 |
| 步骤间数据格式 | ❌ 无 schema 校验 | 运行时错误难排查 |

---

## 六、性能问题

### 问题 15：CPU SAM 推理时间过长

**实际数据**:
```
Speed: 22.4ms preprocess, 265134.2ms inference, 199.9ms postprocess
```

- **推理时间**: 265 秒（约 4.4 分钟）
- **总时间**: 约 4.5 分钟 / 张图

**影响**: 不适合生产环境或交互式使用。

---

## 总结表

| 问题类别 | 核心缺陷 | 代码位置 | 影响 |
|---------|---------|---------|------|
| **逻辑抽取** | 输入截 1000 字、输出截 400 token | `logic_extract.py:59,105` | edges 为空，无逻辑关系 |
| **布局对齐** | 框和节点按索引匹配，语义无关 | `layout_from_image.py:109-126` | 标签全部乱贴 |
| **SAM 重叠** | 嵌套框没有过滤 | `layout_from_image.py:87-97` | SVG 里有嵌套矩形 |
| **SVG 生成** | 无箭头、无着色、无换行 | `svg_generate.py:36-42` | 输出是"框的罗列"而非流程图 |
| **draw.io 导出** | 标签信息丢失 | `export_formats.py:41-44` | 输出是匿名框 |
| **PPT 导出** | 双层重叠绘制 | `export_formats.py:88-96` | 视觉错位 |
| **架构断路** | edges 全链路未使用 | 全流程 | 核心目标"逻辑可视化"未实现 |
| **性能** | CPU SAM 推理 4.5 分钟 | - | 不适合生产 |

---

## 最根本的问题

**logic_graph 的 edges 从未流通到任何后续步骤**，导致整个 pipeline 的输出只是一堆框，而不是有逻辑关系的流程图。

即使解决了所有其他问题，如果 edges 不被使用，这个 pipeline 也**不能完成"逻辑结构可视化"的核心目标**。

---

## 优先修复建议

### P0（核心功能缺失）
1. **修复 logic_extract edges 输出**: 增加 `max_output_tokens` 到 1500+，确保 edges 能输出
2. **在 svg_generate/export_formats 中使用 edges**: 生成箭头/连线

### P1（质量问题）
3. **增加输入长度限制**: `max_chars` 提升到 5000-10000
4. **实现节点-框的语义对齐**: 用 LLM 或规则匹配节点和检测到的框
5. **过滤 SAM 嵌套框**: IoU 检测 + 父子框过滤

### P2（用户体验）
6. **SVG 按 role 着色**: 不同节点类型用不同颜色
7. **draw.io 传递标签**: 修复 `export_formats.py:41-44`
8. **PPT 避免重复绘制**: 移除 `add_shape`，只用 `add_text_element`

### P3（工程质量）
9. **重构重复代码**: 抽取 LLM 调用为独立函数
10. **添加质量校验**: 节点数量、edges 完整性、bbox 合法性
11. **性能优化**: 使用 GPU SAM 或远程 SAM 服务

---

**报告完成日期**: 2026-02-20
**分析人**: Claude Code
**测试运行**: `outputs/run_20260216_161516/`
