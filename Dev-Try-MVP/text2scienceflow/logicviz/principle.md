# 🎯 复杂技术路线图生成系统 - 新方案设计

> **目标**：生成类似 examplePic 的学术技术路线图
> **挑战**：三栏布局 + 虚线框嵌套 + 高信息密度 + 颜色分区

---

## 一、核心挑战分析

### examplePic 示例的复杂特征

| 维度 | 特征 | 技术难度 |
|------|------|---------|
| **布局结构** | 三栏（阶段-内容-方法） | ⭐⭐⭐⭐⭐ |
| **分组嵌套** | 虚线框包围多个模块 | ⭐⭐⭐⭐ |
| **信息密度** | 20-50 个模块 | ⭐⭐⭐ |
| **连线复杂度** | 横向+纵向+跨栏箭头 | ⭐⭐⭐⭐⭐ |
| **视觉风格** | 彩色分区 + 标题栏 | ⭐⭐⭐ |
| **文字排版** | 多行文字 + 自动换行 | ⭐⭐⭐ |

---

## 二、新架构设计

### 🎯 核心思想：**分层抽取 + 模板驱动**

```
文本输入
  ↓
【Phase 1: 结构化抽取】
  LLM 抽取分层结构（不是简单的 nodes+edges）
  ↓
{
  "stages": [          // 大阶段（绪论、核心概念、...）
    {
      "title": "绪论",
      "color": "#e3f2fd",
      "left_column": ["研究背景", "理论基础"],
      "center_column": {
        "groups": [    // 虚线框分组
          {
            "items": ["模块1", "模块2", ...]
          }
        ]
      },
      "right_column": ["文献研究法", "调查法"]
    }
  ],
  "connections": [...]
}
  ↓
【Phase 2: 模板驱动布局】
  选择模板 → 计算三栏位置 → 虚线框嵌套
  ↓
layout_roadmap.json
  ↓
【Phase 3: 精细渲染】
  SVG/Canvas 绘制 + 彩色分区 + 虚线框
  ↓
final.svg / final.png / presentation.pptx
```

---

## 三、Phase 1: 结构化抽取（核心创新）

### 问题：简单的 nodes+edges 无法表达复杂路线图

**旧方案**（LogicViz）：
```json
{
  "nodes": [{"id": "N01", "label": "..."}, ...],
  "edges": [{"from": "N01", "to": "N02"}, ...]
}
```
❌ 无法表达：阶段、栏位、分组、嵌套

---

### 新方案：**分层 JSON Schema**

```json
{
  "roadmap_type": "academic_research",
  "title": "人工智能在教育领域应用【技术路线图】",

  "stages": [
    {
      "id": "S1",
      "title": "绪论",
      "color": "#e3f2fd",
      "position": 1,

      "left_column": {
        "title": "阶段",
        "items": [
          {"label": "问题剖析阶段", "description": "..."}
        ]
      },

      "center_column": {
        "title": "研究思路",
        "groups": [
          {
            "id": "G1",
            "style": "dashed_box",
            "items": [
              {"label": "研究背景及意义"},
              {"label": "文献综述"},
              {"label": "研究方法"},
              {"label": "研究内容"}
            ],
            "internal_flow": [
              {"from": 0, "to": 1},
              {"from": 1, "to": 2}
            ]
          }
        ]
      },

      "right_column": {
        "title": "方法",
        "items": [
          {"label": "文献研究法"},
          {"label": "调查法"}
        ]
      },

      "cross_column_connections": [
        {"from": "left.0", "to": "center.G1.0"},
        {"from": "center.G1.2", "to": "right.0"}
      ]
    },

    {
      "id": "S2",
      "title": "核心概念",
      "color": "#f3e5f5",
      "position": 2,
      // ... 类似结构
    }
  ],

  "stage_connections": [
    {"from": "S1", "to": "S2", "type": "vertical"}
  ]
}
```

---

### LLM Prompt 设计（关键）

