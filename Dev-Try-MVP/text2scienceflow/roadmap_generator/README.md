# RoadmapGenerator

自动从研究方法文本生成学术研究路线图图像（PNG），并可输出结构化JSON与约束Prompt。

> 更新（2026-02-26）：代码生成SVG的 Pipeline 2（templates/renderers/exporters/roadmap_generator.py）已从代码库移除，本文档只覆盖 Pipeline 1。

## 功能特性

- 🤖 **LLM驱动结构化提取**: JSON Schema + 语义校验
- 🎨 **AI图像生成**: nanobanana（JSON约束文生图）
- 📊 **结构化视觉约束**: 多结构布局（linear/layered/parallel/three_column）、分组、箭头、配色
- 📦 **输出友好**: PNG + 可选JSON/Prompt
- 🔧 **CLI工具与Python API**
- 🧪 **Few-shot示例**: `examples/example_0.json`

## 项目结构

```
roadmap_generator/
├── extractors/                 # LLM提取器
│   ├── schemas.py              # Pydantic数据模型
│   ├── prompts.py              # Prompt工程
│   └── structured_extractor.py
├── generators/                 # 图像生成器
│   └── nanobanana_generator.py
├── prompt_builder.py           # Prompt构建器
├── constrained_image_generator.py  # 完整AI生成Pipeline
├── cli.py                      # CLI接口（generate-image）
├── examples/                   # 示例数据
│   ├── ai_education_research_method.txt
│   └── example_0.json
├── tests/                      # 测试文件
└── requirements.txt            # 依赖清单
```

## 安装

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 设置环境变量

```bash
export DOUBAO_API_KEY="your-api-key"
export DOUBAO_API_URL="your-api-url"
```

## 使用方法

### CLI 命令行使用（推荐）

```bash
python -m cli generate-image --text examples/ai_education_research_method.txt --output outputs_v2 --size 1792x1024 --quality hd
```

也支持 PDF/DOCX：

```bash
python -m cli generate-image --text "../input/ClearAgent：AgenticBinaryAnalysisforEffective.pdf" --output outputs_v2 --size 1792x1024 --quality hd
```

<!-- v2 CLI 已移除，统一使用 cli.py -->

**完整示例**：

```bash
python -m cli generate-image --text method.txt --output outputs/ --size 1792x1024 --quality hd --style academic --image-model gemini-nano-banana-2 --model gpt-5.1 --example examples/example_0.json
```

**图片风格参考**：

```bash
python -m cli generate-image --text method.txt --output outputs/ --style engineering_report --style-image "../examplePic/style_ref.png"
```

> 说明：当提供 `--style-image` 时，将忽略 `--style-desc`。

**常用参数说明**：

- `--size`: 1024x1024, 1792x1024, 1024x1792
- `--quality`: standard, hd
- `--style`: 预设风格（engineering_report, academic, business, hand_drawn）
- `--style-desc`: 用户自定义风格描述（可选）
- `--style-image`: 风格参考图路径（png/jpg/jpeg）
- `--image-model`: 文生图模型（默认 `gemini-nano-banana-2`）
- `--model`: 抽取模型（默认 `gpt-5.1`）
- `--example`: few-shot示例JSON
- `--no-intermediate`: 不保存中间文件（JSON, prompt）
- `--text`: 输入文件路径（txt/pdf/docx）

### 生成文件

默认会生成并保存以下文件（可通过 `--no-intermediate` 关闭中间文件）：

- `generated_diagram.png` - AI生成的高质量路线图图像
- `roadmap_structure.json` - 结构化路线图数据
- `generation_prompt.txt` - 约束Prompt

## Python API 使用

### 端到端（推荐）

```python
from constrained_image_generator import ConstrainedImageGenerator
from pathlib import Path

# 初始化生成器
generator = ConstrainedImageGenerator(
    api_key="your-api-key",
    base_url="your-api-url",
    extraction_model="gpt-5.1",
    image_model="gemini-nano-banana-2",
    style="academic"
)

# 读取方法文本
method_text = Path("examples/ai_education_research_method.txt").read_text()

# 生成AI图像
outputs = generator.generate(
    method_text=method_text,
    output_dir=Path("outputs"),
    style_desc=None,
    style_image=None,
    image_size="1792x1024",
    image_quality="hd",
    save_intermediate=True
)

print(outputs["image"])   # generated_diagram.png
print(outputs["json"])    # roadmap_structure.json
print(outputs["prompt"])  # generation_prompt.txt

```

### 分步调用（灵活结构）

```python
from pathlib import Path
from extractors.structured_extractor import StructuredExtractor
from prompt_builder import FlexiblePromptBuilder
from style.style_processor import StyleProcessor

method_text = Path("examples/ai_education_research_method.txt").read_text()

extractor = StructuredExtractor(
    api_key="your-api-key",
    base_url="your-api-url",
    model="gpt-5.1",
)
roadmap = extractor.extract_flexible(method_text)

style_description = StyleProcessor().process_style("engineering_report", None)
prompt = FlexiblePromptBuilder().build_prompt(roadmap, style_description)

print(roadmap.structure_type)  # linear_flow/layered/parallel/three_column/...
print(prompt[:200])
```

> 说明：当传入 `style_image` 时，将忽略 `style_desc`。

## 测试

```bash
# Prompt与Schema测试（无需API）
python -m pytest tests/test_prompt.py -v
python -m pytest tests/test_schema.py -v

# 抽取测试（需要API密钥）
python -m pytest tests/test_extractor.py -v
```

## 技术架构（灵活结构管线）

```
文档输入（PDF/DOCX/TXT）
    ↓
[Step 1] TextExtractor
    ↓
[Step 2] StructuredExtractor.extract_flexible (gpt-5.1)
    ↓
Roadmap JSON（灵活结构）
    ↓
[Step 3] StyleProcessor（9维度）
    ↓
Style Description
    ↓
[Step 4] FlexiblePromptBuilder（4层Prompt）
    ↓
Constraint Prompt
    ↓
[Step 5] NanobananaGenerator (gemini-nano-banana-2)
    ↓
High-Quality PNG

> 备注：旧的三栏固定结构仍保留兼容，但默认流程为灵活结构抽取。
```

## 依赖项

- **pydantic** (>=2.0.0) - 数据验证
- **openai** (>=1.0.0) - LLM API客户端
- **pytest** (>=7.0.0) - 测试框架（可选）

> 备注：Legacy 的 Pipeline 2 需要 `cairosvg`/`cairocffi`，当前不再默认依赖，如需使用请自行安装。

## 许可证

MIT License

## 致谢

使用 Claude Sonnet 4.5 辅助开发。
