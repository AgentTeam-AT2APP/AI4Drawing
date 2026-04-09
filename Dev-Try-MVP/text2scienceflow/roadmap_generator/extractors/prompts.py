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


# ---------------------------------------------------------------------------
# v3: Research logic extraction prompt
# ---------------------------------------------------------------------------

def build_research_logic_prompt(
    method_text: str,
    examples: List[Dict[Any, Any]] | None = None,
) -> str:
    """
    Build a research-mode extraction prompt (v3).

    Extracts the logical reasoning chain of a paper/technical report:
    problem → components → relations → evaluation → claims.
    Output validates against the ResearchLogic Pydantic schema.

    Args:
        method_text: Full paper/doc text (first 12000 chars used)
        examples: Optional few-shot examples (ResearchLogic JSON dicts)

    Returns:
        Complete prompt string
    """
    schema_doc = _build_research_schema_doc()
    rules = _build_research_rules()
    example_str = _format_research_examples(examples or _get_research_examples())

    prompt = f"""你是一个科研论文逻辑结构分析专家。

{schema_doc}

{rules}

{'='*60}
FEW-SHOT EXAMPLES:
{'='*60}

{example_str}

{'='*60}
INPUT TEXT (first 12000 chars):
{'='*60}

\"\"\"
{method_text[:12000]}
\"\"\"

{'='*60}
OUTPUT REQUIREMENTS:
{'='*60}

1. 输出纯 JSON，不要任何解释性文字或 markdown 代码块
2. 严格按照上方 Schema 的字段名和类型
3. components 中所有 id 必须全局唯一（建议 M1/M2… 或 A1/A2… 等前缀）
4. relations 中的 source_id / target_id 必须来自 components 的 id
5. claims 的 supported_by 中的每个 id 必须来自 evaluation.results 的 id
6. consistency_checks 根据你的分析自动填入（找不到就留空列表）
7. logic_type 必须从以下选一：system_architecture / method_verification / protocol_upgrade / experimental_pipeline / survey_taxonomy / custom
8. relation_type 必须从以下选一：causal / dependency / control / feedback / verification
9. component.type 必须从以下选一：module / algorithm / data / protocol / metric / tool
10. 每个 component 必须包含 2-4 个 sub_steps，label 为 2-6 字短标签
11. sub_steps.relation_to_next 必须从以下选一：sequential / parallel / branch / merge / null（最后一个必须为 null）

Output JSON only:
"""
    return prompt


def _build_research_schema_doc() -> str:
    return """OUTPUT JSON SCHEMA (ResearchLogic):

{
  "meta": {
    "title": "论文/文档标题",
    "domain": "研究领域（如 systems / NLP / CV / security / education 等）",
    "logic_type": "system_architecture | method_verification | protocol_upgrade | experimental_pipeline | survey_taxonomy | custom"
  },
  "problem": {
    "context": "研究背景与动机（1-3句）",
    "gap": "当前技术/研究的不足或空白（1-2句）",
    "objective": "本研究的具体目标（1-2句）"
  },
  "claims": [
    {
      "id": "C1",
      "statement": "核心主张或假设的陈述",
      "supported_by": ["R1", "R2"]  // evaluation.results 中的 id
    }
  ],
  "components": [
    {
      "id": "M1",
      "name": "组件名称",
      "type": "module | algorithm | data | protocol | metric | tool",
      "inputs": ["输入数据或信号描述"],
      "outputs": ["输出数据或信号描述"],
      "mechanism": "关键机制或算法简述（1-2句，可选）",
      "sub_steps": [
        {"label": "步骤A", "relation_to_next": "sequential"},
        {"label": "步骤B", "relation_to_next": "parallel"},
        {"label": "步骤C", "relation_to_next": null}
      ]
    }
  ],
  "relations": [
    {
      "source_id": "M1",
      "target_id": "M2",
      "relation_type": "causal | dependency | control | feedback | verification",
      "label": "边标签，如 '升级指令' / '日志数据' / '形式化验证'（可选）"
    }
  ],
  "evaluation": {
    "setup": "实验设置描述（数据集、平台、环境等）",
    "metrics": ["指标名称1", "指标名称2"],
    "baselines": ["对比方法1", "对比方法2"],
    "results": [
      {
        "id": "R1",
        "metric": "指标名称",
        "value": "结果数值或描述",
        "baseline": "对比的 baseline（可选）"
      }
    ]
  },
  "limitations": [
    "局限条件或失效场景描述"
  ],
  "consistency_checks": {
    "unresolved_terms": ["使用不一致或未定义的术语"],
    "dangling_nodes": ["未被任何 relation 引用的 component id"],
    "missing_evidence_claims": ["supported_by 引用了不存在 result id 的 claim id"]
  }
}"""


