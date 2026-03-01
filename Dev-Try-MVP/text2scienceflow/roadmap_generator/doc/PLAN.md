# RoadmapGenerator v2.0 重构计划

> **制定日期**: 2026-02-27
> **目标**: 修正现有系统的设计错误，实现"忠实反映原文逻辑"的结构化提取
> **类型**: 重构计划（基于现有代码）

---

## 📋 执行摘要

### 问题诊断

**核心问题**：当前系统强制所有文本套入"三栏布局"模板，违背了"忠实反映原文逻辑"的原则。

**影响范围**：
- `extractors/schemas.py` - Schema强制三栏
- `extractors/prompts.py` - Prompt强制三栏
- `prompt_builder.py` - PromptBuilder假设三栏
- 缺少独立的风格处理模块

### 修正方案

**Phase 1**: 修正 Step 2（结构化提取）- 重构Schema和Prompt
**Phase 2**: 新增 Step 3（风格处理）- 实现9维度风格系统
**Phase 3**: 修正 Step 4（Prompt构建）- 灵活适配多种结构
**Phase 4**: 整合测试 - 端到端验证

---

## Phase 1: 修正 Step 2（3-4小时）

### 目标

修正结构化提取，使其能够忠实反映原文逻辑，不强加三栏模板。

---

### Task 1.1: 修正 schemas.py（1小时）

#### 问题定位

**文件**: `extractors/schemas.py`

**问题行**:
```python
# 行 110-146: Stage类强制三栏结构
class Stage(BaseModel):
    id: str
    title: str
    color: str                           # ❌ 风格属性，不应在Step 2
    position: int
    left_column: ColumnItems              # ❌ 强制左栏
    center_column: CenterColumn           # ❌ 强制中栏
    right_column: ColumnItems             # ❌ 强制右栏
    cross_column_connections: List[...]
```

**问题**: 所有文本都被强制分成左中右三栏，无法表达其他结构类型。

#### 修正方案

**方案A: 最小改动**（推荐）

在现有文件中添加新的Schema类，保留旧的以保持兼容性：

```python
# 在 schemas.py 末尾添加（行 190+）

from typing import Dict, Any

class FlexibleRoadmap(BaseModel):
    """灵活的路线图结构（v2.0）"""

    title: str = Field(..., description="路线图标题")
    structure_type: str = Field(
        ...,
        description="结构类型：linear_flow/layered/parallel/three_column/radial/matrix/custom"
    )
    description: Optional[str] = Field(None, description="整体描述")

    # 核心：灵活的data字段
    data: Dict[str, Any] = Field(
        ...,
        description="结构化数据，根据structure_type灵活组织"
    )

    # 连接关系
    connections: List[Connection] = Field(
        default_factory=list,
        description="节点间的连接"
    )

    @field_validator('data')
    def validate_data_not_empty(cls, v):
        if not v or len(v) == 0:
            raise ValueError("data字段不能为空")
        return v

    @field_validator('connections')
    def validate_connection_references(cls, v, info):
        """验证连接引用的节点ID存在"""
        if not v:
            return v

        data = info.data.get('data', {})
        all_ids = cls._collect_all_ids(data)

        for conn in v:
            if conn.from_node not in all_ids:
                raise ValueError(f"连接引用了不存在的节点：{conn.from_node}")
            if conn.to_node not in all_ids:
                raise ValueError(f"连接引用了不存在的节点：{conn.to_node}")

        return v

    @staticmethod
    def _collect_all_ids(data: Dict[str, Any]) -> set:
        """递归收集所有ID"""
        ids = set()

        def traverse(obj):
            if isinstance(obj, dict):
                if 'id' in obj:
                    ids.add(obj['id'])
                for value in obj.values():
                    traverse(value)
            elif isinstance(obj, list):
                for item in obj:
                    traverse(item)

        traverse(data)
        return ids

    def validate_id_uniqueness(self) -> None:
        """验证ID唯一性"""
        all_ids = list(self._collect_all_ids(self.data))
        duplicates = [id for id in all_ids if all_ids.count(id) > 1]

        if duplicates:
            raise ValueError(f"发现重复ID: {set(duplicates)}")


class Connection(BaseModel):
    """连接关系（通用）"""

    from_node: str = Field(..., description="起始节点ID")
    to_node: str = Field(..., description="目标节点ID")
    relation_type: Optional[str] = Field(
        None,
        description="关系类型：sequential/dependency/hierarchy/parallel"
    )
    label: Optional[str] = Field(None, description="连接标签")
```