```python
prompt = f"""
Extract a structured academic research roadmap from the method text.

Output MUST be valid JSON with this EXACT schema:

{{
  "title": "研究标题",
  "roadmap_type": "academic_research",

  "stages": [
    {{
      "id": "S1",
      "title": "阶段名称（如：绪论、核心概念、系统设计等）",
      "color": "#e3f2fd",

      "left_column": {{
        "title": "栏位标题（如：阶段、基本思路）",
        "items": [
          {{"label": "项目标签", "description": "可选描述"}}
        ]
      }},

      "center_column": {{
        "title": "研究思路/研究内容",
        "groups": [
          {{
            "id": "G1",
            "title": "分组标题（可选）",
            "items": [
              {{"label": "具体内容模块"}}
            ],
            "internal_flow": [
              {{"from": 0, "to": 1}},
              {{"from": 1, "to": 2}}
            ]
          }}
        ]
      }},

      "right_column": {{
        "title": "方法",
        "items": [
          {{"label": "研究方法名称"}}
        ]
      }},

      "cross_column_connections": [
        {{"from": "left.0", "to": "center.G1.0"}},
        {{"from": "center.G1.items.last", "to": "right.0"}}
      ]
    }}
  ],

  "stage_connections": [
    {{"from": "S1", "to": "S2", "type": "vertical"}}
  ]
}}

CRITICAL RULES:
1. 识别研究的大阶段（通常 4-7 个）
2. 每个阶段必须有左中右三栏
3. 中栏是重点，要有虚线框分组
4. 不同阶段用不同颜色（#e3f2fd, #f3e5f5, #e8f5e9, #fff3e0）
5. 输出 JSON only, no explanations

Method text (first 10000 chars):
\"\"\"
{method_text[:10000]}
\"\"\"

Reference examples (learn the structure):
{json.dumps(example_structures, ensure_ascii=False)}
"""
```

**关键改进**：
- ✅ max_chars: 10000（需要更多上下文）
- ✅ max_tokens: 3000-5000（结构复杂）
- ✅ 提供示例结构（few-shot learning）
- ✅ 严格的 JSON schema

---

## 四、Phase 2: 模板驱动布局

### 问题：Graphviz 无法处理三栏 + 虚线框嵌套

❌ Graphviz/NetworkX 擅长：简单的 DAG 布局
❌ 不擅长：复杂的区域划分 + 嵌套框

---

### 解决方案：**预定义模板 + 自适应计算**

#### 模板 1: 三栏垂直递进型（0.jpeg / 1.jpeg 风格）

```python
class ThreeColumnVerticalTemplate:
    """三栏垂直递进模板"""

    # 画布配置
    canvas_width = 1200
    canvas_height = 1600  # 根据阶段数量自适应

    # 栏位配置
    left_column_width = 200
    center_column_width = 700
    right_column_width = 250
    column_gap = 25

    # 阶段配置
    stage_height = 200  # 基础高度，根据内容自适应
    stage_gap = 30

    def compute_layout(self, roadmap: dict) -> dict:
        """计算所有元素的位置"""

        layout = {
            "canvas": {"width": self.canvas_width, "height": 0},
            "stages": []
        }

        current_y = 50  # 起始 y 坐标

        for stage in roadmap["stages"]:
            stage_layout = self._layout_stage(stage, current_y)
            layout["stages"].append(stage_layout)

            # 更新 y 坐标
            current_y += stage_layout["height"] + self.stage_gap

        layout["canvas"]["height"] = current_y + 50

        return layout

    def _layout_stage(self, stage: dict, y_start: int) -> dict:
        """布局单个阶段"""

        # 计算三栏位置
        left_x = 50
        center_x = left_x + self.left_column_width + self.column_gap
        right_x = center_x + self.center_column_width + self.column_gap

        # 计算中栏高度（包含所有分组）
        center_height = self._calculate_center_height(stage["center_column"])

        # 左栏高度
        left_height = len(stage["left_column"]["items"]) * 60

        # 右栏高度
        right_height = len(stage["right_column"]["items"]) * 60

        # 取最大高度
        stage_height = max(center_height, left_height, right_height) + 100

        return {
            "id": stage["id"],
            "title": stage["title"],
            "color": stage["color"],
            "bbox": {
                "x": 0,
                "y": y_start,
                "width": self.canvas_width,
                "height": stage_height
            },
            "left_column": self._layout_column(
                stage["left_column"],
                left_x, y_start + 60,
                self.left_column_width
            ),
            "center_column": self._layout_center_column(
                stage["center_column"],
                center_x, y_start + 60,
                self.center_column_width
            ),
            "right_column": self._layout_column(
                stage["right_column"],
                right_x, y_start + 60,
                self.right_column_width
            ),
            "height": stage_height
        }

    def _layout_center_column(self, center: dict, x: int, y: int, width: int) -> dict:
        """布局中栏（最复杂，包含虚线框分组）"""

        groups_layout = []
        current_y = y

        for group in center["groups"]:
            # 计算虚线框大小
            item_count = len(group["items"])
            group_height = item_count * 50 + 40  # 每个 item 50px + padding

            # 虚线框
            dashed_box = {
                "x": x,
                "y": current_y,
                "width": width,
                "height": group_height,
                "style": "dashed",
                "stroke": "#999",
                "fill": "none"
            }

            # 内部 items 布局
            items_layout = []
            item_y = current_y + 20

            for item in group["items"]:
                items_layout.append({
                    "label": item["label"],
                    "bbox": {
                        "x": x + 20,
                        "y": item_y,
                        "width": width - 40,
                        "height": 40
                    }
                })
                item_y += 50

            groups_layout.append({
                "id": group["id"],
                "dashed_box": dashed_box,
                "items": items_layout
            })

            current_y += group_height + 20  # 组间间距

        return {
            "groups": groups_layout,
            "total_height": current_y - y
        }

    # ... 其他辅助方法
```

