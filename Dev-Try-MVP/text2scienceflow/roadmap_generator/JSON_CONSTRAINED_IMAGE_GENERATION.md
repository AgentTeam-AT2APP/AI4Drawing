# 🎨 JSON约束文生图方案 - 完整实施指南

> **核心思想**: 用结构化JSON约束文生图模型，生成强逻辑性的流程图/技术路线图
> **创建时间**: 2026-02-22

---

## 一、方案架构

### 完整流程

```
输入文本 (method_text)
    ↓
【Phase 1: 结构化抽取】✅ 已实现
    StructuredExtractor + LLM
    ↓
Roadmap JSON (stages, nodes, edges, connections)
    ↓
【Phase 2: Prompt构造】🆕 新实现
    PromptBuilder
    ↓
详细约束Prompt (包含JSON结构)
    ↓
【Phase 3: nanobanana生成】🆕 新增
    文生图模型 (nanobanana/FLUX/Gemini)
    ↓
强逻辑性流程图 PNG/JPG
    ↓ (可选)
【Phase 4: SVG转换】
    SAM分割 + 多模态LLM → SVG
    ↓
可编辑SVG + 多格式导出
```

---

## 二、核心优势

### ✅ 1. 保证逻辑正确
**通过JSON约束**:
- 节点数量精确（EXACTLY N nodes）
- 连接关系明确（A → B → C）
- 阶段顺序固定（Stage 1 → Stage 2 → Stage 3）

**对比纯文生图**:
| 维度 | 纯文生图 | JSON约束文生图 |
|------|---------|----------------|
| 节点数量 | ❌ 随机（3-8个不等） | ✅ 精确（EXACTLY 5个） |
| 连接关系 | ❌ 可能遗漏或错乱 | ✅ 明确约束 |
| 文字标签 | ❌ 可能模糊或错误 | ✅ 精确指定 |

---

### ✅ 2. 视觉效果更好
**AI绘图能力 > 代码生成**:
- 渐变、阴影、质感
- 图标、装饰元素
- 配色协调性
- 整体美感

**示例对比**:
```
代码生成SVG:
- 纯色填充 (#e3f2fd)
- 2px实线边框
- 无阴影
- 基础矩形

nanobanana生成:
- 渐变填充 (linear-gradient)
- 柔和阴影 (box-shadow)
- 圆角设计 (border-radius)
- 专业配色
```

---

### ✅ 3. 灵活性高
**支持多种风格**:
- 学术论文风格（简洁、高对比）
- 商业汇报风格（现代、配色丰富）
- 手绘风格（创意、亲和）

**支持任意布局**:
- 横向流程图
- 纵向路线图
- 中心辐射架构图
- 矩阵对比图
- 时间线图

**无需开发新模板**:
- AI自动理解布局类型
- 一个Prompt适配多种场景

---

### ✅ 4. 成本效益
**开发成本**:
- 代码生成模板: 1-2周/模板 × N个模板 = 6-12周
- JSON约束文生图: 3-5天（一次性开发）

**运行成本**:
- 代码生成: $0.05/次（仅LLM抽取）
- 文生图: $0.5-2/次（LLM抽取 + 文生图）

**质量对比**:
- 代码生成: 精确但基础（⭐⭐⭐⭐）
- 文生图: 美观但可能有偏差（⭐⭐⭐⭐⭐ 如果约束得当）

---

## 三、Prompt构造策略

### 关键要素

#### 1. **风格定义** (Style Prompt)
```
Style: Academic research diagram
- Clean, professional appearance
- Minimal decoration, high contrast
- Sans-serif fonts, 14-16px
- Solid colors, no gradients
```

#### 2. **布局约束** (Layout Prompt)
```
Layout: Horizontal flow diagram (left to right)
- Stages arranged horizontally
- Items within each stage stacked vertically
- Arrows connect stages from left to right
- Bottom timeline arrow spanning all stages
```

#### 3. **结构约束** (Structure Constraints) ⭐ 最关键
```
CRITICAL STRUCTURE REQUIREMENTS (MUST FOLLOW EXACTLY):

Total Stages: 3 (EXACTLY 3, no more, no less)
Total Nodes/Items: 12
Total Connections: 2

Stage 1: 研究理论构成
Color: #e3f2fd
Left Column (3 items):
  1. 研究背景
  2. 问题剖析
  3. 研究基础

Center Column (1 group):
  Group 1 - 理论框架 (3 items):
    1.1 文献综述
    1.2 理论模型
    1.3 假设提出
  Internal connections:
    Item 0 → Item 1
    Item 1 → Item 2

Right Column (2 items):
  1. 文献研究法
  2. 理论分析法

... (Stage 2, Stage 3 详细描述)

STAGE CONNECTIONS:
S1 → S2
S2 → S3
```