#### 验收标准

**测试用例 1.1.1: FlexibleRoadmap支持linear_flow**

```python
# 创建测试文件 tests/test_flexible_roadmap.py
from extractors.schemas import FlexibleRoadmap

def test_linear_flow():
    data = {
        "title": "测试流程",
        "structure_type": "linear_flow",
        "data": {
            "steps": [
                {"id": "S1", "name": "步骤1"},
                {"id": "S2", "name": "步骤2"}
            ]
        },
        "connections": [
            {"from_node": "S1", "to_node": "S2"}
        ]
    }

    roadmap = FlexibleRoadmap(**data)
    assert roadmap.structure_type == "linear_flow"
    assert len(roadmap.data['steps']) == 2
```

**运行测试**:
```bash
pytest tests/test_flexible_roadmap.py -v
```

期望：✅ PASSED

#### 执行清单

- [x] 在 `schemas.py` 末尾添加 `FlexibleRoadmap` 类
- [x] 在 `schemas.py` 末尾添加 `Connection` 类
- [x] 创建 `tests/test_flexible_roadmap.py`
- [x] 运行测试，确保通过
- [ ] 提交代码

```bash
git add extractors/schemas.py tests/test_flexible_roadmap.py
git commit -m "feat: Add FlexibleRoadmap schema for v2.0

- Support multiple structure types (linear/layered/parallel/three_column)
- Flexible data field instead of forced three-column layout
- Add comprehensive validation
"
```

---

### Task 1.2: 修正 prompts.py（1小时）

#### 问题定位

**文件**: `extractors/prompts.py`

**问题行**:
```python
# 行 136-170: _build_critical_rules() 强制三栏
def _build_critical_rules() -> str:
    return """CRITICAL RULES:

2. **每个阶段必须有左中右三栏**:        # ❌ 这里强制三栏
   - left_column: 阶段标识或理论基础
   - center_column: 核心研究内容
   - right_column: 研究方法或工具
"""
```

**问题**: Prompt强制LLM输出三栏结构，即使原文不是这样组织的。

#### 修正方案

**在 prompts.py 中添加新函数**（不要删除旧的，保持兼容）:

```python
# 在 prompts.py 末尾添加（行 180+）

def build_flexible_prompt(
    method_text: str,
    examples: List[Dict[Any, Any]] = None
) -> str:
    """
    构建灵活的提取Prompt（v2.0）

    核心：让LLM理解并忠实反映原文逻辑，不强加任何结构
    """

    system_prompt = """你是一个文本结构分析专家。

【核心任务】
理解输入文本的逻辑结构，并转化为结构化的JSON格式。

【核心原则】
1. 忠实性：完全忠于原文的组织方式
   ✅ 不添加原文没有的内容
   ✅ 不改变原文的逻辑关系
   ✅ 不遗漏重要信息

2. 结构识别：识别文本的组织类型
   - linear_flow: 线性流程（step1 → step2 → step3）
   - layered: 分层架构（上层 → 中层 → 底层）
   - parallel: 并行模块（模块A | 模块B | 模块C）
   - three_column: 三栏布局（左栏 | 中栏 | 右栏）
   - radial: 中心辐射（中心节点 + 周边节点）
   - matrix: 矩阵结构（行列交叉）
   - custom: 其他原文体现的组织方式

3. 提取方法
   第一步：通读全文，理解整体结构
   第二步：识别文本的组织类型
   第三步：提取关键要素
   第四步：构建JSON，保持原文逻辑

【输出Schema】
{
  "title": "路线图标题",
  "structure_type": "组织类型（必选其一）",
  "description": "整体描述（可选）",
  "data": {
    // 灵活的数据结构，根据原文组织
    // 确保所有节点都有唯一的id字段
  },
  "connections": [
    {
      "from_node": "节点ID",
      "to_node": "节点ID",
      "relation_type": "关系类型",
      "label": "标签（可选）"
    }
  ]
}

【质量标准】
- 完整性：不遗漏重要信息
- 准确性：忠于原文，不臆测
- 忠实性：不改变原文组织方式
- 清晰性：JSON结构清晰易懂
"""

    # Few-shot examples
    if examples is None:
        examples = _get_flexible_examples()

    example_str = _format_examples(examples[:3])

    # 组合完整Prompt
    full_prompt = f"""{system_prompt}

{'='*60}
REFERENCE EXAMPLES（展示不同结构类型）:
{'='*60}

{example_str}

{'='*60}
INPUT TEXT（待提取文本）:
{'='*60}

\"\"\"
{method_text[:10000]}
\"\"\"

Output JSON only (no explanations):
"""

    return full_prompt


def _get_flexible_examples() -> List[Dict[str, Any]]:
    """获取灵活的Few-shot示例"""
    return [
        {
            "type": "linear_flow",
            "input_text": "研究分三步：数据采集、数据清洗、数据分析。",
            "output_json": {
                "title": "数据处理流程",
                "structure_type": "linear_flow",
                "data": {
                    "steps": [
                        {"id": "step1", "name": "数据采集"},
                        {"id": "step2", "name": "数据清洗"},
                        {"id": "step3", "name": "数据分析"}
                    ]
                },
                "connections": [
                    {"from_node": "step1", "to_node": "step2", "relation_type": "sequential"},
                    {"from_node": "step2", "to_node": "step3", "relation_type": "sequential"}
                ]
            }
        },
        {
            "type": "layered",
            "input_text": "系统分三层：展示层负责UI，业务层负责逻辑，数据层负责存储。",
            "output_json": {
                "title": "系统架构",
                "structure_type": "layered",
                "data": {
                    "layers": [
                        {"id": "L1", "name": "展示层", "responsibility": "UI"},
                        {"id": "L2", "name": "业务层", "responsibility": "逻辑"},
                        {"id": "L3", "name": "数据层", "responsibility": "存储"}
                    ]
                },
                "connections": [
                    {"from_node": "L1", "to_node": "L2", "relation_type": "dependency"},
                    {"from_node": "L2", "to_node": "L3", "relation_type": "dependency"}
                ]
            }
        },
        {
            "type": "parallel",
            "input_text": "项目包含三个独立模块：用户管理、权限控制、日志记录。",
            "output_json": {
                "title": "项目模块",
                "structure_type": "parallel",
                "data": {
                    "modules": [
                        {"id": "M1", "name": "用户管理"},
                        {"id": "M2", "name": "权限控制"},
                        {"id": "M3", "name": "日志记录"}
                    ]
                },
                "connections": []
            }
        }
    ]
```

#### 验收标准

**测试用例 1.2.1: Prompt不强加结构**

```python
# tests/test_flexible_prompts.py
from extractors.prompts import build_flexible_prompt

def test_no_forced_structure():
    text = "测试文本"
    prompt = build_flexible_prompt(text)

    # 不应包含强制性表述
    assert "必须有左中右三栏" not in prompt
    assert "必须包含" not in prompt

    # 应包含灵活性表述
    assert "忠实性" in prompt
    assert "linear_flow" in prompt
    assert "layered" in prompt
```

**运行测试**:
```bash
pytest tests/test_flexible_prompts.py -v
```

期望：✅ PASSED

#### 执行清单

- [x] 在 `prompts.py` 末尾添加 `build_flexible_prompt()` 函数
- [x] 在 `prompts.py` 末尾添加 `_get_flexible_examples()` 函数
- [x] 创建 `tests/test_flexible_prompt.py`
- [x] 运行测试
- [ ] 提交代码

---

### Task 1.3: 修正 structured_extractor.py（1小时）

#### 问题定位

**文件**: `extractors/structured_extractor.py`

**问题**: 使用了旧的Schema和Prompt，需要添加使用新Schema和Prompt的方法。

#### 修正方案

**在 structured_extractor.py 中添加新方法**:

```python
# 在 StructuredExtractor 类中添加新方法（行 100+）

def extract_flexible(
    self,
    method_text: str,
    examples: Optional[List[Dict[str, Any]]] = None
) -> FlexibleRoadmap:
    """
    灵活提取（v2.0）- 忠实反映原文逻辑

    Args:
        method_text: 研究方法文本
        examples: Few-shot示例（可选）

    Returns:
        FlexibleRoadmap对象
    """
    from .prompts import build_flexible_prompt
    from .schemas import FlexibleRoadmap

    # 1. 构建Prompt
    prompt = build_flexible_prompt(method_text, examples)

    # 2. 调用LLM
    response = self.client.chat.completions.create(
        model=self.model,
        messages=[
            {"role": "system", "content": "You are a text structure analyzer."},
            {"role": "user", "content": prompt}
        ],
        response_format={"type": "json_object"},
        temperature=0,
        max_tokens=4096
    )

    raw_json = response.choices[0].message.content

    # 3. 解析和验证
    try:
        import json
        data = json.loads(raw_json)
        roadmap = FlexibleRoadmap(**data)

        # 4. 后处理验证
        roadmap.validate_id_uniqueness()

        return roadmap

    except Exception as e:
        print(f"❌ 提取失败: {e}")
        print(f"原始JSON: {raw_json[:500]}...")
        raise
```

#### 验收标准

**测试用例 1.3.1: 端到端提取**

```python
# tests/test_flexible_extraction.py
from extractors.structured_extractor import StructuredExtractor
import os

def test_flexible_extraction():
    extractor = StructuredExtractor(
        api_key=os.getenv('OPENAI_API_KEY'),
        model='gpt-4'
    )

    text = "研究分三步：第一步数据采集，第二步数据清洗，第三步数据分析。"

    roadmap = extractor.extract_flexible(text)

    assert roadmap.structure_type in ['linear_flow', 'custom']
    assert len(roadmap.data) > 0
    assert roadmap.title != ""
```

**运行测试**（需要API key）:
```bash
export OPENAI_API_KEY="your-key"
pytest tests/test_flexible_extraction.py -v
```

期望：✅ PASSED

#### 执行清单

- [x] 在 `structured_extractor.py` 中添加 `extract_flexible()` 方法
- [x] 创建 `tests/test_flexible_extraction.py`
- [x] 设置API key环境变量
- [x] 运行测试（需要联网和API key）
- [ ] 提交代码

---

### Task 1.4: Phase 1 总结（30分钟）

#### 验收清单

**Phase 1 完成标准**：

- [x] `schemas.py` 添加了 `FlexibleRoadmap` 类
- [x] `prompts.py` 添加了 `build_flexible_prompt()` 函数
- [x] `structured_extractor.py` 添加了 `extract_flexible()` 方法
- [x] 所有单元测试通过
- [x] 至少1个端到端测试通过
- [ ] 代码已提交

**提交代码**:

```bash
git add extractors/schemas.py extractors/prompts.py extractors/structured_extractor.py
git add tests/test_flexible_roadmap.py tests/test_flexible_prompts.py tests/test_flexible_extraction.py
git commit -m "feat(step2): Add flexible extraction for v2.0

- Add FlexibleRoadmap schema with flexible data field
- Add build_flexible_prompt without forced structure
- Add extract_flexible method in StructuredExtractor
- Support multiple structure types: linear/layered/parallel/three_column
- All tests passing
"
```

**验证样本测试**（重要）：

```bash
# 使用真实PDF测试
python -c "
from extractors.structured_extractor import StructuredExtractor
from extractors.text_extractor import TextExtractor  # 如果有的话

# 提取PDF文本
text_extractor = TextExtractor()
text = text_extractor.extract('Dev-Try-MVP/text2scienceflow/input/ClearAgent：AgenticBinaryAnalysisforEffective.pdf')

# 灵活提取
extractor = StructuredExtractor(api_key='your-key')
roadmap = extractor.extract_flexible(text)

print(f'结构类型: {roadmap.structure_type}')
print(f'标题: {roadmap.title}')
print(f'数据: {list(roadmap.data.keys())}')
"
```

期望：能成功提取，structure_type不是固定的"three_column"

---

## Phase 2: 新增风格处理（2-3小时）

### 目标

实现独立的Step 3风格处理模块，将风格和结构分离。

---

### Task 2.1: 创建风格处理模块（2小时）

#### 问题定位

**当前状态**: 没有独立的风格处理模块，风格混在Schema中（`color`字段）。

#### 修正方案

**创建新目录和文件**:

```bash
mkdir -p style
touch style/__init__.py
touch style/style_processor.py
touch style/style_dimensions.py
```

**文件: `style/style_dimensions.py`**

