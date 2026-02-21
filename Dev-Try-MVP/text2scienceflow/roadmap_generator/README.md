# RoadmapGenerator

自动从研究方法文本生成学术研究路线图的工具，支持输出 SVG、PNG、PDF 多种格式。

## 功能特性

- 🤖 **LLM驱动提取**: 使用大语言模型从文本中提取结构化路线图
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
├── roadmap_generator.py # 主流程类
├── cli.py              # CLI接口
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

#### 从方法文本生成路线图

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

### Python API 使用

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

### 生成的文件

从一段1.8KB的研究方法文本，生成：

- `roadmap.json` (18KB) - 结构化路线图数据
- `roadmap.svg` (25KB) - 可缩放矢量图
- `roadmap.png` (147KB) - 高清位图
- `roadmap.pdf` (35KB) - PDF文档

### 路线图结构

生成的路线图包含：

- **4个阶段**: 理论框架 → 模型构建 → 实践验证 → 成果推广
- **9个分组**: 虚线框组织研究内容
- **58个项目**: 具体研究模块
- **49个连接**: 26个组内箭头 + 23个跨栏连接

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

### 流程图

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

### 核心组件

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

- **总代码量**: ~2,700行 Python
- **模块数**: 4个核心模块（extractors, templates, renderers, exporters）
- **测试文件**: 5个完整测试套件
- **数据模型**: 9个Pydantic类
- **Git提交**: 15+次提交

## 许可证

MIT License

## 致谢

使用 Claude Sonnet 4.5 辅助开发。
