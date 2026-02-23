# RoadmapGenerator

自动从研究方法文本生成学术研究路线图的工具，支持输出 SVG、PNG、PDF 多种格式。

## 功能特性

- 🤖 **LLM驱动提取**: 使用大语言模型从文本中提取结构化路线图
- 🎨 **AI图像生成**: 支持nanobanana高质量图像生成（JSON约束文生图）⭐ 新增
- 📊 **三栏布局**: 左栏（阶段/背景）+ 中栏（研究内容分组）+ 右栏（研究方法）
- 🎨 **彩色阶段**: 自动使用不同颜色区分研究阶段
- 📦 **虚线分组**: 中栏研究内容用虚线框分组展示
- ➡️ **箭头连接**: 自动生成组内flow和跨栏连接箭头
- 📄 **多格式导出**: 支持 SVG、PNG、PDF 格式输出
- 🔧 **CLI工具**: 命令行界面，易于集成到工作流

## 项目结构

```
roadmap_generator/
├── extractors/          # LLM提取器
│   ├── schemas.py      # Pydantic数据模型
│   ├── prompts.py      # Prompt工程
│   └── structured_extractor.py
├── generators/          # 图像生成器 ⭐ 新增
│   └── nanobanana_generator.py  # UNIAPI nanobanana集成
├── templates/          # 布局模板
│   ├── layout_data.py  # 布局数据结构
│   └── three_column_vertical.py
├── renderers/          # SVG渲染器
│   ├── utils.py
│   └── svg_renderer.py
├── exporters/          # 多格式导出
│   ├── png_exporter.py
│   └── pdf_exporter.py
├── tests/              # 测试文件
├── examples/           # 示例数据
├── roadmap_generator.py        # 主流程类（代码生成）
├── prompt_builder.py           # Prompt构建器 ⭐ 新增
├── constrained_image_generator.py  # AI图像生成流程 ⭐ 新增
├── cli.py              # CLI接口（含generate-image命令）
└── requirements.txt    # 依赖清单
```

## 安装

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 设置环境变量

```bash
export UNIAPI_API_KEY="your-api-key"
export UNIAPI_API_URL="your-api-url"
```

## 使用方法

### CLI 命令行使用

#### 🎨 **推荐**: AI图像生成（nanobanana）⭐ 新增

使用AI模型生成高质量路线图图像，视觉效果最佳：

```bash
python -m cli generate-image \
  --text examples/ai_education_research_method.txt \
  --output outputs/ \
  --size 1792x1024 \
  --quality hd
```

**完整选项**：

```bash
python -m cli generate-image \
  --text method.txt \
  --output outputs/ \
  --size 1792x1024 \           # 图像尺寸: 1024x1024, 1792x1024, 1024x1792
  --quality hd \                # 图像质量: standard, hd
  --style academic \            # 视觉风格: academic, business, hand_drawn
  --image-model gemini-nano-banana-2 \
  --model gpt-5.1 \
  --no-intermediate             # 不保存中间文件（JSON, prompt）
```

**生成文件**：
- `roadmap.png` (700KB+) - AI生成的高质量路线图
- `roadmap.json` (可选) - 结构化数据
- `roadmap_prompt.txt` (可选) - 生成Prompt

#### 从方法文本生成路线图（代码生成SVG）

使用代码生成SVG/PNG/PDF，可编辑性更好：

```bash
python -m cli generate \
  --text examples/ai_education_research_method.txt \
  --output outputs/ \
  --formats svg png pdf
```

#### 从已有路线图JSON生成可视化

```bash
python -m cli visualize \
  --roadmap outputs/roadmap.json \
  --output outputs/ \
  --formats svg png
```

#### 自定义输出

```bash
python -m cli generate \
  --text method.txt \
  --output my_outputs/ \
  --formats svg png \
  --name my_roadmap \
  --example templates/examples/example_0.json \
  --model gpt-5.1
```

### 两种生成方式对比

| 维度 | `generate-image` (AI生成) | `generate` (代码生成) |
|------|--------------------------|---------------------|
| 🎨 **视觉质量** | ⭐⭐⭐⭐⭐ 专业美观 | ⭐⭐⭐ 基础清晰 |
| ⚡ **开发效率** | ⭐⭐⭐⭐⭐ 无需模板 | ⭐⭐⭐ 需开发模板 |
| 🔧 **可编辑性** | ⭐⭐⭐ PNG格式 | ⭐⭐⭐⭐⭐ SVG可编辑 |
| 💰 **运行成本** | ~$1-2/次 | ~$0.05/次 |
| ⏱️ **生成速度** | ~30秒 | ~10秒 |
| 🎯 **逻辑准确性** | ⭐⭐⭐⭐⭐ 100% | ⭐⭐⭐⭐⭐ 100% |
| 📱 **灵活性** | ⭐⭐⭐⭐⭐ 任意布局 | ⭐⭐ 固定模板 |