```python
"""
9维度风格系统定义
"""

class StyleDimensions:
    """9维度风格系统"""

    # 维度1: 视觉媒介与质感
    VISUAL_MEDIUM = {
        "flat": "扁平化设计",
        "skeuomorphic": "拟物化设计",
        "glassmorphism": "玻璃拟态",
        "neumorphism": "新拟态",
    }

    # 维度2: 配色体系
    COLOR_SCHEME = {
        "tech_blue": "科技蓝（#0066CC系）",
        "medical_green": "医疗绿（#00A86B系）",
        "warm_orange": "暖橙（#FF6B35系）",
        "morandi": "莫兰迪色系",
        "monochrome": "黑白灰",
    }

    # 维度3-9: 参考 PROCESS_PRINCIPLES.md 完整定义
    # ...
```

**文件: `style/style_processor.py`**

```python
"""
风格处理器
"""

from typing import Optional

class StyleProcessor:
    """风格处理器"""

    # 预定义风格库
    PREDEFINED_STYLES = {
        "academic": {
            "name": "学术风格",
            "prompt_template": """
# 学术论文配图风格

1. 视觉媒介与质感
   - 扁平化设计
   - 轻柔投影或无投影
   - 适合黑白打印

2. 配色体系
   - 主色：黑白灰
   - 强调色：深蓝、深红（仅重点）
   - 低饱和度

3. 字体与排版
   - 衬线字体（学术感）
   - 三档字号层级
   - 行距适中

4-9. [其他维度...]
"""
        },
        "business": {
            "name": "商务风格",
            "prompt_template": """
# 企业商务汇报风格

1. 视觉媒介与质感
   - 扁平化，带轻微投影
   - 现代、专业

2. 配色体系
   - 主色：企业蓝
   - 辅助色：灰色、白色

3-9. [其他维度...]
"""
        }
    }

    @staticmethod
    def process_style(
        user_style: Optional[str] = None,
        default_style: str = "academic"
    ) -> str:
        """
        处理风格

        Args:
            user_style: 用户自定义风格描述（可选）
            default_style: 默认预定义风格

        Returns:
            风格描述块（Prompt格式）
        """
        if user_style:
            # 用户自定义风格
            return StyleProcessor._process_user_style(user_style)
        else:
            # 预定义风格
            return StyleProcessor.get_predefined_style(default_style)

    @staticmethod
    def get_predefined_style(style_name: str) -> str:
        """获取预定义风格"""
        if style_name not in StyleProcessor.PREDEFINED_STYLES:
            print(f"⚠️  未知风格 '{style_name}'，使用默认 'academic'")
            style_name = "academic"

        return StyleProcessor.PREDEFINED_STYLES[style_name]["prompt_template"]

    @staticmethod
    def _process_user_style(user_description: str) -> str:
        """处理用户自定义风格"""
        # 简化版本：直接格式化
        return f"""
# 用户自定义风格

{user_description}

请严格按照上述风格要求进行设计。
"""
```

#### 验收标准

**测试用例 2.1.1: 预定义风格**

```python
# tests/test_style_processor.py
from style.style_processor import StyleProcessor

def test_predefined_style():
    style_prompt = StyleProcessor.get_predefined_style("academic")

    assert "学术论文配图风格" in style_prompt
    assert "扁平化设计" in style_prompt

def test_user_style():
    user_desc = "我想要科技蓝配色，扁平化风格"
    style_prompt = StyleProcessor.process_style(user_style=user_desc)

    assert user_desc in style_prompt
```

**运行测试**:
```bash
pytest tests/test_style_processor.py -v
```

#### 执行清单

- [x] 创建 `style/` 目录
- [x] 创建 `style/style_dimensions.py`
- [x] 创建 `style/style_processor.py`
- [x] 创建 `tests/test_style_processor.py`
- [x] 运行测试
- [ ] 提交代码

```bash
git add style/
git add tests/test_style_processor.py
git commit -m "feat(step3): Add style processing module

- Implement 9-dimension style system
- Add predefined styles (academic/business)
- Support user-defined style descriptions
"
```

---

## Phase 3: 修正 Prompt构建（2-3小时）

### 目标

修正PromptBuilder，使其能灵活适配不同结构类型，并融合风格描述。

---

### Task 3.1: 修正 prompt_builder.py（2小时）

#### 问题定位

**文件**: `prompt_builder.py`

**问题**: 当前PromptBuilder假设所有结构都是三栏布局。

#### 修正方案

**在 prompt_builder.py 中添加新类**:

```python
# 在文件末尾添加（行 250+）

from extractors.schemas import FlexibleRoadmap

class FlexiblePromptBuilder:
    """
    灵活的Prompt构建器（v2.0）

    能适配多种结构类型，融合风格描述
    """

    def build_prompt(
        self,
        roadmap: FlexibleRoadmap,
        style_description: str
    ) -> str:
        """
        构建完整的约束Prompt

        Args:
            roadmap: 灵活的结构化路线图
            style_description: 风格描述块

        Returns:
            完整的文生图Prompt
        """
        # Layer 1: 风格描述
        layer1 = style_description

        # Layer 2: 布局约束（根据structure_type选择）
        layer2 = self._build_layout_constraints(roadmap)

        # Layer 3: 结构约束（根据structure_type生成）
        layer3 = self._build_structure_constraints(roadmap)

        # Layer 4: 视觉要求
        layer4 = self._build_visual_requirements()

        # 拼接
        return f"""
{layer1}

{'='*60}

{layer2}

{'='*60}

{layer3}

{'='*60}

{layer4}
"""

    def _build_layout_constraints(self, roadmap: FlexibleRoadmap) -> str:
        """根据structure_type返回布局Prompt"""
        layout_prompts = {
            "linear_flow": """
# 布局类型：线性流程图

- 从左到右（或上到下）的线性流程
- 每个步骤用圆角矩形表示
- 箭头连接各步骤
""",
            "layered": """
# 布局类型：分层架构图

- 从上到下的分层结构
- 每层用大矩形框表示
- 层间清晰分隔
""",
            "three_column": """
# 布局类型：三栏垂直布局

- 每个阶段包含3列：左栏 | 中栏 | 右栏
- 阶段垂直堆叠
- 中栏可有虚线分组框
""",
            # 其他类型...
        }

        return layout_prompts.get(
            roadmap.structure_type,
            f"# 布局类型：{roadmap.structure_type}\n根据数据结构灵活布局"
        )

    def _build_structure_constraints(self, roadmap: FlexibleRoadmap) -> str:
        """根据structure_type生成结构约束"""
        # 根据类型分发
        if roadmap.structure_type == "linear_flow":
            return self._generate_linear_constraints(roadmap)
        elif roadmap.structure_type == "layered":
            return self._generate_layered_constraints(roadmap)
        elif roadmap.structure_type == "three_column":
            return self._generate_three_column_constraints(roadmap)
        else:
            return self._generate_generic_constraints(roadmap)

    def _generate_linear_constraints(self, roadmap: FlexibleRoadmap) -> str:
        """生成线性流程约束"""
        steps = roadmap.data.get('steps', [])
        lines = [
            "CRITICAL STRUCTURE REQUIREMENTS",
            f"Total Steps: {len(steps)}",
            f"EXACTLY {len(steps)} steps!\n"
        ]

        for i, step in enumerate(steps, 1):
            lines.append(f"Step {i}: {step.get('name', step.get('id'))}")

        return "\n".join(lines)

    def _generate_three_column_constraints(self, roadmap: FlexibleRoadmap) -> str:
        """生成三栏布局约束（只有这种类型才有左中右栏）"""
        stages = roadmap.data.get('stages', [])
        lines = [
            "CRITICAL STRUCTURE REQUIREMENTS",
            f"Total Stages: {len(stages)}",
            f"EXACTLY {len(stages)} stages!\n"
        ]

        for i, stage in enumerate(stages, 1):
            lines.append(f"\nStage {i}: {stage.get('name')}")
            lines.append(f"  Left: {len(stage.get('left', []))} items")
            lines.append(f"  Center: {len(stage.get('center', []))} items")
            lines.append(f"  Right: {len(stage.get('right', []))} items")

        return "\n".join(lines)

    def _generate_generic_constraints(self, roadmap: FlexibleRoadmap) -> str:
        """通用约束生成"""
        import json
        return f"""
CRITICAL STRUCTURE REQUIREMENTS

Structure Type: {roadmap.structure_type}

Data:
{json.dumps(roadmap.data, indent=2, ensure_ascii=False)}
"""

    def _build_visual_requirements(self) -> str:
        """视觉要求"""
        return """
VISUAL REQUIREMENTS:
- Clear visual hierarchy
- Consistent spacing and alignment
- Readable text
- Clear connections/arrows
"""
```

#### 验收标准

**测试用例 3.1.1: 灵活Prompt构建**