#### 4. **视觉要求** (Visual Requirements)
```
VISUAL REQUIREMENTS:
- Use dashed borders for group boxes
- Use solid borders for individual items
- Use rounded corners (border-radius: 8px)
- Add subtle shadows
- Clear, legible fonts
- Arrows with clear arrowheads
- Consistent spacing and alignment
```

---

### Prompt长度控制

**问题**: 文生图模型通常限制Prompt长度（500-2000 tokens）

**解决方案**: 分层描述

```python
# 简化版Prompt（适用于简单图表）
def build_simple_prompt(roadmap):
    return f"""
    Generate a {len(roadmap['stages'])}-stage flowchart:
    Stages: {', '.join(s['title'] for s in roadmap['stages'])}
    Connections: {' → '.join(s['id'] for s in roadmap['stages'])}

    Style: Academic, professional, clean
    Layout: Horizontal flow
    """

# 完整版Prompt（适用于复杂图表）
def build_detailed_prompt(roadmap):
    # 包含所有节点、连接的详细描述
    # 可能超过2000 tokens
    pass
```

**策略**:
1. 优先使用简化版Prompt
2. 如果生成质量不佳，逐步增加细节
3. 使用多轮生成（先生成框架，再填充细节）

---

## 四、nanobanana集成

### API调用示例

```python
import requests
from pathlib import Path


class NanobananaGenerator:
    """nanobanana文生图生成器"""

    def __init__(self, api_key: str, api_url: str = "https://api.nanobanana.com/v1/generate"):
        self.api_key = api_key
        self.api_url = api_url

    def generate_image(
        self,
        prompt: str,
        width: int = 1200,
        height: int = 800,
        style: str = "academic",
        output_path: Path = None
    ) -> Path:
        """
        调用nanobanana生成图像

        Args:
            prompt: 详细的文生图Prompt
            width: 图像宽度（像素）
            height: 图像高度（像素）
            style: 风格预设
            output_path: 输出路径

        Returns:
            生成图像的路径
        """
        # 构造请求
        payload = {
            "prompt": prompt,
            "width": width,
            "height": height,
            "style": style,
            "guidance_scale": 7.5,  # 增强Prompt约束
            "num_inference_steps": 50,  # 生成质量
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        # 调用API
        response = requests.post(
            self.api_url,
            json=payload,
            headers=headers,
            timeout=60
        )

        if response.status_code != 200:
            raise Exception(f"nanobanana API error: {response.status_code} - {response.text}")

        # 保存图像
        if output_path is None:
            output_path = Path("outputs") / "generated_diagram.png"

        output_path.parent.mkdir(parents=True, exist_ok=True)

        # 处理返回数据
        result = response.json()
        image_url = result.get("image_url")  # 或直接返回base64

        # 下载图像
        if image_url:
            image_response = requests.get(image_url)
            output_path.write_bytes(image_response.content)
        else:
            # 如果返回base64
            import base64
            image_data = base64.b64decode(result["image_base64"])
            output_path.write_bytes(image_data)

        print(f"✅ Generated image: {output_path}")
        print(f"   Size: {output_path.stat().st_size / 1024:.1f} KB")

        return output_path
```

---

### 完整Pipeline集成

