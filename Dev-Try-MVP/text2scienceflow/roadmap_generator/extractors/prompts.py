"""
Prompt engineering for LLM-based roadmap structure extraction.
"""

import json
from typing import List, Dict, Any


def build_extraction_prompt(method_text: str, examples: List[Dict[Any, Any]]) -> str:
    """
    Build a comprehensive prompt for extracting structured roadmap data from method text.

    Args:
        method_text: Raw method description text (research methodology, etc.)
        examples: List of example roadmap structures for few-shot learning

    Returns:
        Complete prompt string for LLM extraction
    """

    # Step 1: Format few-shot examples (limit to 2 for context)
    example_str = _format_examples(examples[:2])

    # Step 2: Build schema documentation
    schema_doc = _build_schema_documentation()

    # Step 3: Define critical rules
    rules = _build_critical_rules()

    # Step 4: Assemble complete prompt
    prompt = f"""Extract a structured academic research roadmap from the method text below.

{schema_doc}

{rules}

REFERENCE EXAMPLES (learn the structure):
{example_str}

METHOD TEXT (first 10000 chars):
\"\"\"
{method_text[:10000]}
\"\"\"

Output JSON only (no explanations):
"""

    return prompt


def _format_examples(examples: List[Dict[Any, Any]]) -> str:
    """Format example roadmaps for few-shot learning."""
    if not examples:
        return "No examples provided."

    formatted = []
    for i, example in enumerate(examples, 1):
        example_json = json.dumps(example, indent=2, ensure_ascii=False)
        formatted.append(f"Example {i}:\n{example_json}")

    return "\n\n".join(formatted)


def _build_schema_documentation() -> str:
    """Build comprehensive JSON schema documentation."""
    return """OUTPUT JSON SCHEMA:

{
  "title": "研究标题",
  "roadmap_type": "academic_research",

  "stages": [
    {
      "id": "S1",
      "title": "阶段名称（如：绪论、核心概念、系统设计等）",
      "color": "#e3f2fd",  // 淡蓝色，后续阶段用 #f3e5f5, #e8f5e9, #fff3e0
      "position": 1,

      "left_column": {
        "title": "基本思路",  // 或 "阶段"、"背景" 等
        "items": [
          {"label": "项目标签", "description": "可选描述"}
        ]
      },

      "center_column": {
        "title": "研究内容",  // 或 "研究思路"
        "groups": [
          {
            "id": "G1",
            "title": "分组标题（可选）",
            "items": [
              {"label": "具体内容模块"},
              {"label": "另一个模块"}
            ],
            "internal_flow": [
              {"from": 0, "to": 1},  // 组内箭头，使用索引
              {"from": 1, "to": 2}
            ]
          }
        ]
      },

      "right_column": {
        "title": "研究方法",
        "items": [
          {"label": "研究方法名称"}
        ]
      },

      "cross_column_connections": [
        {"from": "left.0", "to": "center.G1.0"},
        {"from": "center.G1.2", "to": "right.0"}
      ]
    }
  ],

  "stage_connections": [
    {"from": "S1", "to": "S2", "type": "vertical"}
  ]
}

FIELD DESCRIPTIONS:
- stages: 研究的大阶段（通常 4-7 个），纵向递进
- left_column: 左栏，通常是阶段名称、背景、理论基础等
- center_column: 中栏，包含虚线框分组，是核心研究内容
- groups: 虚线框，每个 group 是一个逻辑分组
- internal_flow: 组内箭头，使用 0-based 索引
- right_column: 右栏，通常是研究方法、工具等
- cross_column_connections: 跨栏箭头，使用引用格式
- stage_connections: 阶段间的纵向连接"""


def _build_critical_rules() -> str:
    """Build critical extraction rules for LLM."""
    return """CRITICAL RULES:

1. **识别 4-7 个大阶段**: 分析文本，识别研究的主要阶段（如：理论框架→模型构建→实践验证→成果推广）

2. **每个阶段必须有左中右三栏**:
   - left_column: 阶段标识或理论基础
   - center_column: 核心研究内容（必须有至少 1 个 group）
   - right_column: 研究方法或工具

3. **中栏要有虚线框分组**:
   - 每个 group 代表一个逻辑模块
   - 每个 group 至少有 1 个 item
   - 复杂阶段可以有多个 groups (如 G2_1, G2_2, G2_3)

4. **不同阶段用不同颜色**:
   - S1: #e3f2fd (淡蓝)
   - S2: #f3e5f5 (淡紫)
   - S3: #e8f5e9 (淡绿)
   - S4: #fff3e0 (淡橙)
   - 后续阶段可重复使用

5. **internal_flow 使用索引**:
   - 从 0 开始计数
   - 只能引用同一 group 内的 items
   - 例如 {"from": 0, "to": 1} 表示第 1 个 item → 第 2 个 item

6. **输出纯 JSON**:
   - 不要输出任何解释性文字
   - 不要使用 markdown 代码块
   - 直接输出有效的 JSON 对象

7. **保持标签简洁**:
   - label 字段不超过 200 字符
   - 可以使用 "+" 连接多个概念
   - 重要的细节放在 description 字段（可选）"""