```python
# tests/test_flexible_prompt_builder.py
from prompt_builder import FlexiblePromptBuilder
from extractors.schemas import FlexibleRoadmap

def test_linear_flow_prompt():
    roadmap = FlexibleRoadmap(**{
        "title": "测试",
        "structure_type": "linear_flow",
        "data": {"steps": [{"id": "S1", "name": "步骤1"}]},
        "connections": []
    })

    builder = FlexiblePromptBuilder()
    prompt = builder.build_prompt(roadmap, "风格描述")

    assert "linear_flow" in prompt.lower() or "线性" in prompt
    assert "步骤1" in prompt
    assert "风格描述" in prompt
```

#### 执行清单

- [x] 在 `prompt_builder.py` 添加 `FlexiblePromptBuilder` 类
- [x] 创建 `tests/test_flexible_prompt_builder.py`
- [x] 运行测试
- [ ] 提交代码

---

## Phase 4: 整合测试（2-3小时）

### 目标

端到端测试新系统，确保所有模块协同工作。

---

### Task 4.1: 创建端到端测试（1小时）

#### 验收标准

**测试用例 4.1.1: 完整流程测试**

```python
# tests/test_end_to_end_v2.py
from extractors.structured_extractor import StructuredExtractor
from style.style_processor import StyleProcessor
from prompt_builder import FlexiblePromptBuilder
import os

def test_complete_pipeline():
    """测试完整的v2.0 pipeline"""

    # Step 1: 文本（这里直接用字符串）
    text = "研究分三步：数据采集、数据清洗、数据分析。"

    # Step 2: 结构化提取
    extractor = StructuredExtractor(
        api_key=os.getenv('OPENAI_API_KEY')
    )
    roadmap = extractor.extract_flexible(text)

    # 验证：不是固定的three_column
    assert roadmap.structure_type != "three_column"  # 应该是linear_flow或其他

    # Step 3: 风格处理
    style_desc = StyleProcessor.process_style(default_style="academic")
    assert len(style_desc) > 100

    # Step 4: Prompt构建
    builder = FlexiblePromptBuilder()
    prompt = builder.build_prompt(roadmap, style_desc)

    # 验证：Prompt包含关键内容
    assert "数据采集" in prompt
    assert "数据清洗" in prompt
    assert "学术" in prompt or "academic" in prompt.lower()

    print(f"✅ 端到端测试通过")
    print(f"  结构类型: {roadmap.structure_type}")
    print(f"  Prompt长度: {len(prompt)} 字符")
```

**运行测试**:
```bash
export OPENAI_API_KEY="your-key"
pytest tests/test_end_to_end_v2.py -v -s
```

期望：✅ PASSED，并显示结构类型不是three_column

#### 执行清单

- [x] 创建 `tests/test_end_to_end_v2.py`
- [x] 设置环境变量
- [x] 运行测试
- [x] 所有测试通过
- [ ] 提交代码

---

### Task 4.2: 使用真实PDF验证（1小时）

#### 验收标准

**使用提供的PDF进行测试**:

```bash
python -c "
from extractors.text_extractor import TextExtractor
from extractors.structured_extractor import StructuredExtractor
from style.style_processor import StyleProcessor
from prompt_builder import FlexiblePromptBuilder

# 1. 提取文本
text_extractor = TextExtractor()
text = text_extractor.extract('Dev-Try-MVP/text2scienceflow/input/ClearAgent：AgenticBinaryAnalysisforEffective.pdf')
print(f'文本长度: {len(text)} 字符\n')

# 2. 结构化提取
extractor = StructuredExtractor(api_key='your-key')
roadmap = extractor.extract_flexible(text)
print(f'结构类型: {roadmap.structure_type}')
print(f'标题: {roadmap.title}')
print(f'数据键: {list(roadmap.data.keys())}\n')

# 3. 风格处理
style_desc = StyleProcessor.process_style(default_style='academic')
print(f'风格描述长度: {len(style_desc)} 字符\n')

# 4. Prompt构建
builder = FlexiblePromptBuilder()
prompt = builder.build_prompt(roadmap, style_desc)
print(f'最终Prompt长度: {len(prompt)} 字符\n')

# 5. 保存结果
import json
with open('test_output_v2.json', 'w', encoding='utf-8') as f:
    json.dump(roadmap.dict(), f, indent=2, ensure_ascii=False)

print('✅ 测试完成，结果保存到 test_output_v2.json')
"
```

