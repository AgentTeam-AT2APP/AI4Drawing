"""
JSON to Image Prompt Generator for nanobanana
将结构化JSON转换为约束性的文生图Prompt
"""

from typing import Dict, List, Any
import json


class PromptBuilder:
    """构造约束性文生图Prompt"""

    def __init__(self, style: str = "academic"):
        """
        Args:
            style: 图表风格
                - "academic": 学术论文风格（简洁、专业）
                - "business": 商业汇报风格（现代、配色丰富）
                - "hand_drawn": 手绘风格（创意、亲和）
        """
        self.style = style

    def build_prompt(self, roadmap: Dict[str, Any]) -> str:
        """
        将Roadmap JSON转换为详细的文生图Prompt

        Args:
            roadmap: 结构化Roadmap JSON

        Returns:
            详细的文生图Prompt（包含结构约束）
        """
        # 1. 基础风格设定
        style_prompt = self._get_style_prompt()

        # 2. 布局类型识别
        layout_type = self._detect_layout_type(roadmap)
        layout_prompt = self._get_layout_prompt(layout_type)

        # 3. 结构约束（核心）
        structure_prompt = self._build_structure_constraints(roadmap)

        # 4. 视觉要求
        visual_prompt = self._get_visual_requirements()

        # 5. 组合完整Prompt
        full_prompt = f"""
{style_prompt}

{layout_prompt}

CRITICAL STRUCTURE REQUIREMENTS (MUST FOLLOW EXACTLY):
{structure_prompt}

{visual_prompt}

Title: {roadmap.get('title', 'Technical Roadmap')}

IMPORTANT: Follow the structure EXACTLY as specified above.
Do not add or remove any nodes or connections.
"""

        return full_prompt.strip()

    def _get_style_prompt(self) -> str:
        """获取风格Prompt"""
        styles = {
            "academic": """
Style: Academic research diagram
- Clean, professional appearance
- Minimal decoration
- Clear hierarchy
- High contrast for printing
- No gradients, use solid colors
- Font: Sans-serif, readable
""",
            "business": """
Style: Modern business presentation
- Professional and polished
- Subtle gradients and shadows
- Rich color palette
- Icons and visual elements
- Font: Modern sans-serif
""",
            "hand_drawn": """
Style: Hand-drawn sketch style
- Organic, friendly appearance
- Sketch-like borders
- Soft colors
- Handwritten-style text
- Casual and approachable
"""
        }
        return styles.get(self.style, styles["academic"])

    def _detect_layout_type(self, roadmap: Dict[str, Any]) -> str:
        """检测布局类型"""
        stages = roadmap.get("stages", [])

        # 检查是否有center_column (三栏布局)
        if stages and "center_column" in stages[0]:
            return "three_column_vertical"

        # 检查是否有中心节点
        if roadmap.get("layout_type") == "center_radial":
            return "center_radial"

        # 默认横向流程图
        return "horizontal_flow"

    def _get_layout_prompt(self, layout_type: str) -> str:
        """获取布局Prompt"""
        layouts = {
            "horizontal_flow": """
Layout: Horizontal flow diagram (left to right)
- Stages arranged horizontally
- Each stage is a vertical column
- Items within each stage are stacked vertically
- Arrows connect stages from left to right
- Bottom timeline arrow spanning all stages
""",
            "three_column_vertical": """
Layout: Three-column vertical layout
- Each stage has 3 columns: Left (Context) | Center (Content) | Right (Methods)
- Stages stacked vertically
- Center column has dashed box groups
- Cross-column connections with curved arrows
""",
            "center_radial": """
Layout: Center radial architecture diagram
- Large center node in the middle
- Modules distributed around the center
- Radial connections from center to modules
- Labels on connection lines
"""
        }
        return layouts.get(layout_type, layouts["horizontal_flow"])

    def _build_structure_constraints(self, roadmap: Dict[str, Any]) -> str:
        """构造结构约束（最关键）"""
        stages = roadmap.get("stages", [])
        connections = roadmap.get("stage_connections", [])

        # 统计节点和连接
        total_items = sum(
            len(stage.get("left_column", {}).get("items", [])) +
            sum(len(g.get("items", [])) for g in stage.get("center_column", {}).get("groups", [])) +
            len(stage.get("right_column", {}).get("items", []))
            for stage in stages
        )

        structure_text = f"""
Total Stages: {len(stages)} (EXACTLY {len(stages)}, no more, no less)
Total Nodes/Items: {total_items}
Total Stage Connections: {len(connections)}

DETAILED STRUCTURE:
"""

        # 详细描述每个阶段
        for i, stage in enumerate(stages, 1):
            structure_text += f"\n{'='*60}\n"
            structure_text += f"Stage {i}: {stage.get('title', f'Stage {i}')}\n"
            structure_text += f"Color: {stage.get('color', '#e3f2fd')}\n"
            structure_text += f"{'='*60}\n"

            # 左栏
            left_items = stage.get("left_column", {}).get("items", [])
            if left_items:
                structure_text += f"\nLeft Column ({len(left_items)} items):\n"
                for j, item in enumerate(left_items, 1):
                    label = item.get("label", item) if isinstance(item, dict) else item
                    structure_text += f"  {j}. {label}\n"

            # 中栏（分组）
            center = stage.get("center_column", {})
            groups = center.get("groups", [])
            if groups:
                structure_text += f"\nCenter Column ({len(groups)} groups):\n"
                for g_idx, group in enumerate(groups, 1):
                    items = group.get("items", [])
                    structure_text += f"  Group {g_idx} - {group.get('title', '')} ({len(items)} items):\n"
                    for j, item in enumerate(items, 1):
                        label = item.get("label", item) if isinstance(item, dict) else item
                        structure_text += f"    {g_idx}.{j} {label}\n"

                    # 组内连接
                    internal_flow = group.get("internal_flow", [])
                    if internal_flow:
                        structure_text += f"    Internal connections:\n"
                        for conn in internal_flow:
                            structure_text += f"      Item {conn['from']} → Item {conn['to']}\n"

            # 右栏
            right_items = stage.get("right_column", {}).get("items", [])
            if right_items:
                structure_text += f"\nRight Column ({len(right_items)} items):\n"
                for j, item in enumerate(right_items, 1):
                    label = item.get("label", item) if isinstance(item, dict) else item
                    structure_text += f"  {j}. {label}\n"

        # 阶段间连接
        if connections:
            structure_text += f"\n{'='*60}\n"
            structure_text += f"STAGE CONNECTIONS:\n"
            structure_text += f"{'='*60}\n"
            for conn in connections:
                from_stage = conn.get("from", conn.get("source"))
                to_stage = conn.get("to", conn.get("target"))
                label = conn.get("label", "")
                structure_text += f"{from_stage} → {to_stage}"
                if label:
                    structure_text += f" ({label})"
                structure_text += "\n"

        return structure_text

    def _get_visual_requirements(self) -> str:
        """获取视觉要求"""
        return """
VISUAL REQUIREMENTS:
- Use dashed borders for group boxes
- Use solid borders for individual items
- Use rounded corners (border-radius: 8px)
- Add subtle shadows to make boxes stand out
- Use clear, legible fonts (14-16px)
- Ensure all text is readable
- Use arrows with clear arrowheads
- Add labels on arrows when specified
- Maintain consistent spacing and alignment
- Use the specified colors for each stage

OUTPUT FORMAT:
- High resolution (1200px width minimum)
- Clean, professional appearance
- Suitable for academic publication
"""