---

#### 模板 2: 横向分层型（2.jpeg 风格）

```python
class HorizontalLayeredTemplate:
    """横向分层模板（每个阶段占一个横条）"""

    def _layout_stage(self, stage: dict, y_start: int) -> dict:
        """每个阶段是一个横向条形区域"""

        # 阶段标题横条
        title_bar = {
            "x": 50,
            "y": y_start,
            "width": self.canvas_width - 100,
            "height": 50,
            "text": stage["title"],
            "fill": stage["color"]
        }

        # 内容区域（横向并列多个模块）
        items = stage["center_column"]["groups"][0]["items"]
        item_width = (self.canvas_width - 100 - 20 * len(items)) / len(items)

        items_layout = []
        current_x = 50

        for item in items:
            items_layout.append({
                "label": item["label"],
                "bbox": {
                    "x": current_x,
                    "y": y_start + 60,
                    "width": item_width,
                    "height": 80
                }
            })
            current_x += item_width + 20

        return {
            "title_bar": title_bar,
            "items": items_layout,
            "height": 160
        }
```

---

## 五、Phase 3: 精细渲染（SVG 生成）

### 挑战：复杂的视觉元素

1. **彩色分区背景**
2. **虚线框嵌套**
3. **多种箭头**（横向、纵向、跨栏、曲线）
4. **文字自动换行**
5. **标题栏样式**

---

### 方案 A: 纯代码生成（推荐）