**推荐使用场景**：

- ✅ **优先使用 `generate-image`**: 学术论文配图、项目展示、PPT演示、海报设计
- ⚠️ **考虑使用 `generate`**: 需要频繁编辑、预算敏感、已有成熟模板

### Python API 使用

#### AI图像生成API

```python
from constrained_image_generator import ConstrainedImageGenerator
from pathlib import Path

# 初始化生成器
generator = ConstrainedImageGenerator(
    api_key="your-api-key",
    base_url="your-api-url",
    extraction_model="gpt-5.1",
    image_model="gemini-nano-banana-2",
    style="academic"  # academic, business, hand_drawn
)

# 读取方法文本
method_text = Path("examples/ai_education_research_method.txt").read_text()

# 生成AI图像
outputs = generator.generate(
    method_text=method_text,
    output_dir=Path("outputs"),
    image_size="1792x1024",  # 1024x1024, 1792x1024, 1024x1792
    image_quality="hd",       # standard, hd
    save_intermediate=True    # 保存JSON和prompt
)

print(f"生成了 {len(outputs)} 个文件:")
for fmt, path in outputs.items():
    size_kb = path.stat().st_size / 1024
    print(f"  - {fmt}: {path} ({size_kb:.1f} KB)")
```

#### 代码生成SVG API

```python
from roadmap_generator import RoadmapGenerator
from pathlib import Path

# 初始化生成器
generator = RoadmapGenerator(
    api_key="your-api-key",
    base_url="your-api-url",
    model="gpt-5.1"
)

# 读取方法文本
method_text = Path("examples/ai_education_research_method.txt").read_text()

# 生成路线图（所有格式）
outputs = generator.generate(
    method_text=method_text,
    output_dir=Path("outputs"),
    formats=["svg", "png", "pdf", "json"],
    base_name="my_roadmap"
)

print(f"生成了 {len(outputs)} 个文件:")
for fmt, path in outputs.items():
    print(f"  - {fmt}: {path}")
```

## 输出示例

### AI图像生成输出 ⭐ 新增

从一段1.8KB的研究方法文本，使用 `generate-image` 生成：

- `roadmap.png` (700KB) - AI生成的高质量路线图图像（1792×1024 HD）
- `roadmap.json` (18KB, 可选) - 结构化路线图数据
- `roadmap_prompt.txt` (5KB, 可选) - 生成Prompt

**典型案例**：
- **AI教育研究** (3阶段, 27项目): 689KB PNG
- **ClearAgent** (5阶段, 68项目, 9分组): 940KB PNG
- **简单演示** (3阶段): 477KB PNG

**特点**：
- ✅ 视觉效果专业美观
- ✅ 中英文混排完美
- ✅ 自动颜色配色协调
- ✅ 圆角设计现代化
- ✅ 适合学术出版

### 代码生成SVG输出

从一段1.8KB的研究方法文本，使用 `generate` 生成：

- `roadmap.json` (18KB) - 结构化路线图数据
- `roadmap.svg` (25KB) - 可缩放矢量图
- `roadmap.png` (147KB) - 高清位图
- `roadmap.pdf` (35KB) - PDF文档

**路线图结构**：

- **4个阶段**: 理论框架 → 模型构建 → 实践验证 → 成果推广
- **9个分组**: 虚线框组织研究内容
- **58个项目**: 具体研究模块
- **49个连接**: 26个组内箭头 + 23个跨栏连接

**特点**：
- ✅ SVG可编辑
- ✅ 多格式导出
- ✅ 精确布局控制

## 测试

运行所有测试：

```bash
# 提取器测试（需要API密钥）
python -m pytest tests/test_extractor.py -v

# 模板布局测试
python -m pytest tests/test_template.py -v

# SVG渲染测试
python -m pytest tests/test_renderer.py -v

# 多格式导出测试
python -m pytest tests/test_exporters.py -v

# 端到端流程测试
python -m pytest tests/test_pipeline.py -v
```

或直接运行测试脚本：

```bash
python -m tests.test_pipeline
python -m tests.test_exporters
```

## 配置选项

### 模板配置