```python
from extractors.structured_extractor import StructuredExtractor
from prompt_builder import PromptBuilder


class ConstrainedImageGenerator:
    """JSON约束文生图生成器"""

    def __init__(
        self,
        api_key: str,
        base_url: str,
        model: str = "gpt-5.1",
        nanobanana_api_key: str = None,
        nanobanana_url: str = None
    ):
        # Phase 1: 结构化抽取
        self.extractor = StructuredExtractor(api_key, base_url, model)

        # Phase 2: Prompt构造
        self.prompt_builder = PromptBuilder(style="academic")

        # Phase 3: 文生图
        self.image_generator = NanobananaGenerator(
            api_key=nanobanana_api_key or api_key,
            api_url=nanobanana_url or "https://api.nanobanana.com/v1/generate"
        )

    def generate(
        self,
        method_text: str,
        output_dir: Path,
        style: str = "academic",
        width: int = 1200,
        height: int = 800
    ) -> Path:
        """
        从文本生成流程图/路线图

        Args:
            method_text: 研究方法文本
            output_dir: 输出目录
            style: 风格（academic/business/hand_drawn）
            width: 图像宽度
            height: 图像高度

        Returns:
            生成图像路径
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        print("="*70)
        print("JSON-CONSTRAINED IMAGE GENERATION PIPELINE")
        print("="*70)

        # Step 1: 结构化抽取
        print("\n[1/3] Extracting structured roadmap...")
        roadmap = self.extractor.extract(method_text, [])
        print(f"  ✓ Extracted: {roadmap.title}")
        print(f"  ✓ Stages: {len(roadmap.stages)}")

        # 保存JSON
        json_path = output_dir / "roadmap_structure.json"
        json_path.write_text(
            roadmap.model_dump_json(indent=2, by_alias=True),
            encoding="utf-8"
        )
        print(f"  ✓ Saved JSON: {json_path}")

        # Step 2: 构造Prompt
        print("\n[2/3] Building constrained prompt...")
        self.prompt_builder.style = style
        prompt = self.prompt_builder.build_prompt(roadmap.model_dump(by_alias=True))
        print(f"  ✓ Prompt length: {len(prompt)} characters")

        # 保存Prompt
        prompt_path = output_dir / "generation_prompt.txt"
        prompt_path.write_text(prompt, encoding="utf-8")
        print(f"  ✓ Saved prompt: {prompt_path}")

        # Step 3: 生成图像
        print("\n[3/3] Generating image with nanobanana...")
        image_path = self.image_generator.generate_image(
            prompt=prompt,
            width=width,
            height=height,
            style=style,
            output_path=output_dir / "generated_diagram.png"
        )

        print("\n" + "="*70)
        print("✅ GENERATION COMPLETE!")
        print("="*70)
        print(f"\nOutputs:")
        print(f"  - Structure: {json_path}")
        print(f"  - Prompt: {prompt_path}")
        print(f"  - Image: {image_path}")

        return image_path
```

---

## 五、使用示例

### 示例1: 生成研究路线图

```python
from constrained_image_generator import ConstrainedImageGenerator

# 初始化生成器
generator = ConstrainedImageGenerator(
    api_key="your-openai-key",
    base_url="https://api.uniapi.com",
    model="gpt-5.1",
    nanobanana_api_key="your-nanobanana-key"
)

# 输入文本
method_text = """
本研究分为三个阶段：

第一阶段：研究理论构成
- 研究背景：分析当前问题域的研究现状
- 问题剖析：识别关键问题和挑战
- 研究基础：梳理相关理论基础
研究内容包括文献综述、理论模型构建、假设提出
采用文献研究法和理论分析法

第二阶段：研究设计
- 研究设想：提出具体研究方案
- 研究思路：明确研究路径
研究内容包括实验设计、变量控制、数据采集方案
采用实验法和调查法

第三阶段：实施及效果评估
- 实施过程：按计划执行研究
- 效果评估：分析研究成果
研究内容包括数据分析、结果验证、结论总结
采用统计分析法和案例分析法
"""

# 生成图像
image_path = generator.generate(
    method_text=method_text,
    output_dir="outputs/research_roadmap",
    style="academic",
    width=1200,
    height=800
)

print(f"✅ Generated: {image_path}")
```

---

### 示例2: 生成系统架构图

```python
# ZeroMQ架构图
method_text = """
系统采用ZeroMQ作为中心消息队列，周围分布4个功能模块：

左上：CSF核心仿真环境模块
- 驱动硬盘
- Basilisk仿真框架
- cFS飞行软件

右上：RUNs高可靠性协议模块
- 软硬件协议
- 升级协议
- Z3形式化验证

左下：HRTs硬件模拟与故障仿真模块
- 可编程硬件
- Verilator验证
- Verilog HDL建模
- 硬件故障封装主机

右下：ISAs智能安全分析模块
- 仿真过程
- 规则库
- 关系图
- 白盒测试
- 符号执行水线
- 组件依赖分析水线

各模块通过ZeroMQ进行消息通信。
"""

# 切换为center_radial布局
generator.prompt_builder.layout_type = "center_radial"

image_path = generator.generate(
    method_text=method_text,
    output_dir="outputs/zeromq_arch",
    style="business",  # 商业风格
    width=1400,
    height=1000
)
```

---

## 六、质量保证策略

### 1. Prompt迭代优化

**初版Prompt** (简化):
```
Generate a 3-stage research roadmap.
Stages: Theory, Design, Implementation
```

**问题**: 太简单，AI自由发挥，结构不可控

---

**改进版1** (增加结构约束):
```
Generate a 3-stage research roadmap:
Stage 1: Theory (3 items: Background, Analysis, Foundation)
Stage 2: Design (2 items: Concept, Approach)
Stage 3: Implementation (2 items: Execution, Evaluation)
Connections: S1 → S2 → S3
```

