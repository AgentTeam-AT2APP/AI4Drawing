"""
JSON to Image Prompt Generator for nanobanana
将结构化JSON转换为约束性的文生图Prompt
"""

from typing import Dict, List, Any
import json
import re
from extractors.schemas import FlexibleRoadmap, ResearchLogic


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


class FlexiblePromptBuilder:
    """
    Flexible prompt builder (v2.0) that adapts to structure_type
    and merges style description.
    """

    def build_prompt(
        self,
        roadmap: FlexibleRoadmap,
        style_description: str
    ) -> str:
        # Layer 1: style
        layer1 = style_description

        # Layer 2: layout constraints
        layer2 = self._build_layout_constraints(roadmap)

        # Layer 3: structure constraints
        layer3 = self._build_structure_constraints(roadmap)

        # Layer 4: visual requirements
        layer4 = self._build_visual_requirements()

        return f"""
{layer1}

{'='*60}

{layer2}

{'='*60}

{layer3}

{'='*60}

{layer4}
""".strip()

    def _build_layout_constraints(self, roadmap: FlexibleRoadmap) -> str:
        layout_prompts = {
            "linear_flow": """
# 布局类型：线性流程图
- 从左到右或从上到下线性流程
- 每个步骤用圆角矩形表示
- 箭头连接各步骤
""",
            "layered": """
# 布局类型：分层架构图
- 从上到下分层结构
- 每层用大矩形框表示
- 层间清晰分隔
""",
            "three_column": """
# 布局类型：三栏垂直布局
- 每个阶段包含3列：左栏 | 中栏 | 右栏
- 阶段垂直堆叠
- 中栏可有虚线分组框
""",
        }
        return layout_prompts.get(
            roadmap.structure_type,
            f"# 布局类型：{roadmap.structure_type}\n根据数据结构灵活布局"
        )

    def _build_structure_constraints(self, roadmap: FlexibleRoadmap) -> str:
        # If the declared structure_type doesn't match the actual `data` shape,
        # fall back to a generic, ID-based constraints block.
        if roadmap.structure_type == "linear_flow":
            steps = roadmap.data.get("steps", [])
            if isinstance(steps, list) and steps:
                return self._generate_linear_constraints(roadmap)
            return self._generate_generic_constraints(roadmap)
        if roadmap.structure_type == "layered":
            layers = roadmap.data.get("layers", [])
            if isinstance(layers, list) and layers:
                return self._generate_layered_constraints(roadmap)
            return self._generate_generic_constraints(roadmap)
        if roadmap.structure_type == "three_column":
            stages = roadmap.data.get("stages", [])
            if isinstance(stages, list) and stages:
                return self._generate_three_column_constraints(roadmap)
            return self._generate_generic_constraints(roadmap)
        return self._generate_generic_constraints(roadmap)

    def _generate_linear_constraints(self, roadmap: FlexibleRoadmap) -> str:
        steps = roadmap.data.get("steps", [])
        lines = [
            "CRITICAL STRUCTURE REQUIREMENTS",
            f"Total Steps: {len(steps)}",
            f"EXACTLY {len(steps)} steps!\n"
        ]
        for i, step in enumerate(steps, 1):
            lines.append(f"Step {i}: {step.get('name', step.get('id'))}")
        return "\n".join(lines)

    def _generate_layered_constraints(self, roadmap: FlexibleRoadmap) -> str:
        layers = roadmap.data.get("layers", [])
        lines = [
            "CRITICAL STRUCTURE REQUIREMENTS",
            f"Total Layers: {len(layers)}",
            f"EXACTLY {len(layers)} layers!\n"
        ]
        for i, layer in enumerate(layers, 1):
            lines.append(f"Layer {i}: {layer.get('name', layer.get('id'))}")
        return "\n".join(lines)

    def _generate_three_column_constraints(self, roadmap: FlexibleRoadmap) -> str:
        stages = roadmap.data.get("stages", [])
        lines = [
            "CRITICAL STRUCTURE REQUIREMENTS",
            f"Total Stages: {len(stages)}",
            f"EXACTLY {len(stages)} stages!\n"
        ]
        for i, stage in enumerate(stages, 1):
            lines.append(f"\nStage {i}: {stage.get('name', stage.get('id'))}")
            lines.append(f"  Left: {len(stage.get('left', []))} items")
            lines.append(f"  Center: {len(stage.get('center', []))} items")
            lines.append(f"  Right: {len(stage.get('right', []))} items")
        return "\n".join(lines)

    def _generate_generic_constraints(self, roadmap: FlexibleRoadmap) -> str:
        nodes: List[Dict[str, Any]] = []
        maybe_nodes = getattr(roadmap, "nodes", None)
        if isinstance(maybe_nodes, list):
            nodes = list(maybe_nodes)
        if not nodes and isinstance(roadmap.data, dict) and roadmap.data:
            nodes = self._extract_nodes_from_data(roadmap.data)

        lines: List[str] = []
        lines.append("CRITICAL STRUCTURE REQUIREMENTS (MUST FOLLOW EXACTLY):")
        lines.append("=" * 60)
        lines.append("STRUCTURE SUMMARY")
        lines.append("=" * 60)
        lines.append(f"Structure Type: {roadmap.structure_type}")
        lines.append(f"Total Nodes: {len(nodes)}")
        lines.append(f"Total Connections: {len(roadmap.connections)}\n")

        if nodes:
            lines.append("DETAILED NODES:")
            for i, node in enumerate(nodes, 1):
                node_id = node.get("id", "")
                label = node.get("label") or node.get("text") or node.get("name") or node.get("type") or ""
                path = node.get("path", "")
                if path:
                    lines.append(f"  {i}. {node_id} - {label} (path: {path})")
                else:
                    lines.append(f"  {i}. {node_id} - {label}")
            lines.append("")

        lines.append("CONNECTIONS:")
        if roadmap.connections:
            for i, conn in enumerate(roadmap.connections, 1):
                a = conn.from_node
                b = conn.to_node
                rel = conn.relation_type
                lbl = f" ({conn.label})" if conn.label else ""
                lines.append(f"  {i}. {a} → {b} [{rel}]{lbl}")
        else:
            lines.append("  (none)")

        lines.append("\nREMINDER:")
        lines.append("- Do NOT add extra nodes")
        lines.append("- Do NOT remove nodes")
        lines.append("- Keep all node ids exactly as listed")

        return "\n".join(lines).strip()

    def _extract_nodes_from_data(self, data: Any) -> List[Dict[str, Any]]:
        """Extract node-like dicts (with `id`) from arbitrary nested `data`."""
        nodes: List[Dict[str, Any]] = []
        seen: set[str] = set()

        def walk(obj: Any, path: str) -> None:
            if isinstance(obj, dict):
                node_id = obj.get("id")
                if isinstance(node_id, str) and node_id and node_id not in seen:
                    seen.add(node_id)
                    nodes.append(
                        {
                            "id": node_id,
                            "label": obj.get("label") or obj.get("text") or obj.get("name") or obj.get("type") or "",
                            "path": path,
                        }
                    )
                for k, v in obj.items():
                    child_path = f"{path}.{k}" if path else str(k)
                    walk(v, child_path)
            elif isinstance(obj, list):
                for idx, item in enumerate(obj):
                    child_path = f"{path}.{idx}" if path else str(idx)
                    walk(item, child_path)

        walk(data, "")
        return nodes

    def _build_visual_requirements(self) -> str:
        return """
VISUAL REQUIREMENTS:
- Clear visual hierarchy
- Consistent spacing and alignment
- Readable text
- Clear connections/arrows
""".strip()