```python
template_config = {
    "canvas_margin": 40,
    "stage_spacing": 60,
    "item_height": 50,
    "left_column_width": 180,
    "center_column_width": 400,
    "right_column_width": 150,
}

generator = RoadmapGenerator(
    api_key=api_key,
    base_url=base_url,
    template_config=template_config
)
```

### 导出配置

```python
# PNG导出（自定义DPI和尺寸）
from exporters import PNGExporter

png_exporter = PNGExporter(dpi=150)
png_exporter.export_with_size(
    svg_content,
    output_path,
    width=1200  # 指定宽度
)

# PDF导出（自定义DPI）
from exporters import PDFExporter

pdf_exporter = PDFExporter(dpi=150)
pdf_exporter.export(svg_content, output_path)
```

## 技术架构

### 流程对比

#### Pipeline 1: AI图像生成（推荐）⭐ 新增

```
研究方法文本 (1.8KB)
    ↓
[Phase 1] StructuredExtractor (gpt-5.1)
    ↓
Roadmap JSON (18KB)
    ↓
[Phase 2] PromptBuilder
    ↓
Constraint Prompt (5KB, 200+ lines)
    ↓
[Phase 3] NanobananaGenerator (gemini-nano-banana-2)
    ↓
High-Quality PNG (700KB+, 1792×1024 HD)
```

**优势**：
- ✅ 视觉质量优秀（专业级设计）
- ✅ 开发效率极高（无需模板开发）
- ✅ 灵活通用（支持任意布局）
- ✅ 逻辑准确（JSON约束保证100%）

#### Pipeline 2: 代码生成SVG

```
研究方法文本 (1.8KB)
    ↓
[LLM Extractor] gpt-5.1
    ↓
Roadmap JSON (18KB)
    ↓
[Template] ThreeColumnVerticalTemplate
    ↓
LayoutData (48KB)
    ↓
[Renderer] SVGRenderer
    ↓
SVG (25KB)
    ↓
[Exporters] PNG/PDF
    ↓
PNG (147KB) / PDF (35KB)
```

**优势**：
- ✅ 可编辑性好（SVG格式）
- ✅ 运行成本低（~$0.05/次）
- ✅ 精确控制（代码级布局）

### 核心组件

#### AI图像生成组件 ⭐ 新增

1. **PromptBuilder**: JSON到Prompt转换
   - Style定义（Academic/Business/Hand-drawn）
   - Layout约束（三栏/时间轴等）
   - 结构约束（阶段、分组、连接）
   - 视觉要求（颜色、箭头、圆角）

2. **NanobananaGenerator**: UNIAPI集成
   - API调用（gemini-nano-banana-2）
   - 图像尺寸控制（1024×1024, 1792×1024, 1024×1792）
   - 质量控制（standard, hd）
   - Base64解码和文件保存

3. **ConstrainedImageGenerator**: 完整Pipeline
   - Phase 1: 结构化提取
   - Phase 2: Prompt构建
   - Phase 3: 图像生成
   - 中间文件保存（可选）

#### 代码生成组件

1. **StructuredExtractor**: 5步LLM提取流程
   - Prompt构建（10.7KB）
   - LLM调用（JSON模式）
   - JSON解析
   - Schema验证（Pydantic）
   - 自动修复

2. **ThreeColumnVerticalTemplate**: 动态布局计算
   - 画布尺寸自适应
   - 三栏项目定位
   - 虚线框分组
   - 箭头连接生成

3. **SVGRenderer**: 高质量SVG渲染
   - 文本自动换行
   - 多行文本支持
   - 箭头标记定义
   - Z-order管理

4. **Exporters**: 多格式导出
   - PNG (cairosvg)
   - PDF (cairosvg)
   - 尺寸/DPI配置

## 依赖项

- **pydantic** (>=2.0.0) - 数据验证
- **openai** (>=1.0.0) - LLM API客户端
- **cairosvg** (>=2.7.0) - SVG转PNG/PDF
- **pytest** (>=7.0.0) - 测试框架

## 开发统计

- **总代码量**: ~3,400行 Python
- **模块数**: 5个核心模块（extractors, generators, templates, renderers, exporters）
- **测试文件**: 7个完整测试套件
- **数据模型**: 9个Pydantic类
- **Git提交**: 20+次提交
- **新增功能**: AI图像生成（JSON约束文生图）⭐
  - PromptBuilder (306行)
  - NanobananaGenerator (144行)
  - ConstrainedImageGenerator (247行)

## 许可证

MIT License

## 致谢

使用 Claude Sonnet 4.5 辅助开发。