```python
def render_roadmap_svg(layout: dict, roadmap: dict) -> str:
    """渲染为 SVG"""

    svg_parts = [
        f'<svg width="{layout["canvas"]["width"]}" height="{layout["canvas"]["height"]}" '
        f'xmlns="http://www.w3.org/2000/svg">',
        '<defs>',
        '  <marker id="arrowhead" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">',
        '    <polygon points="0 0, 10 3.5, 0 7" fill="#666" />',
        '  </marker>',
        '</defs>',
    ]

    # 渲染每个阶段
    for stage_layout, stage_data in zip(layout["stages"], roadmap["stages"]):
        # 1. 阶段背景色
        svg_parts.append(
            f'<rect x="0" y="{stage_layout["bbox"]["y"]}" '
            f'width="{layout["canvas"]["width"]}" height="{stage_layout["height"]}" '
            f'fill="{stage_data["color"]}" opacity="0.3" />'
        )

        # 2. 阶段标题栏
        svg_parts.append(
            f'<rect x="50" y="{stage_layout["bbox"]["y"]}" '
            f'width="{layout["canvas"]["width"] - 100}" height="40" '
            f'fill="{stage_data["color"]}" rx="20" />'
        )
        svg_parts.append(
            f'<text x="{layout["canvas"]["width"] / 2}" y="{stage_layout["bbox"]["y"] + 25}" '
            f'font-size="18" font-weight="bold" text-anchor="middle" fill="#333">'
            f'{stage_data["title"]}</text>'
        )

        # 3. 虚线框（中栏分组）
        for group_layout in stage_layout["center_column"]["groups"]:
            box = group_layout["dashed_box"]
            svg_parts.append(
                f'<rect x="{box["x"]}" y="{box["y"]}" '
                f'width="{box["width"]}" height="{box["height"]}" '
                f'fill="none" stroke="{box["stroke"]}" stroke-width="2" '
                f'stroke-dasharray="5,5" rx="8" />'
            )

            # 内部 items
            for item_layout in group_layout["items"]:
                bbox = item_layout["bbox"]

                # 模块矩形
                svg_parts.append(
                    f'<rect x="{bbox["x"]}" y="{bbox["y"]}" '
                    f'width="{bbox["width"]}" height="{bbox["height"]}" '
                    f'fill="white" stroke="#666" stroke-width="1.5" rx="4" />'
                )

                # 文字（自动换行）
                wrapped_text = wrap_text(item_layout["label"], bbox["width"] - 10)
                for i, line in enumerate(wrapped_text):
                    svg_parts.append(
                        f'<text x="{bbox["x"] + bbox["width"] / 2}" '
                        f'y="{bbox["y"] + 20 + i * 16}" '
                        f'font-size="14" text-anchor="middle" fill="#333">{line}</text>'
                    )

        # 4. 左栏和右栏
        # ... 类似渲染

        # 5. 箭头
        # ... 复杂箭头路径

    svg_parts.append('</svg>')
    return '\n'.join(svg_parts)
```

---

### 方案 B: LLM 辅助美化（可选）

```python
def llm_enhance_svg(base_svg: str, roadmap: dict) -> str:
    """LLM 美化 SVG（添加渐变、阴影、图标等）"""

    prompt = f"""
    Enhance this academic research roadmap SVG with professional styling.

    You can:
    - Add subtle gradients to stage backgrounds
    - Add shadows to boxes
    - Add icons for different research methods
    - Improve typography

    DO NOT:
    - Change layout or positions
    - Remove any content

    Roadmap structure:
    {json.dumps(roadmap, indent=2, ensure_ascii=False)}

    Base SVG:
    {base_svg}

    Output ONLY the enhanced SVG code.
    """

    # ... LLM 调用
```

---

## 六、完整实现架构

```
roadmap_generator/
├── __init__.py
├── pipeline.py               # 主流程
├── extractors/
│   ├── __init__.py
│   ├── structured_extractor.py  # Phase 1: 结构化抽取
│   └── validators.py            # 验证逻辑
├── templates/
│   ├── __init__.py
│   ├── base_template.py         # 模板基类
│   ├── three_column_vertical.py # 三栏垂直模板
│   ├── horizontal_layered.py    # 横向分层模板
│   └── examples/                # 示例结构（few-shot）
│       ├── example_0.json
│       ├── example_1.json
│       └── example_2.json
├── renderers/
│   ├── __init__.py
│   ├── svg_renderer.py          # SVG 渲染器
│   └── utils.py                 # 文字换行、箭头路径等
├── exporters/
│   ├── __init__.py
│   ├── png_exporter.py          # SVG → PNG
│   ├── ppt_exporter.py          # SVG → PPT
│   └── drawio_exporter.py       # JSON → draw.io
└── cli.py                       # 命令行工具
```

---

## 七、关键技术细节

### 1. 文字自动换行

```python
def wrap_text(text: str, max_width_px: int, font_size: int = 14) -> list:
    """
    自动换行（中英文混合）
    """
    # 估算：英文字母 ~7px, 中文字符 ~14px
    max_chars = int(max_width_px / 10)  # 保守估计

    if len(text) <= max_chars:
        return [text]

    # 按语义切分
    words = text.split()
    lines = []
    current_line = ""

    for word in words:
        if len(current_line + word) <= max_chars:
            current_line += word + " "
        else:
            lines.append(current_line.strip())
            current_line = word + " "

    if current_line:
        lines.append(current_line.strip())

    return lines
```

### 2. 跨栏箭头路径计算