def _build_research_rules() -> str:
    return """EXTRACTION RULES:

【逻辑链完整性】
1. 必须存在从"问题"到"验证"的完整链路：
   problem.gap → 至少一个 component → 至少一个 relation → evaluation
2. 至少有一条 verification 类型的 relation（说明有验证步骤）
3. 若论文有实验，evaluation.results 不能为空

【关系语义精确性】
4. causal：A 是 B 的直接原因或触发条件
5. dependency：B 的执行依赖 A 的输出（数据/结果依赖）
6. control：A 发出指令/信号控制 B 的行为
7. feedback：B 向 A 返回结果、状态或监控数据
8. verification：A 对 B 进行形式化验证、测试或评估

【组件粒度】
9. 粒度以"可在图中作为独立节点"为准
10. 过细的实现细节合并为一个组件；过粗的"整个系统"应拆分
11. 每个 component 的 mechanism 字段尽量填写核心算法/技术简述

【精简原则】
12. claims 控制在 1-4 个（只保留论文核心主张）
13. components 控制在 4-15 个（忠实原文，不臆造）
14. limitations 控制在 1-5 条（来自论文明确表述或合理推断）

【术语一致性】
15. 同一个组件或概念在整个 JSON 中使用相同名称
16. 若发现不一致，统一后放入 consistency_checks.unresolved_terms

【子步骤提取（sub_steps）— 非常重要】
17. 每个 component 必须包含 2-4 个 sub_steps，从 mechanism 中提炼核心处理步骤
18. sub_steps.label 必须是 2-6 个中文字或一个短英文术语（如"反编译""IR分析""PoC生成"），绝不是整句话
19. sub_steps 不是简单拆分组件名的词语，而是组件内部真正的处理流程或核心概念
20. relation_to_next 必须真实反映步骤间的逻辑关系：
    - sequential：步骤A的输出是步骤B的输入（如"解析 → 转换 → 输出"）
    - parallel：步骤A和步骤B是并行或并列的概念（如"精度 | 召回"）
    - branch：步骤A之后有分支选择（如"匹配成功 -?> 路径A / 路径B"）
    - merge：多个步骤汇聚为一个结果（如"特征A + 特征B → 融合"）
21. 最后一个 sub_step 的 relation_to_next 必须为 null
22. 示例 — 对于 mechanism="采用现有静态翻译与反编译技术将二进制映射到 LLVM IR，需要时生成伪 C 代码"，好的 sub_steps 是：
    [{"label": "反汇编", "relation_to_next": "sequential"},
     {"label": "IR映射", "relation_to_next": "branch"},
     {"label": "伪C生成", "relation_to_next": null}]
    不好的 sub_steps 是：
    [{"label": "Static", "relation_to_next": "sequential"},
     {"label": "Binary", "relation_to_next": "sequential"},
     {"label": "Transl", "relation_to_next": null}]"""


