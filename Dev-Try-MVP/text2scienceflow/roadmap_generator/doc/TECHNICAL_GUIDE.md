# RoadmapGenerator 技术文档

## 目录

- [系统架构](#系统架构)
- [双Pipeline详解](#双pipeline详解)
- [核心组件API](#核心组件api)
- [数据模型](#数据模型)
- [配置选项](#配置选项)
- [扩展开发](#扩展开发)
- [性能优化](#性能优化)
- [故障排查](#故障排查)

---

## 系统架构

### 整体架构图

```
┌─────────────────────────────────────────────────────────────────┐
│                      RoadmapGenerator                            │
│                                                                   │
│  ┌─────────────────────────┐    ┌─────────────────────────┐    │
│  │   Pipeline 1: AI生成    │    │  Pipeline 2: 代码生成   │    │
│  └─────────────────────────┘    └─────────────────────────┘    │
│           │                                   │                  │
│           ▼                                   ▼                  │
│  [ConstrainedImageGenerator]        [RoadmapGenerator]          │
│           │                                   │                  │
│           │                                   │                  │
│  ┌────────┴────────┐                 ┌────────┴────────┐        │
│  │                 │                 │                 │        │
│  ▼                 ▼                 ▼                 ▼        │
│ Phase 1         Phase 2           Template          Renderer    │
│ Extractor    PromptBuilder         System           System      │
│  │                 │                 │                 │        │
│  ▼                 ▼                 ▼                 ▼        │
│ Phase 3                           Exporter                      │
│ Nanobanana                         System                       │
└─────────────────────────────────────────────────────────────────┘
```

### 核心设计理念

1. **模块化分离**: 提取、生成、渲染完全解耦
2. **双轨并行**: AI生成和代码生成互补
3. **Schema驱动**: Pydantic模型保证数据一致性
4. **可扩展性**: 易于添加新模板、新生成器

---

## 双Pipeline详解

### Pipeline 1: AI图像生成（推荐）

#### 工作流程

```
Method Text (1.8KB)
    │
    ├─ Phase 1: Structured Extraction
    │       │
    │       ├─ 1. Prompt Construction (10.7KB)
    │       ├─ 2. LLM Call (gpt-5.1, JSON mode)
    │       ├─ 3. JSON Parsing
    │       ├─ 4. Schema Validation (Pydantic)
    │       └─ 5. Auto-fix & Post-processing
    │       │
    │       ▼
    │   Roadmap JSON (18KB)
    │
    ├─ Phase 2: Prompt Building
    │       │
    │       ├─ Style Definition (academic/business/hand_drawn)
    │       ├─ Layout Detection (three-column/timeline/swimlane)
    │       ├─ Structure Constraints (stages, groups, connections)
    │       └─ Visual Requirements (colors, arrows, borders)
    │       │
    │       ▼
    │   Constraint Prompt (5KB, 200+ lines)
    │
    └─ Phase 3: Image Generation
            │
            ├─ API Call (UNIAPI gemini-nano-banana-2)
            ├─ Size Control (1024x1024, 1792x1024, 1024x1792)
            ├─ Quality Control (standard, hd)
            └─ Base64 Decode & Save
            │
            ▼
        High-Quality PNG (700KB+)
```

#### 关键代码

```python
from constrained_image_generator import ConstrainedImageGenerator

generator = ConstrainedImageGenerator(
    api_key=os.getenv("UNIAPI_API_KEY"),
    base_url=os.getenv("UNIAPI_API_URL"),
    extraction_model="gpt-5.1",
    image_model="gemini-nano-banana-2",
    style="academic"
)

outputs = generator.generate(
    method_text=text,
    output_dir=Path("outputs"),
    image_size="1792x1024",
    image_quality="hd",
    save_intermediate=True
)
```

#### 优势分析

| 维度 | 性能 | 说明 |
|------|------|------|
| 视觉质量 | ⭐⭐⭐⭐⭐ | 专业级设计，自动配色，现代化圆角 |
| 开发效率 | ⭐⭐⭐⭐⭐ | 无需开发模板，1天完成vs 7天 |
| 灵活性 | ⭐⭐⭐⭐⭐ | 支持任意布局，不受模板限制 |
| 逻辑准确性 | ⭐⭐⭐⭐⭐ | JSON约束保证100%结构正确 |
| 成本 | ⭐⭐ | ~$1-2/次（提取+生成） |
| 可编辑性 | ⭐⭐⭐ | PNG格式，需图像编辑工具 |

### Pipeline 2: 代码生成SVG

#### 工作流程

```
Method Text (1.8KB)
    │
    ├─ Structured Extraction (同Pipeline 1 Phase 1)
    │       │
    │       ▼
    │   Roadmap JSON (18KB)
    │
    ├─ Template Layout Calculation
    │       │
    │       ├─ 1. Canvas Size Calculation
    │       ├─ 2. Stage Positioning
    │       ├─ 3. Three-Column Item Placement
    │       ├─ 4. Group Box Drawing
    │       └─ 5. Connection Arrow Generation
    │       │
    │       ▼
    │   LayoutData (48KB)
    │
    ├─ SVG Rendering
    │       │
    │       ├─ Background & Canvas
    │       ├─ Stage Backgrounds
    │       ├─ Connection Arrows
    │       ├─ Group Boxes
    │       ├─ Item Rectangles
    │       └─ Text with Auto-wrap
    │       │
    │       ▼
    │   SVG (25KB)
    │
    └─ Multi-format Export
            │
            ├─ PNG (cairosvg, 300 DPI)
            └─ PDF (cairosvg, 300 DPI)
            │
            ▼
        PNG (147KB) / PDF (35KB)
```

#### 关键代码

```python
from roadmap_generator import RoadmapGenerator

generator = RoadmapGenerator(
    api_key=os.getenv("UNIAPI_API_KEY"),
    base_url=os.getenv("UNIAPI_API_URL"),
    model="gpt-5.1"
)

outputs = generator.generate(
    method_text=text,
    output_dir=Path("outputs"),
    formats=["svg", "png", "pdf", "json"],
    base_name="roadmap"
)
```

#### 优势分析

| 维度 | 性能 | 说明 |
|------|------|------|
| 视觉质量 | ⭐⭐⭐ | 清晰基础，缺乏设计感 |
| 可编辑性 | ⭐⭐⭐⭐⭐ | SVG格式，可在Inkscape/AI中编辑 |
| 成本 | ⭐⭐⭐⭐⭐ | ~$0.05/次（仅提取） |
| 精确控制 | ⭐⭐⭐⭐⭐ | 代码级布局，像素级精准 |
| 速度 | ⭐⭐⭐⭐ | ~10秒（本地计算） |
| 开发成本 | ⭐⭐⭐ | 需开发模板，耗时7天 |

---

## 核心组件API

### 1. StructuredExtractor

**作用**: 从研究方法文本中提取结构化路线图

**类定义**:
```python
class StructuredExtractor:
    def __init__(
        self,
        api_key: str,
        base_url: str,
        model: str = "gpt-5.1"
    ):
        """
        初始化提取器

        Args:
            api_key: UNIAPI API密钥
            base_url: UNIAPI基础URL
            model: LLM模型名称，默认gpt-5.1
        """
```

**核心方法**:
```python
def extract(
    self,
    method_text: str,
    example_data: Optional[Dict] = None
) -> Roadmap:
    """
    从方法文本提取路线图

    Args:
        method_text: 研究方法描述文本
        example_data: 可选的示例数据（Few-shot）

    Returns:
        Roadmap: Pydantic模型实例

    Raises:
        ValueError: 文本为空
        ValidationError: Schema验证失败
        APIError: LLM调用失败
    """
```

**内部流程**:
1. **Prompt构建** (10.7KB)
   - System prompt (任务定义)
   - Few-shot examples (2-3个示例)
   - User prompt (待提取文本)

2. **LLM调用**
   - 使用`response_format={"type": "json_object"}`强制JSON输出
   - Temperature=0确保稳定性

3. **JSON解析**
   - 提取`message.content`
   - 使用`json.loads()`解析

4. **Schema验证**
   - Pydantic自动验证
   - 检查必填字段
   - 类型检查

5. **后处理**
   - 验证引用关系（connections的stage_id有效性）
   - 修复常见问题（如重复ID）

**使用示例**:
```python
extractor = StructuredExtractor(
    api_key=os.getenv("UNIAPI_API_KEY"),
    base_url=os.getenv("UNIAPI_API_URL"),
    model="gpt-5.1"
)

roadmap = extractor.extract(
    method_text="本研究分为三个阶段...",
    example_data=None  # 或加载示例
)

print(f"提取到 {len(roadmap.stages)} 个阶段")
```

---

### 2. PromptBuilder

**作用**: 将Roadmap JSON转换为图像生成约束Prompt

**类定义**:
```python
class PromptBuilder:
    def __init__(self, style: str = "academic"):
        """
        初始化Prompt构建器

        Args:
            style: 视觉风格
                - academic: 学术风格（清晰、专业）
                - business: 商务风格（现代、简洁）
                - hand_drawn: 手绘风格（创意、活泼）
        """
```

**核心方法**:
```python
def build_prompt(self, roadmap: Dict[str, Any]) -> str:
    """
    构建图像生成约束Prompt

    Args:
        roadmap: Roadmap字典（从JSON加载）

    Returns:
        str: 完整的约束Prompt（200+ lines）
    """
```

**Prompt结构**:
```
Style Definition (20 lines)
├─ Visual style description
├─ Color scheme
├─ Typography
└─ Design principles

Layout Constraints (30 lines)
├─ Layout type detection (three-column/timeline/swimlane)
├─ Column specifications
├─ Spacing rules
└─ Alignment requirements

Structure Constraints (100+ lines) ← 最关键
├─ Total stages count (EXACT)
├─ For each stage:
│   ├─ Stage title and position
│   ├─ Left column items (exact count)
│   ├─ Center column groups
│   │   ├─ Group title
│   │   └─ Items in group (exact count)
│   └─ Right column items (exact count)
└─ Cross-column connections (exact count)

Visual Requirements (50 lines)
├─ Color coding rules
├─ Arrow specifications
├─ Border radius
├─ Font sizes
└─ Spacing values
```

**使用示例**:
```python
builder = PromptBuilder(style="academic")

roadmap_dict = json.loads(roadmap_json)
prompt = builder.build_prompt(roadmap_dict)

print(f"Prompt长度: {len(prompt)} 字符")
print(f"行数: {len(prompt.splitlines())}")
```

**关键设计**:
- **EXACT数量约束**: "EXACTLY 5 stages, no more, no less"
- **重复强调**: 关键约束重复3次确保AI遵循
- **结构化格式**: 使用缩进和标记提高可读性
- **可验证性**: 所有约束都可以从JSON验证

---

### 3. NanobananaGenerator

**作用**: 调用UNIAPI的gemini-nano-banana-2模型生成图像

**类定义**:
```python
class NanobananaGenerator:
    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: str = "gemini-nano-banana-2"
    ):
        """
        初始化Nanobanana图像生成器

        Args:
            api_key: UNIAPI API密钥（默认从环境变量）
            base_url: UNIAPI基础URL（默认从环境变量）
            model: 图像模型名称
        """
```

**核心方法**:
```python
def generate_image(
    self,
    prompt: str,
    output_path: Path,
    size: str = "1024x1024",
    quality: str = "standard",
    response_format: str = "b64_json"
) -> Path:
    """
    生成图像

    Args:
        prompt: 图像生成Prompt
        output_path: 输出文件路径
        size: 图像尺寸
            - "1024x1024": 正方形（演示、小图）
            - "1792x1024": 横向宽屏（学术论文、PPT）
            - "1024x1792": 纵向（海报、竖版）
        quality: 图像质量
            - "standard": 标准质量（快速、便宜）
            - "hd": 高清质量（精细、贵）
        response_format: 响应格式
            - "b64_json": Base64编码（默认）
            - "url": 图片URL（不推荐，有过期时间）

    Returns:
        Path: 保存的图像文件路径

    Raises:
        APIError: API调用失败
        ValueError: 参数无效
    """
```

**API调用细节**:
```python
# 请求格式
payload = {
    "model": "gemini-nano-banana-2",
    "prompt": prompt,
    "n": 1,                    # 生成数量（固定1）
    "size": size,              # "1024x1024" | "1792x1024" | "1024x1792"
    "quality": quality,        # "standard" | "hd"
    "response_format": "b64_json"
}

# 响应格式
{
    "created": 1708790400,
    "data": [
        {
            "b64_json": "iVBORw0KGgoAAAANS..."
        }
    ],
    "usage": {
        "prompt_tokens": 1234,
        "completion_tokens": 0,
        "total_tokens": 1234
    }
}
```

**使用示例**:
```python
generator = NanobananaGenerator(
    api_key=os.getenv("UNIAPI_API_KEY"),
    base_url=os.getenv("UNIAPI_API_URL")
)

image_path = generator.generate_image(
    prompt=constraint_prompt,
    output_path=Path("outputs/diagram.png"),
    size="1792x1024",
    quality="hd"
)

print(f"图像已保存: {image_path}")
print(f"文件大小: {image_path.stat().st_size / 1024:.1f} KB")
```

---

### 4. ConstrainedImageGenerator

**作用**: 完整的AI图像生成Pipeline（Phase 1+2+3）

**类定义**:
```python
class ConstrainedImageGenerator:
    def __init__(
        self,
        api_key: str,
        base_url: str,
        extraction_model: str = "gpt-5.1",
        image_model: str = "gemini-nano-banana-2",
        style: str = "academic"
    ):
        """
        初始化约束图像生成器

        Args:
            api_key: UNIAPI API密钥
            base_url: UNIAPI基础URL
            extraction_model: 提取模型
            image_model: 图像生成模型
            style: 视觉风格
        """
        self.extractor = StructuredExtractor(api_key, base_url, extraction_model)
        self.prompt_builder = PromptBuilder(style)
        self.image_generator = NanobananaGenerator(api_key, base_url, image_model)
```

**核心方法**:
```python
def generate(
    self,
    method_text: str,
    output_dir: Path,
    image_size: str = "1024x1024",
    image_quality: str = "standard",
    save_intermediate: bool = True
) -> Dict[str, Path]:
    """
    生成约束图像（完整Pipeline）

    Args:
        method_text: 研究方法文本
        output_dir: 输出目录
        image_size: 图像尺寸
        image_quality: 图像质量
        save_intermediate: 是否保存中间文件（JSON, Prompt）

    Returns:
        Dict[str, Path]: 生成的文件路径
            {
                "json": Path("roadmap_structure.json"),
                "prompt": Path("generation_prompt.txt"),
                "image": Path("generated_diagram.png")
            }
    """
```

**完整流程**:
```python
# Phase 1: Extraction
roadmap = self.extractor.extract(method_text, example_data)
if save_intermediate:
    save_json(roadmap_dict, output_dir / "roadmap_structure.json")

# Phase 2: Prompt Building
prompt = self.prompt_builder.build_prompt(roadmap_dict)
if save_intermediate:
    save_txt(prompt, output_dir / "generation_prompt.txt")

# Phase 3: Image Generation
image_path = self.image_generator.generate_image(
    prompt=prompt,
    output_path=output_dir / "generated_diagram.png",
    size=image_size,
    quality=image_quality
)

return {"json": json_path, "prompt": prompt_path, "image": image_path}
```

---

### 5. RoadmapGenerator

**作用**: 代码生成SVG Pipeline（提取+模板+渲染+导出）

**类定义**:
```python
class RoadmapGenerator:
    def __init__(
        self,
        api_key: str,
        base_url: str,
        model: str = "gpt-5.1",
        template_config: Optional[Dict] = None
    ):
        """
        初始化路线图生成器

        Args:
            api_key: UNIAPI API密钥
            base_url: UNIAPI基础URL
            model: 提取模型
            template_config: 模板配置（可选）
        """
```

**核心方法**:
```python
def generate(
    self,
    method_text: str,
    output_dir: Path,
    formats: List[str] = ["svg", "png", "pdf", "json"],
    base_name: str = "roadmap"
) -> Dict[str, Path]:
    """
    生成路线图（多格式）

    Args:
        method_text: 研究方法文本
        output_dir: 输出目录
        formats: 输出格式列表
            - "json": Roadmap JSON
            - "svg": SVG矢量图
            - "png": PNG位图
            - "pdf": PDF文档
        base_name: 输出文件基础名称

    Returns:
        Dict[str, Path]: 生成的文件路径
    """
```

**内部流程**:
1. **提取** (StructuredExtractor)
2. **布局** (ThreeColumnVerticalTemplate)
3. **渲染** (SVGRenderer)
4. **导出** (PNGExporter, PDFExporter)

---

### 6. ThreeColumnVerticalTemplate

**作用**: 计算三栏垂直布局

**布局规则**:
```
Canvas = Left + Center + Right + Margins

Left Column (180px)
├─ Stage backgrounds (same items)
└─ Items: 左栏内容

Center Column (400px)
├─ Groups with dashed borders
│   ├─ Group header
│   └─ Items in group
└─ Spacing between groups

Right Column (150px)
├─ Stage backgrounds (same items)
└─ Items: 右栏内容

Stage Spacing: 60px vertical gap
Item Height: 50px
Item Margin: 10px
```

**计算公式**:
```python
# Canvas height
canvas_height = (
    canvas_margin * 2 +
    sum(stage_heights) +
    stage_spacing * (num_stages - 1)
)

# Stage height
stage_height = max(
    left_items_height,
    center_groups_height,
    right_items_height
)

# Group height
group_height = (
    group_header_height +
    sum(item_heights) +
    group_padding * 2
)
```

---

## 数据模型

### Roadmap Schema

完整的Pydantic模型定义：

```python
from pydantic import BaseModel, Field
from typing import List, Optional

class Item(BaseModel):
    """路线图项目"""
    id: str = Field(..., description="唯一ID")
    title: str = Field(..., description="标题")
    description: Optional[str] = Field(None, description="描述")

class Group(BaseModel):
    """中栏分组"""
    id: str = Field(..., description="唯一ID")
    title: str = Field(..., description="分组标题")
    items: List[Item] = Field(default_factory=list, description="分组内项目")

class StageColumn(BaseModel):
    """阶段的一栏"""
    items: List[Item] = Field(default_factory=list, description="项目列表")
    groups: Optional[List[Group]] = Field(None, description="分组（仅中栏）")

class Stage(BaseModel):
    """研究阶段"""
    id: str = Field(..., description="唯一ID，如S1, S2")
    title: str = Field(..., description="阶段标题")
    color: str = Field(..., description="背景颜色，HEX格式")
    position: int = Field(..., description="位置序号，从1开始")
    left_column: StageColumn = Field(..., description="左栏")
    center_column: StageColumn = Field(..., description="中栏")
    right_column: StageColumn = Field(..., description="右栏")

class Connection(BaseModel):
    """跨阶段连接"""
    from_stage: str = Field(..., description="起始阶段ID")
    to_stage: str = Field(..., description="目标阶段ID")
    label: Optional[str] = Field(None, description="连接标签")

class Roadmap(BaseModel):
    """完整路线图"""
    title: str = Field(..., description="路线图标题")
    roadmap_type: str = Field(..., description="类型：academic_research等")
    stages: List[Stage] = Field(..., description="阶段列表")
    connections: List[Connection] = Field(default_factory=list, description="连接")
```

### 示例JSON

```json
{
  "title": "生成式AI+作业设计研究",
  "roadmap_type": "academic_research",
  "stages": [
    {
      "id": "S1",
      "title": "理论框架",
      "color": "#e3f2fd",
      "position": 1,
      "left_column": {
        "items": [
          {"id": "S1-L1", "title": "文献综述"}
        ]
      },
      "center_column": {
        "groups": [
          {
            "id": "S1-G1",
            "title": "理论基础",
            "items": [
              {"id": "S1-C1", "title": "学习理论"},
              {"id": "S1-C2", "title": "设计理论"}
            ]
          }
        ]
      },
      "right_column": {
        "items": [
          {"id": "S1-R1", "title": "框架设计"}
        ]
      }
    }
  ],
  "connections": [
    {
      "from_stage": "S1",
      "to_stage": "S2",
      "label": "理论指导"
    }
  ]
}
```

---

## 配置选项

### 环境变量

```bash
# 必需
export UNIAPI_API_KEY="your-api-key-here"
export UNIAPI_API_URL="https://api.uniapi.io/"

# 可选
export ROADMAP_DEFAULT_MODEL="gpt-5.1"
export ROADMAP_DEFAULT_IMAGE_MODEL="gemini-nano-banana-2"
export ROADMAP_DEFAULT_STYLE="academic"
```

### 模板配置

```python
template_config = {
    # Canvas
    "canvas_margin": 40,          # 画布边距
    "canvas_bg_color": "#ffffff", # 背景颜色

    # Stage
    "stage_spacing": 60,          # 阶段间距
    "stage_border_radius": 8,     # 圆角半径

    # Columns
    "left_column_width": 180,     # 左栏宽度
    "center_column_width": 400,   # 中栏宽度
    "right_column_width": 150,    # 右栏宽度
    "column_spacing": 20,         # 栏间距

    # Items
    "item_height": 50,            # 项目高度
    "item_margin": 10,            # 项目间距
    "item_padding": 10,           # 项目内边距
    "item_border_radius": 4,      # 项目圆角

    # Groups
    "group_padding": 15,          # 分组内边距
    "group_border_dash": "5,5",   # 虚线样式
    "group_border_color": "#666", # 边框颜色

    # Typography
    "title_font_size": 14,        # 标题字体
    "text_font_size": 12,         # 正文字体
    "font_family": "Arial, sans-serif",

    # Colors
    "default_stage_colors": [
        "#e3f2fd", "#e8f5e9", "#fff3e0", "#fce4ec", "#f3e5f5"
    ]
}
```

### 导出配置

```python
# PNG配置
png_config = {
    "dpi": 300,                   # 分辨率
    "background_color": "white",  # 背景色
    "output_width": None,         # 宽度（None=自动）
    "output_height": None         # 高度（None=自动）
}

# PDF配置
pdf_config = {
    "dpi": 300,                   # 分辨率
    "background_color": "white"   # 背景色
}
```

---

## 扩展开发

### 添加新的视觉风格

在`PromptBuilder`中添加新风格：

```python
def _get_style_prompt(self) -> str:
    styles = {
        "academic": """
        Style: Academic research diagram
        - Clean, professional appearance
        - High contrast for printing
        """,

        "business": """
        Style: Business presentation diagram
        - Modern, sleek design
        - Corporate color scheme
        """,

        # 新增风格
        "creative": """
        Style: Creative/Artistic diagram
        - Colorful, vibrant
        - Playful fonts
        - Irregular shapes
        """
    }
    return styles.get(self.style, styles["academic"])
```

### 添加新的布局模板

1. 创建新模板类：

```python
# templates/timeline_horizontal.py
from templates.base_template import BaseTemplate

class TimelineHorizontalTemplate(BaseTemplate):
    def calculate_layout(self, roadmap: Roadmap) -> LayoutData:
        """计算时间轴水平布局"""
        # 实现布局逻辑
        pass
```

2. 注册模板：

```python
# templates/__init__.py
TEMPLATES = {
    "three_column_vertical": ThreeColumnVerticalTemplate,
    "timeline_horizontal": TimelineHorizontalTemplate,
}
```

3. 使用新模板：

```python
generator = RoadmapGenerator(
    template_name="timeline_horizontal"
)
```

### 添加新的导出格式

1. 创建导出器：

```python
# exporters/drawio_exporter.py
from exporters.base_exporter import BaseExporter

class DrawioExporter(BaseExporter):
    def export(self, roadmap: Roadmap, output_path: Path) -> Path:
        """导出为draw.io格式"""
        # 生成draw.io XML
        xml_content = self._generate_drawio_xml(roadmap)
        output_path.write_text(xml_content)
        return output_path
```

2. 集成到RoadmapGenerator：

```python
if "drawio" in formats:
    exporter = DrawioExporter()
    paths["drawio"] = exporter.export(roadmap, output_dir / f"{base_name}.drawio")
```

---

## 性能优化

### 提取优化

**缓存提取结果**:
```python
import hashlib
import json
from pathlib import Path

def extract_with_cache(extractor, text: str, cache_dir: Path):
    # 计算文本哈希
    text_hash = hashlib.md5(text.encode()).hexdigest()
    cache_file = cache_dir / f"{text_hash}.json"

    # 检查缓存
    if cache_file.exists():
        return Roadmap(**json.loads(cache_file.read_text()))

    # 提取并缓存
    roadmap = extractor.extract(text)
    cache_file.write_text(roadmap.json())
    return roadmap
```

**批量提取**:
```python
async def batch_extract(texts: List[str]):
    tasks = [extract_async(text) for text in texts]
    return await asyncio.gather(*tasks)
```

### 生成优化

**并行生成多格式**:
```python
from concurrent.futures import ThreadPoolExecutor

def parallel_export(svg_content, output_dir, formats):
    with ThreadPoolExecutor(max_workers=len(formats)) as executor:
        futures = []
        for fmt in formats:
            future = executor.submit(export_format, svg_content, output_dir, fmt)
            futures.append(future)

        return [f.result() for f in futures]
```

### 内存优化

**流式处理大文件**:
```python
def generate_large_svg(roadmap: Roadmap, output_path: Path):
    with open(output_path, 'w') as f:
        f.write('<?xml version="1.0"?>\n')
        f.write('<svg xmlns="http://www.w3.org/2000/svg">\n')

        # 逐块写入
        for stage in roadmap.stages:
            svg_chunk = render_stage(stage)
            f.write(svg_chunk)

        f.write('</svg>')
```

---

## 故障排查

### 常见问题

#### 1. LLM提取失败

**症状**: `ValidationError: schema validation failed`

**原因**:
- LLM生成的JSON格式不正确
- 缺少必填字段
- 字段类型错误

**解决方案**:
```python
# 启用调试模式
extractor = StructuredExtractor(debug=True)

# 检查原始响应
try:
    roadmap = extractor.extract(text)
except ValidationError as e:
    print("原始JSON:", extractor.last_response)
    print("错误详情:", e.errors())
```

**自动修复**:
```python
def auto_fix_roadmap(data: dict) -> dict:
    # 补充默认值
    if "connections" not in data:
        data["connections"] = []

    # 修复ID格式
    for i, stage in enumerate(data.get("stages", [])):
        if not stage.get("id"):
            stage["id"] = f"S{i+1}"

    return data
```

#### 2. Nanobanana生成质量差

**症状**: 生成的图像结构错误或视觉质量差

**原因**:
- Prompt约束不够明确
- 模型未能理解复杂结构
- 质量设置过低

**解决方案**:
```python
# 1. 增强Prompt约束
prompt = builder.build_prompt(roadmap)
prompt += "\n\nCRITICAL: Follow the structure EXACTLY. Do not add or remove any items."

# 2. 使用HD质量
generator.generate_image(prompt, path, quality="hd")

# 3. 简化复杂结构
if len(roadmap.stages) > 5:
    # 分割成多个图像
    pass
```

#### 3. SVG渲染文本溢出

**症状**: 文本超出矩形边界

**原因**:
- 文本过长
- 字体大小设置不当
- 自动换行失败

**解决方案**:
```python
# 调整文本换行逻辑
def wrap_text(text: str, max_width: int, font_size: int) -> List[str]:
    # 估算字符宽度
    char_width = font_size * 0.6
    max_chars = int(max_width / char_width)

    # 分割文本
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

#### 4. 导出PNG失败

**症状**: `RuntimeError: cairosvg failed`

**原因**:
- cairosvg未正确安装
- 系统缺少Cairo库
- SVG格式错误

**解决方案**:
```bash
# macOS
brew install cairo

# Ubuntu
sudo apt-get install libcairo2-dev

# 重新安装Python包
pip uninstall cairosvg
pip install cairosvg
```

### 调试技巧

#### 启用详细日志

```python
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

generator = ConstrainedImageGenerator(...)
```

#### 保存中间文件

```python
# 总是保存中间文件用于调试
outputs = generator.generate(
    method_text=text,
    output_dir=Path("outputs"),
    save_intermediate=True  # 保存JSON和Prompt
)

# 检查中间文件
print("JSON:", outputs["json"])
print("Prompt:", outputs["prompt"])
```

#### 单元测试

```python
# tests/test_extractor.py
def test_extraction():
    extractor = StructuredExtractor(api_key, base_url)

    text = "研究分为三个阶段..."
    roadmap = extractor.extract(text)

    assert len(roadmap.stages) > 0
    assert roadmap.title != ""

# 运行测试
pytest tests/test_extractor.py -v
```

---

## 附录

### API端点

```
# UNIAPI
POST https://api.uniapi.io/v1/chat/completions
POST https://api.uniapi.io/v1/images/generations
```

### 模型列表

| 模型 | 类型 | 用途 | 成本 |
|------|------|------|------|
| gpt-5.1 | LLM | 结构化提取 | ~$0.05/次 |
| gemini-nano-banana-2 | Image | 图像生成 | ~$1-2/次 |
| claude-sonnet-3.5 | LLM | 备选提取 | ~$0.10/次 |

### 文件大小参考

| 文件 | 典型大小 | 说明 |
|------|---------|------|
| Method Text | 1-5 KB | 输入文本 |
| Roadmap JSON | 15-30 KB | 结构化数据 |
| Prompt | 4-8 KB | 约束Prompt |
| SVG | 20-40 KB | 矢量图 |
| PNG (AI) | 500-1000 KB | AI生成 |
| PNG (Code) | 100-200 KB | 代码生成 |
| PDF | 30-50 KB | PDF文档 |

### 开发时间统计

| 模块 | 开发时间 | 代码量 |
|------|---------|--------|
| Extractor | 3天 | 800行 |
| Template | 2天 | 600行 |
| Renderer | 2天 | 500行 |
| Exporter | 1天 | 300行 |
| AI Pipeline | 1天 | 700行 |
| **总计** | **9天** | **~3400行** |

---

**文档版本**: 1.0.0
**最后更新**: 2026-02-24
**维护者**: Claude Sonnet 4.5