**问题**: 缺少布局约束，可能生成纵向或其他布局

---

**改进版2** (增加布局约束):
```
Layout: Horizontal flow diagram (left to right)
- Stages arranged horizontally
- Items within each stage stacked vertically
- Arrows connect stages from left to right

Generate a 3-stage research roadmap:
...
```

**问题**: 缺少视觉要求，可能不够专业

---

**最终版** (完整约束):
```
Style: Academic research diagram
Layout: Horizontal flow diagram
Structure: (详细的JSON结构描述)
Visual: Dashed boxes, rounded corners, shadows
```

**结果**: ⭐⭐⭐⭐⭐ 高质量输出

---

### 2. 多轮生成策略

**单次生成问题**: 一次生成可能不完美

**解决方案**: 批量生成 + 选择最佳

```python
def generate_multiple(self, method_text, n=5):
    """生成N张图，选择最佳"""
    results = []

    for i in range(n):
        image_path = self.generate(
            method_text=method_text,
            output_dir=f"outputs/batch_{i}",
            seed=i  # 不同随机种子
        )
        results.append(image_path)

    # 人工选择或自动评分
    return results
```

---

### 3. 自动验证

**验证步骤**:
1. 用SAM检测生成图像中的框数量
2. 对比JSON中的节点数量
3. 如果不匹配，重新生成

```python
def validate_and_regenerate(self, image_path, expected_node_count):
    """验证生成质量，不合格则重新生成"""
    # SAM检测框数量
    detected_boxes = sam_detect(image_path)

    if len(detected_boxes) != expected_node_count:
        print(f"⚠️ Validation failed: {len(detected_boxes)} boxes detected, expected {expected_node_count}")
        print("🔄 Regenerating...")
        return self.generate(...)  # 重新生成

    print("✅ Validation passed!")
    return image_path
```

---

## 七、与现有方案对比

| 维度 | 代码生成SVG | JSON约束文生图 | 纯文生图 |
|------|-------------|----------------|----------|
| **逻辑正确性** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐ |
| **视觉美观** | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **灵活性** | ⭐⭐ (需开发模板) | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **可编辑性** | ⭐⭐⭐⭐⭐ (SVG) | ⭐⭐⭐ (PNG转SVG) | ⭐⭐ (PNG) |
| **稳定性** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐ |
| **开发成本** | 高 (1-2周/模板) | 低 (3-5天) | 0 |
| **运行成本** | $0.05 | $0.5-2 | $0.5-2 |
| **适用场景** | 规则图表 | 任意图表 | 快速原型 |

---

## 八、下一步实施

### Phase 1: 核心开发（3-5天）

**任务**:
1. ✅ 实现`PromptBuilder` (已完成)
2. ⬜ 集成nanobanana API
3. ⬜ 创建`ConstrainedImageGenerator`主类
4. ⬜ 测试三种示例图

**验收标准**:
- 能成功生成图1（研究路线图）
- 能成功生成图2（ZeroMQ架构）
- 能成功生成图3（工程化调研）
- 图像中节点数量与JSON一致

---

### Phase 2: 质量优化（1周）

**任务**:
1. Prompt迭代优化（测试不同Prompt策略）
2. 多轮生成+选择机制
3. SAM验证+自动重生成
4. 风格预设扩展（学术/商业/手绘）

**验收标准**:
- 生成成功率 > 80%
- 质量评分 > 8.0/10
- 支持3种风格

---

### Phase 3: SVG转换（可选，1周）

**任务**:
1. SAM3分割生成的PNG
2. 多模态LLM转换为SVG
3. SVG验证和优化

**验收标准**:
- PNG → SVG转换成功率 > 70%
- SVG可编辑（箭头、文字、颜色）

---

## 九、总结

### ✅ 您的想法完全可行且优秀！

**核心优势**:
1. **保证逻辑**: JSON结构约束
2. **视觉美观**: AI绘图能力
3. **灵活性高**: 无需开发模板
4. **成本效益**: 开发时间短

**推荐实施**:
- ✅ 立即开始Phase 1开发（3-5天）
- ✅ 集成nanobanana API
- ✅ 测试三张示例图

**预期效果**:
- 图1、图3（横向流程图）: ⭐⭐⭐⭐⭐
- 图2（ZeroMQ架构）: ⭐⭐⭐⭐

---

**创建日期**: 2026-02-22
**方案状态**: 可行且推荐实施
**下一步**: 集成nanobanana API，开始测试