def _get_research_examples() -> List[Dict[Any, Any]]:
    """Built-in few-shot examples for research logic extraction."""
    return [
        {
            "input_summary": "一篇关于在轨卫星软件高可靠升级协议的论文，使用 ZeroMQ 总线集成多个模块，并通过形式化方法验证协议正确性。",
            "output_json": {
                "meta": {
                    "title": "基于 ZeroMQ 的在轨软件高可靠升级协议",
                    "domain": "systems",
                    "logic_type": "system_architecture"
                },
                "problem": {
                    "context": "卫星在轨运行期间需对星载软件进行升级，传统方法可靠性不足。",
                    "gap": "缺乏在轨升级协议的形式化验证手段，升级过程存在状态不一致风险。",
                    "objective": "设计一套基于消息总线的高可靠升级协议并进行形式化离线验证。"
                },
                "claims": [
                    {
                        "id": "C1",
                        "statement": "所提协议可在 Z3 形式化验证框架下证明其状态转换的正确性。",
                        "supported_by": ["R1"]
                    }
                ],
                "components": [
                    {"id": "M1", "name": "ZeroMQ 消息总线", "type": "module",
                     "inputs": ["升级指令", "遥测数据"], "outputs": ["分发消息"],
                     "mechanism": "发布-订阅模式实现模块间解耦通信",
                     "sub_steps": [
                         {"label": "发布订阅", "relation_to_next": "sequential"},
                         {"label": "消息路由", "relation_to_next": "sequential"},
                         {"label": "解耦分发", "relation_to_next": None}
                     ]},
                    {"id": "M2", "name": "RUPS 升级协议状态机", "type": "protocol",
                     "inputs": ["地面升级指令"], "outputs": ["升级结果", "升级过程监控"],
                     "mechanism": "有限状态机定义合法升级状态转换序列",
                     "sub_steps": [
                         {"label": "指令解析", "relation_to_next": "sequential"},
                         {"label": "状态转换", "relation_to_next": "sequential"},
                         {"label": "结果上报", "relation_to_next": None}
                     ]},
                    {"id": "M3", "name": "Z3 形式化验证器", "type": "tool",
                     "inputs": ["协议状态机规范"], "outputs": ["验证报告"],
                     "mechanism": "SMT 求解器对协议属性进行离线验证",
                     "sub_steps": [
                         {"label": "规范建模", "relation_to_next": "sequential"},
                         {"label": "SMT求解", "relation_to_next": "sequential"},
                         {"label": "属性判定", "relation_to_next": None}
                     ]},
                    {"id": "M4", "name": "CSE 仿真环境", "type": "module",
                     "inputs": ["硬件状态数据"], "outputs": ["物理仿真结果"],
                     "mechanism": "提供完善的仿真运行时支撑",
                     "sub_steps": [
                         {"label": "硬件建模", "relation_to_next": "parallel"},
                         {"label": "运行仿真", "relation_to_next": "sequential"},
                         {"label": "结果采集", "relation_to_next": None}
                     ]}
                ],
                "relations": [
                    {"source_id": "M1", "target_id": "M2", "relation_type": "control",
                     "label": "地面升级指令"},
                    {"source_id": "M2", "target_id": "M1", "relation_type": "feedback",
                     "label": "升级结果与监控"},
                    {"source_id": "M3", "target_id": "M2", "relation_type": "verification",
                     "label": "Z3 离线形式化验证"},
                    {"source_id": "M4", "target_id": "M1", "relation_type": "dependency",
                     "label": "实时遥测数据"}
                ],
                "evaluation": {
                    "setup": "在 CSE 仿真平台上运行升级协议，同时用 Z3 对协议状态机进行离线验证。",
                    "metrics": ["状态转换正确率", "升级成功率", "形式化验证覆盖率"],
                    "baselines": ["传统直接刷写方法"],
                    "results": [
                        {"id": "R1", "metric": "形式化验证覆盖率",
                         "value": "所有关键状态转换均通过 Z3 验证", "baseline": None}
                    ]
                },
                "limitations": [
                    "形式化验证基于离线模型，未覆盖运行时硬件异常场景",
                    "当前实现针对特定硬件平台，跨平台适配需额外工作"
                ],
                "consistency_checks": {
                    "unresolved_terms": [],
                    "dangling_nodes": [],
                    "missing_evidence_claims": []
                }
            }
        }
    ]


def _format_research_examples(examples: List[Dict[Any, Any]]) -> str:
    formatted = []
    for i, example in enumerate(examples, 1):
        summary = example.get("input_summary", "")
        output_json = example.get("output_json", {})
        example_json = json.dumps(output_json, indent=2, ensure_ascii=False)
        formatted.append(
            f"Example {i}:\n\n"
            f"Input Summary:\n\"\"\"{summary}\"\"\"\n\n"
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