def build_flexible_prompt(
    method_text: str,
    examples: List[Dict[Any, Any]] | None = None
) -> str:
    """
    Build a flexible extraction prompt (v2.0).

    Core: faithfully reflect original text structure, no forced layout.
    """
    system_prompt = _build_flexible_system_prompt()

    if examples is None:
        examples = _get_flexible_examples()
    example_str = _format_flexible_examples(examples)

    prompt = f"""{system_prompt}

{'='*60}
REFERENCE EXAMPLES (diverse structure types):
{'='*60}

{example_str}

{'='*60}
INPUT TEXT (first 10000 chars):
{'='*60}

\"\"\"
{method_text[:10000]}
\"\"\"

{'='*60}
OUTPUT REQUIREMENTS:
{'='*60}

1. Output JSON only, no explanations
2. structure_type must match the source organization
3. data must faithfully represent the source structure
4. all id fields must be unique
5. connections must reflect relationships from the text

Output JSON only (no explanations):
"""
    return prompt


def _build_flexible_system_prompt() -> str:
    return """你是一个文本结构分析专家。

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
   - matrix: 矩阵结构（行列交叉）
   - radial: 中心辐射（中心节点 + 周边节点）
   - three_column: 三栏布局（左栏 | 中栏 | 右栏）
   - custom: 其他原文体现的组织方式

3. 层级保留：保持原文的层级关系
   - 主标题 vs 子标题
   - 一级要素 vs 二级要素
   - 父子关系 vs 兄弟关系

4. 关系提取：识别元素间的关系
   - sequential: 顺序关系（先后、因果）
   - dependency: 依赖关系（前置条件）
   - hierarchy: 层级关系（上下级）
   - parallel: 并列关系（同级要素）

【输出Schema】
{
  "title": "路线图标题",
  "structure_type": "组织类型（必选其一）",
  "description": "整体描述（可选）",
  "data": {
    // 灵活的数据结构，根据原文组织
  },
  "connections": [
    {
      "from_node": "节点ID",
      "to_node": "节点ID",
      "relation_type": "关系类型",
      "label": "连接标签（可选）"
    }
  ]
}

【质量标准】
- 完整性：不遗漏重要信息
- 准确性：忠于原文，不臆测
- 忠实性：不改变原文组织方式
- 清晰性：JSON结构清晰易懂
"""


def _get_flexible_examples() -> List[Dict[Any, Any]]:
    return [
        {
            "type": "linear_flow",
            "input_text": "研究分三步：第一步数据采集，第二步数据清洗，第三步数据分析。",
            "output_json": {
                "title": "数据处理流程",
                "structure_type": "linear_flow",
                "description": "三步数据处理流程",
                "data": {
                    "steps": [
                        {"id": "step1", "name": "数据采集", "order": 1},
                        {"id": "step2", "name": "数据清洗", "order": 2},
                        {"id": "step3", "name": "数据分析", "order": 3}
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
                "description": "三层架构",
                "data": {
                    "layers": [
                        {"id": "L1", "name": "展示层", "responsibility": "UI", "level": 1},
                        {"id": "L2", "name": "业务层", "responsibility": "逻辑", "level": 2},
                        {"id": "L3", "name": "数据层", "responsibility": "存储", "level": 3}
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
                "description": "三个独立模块",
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


def _format_flexible_examples(examples: List[Dict[Any, Any]]) -> str:
    formatted = []
    for i, example in enumerate(examples, 1):
        input_text = example.get("input_text", "")
        output_json = example.get("output_json", {})
        struct_type = example.get("type", "unknown")
        example_json = json.dumps(output_json, indent=2, ensure_ascii=False)
        formatted.append(
            f"Example {i} - {struct_type}:\n\n"
            f"Input Text:\n\"\"\"{input_text}\"\"\"\n\n"
            f"Output JSON:\n{example_json}"
        )

    return "\n\n".join(formatted)


if __name__ == "__main__":
    # Test prompt generation
    test_text = "这是一个测试方法文本。"
    test_examples = [{"title": "Test", "stages": []}]

    prompt = build_extraction_prompt(test_text, test_examples)
    print(prompt)
    print(f"\n✅ Prompt length: {len(prompt)} characters")