```python
def compute_cross_column_arrow(from_bbox: dict, to_bbox: dict) -> str:
    """
    计算跨栏箭头的 SVG path
    """
    # 起点：from_bbox 右侧中点
    x1 = from_bbox["x"] + from_bbox["width"]
    y1 = from_bbox["y"] + from_bbox["height"] / 2

    # 终点：to_bbox 左侧中点
    x2 = to_bbox["x"]
    y2 = to_bbox["y"] + to_bbox["height"] / 2

    # 贝塞尔曲线控制点
    mid_x = (x1 + x2) / 2

    path = f"M {x1},{y1} C {mid_x},{y1} {mid_x},{y2} {x2},{y2}"

    return path
```

### 3. 虚线框智能调整

```python
def auto_adjust_dashed_box(items: list, padding: int = 20) -> dict:
    """
    根据内部 items 自动调整虚线框大小
    """
    if not items:
        return None

    # 计算 bounding box
    min_x = min(item["bbox"]["x"] for item in items)
    min_y = min(item["bbox"]["y"] for item in items)
    max_x = max(item["bbox"]["x"] + item["bbox"]["width"] for item in items)
    max_y = max(item["bbox"]["y"] + item["bbox"]["height"] for item in items)

    return {
        "x": min_x - padding,
        "y": min_y - padding,
        "width": max_x - min_x + 2 * padding,
        "height": max_y - min_y + 2 * padding
    }
```

---

## 八、实施计划

### MVP (第 1 周)

**目标**：生成基础的三栏路线图

- [ ] Phase 1: 结构化抽取 (LLM + JSON schema)
- [ ] Phase 2: 三栏垂直模板布局
- [ ] Phase 3: SVG 基础渲染（彩色分区 + 虚线框）
- [ ] Phase 4: PNG / PPT 导出

**测试**：用 examplePic/0.jpeg 对应的文本测试

---

### v1.0 (第 2 周)

**目标**：支持多种模板 + 美化

- [ ] 横向分层模板
- [ ] 复杂箭头路径
- [ ] LLM 美化（可选）
- [ ] 文字自动换行优化

---

### v2.0 (第 3-4 周)

**目标**：交互式编辑 + 模板库

- [ ] Web UI（拖拽调整）
- [ ] 模板库（10+ 种学术路线图风格）
- [ ] 批量生成

---

## 九、预期效果对比

| 维度 | examplePic 原图 | 生成的路线图 |
|------|----------------|--------------|
| **布局结构** | 三栏 + 虚线框 | ✅ 完全一致 |
| **信息密度** | 20-50 模块 | ✅ 支持 |
| **颜色分区** | 淡蓝/淡紫/淡绿 | ✅ 自动配色 |
| **箭头复杂度** | 横向+纵向+跨栏 | ✅ 全部支持 |
| **视觉精细度** | 手工调整 | ⚠️ 80-90% |

---

## 十、与简单流程图方案的对比

| 维度 | LogicViz (简单流程图) | RoadmapGen (复杂路线图) |
|------|---------------------|----------------------|
| **目标场景** | 方法逻辑流程 | 学术技术路线图 |
| **节点数量** | 4-10 个 | 20-50 个 |
| **布局方式** | Graphviz 自动 | 模板驱动 + 手工调整 |
| **数据结构** | nodes + edges | stages + columns + groups |
| **视觉复杂度** | 简单 | 高（虚线框+彩色分区） |
| **实现难度** | ⭐⭐ | ⭐⭐⭐⭐⭐ |
| **开发时间** | 1 周 | 3-4 周 |

---

## 十一、下一步行动

### A. 立即开始实现 MVP
- 写 `structured_extractor.py`（结构化抽取）
- 写 `three_column_vertical.py`（三栏模板）
- 写 `svg_renderer.py`（SVG 渲染）
- **预计时间**：4-6 小时完成核心代码

### B. 先做原型验证
- 手工构造一个 roadmap.json（按照新 schema）
- 直接测试模板布局 + SVG 渲染
- 看看效果是否接近 examplePic

### C. 准备示例数据
- 提取 examplePic/0.jpeg 对应的文本
- 手工标注期望的结构化输出
- 用于训练/验证 LLM 抽取质量

---

**文档创建日期**: 2026-02-20
**设计状态**: 待实施
**推荐下一步**: A（直接实现 MVP）