期望输出：
- 结构类型：**不是固定的three_column**（可能是linear_flow、layered等）
- 能成功生成JSON和Prompt
- JSON结构忠实反映PDF内容的组织方式

#### 执行清单

- [x] 运行真实PDF测试
- [x] 结构类型不是固定three_column
- [x] 生成的JSON合理
- [x] 生成的Prompt包含完整信息

---

## 最终验收清单

### 代码修改验收

- [x] **Phase 1**: Step 2 修正完成
  - [x] `schemas.py` 添加 `FlexibleRoadmap`
  - [x] `prompts.py` 添加 `build_flexible_prompt()`
  - [x] `structured_extractor.py` 添加 `extract_flexible()`

- [x] **Phase 2**: Step 3 新增完成
  - [x] 创建 `style/` 模块
  - [x] 实现 `StyleProcessor`

- [x] **Phase 3**: Step 4 修正完成
  - [x] `prompt_builder.py` 添加 `FlexiblePromptBuilder`

- [x] **Phase 4**: 整合测试通过
  - [x] 端到端测试通过
  - [x] 真实PDF测试通过

### 功能验收

- [x] 能识别多种结构类型（不是固定three_column）
- [x] 能忠实反映原文逻辑
- [x] 风格和结构分离
- [x] 所有单元测试通过
- [x] 至少1个真实样本测试成功

### 文档更新

- [x] 更新 `README.md` 说明v2.0用法
- [ ] 更新示例代码

---

## 附录：快速验证脚本

保存以下脚本为 `validate_v2.sh`：

```bash
#!/bin/bash

echo "🔍 验证 RoadmapGenerator v2.0 重构"
echo "=================================="

# 1. 检查文件是否存在
echo -e "\n[1/5] 检查文件..."
files=(
    "extractors/schemas.py"
    "extractors/prompts.py"
    "extractors/structured_extractor.py"
    "style/style_processor.py"
    "prompt_builder.py"
)

for file in "${files[@]}"; do
    if [ -f "$file" ]; then
        echo "  ✅ $file"
    else
        echo "  ❌ $file 不存在"
        exit 1
    fi
done

# 2. 检查关键类/函数是否存在
echo -e "\n[2/5] 检查关键类..."
if grep -q "class FlexibleRoadmap" extractors/schemas.py; then
    echo "  ✅ FlexibleRoadmap 存在"
else
    echo "  ❌ FlexibleRoadmap 不存在"
    exit 1
fi

if grep -q "def build_flexible_prompt" extractors/prompts.py; then
    echo "  ✅ build_flexible_prompt 存在"
else
    echo "  ❌ build_flexible_prompt 不存在"
    exit 1
fi

# 3. 运行单元测试
echo -e "\n[3/5] 运行单元测试..."
pytest tests/test_flexible_*.py -v

if [ $? -eq 0 ]; then
    echo "  ✅ 单元测试通过"
else
    echo "  ❌ 单元测试失败"
    exit 1
fi

# 4. 检查是否移除了强制三栏的代码
echo -e "\n[4/5] 检查Prompt..."
if grep -q "必须有左中右三栏" extractors/prompts.py; then
    echo "  ⚠️  旧的Prompt还存在（这是正常的，我们保留了向后兼容）"
fi

if grep -q "忠实性" extractors/prompts.py; then
    echo "  ✅ 新的灵活Prompt存在"
else
    echo "  ❌ 新的灵活Prompt不存在"
    exit 1
fi

# 5. 运行端到端测试（需要API key）
echo -e "\n[5/5] 端到端测试..."
if [ -z "$OPENAI_API_KEY" ]; then
    echo "  ⚠️  未设置OPENAI_API_KEY，跳过端到端测试"
else
    pytest tests/test_end_to_end_v2.py -v
    if [ $? -eq 0 ]; then
        echo "  ✅ 端到端测试通过"
    else
        echo "  ❌ 端到端测试失败"
        exit 1
    fi
fi

echo -e "\n=================================="
echo "✅ 所有验证通过！v2.0 重构成功"
```

**运行验证**:
```bash
chmod +x validate_v2.sh
./validate_v2.sh
```

---

**计划完成日期**: 待执行
**预计总时间**: 10-13小时（分4个Phase）
**执行人**: [待指定]
