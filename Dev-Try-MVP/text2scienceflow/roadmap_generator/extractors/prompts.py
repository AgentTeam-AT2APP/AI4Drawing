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


if __name__ == "__main__":
    # Test prompt generation
    test_text = "这是一个测试方法文本。"
    test_examples = [{"title": "Test", "stages": []}]

    prompt = build_extraction_prompt(test_text, test_examples)
    print(prompt)
    print(f"\n✅ Prompt length: {len(prompt)} characters")