def test_prompt_builder():
    """测试示例"""
    # 示例Roadmap JSON
    roadmap = {
        "title": "研究技术路线图",
        "roadmap_type": "academic_research",
        "stages": [
            {
                "id": "S1",
                "title": "研究理论构成",
                "color": "#e3f2fd",
                "left_column": {
                    "title": "阶段",
                    "items": ["研究背景", "问题剖析", "研究基础"]
                },
                "center_column": {
                    "title": "研究内容",
                    "groups": [
                        {
                            "id": "G1",
                            "title": "理论框架",
                            "items": ["文献综述", "理论模型", "假设提出"],
                            "internal_flow": [
                                {"from": 0, "to": 1},
                                {"from": 1, "to": 2}
                            ]
                        }
                    ]
                },
                "right_column": {
                    "title": "方法",
                    "items": ["文献研究法", "理论分析法"]
                }
            },
            {
                "id": "S2",
                "title": "研究设计",
                "color": "#f3e5f5",
                "left_column": {
                    "title": "阶段",
                    "items": ["研究设想", "研究思路"]
                },
                "center_column": {
                    "title": "研究内容",
                    "groups": [
                        {
                            "id": "G2",
                            "title": "实验设计",
                            "items": ["实验方案", "变量控制", "数据采集"],
                            "internal_flow": [
                                {"from": 0, "to": 1},
                                {"from": 1, "to": 2}
                            ]
                        }
                    ]
                },
                "right_column": {
                    "title": "方法",
                    "items": ["实验法", "调查法"]
                }
            }
        ],
        "stage_connections": [
            {"from": "S1", "to": "S2"}
        ]
    }

    builder = PromptBuilder(style="academic")
    prompt = builder.build_prompt(roadmap)

    print("Generated Prompt:")
    print("="*80)
    print(prompt)
    print("="*80)
    print(f"\nPrompt length: {len(prompt)} characters")


if __name__ == "__main__":
    test_prompt_builder()