class TextOnlyPromptBuilder:
    """Prompt builder for text-only structured outlines (no JSON constraints)."""

    def build_prompt(self, structured_text: str, style_description: str) -> str:
        return f"""
{style_description}

{'='*60}
STRUCTURED OUTLINE (AUTHORITATIVE):
{'='*60}
{structured_text}

{'='*60}
VISUAL REQUIREMENTS:
{'='*60}
1. Use clear typography and legible text.
2. Maintain consistent spacing and alignment.
3. Use arrows or lines to show relationships if listed.
4. Preserve the hierarchy in the outline.
5. Do not add new content beyond the outline.
6. If content is dense, reduce font size slightly but keep readability. Avoid overflow.

Title: (use outline title)
""".strip()

class ResearchPromptBuilder:
    """
    v3 prompt builder for research-mode extraction (ResearchLogic → image prompt).

    Generates a 4-layer prompt:
      Layer 1: style description (from StyleProcessor)
      Layer 2: layout guidance (driven by logic_type)
      Layer 3: node + edge constraints (from components + relations)
      Layer 4: visual requirements specific to scientific diagrams
    """

    # Layout guidance per logic_type
    _LAYOUT_GUIDANCE: Dict[str, str] = {
        "system_architecture": (
            "Layout: Central-bus architecture diagram\n"
            "- Place the central message bus / coordinator in the CENTER\n"
            "- Distribute functional modules around it (top-left, top-right, bottom-left, bottom-right)\n"
            "- Each module box shows: name (bold) + type tag + key mechanism (smaller text)\n"
            "- Use bidirectional arrows where feedback loops exist\n"
            "- Dashed arrows for verification/formal-proof edges"
        ),
        "method_verification": (
            "Layout: Left-to-right method pipeline\n"
            "- Arrange components as a horizontal pipeline from Problem → Method → Evaluation\n"
            "- Verification components branch downward from their target\n"
            "- Feedback arrows curve back above the pipeline\n"
            "- Each node: name + mechanism on two lines"
        ),
        "protocol_upgrade": (
            "Layout: State-machine with verification side-path\n"
            "- Main protocol states as a vertical or horizontal sequence\n"
            "- Formal verification tool shown as a separate panel on the right\n"
            "- Verification arrow from tool to protocol with dashed style\n"
            "- Control/feedback edges clearly labeled"
        ),
        "experimental_pipeline": (
            "Layout: Top-to-bottom experimental pipeline\n"
            "- Data sources at the top, evaluation metrics at the bottom\n"
            "- Algorithm/model components in the middle\n"
            "- Baseline comparisons shown as parallel branches\n"
            "- Result nodes at the bottom connecting to claims"
        ),
        "survey_taxonomy": (
            "Layout: Tree or radial taxonomy\n"
            "- Root concept in the center or at the top\n"
            "- Category branches radiating outward or downward\n"
            "- Leaf nodes labeled with representative works or subtopics\n"
            "- Use consistent color per category branch"
        ),
        "custom": (
            "Layout: Custom scientific diagram\n"
            "- Use the structure implied by the component types and relations\n"
            "- Group components of the same type visually\n"
            "- Ensure all relation labels are visible on the arrows"
        ),
    }

    # Color per component type
    _TYPE_COLORS: Dict[str, str] = {
        "module": "steel blue (#4A90D9)",
        "algorithm": "purple (#9B59B6)",
        "data": "green (#27AE60)",
        "protocol": "orange (#E67E22)",
        "tool": "gray (#7F8C8D)",
        "metric": "teal (#16A085)",
    }

    # Arrow style per relation type
    _RELATION_STYLES: Dict[str, str] = {
        "causal": "solid arrow, bold",
        "dependency": "solid arrow",
        "control": "solid arrow with label, distinct color",
        "feedback": "curved dashed arrow",
        "verification": "dashed arrow, distinct color (e.g. red or orange)",
    }

    # Short relation labels for compact diagrams
    _RELATION_LABELS: Dict[str, str] = {
        "causal": "因果",
        "dependency": "依赖",
        "control": "控制",
        "feedback": "反馈",
        "verification": "验证",
    }

    def build_prompt(
        self,
        logic: ResearchLogic,
        style_description: str,
        node_text_mode: str = "keyword",
        max_keywords: int = 4,
        max_node_chars: int = 28,
    ) -> str:
        """
        Build the full image generation prompt for research mode.

        Args:
            logic: Validated ResearchLogic object
            style_description: Style block from StyleProcessor

        Returns:
            Complete prompt string for NanobananaGenerator
        """
        layer1 = style_description
        layer2 = self._build_layout_guidance(logic, node_text_mode)
        layer3 = self._build_node_edge_constraints(
            logic=logic,
            node_text_mode=node_text_mode,
            max_keywords=max_keywords,
            max_node_chars=max_node_chars,
        )
        layer4 = self._build_visual_requirements(node_text_mode)

        sep = "\n" + "=" * 60 + "\n"
        return f"{layer1}{sep}{layer2}{sep}{layer3}{sep}{layer4}".strip()

    def _build_layout_guidance(self, logic: ResearchLogic, node_text_mode: str) -> str:
        base = self._LAYOUT_GUIDANCE.get(
            logic.meta.logic_type.value,
            self._LAYOUT_GUIDANCE["custom"],
        )
        if node_text_mode == "keyword":
            text_mode_note = (
                "CRITICAL NODE RENDERING RULE:\n"
                "Each component is a CONTAINER BOX with a title bar at top.\n"
                "Inside each container, draw 2-4 SMALL SUB-BOXES (keyword chips).\n"
                "Sub-boxes contain short keywords (2-6 chars each), NOT sentences.\n"
                "If sub-boxes have a logical order, connect them with INTERNAL ARROWS inside the container.\n"
                "If sub-boxes are parallel concepts, place them side-by-side without arrows.\n"
                "Below the sub-boxes, show a one-line summary text (mechanism description).\n"
                "NO paragraph text anywhere. Every piece of information uses a sub-box or short label."
            )
        else:
            text_mode_note = "Node text mode: full text (legacy)."
        return (
            f"DIAGRAM TITLE: {logic.meta.title}\n"
            f"LOGIC TYPE: {logic.meta.logic_type.value}\n\n"
            f"LAYOUT GUIDANCE:\n{base}\n\n"
            f"{text_mode_note}"
        )

    def _build_node_edge_constraints(
        self,
        logic: ResearchLogic,
        node_text_mode: str,
        max_keywords: int,
        max_node_chars: int,
    ) -> str:
        lines: List[str] = [
            "CRITICAL STRUCTURE REQUIREMENTS (MUST FOLLOW EXACTLY):",
            f"Total Components (nodes): {len(logic.components)}",
            f"Total Relations (edges): {len(logic.relations)}",
            "",
        ]

        # Nodes
        lines.append("COMPONENT NODES (each is a CONTAINER with internal sub-boxes):")
        for comp in logic.components:
            color = self._TYPE_COLORS.get(comp.type.value, "default")

            if node_text_mode == "keyword":
                name_short = self._truncate_phrase(comp.name, max_node_chars)
                summary = self._truncate_phrase(
                    comp.mechanism or comp.name, 20
                )

                lines.append(f"  CONTAINER [{comp.id}]: {name_short}  ({comp.type.value}, {color})")

                lines.append("    SUB-BOXES inside this container:")
                if comp.sub_steps:
                    sb_parts: List[str] = []
                    for i, ss in enumerate(comp.sub_steps):
                        sb_parts.append(f"[{ss.label}]")
                        if i < len(comp.sub_steps) - 1:
                            connector = self._sub_step_connector(
                                ss.relation_to_next.value if ss.relation_to_next else "parallel"
                            )
                            sb_parts.append(connector)
                    lines.append("      " + " ".join(sb_parts))
                else:
                    keywords = self._to_keywords(comp, max_keywords=max_keywords, max_chars=max(max_node_chars // 4, 8))
                    lines.append("      " + " ".join(f"[{kw}]" for kw in keywords))
                lines.append(f"    SUMMARY: {summary}")
            else:
                mech = self._truncate_phrase(comp.mechanism or "(see diagram)", max_node_chars * 2)
                inputs_str = self._truncate_phrase(", ".join(comp.inputs) if comp.inputs else "—", max_node_chars)
                outputs_str = self._truncate_phrase(", ".join(comp.outputs) if comp.outputs else "—", max_node_chars)
                lines.append(f"  [{comp.id}]")
                lines.append(f"       type={comp.type.value}  color={color}")
                lines.append(f"       name: {self._truncate_phrase(comp.name, max_node_chars)}")
                lines.append(f"       mechanism: {mech}")
                lines.append(f"       in: {inputs_str} | out: {outputs_str}")

        lines.append("")

        # Edges
        lines.append("EDGES (directed, labeled):")
        if logic.relations:
            for rel in logic.relations:
                src = next(
                    (c.name for c in logic.components if c.id == rel.source_id),
                    rel.source_id,
                )
                tgt = next(
                    (c.name for c in logic.components if c.id == rel.target_id),
                    rel.target_id,
                )
                style = self._RELATION_STYLES.get(rel.relation_type.value, "solid arrow")
                label = self._relation_label(rel.relation_type.value, rel.label)
                lines.append(
                    f"  {self._truncate_phrase(src, max_node_chars)} --[{rel.relation_type.value}: \"{label}\"]"
                    f"--> {self._truncate_phrase(tgt, max_node_chars)}   ({style})"
                )
        else:
            lines.append("  (none)")

        lines.append("")

        # Research objective as caption
        lines.append(
            f"CAPTION / SUBTITLE:\n  {logic.problem.objective}"
        )

        return "\n".join(lines)

    def _build_visual_requirements(self, node_text_mode: str) -> str:
        color_legend = "\n".join(
            f"  - {t}: {c}" for t, c in self._TYPE_COLORS.items()
        )
        relation_legend = "\n".join(
            f"  - {r}: {s}" for r, s in self._RELATION_STYLES.items()
        )
        if node_text_mode == "keyword":
            node_text_rule = (
                "1. CONTAINER NODE RENDERING (CRITICAL):\n"
                "   a. Each component is a CONTAINER BOX with a colored title bar at the top\n"
                "   b. Title bar shows: component name (bold) + type tag (small)\n"
                "   c. Inside the container: draw 2-4 SMALL ROUNDED SUB-BOXES (keyword chips)\n"
                "   d. Each sub-box contains a SHORT keyword (2-6 characters), NOT a sentence\n"
                "   e. If sub-boxes are sequential (-->), connect them with SMALL INTERNAL ARROWS inside the container\n"
                "   f. If sub-boxes are parallel (side-by-side), place them next to each other without arrows\n"
                "   f2. If sub-boxes branch (-?>), draw a FORK from one box to two alternatives\n"
                "   f3. If sub-boxes merge (<--), draw two boxes converging into one\n"
                "   g. Below the sub-boxes: ONE short summary line (max 15 chars)\n"
                "   h. ABSOLUTELY NO paragraph text or long sentences inside any container\n"
                "   i. Think of each container as a mini-diagram with its own internal structure"
            )
        else:
            node_text_rule = "1. Each node box shows concise 2-3 lines of text."
        return (
            "VISUAL REQUIREMENTS:\n"
            f"{node_text_rule}\n"
            "2. EXTERNAL ARROWS between containers MUST carry semantic labels\n"
            "3. Verification edges: dashed arrow style\n"
            "4. Feedback edges: curved arrow style\n"
            "5. Control edges: solid, with label clearly visible\n"
            "6. Component type color coding (title bar color):\n"
            f"{color_legend}\n"
            "7. Relation arrow style guide:\n"
            f"{relation_legend}\n"
            "8. Layout must clearly show causal/logic chain from left/top to right/bottom\n"
            "9. Output: clean, publication-quality, suitable for academic paper figures\n"
            "10. High resolution, white or light-gray background\n"
            "11. Sub-boxes inside containers should be visibly SMALLER than the container\n"
            "12. Internal arrows inside containers should be THINNER than external arrows"
        )

    def _relation_label(self, relation_type: str, original_label: str | None) -> str:
        base = self._RELATION_LABELS.get(relation_type, relation_type)
        if not original_label:
            return base
        short = self._to_short_label(original_label, max_chars=10)
        if short and short != base:
            return f"{base}/{short}"
        return base

    def _to_short_label(self, text: str, max_chars: int = 10) -> str:
        cleaned = self._normalize_text(text)
        if not cleaned:
            return ""
        return self._truncate_phrase(cleaned, max_chars)

    _SUB_STEP_CONNECTORS: Dict[str, str] = {
        "sequential": "-->",
        "parallel": "  ",
        "branch": "-?>",
        "merge": "<--",
    }

    def _sub_step_connector(self, relation: str) -> str:
        return self._SUB_STEP_CONNECTORS.get(relation, "  ")

    def _to_keywords(self, comp: Any, max_keywords: int = 4, max_chars: int = 8) -> List[str]:
        stop_words = {
            "通过", "进行", "实现", "用于", "以及", "并且", "相关", "模块",
            "系统", "方法", "工具", "数据", "分析", "支持", "提供", "负责",
            "的", "在", "和", "与", "等", "对", "为", "以", "了", "是",
            "with", "for", "and", "the", "from", "into", "using", "based",
            "of", "in", "on", "to", "a", "an", "by", "is", "are", "that",
        }

        pool: List[str] = []

        if comp.mechanism:
            pool.append(comp.mechanism)
        pool.extend(comp.inputs or [])
        pool.extend(comp.outputs or [])
        pool.append(comp.name)

        keywords: List[str] = []
        seen: set = set()
        for text in pool:
            for token in self._split_text_to_tokens(text):
                lower = token.lower()
                if lower in stop_words or lower in seen:
                    continue
                if len(token) <= 1:
                    continue
                seen.add(lower)
                if len(token) <= max_chars:
                    keywords.append(token)
                else:
                    short = self._abbreviate(token, max_chars)
                    if short and short.lower() not in seen:
                        seen.add(short.lower())
                        keywords.append(short)
                if len(keywords) >= max_keywords:
                    return keywords
        return keywords

    def _abbreviate(self, token: str, max_chars: int) -> str:
        """Shorten a token to fit within max_chars while staying meaningful."""
        if len(token) <= max_chars:
            return token
        if all(ord(c) < 128 for c in token):
            upper = "".join(c for c in token if c.isupper())
            if 2 <= len(upper) <= max_chars:
                return upper
        return token[:max_chars]

    def _split_text_to_tokens(self, text: str) -> List[str]:
        cleaned = self._normalize_text(text)
        if not cleaned:
            return []
        parts = re.split(r"[,，;；:：/|()\[\]{}·\s\-→]+", cleaned)
        return [p for p in parts if p]

    def _compact_io(self, items: List[str], max_chars: int) -> str:
        if not items:
            return "—"
        short = [self._truncate_phrase(self._normalize_text(x), max_chars) for x in items[:2]]
        short = [s for s in short if s]
        return "+".join(short) if short else "—"

    def _truncate_phrase(self, text: str, max_chars: int) -> str:
        text = self._normalize_text(text)
        if len(text) <= max_chars:
            return text
        return text[:max_chars]

    def _normalize_text(self, text: str) -> str:
        return re.sub(r"\s+", " ", (text or "").strip())


def test_prompt_builder():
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
