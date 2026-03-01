"""
StyleProcessor for RoadmapGenerator v2.0.

Provides:
- user style parsing -> keyword extraction -> 9-dim mapping -> prompt block
- predefined styles (academic/business/hand_drawn)
"""

from __future__ import annotations

from typing import Dict, Any, List, Optional

from .style_dimensions import StyleDimensions


class StyleProcessor:
    """Process style descriptions into a structured style prompt block."""

    PREDEFINED_STYLES: Dict[str, Dict[str, Any]] = {
        "engineering_report": {
            "name": "工程技术汇报风格",
            "dimensions": {
                "visual_medium": "flat",
                "shadow": "none",
                "color_scheme": "tech_blue",
                "saturation": "low",
                "font_type": "sans_serif",
                "typography_density": "normal",
                "shape_style": "rounded",
                "container_type": "card",
                "line_weight": "thin",
                "line_style": "solid",
                "connection_type": "arrow",
                "icon_style": "linear",
                "structure_type": "pipeline",
                "info_density": "moderate",
                "whitespace": "balanced",
                "alignment": "strict_grid",
                "scene_tag": "engineering_arch",
            },
            "prompt_template": """# Engineering Report Style (Reference)

1. Visual Medium & Texture
   - Flat vector style
   - Minimal shadows, clean edges

2. Color System
   - Light background + thin colored borders
   - Low saturation with restrained accents (blue/green/orange/red zones)

3. Typography & Layout
   - Sans-serif font
   - Bold titles, clear hierarchy

4. Shape Language
   - Consistent rounded-rectangle cards
   - Clear section blocks

5. Lines & Connections
   - Thin strokes
   - Straight arrows with clear direction

6. Icons & Illustration
   - Linear icons
   - Consistent line weight, light decoration

7. Information Structure & Narrative
   - Logical and well organized
   - Clear structure and hierarchy
   - Concise yet insightful

8. Whitespace & Grid
   - Strict grid alignment
   - Balanced whitespace

9. Tone & Scene Tag
   - Engineering architecture infographic
   - Enterprise technical report style
""",
        },
        "academic": {
            "name": "学术风格",
            "dimensions": {
                "visual_medium": "flat",
                "shadow": "soft",
                "color_scheme": "monochrome",
                "saturation": "low",
                "font_type": "serif",
                "typography_density": "normal",
                "shape_style": "sharp",
                "container_type": "frame",
                "line_weight": "medium",
                "line_style": "solid",
                "connection_type": "arrow",
                "icon_style": "linear",
                "structure_type": "pipeline",
                "info_density": "moderate",
                "whitespace": "balanced",
                "alignment": "strict_grid",
                "scene_tag": "academic_paper",
            },
            "prompt_template": """# Academic Paper Figure Style

1. Visual Medium & Texture
   - Flat design
   - Soft or no shadows
   - Suitable for black-and-white printing

2. Color System
   - Primary: black/white/gray
   - Accents: deep blue, deep red (for emphasis only)
   - Low saturation for print clarity

3. Typography & Layout
   - Serif font (formal academic tone)
   - Clear 3-level sizing hierarchy
   - Comfortable line spacing, high readability

4. Shape Language
   - Right angles or slight rounding (professional)
   - Large section frames
   - Consistent border style

5. Lines & Connections
   - Medium-weight solid lines
   - Arrow connections with clear direction
   - High contrast

6. Icon Style
   - Simple linear icons
   - Minimal or no decoration

7. Information Structure
   - Process or architecture layout
   - Clear hierarchy
   - Moderate information density

8. Whitespace & Grid
   - Strict alignment
   - Balanced whitespace
   - Standard margins

9. Tone
   - Academic paper figure
   - Professional, rigorous, clear
""",
        },
        "business": {
            "name": "商务风格",
            "dimensions": {
                "visual_medium": "flat",
                "shadow": "soft",
                "color_scheme": "tech_blue",
                "saturation": "high",
                "font_type": "sans_serif",
                "typography_density": "tight",
                "shape_style": "rounded",
                "container_type": "card",
                "line_weight": "medium",
                "line_style": "solid",
                "connection_type": "curved",
                "icon_style": "filled",
                "structure_type": "architecture",
                "info_density": "dense",
                "whitespace": "compact",
                "alignment": "strict_grid",
                "scene_tag": "corporate_tech",
            },
            "prompt_template": """# Business Presentation Style

1. Visual Medium & Texture
   - Flat with subtle shadows
   - Modern, professional
   - Suitable for slides

2. Color System
   - Primary: corporate blue
   - Secondary: gray, white
   - High-saturation accents

3. Typography & Layout
   - Sans-serif font (modern feel)
   - Bold titles
   - Compact yet clear hierarchy

4. Shape Language
   - Rounded-rectangle cards
   - Consistent corner radius (8px)
   - Modular design

5. Lines & Connections
   - Medium line weight
   - Curved connections (soft)
   - Clear arrows

6. Icon Style
   - Filled icons
   - Rich colors
   - Modern design

7. Information Structure
   - Architecture layout
   - Clear modules
   - High information density

8. Whitespace & Grid
   - Compact but not crowded
   - Strict grid
   - Consistent card spacing

9. Tone
   - Enterprise tech reporting
   - Professional, efficient, modern
""",
        },
        "hand_drawn": {
            "name": "手绘风格",
            "dimensions": {
                "visual_medium": "textured",
                "shadow": "none",
                "color_scheme": "warm_orange",
                "saturation": "high",
                "font_type": "handwritten",
                "typography_density": "loose",
                "shape_style": "rounded",
                "container_type": "circle",
                "line_weight": "medium",
                "line_style": "solid",
                "connection_type": "curved",
                "icon_style": "hand_drawn",
                "structure_type": "pipeline",
                "info_density": "minimal",
                "whitespace": "generous",
                "alignment": "free",
                "scene_tag": "creative_infographic",
            },
            "prompt_template": """# Hand-Drawn Creative Style

1. Visual Medium & Texture
   - Hand-drawn doodle feel
   - Rich texture
   - Irregular, organic

2. Color System
   - Warm palette (orange/yellow/pink)
   - High saturation
   - Lively and warm

3. Typography & Layout
   - Handwritten font
   - Relaxed and creative
   - Clear size contrast

4. Shape Language
   - Rounded or irregular shapes
   - Circular nodes
   - Free and organic

5. Lines & Connections
   - Hand-drawn lines (slightly wavy)
   - Curved connections
   - Relaxed, natural

6. Icon Style
   - Hand-drawn doodle icons
   - Cute and creative

7. Information Structure
   - Process layout
   - Minimal
   - Easy to grasp

8. Whitespace & Grid
   - Generous whitespace
   - Free arrangement
   - Breathable layout

9. Tone
   - Creative infographic
   - Light, friendly, fun
""",
        },
    }

    KEYWORD_BANK = {
        # visual medium / texture
        "扁平": ("visual_medium", "flat"),
        "拟物": ("visual_medium", "skeuomorphic"),
        "玻璃": ("visual_medium", "glassmorphism"),
        "新拟态": ("visual_medium", "neumorphism"),
        "矢量": ("visual_medium", "vectorial"),
        "纹理": ("visual_medium", "textured"),
        "无阴影": ("shadow", "none"),
        "轻投影": ("shadow", "soft"),
        "强投影": ("shadow", "hard"),
        "内阴影": ("shadow", "inner"),

        # color
        "科技蓝": ("color_scheme", "tech_blue"),
        "医疗绿": ("color_scheme", "medical_green"),
        "暖橙": ("color_scheme", "warm_orange"),
        "莫兰迪": ("color_scheme", "morandi"),
        "霓虹": ("color_scheme", "neon"),
        "黑白": ("color_scheme", "monochrome"),
        "高饱和": ("saturation", "high"),
        "低饱和": ("saturation", "low"),
        "灰度": ("saturation", "grayscale"),
        "粉彩": ("saturation", "pastel"),

        # typography
        "无衬线": ("font_type", "sans_serif"),
        "衬线": ("font_type", "serif"),
        "等宽": ("font_type", "monospace"),
        "手写": ("font_type", "handwritten"),
        "紧凑": ("typography_density", "tight"),
        "疏松": ("typography_density", "loose"),
        "适中": ("typography_density", "normal"),

        # shape
        "圆角": ("shape_style", "rounded"),
        "直角": ("shape_style", "sharp"),
        "卡片": ("container_type", "card"),
        "胶囊": ("container_type", "pill"),
        "标签": ("container_type", "tag"),
        "圆形": ("container_type", "circle"),
        "大框": ("container_type", "frame"),

        # lines
        "细线": ("line_weight", "thin"),
        "粗线": ("line_weight", "thick"),
        "实线": ("line_style", "solid"),
        "虚线": ("line_style", "dashed"),
        "点划线": ("line_style", "dotted"),
        "直线": ("connection_type", "straight"),
        "折线": ("connection_type", "polyline"),
        "曲线": ("connection_type", "curved"),
        "箭头": ("connection_type", "arrow"),

        # icon
        "线性图标": ("icon_style", "linear"),
        "面型图标": ("icon_style", "filled"),
        "3D": ("icon_style", "3d"),
        "手绘图标": ("icon_style", "hand_drawn"),

        # structure
        "流程": ("structure_type", "pipeline"),
        "架构": ("structure_type", "architecture"),
        "对比": ("structure_type", "comparison"),
        "矩阵": ("structure_type", "matrix"),
        "分层": ("structure_type", "layered"),
        "极简": ("info_density", "minimal"),
        "密集": ("info_density", "dense"),

        # whitespace & grid
        "留白": ("whitespace", "generous"),
        "紧凑布局": ("whitespace", "compact"),
        "网格": ("alignment", "strict_grid"),
        "自由排布": ("alignment", "free"),

        # scene tag
        "企业": ("scene_tag", "corporate_tech"),
        "工程": ("scene_tag", "engineering_arch"),
        "扁平化流程图": ("scene_tag", "flat_vector"),
        "模块化": ("scene_tag", "modular_system"),
        "学术": ("scene_tag", "academic_paper"),
        "路演": ("scene_tag", "startup_pitch"),
        "创意": ("scene_tag", "creative_infographic"),
    }

    @staticmethod
    def process_style(
        user_description: Optional[str] = None,
        default_style: str = "engineering_report"
    ) -> str:
        """
        Main entry: return a style description block.
        """
        if user_description and user_description.strip():
            return StyleProcessor.process_user_style(user_description, default_style)
        return StyleProcessor.get_predefined_style(default_style)

    @staticmethod
    def format_style_from_dimensions(
        dimensions: Dict[str, Any],
        source_name: str,
        summary: str = "",
    ) -> str:
        """Format style description block from dimension values."""

        def pick(table: Dict[str, str], key: str) -> str:
            return table.get(key, key)

        dims = dict(dimensions)

        lines = []
        lines.append(f"# 风格参考图（{source_name}）")
        if summary:
            lines.append(f"摘要: {summary}\n")

        lines.append("# 风格维度解析")

        vm = pick(StyleDimensions.VISUAL_MEDIUM, dims.get("visual_medium", "flat"))
        sh = pick(StyleDimensions.SHADOW_STYLE, dims.get("shadow", "soft"))
        lines.append("1. 视觉媒介与质感")
        lines.append(f"   - {vm}")
        lines.append(f"   - 阴影：{sh}")

        cs = pick(StyleDimensions.COLOR_SCHEME, dims.get("color_scheme", "tech_blue"))
        sa = pick(StyleDimensions.SATURATION, dims.get("saturation", "low"))
        lines.append("2. 配色体系")
        lines.append(f"   - 色相：{cs}")
        lines.append(f"   - 饱和度：{sa}")

        ft = pick(StyleDimensions.FONT_TYPE, dims.get("font_type", "sans_serif"))
        td = pick(StyleDimensions.TYPOGRAPHY_DENSITY, dims.get("typography_density", "normal"))
        lines.append("3. 字体与排版")
        lines.append(f"   - 字体：{ft}")
        lines.append(f"   - 排版密度：{td}")

        ss = pick(StyleDimensions.SHAPE_STYLE, dims.get("shape_style", "rounded"))
        ct = pick(StyleDimensions.CONTAINER_TYPE, dims.get("container_type", "card"))
        lines.append("4. 形状语言")
        lines.append(f"   - 形状：{ss}")
        lines.append(f"   - 容器：{ct}")

        lw = pick(StyleDimensions.LINE_WEIGHT, dims.get("line_weight", "medium"))
        ls = pick(StyleDimensions.LINE_STYLE, dims.get("line_style", "solid"))
        cn = pick(StyleDimensions.CONNECTION_TYPE, dims.get("connection_type", "arrow"))
        lines.append("5. 线条、边框与连接")
        lines.append(f"   - 线条粗细：{lw}")
        lines.append(f"   - 边框风格：{ls}")
        lines.append(f"   - 连接方式：{cn}")

        ic = pick(StyleDimensions.ICON_STYLE, dims.get("icon_style", "linear"))
        lines.append("6. 图标与插画风格")
        lines.append(f"   - {ic}")

        st = pick(StyleDimensions.STRUCTURE_TYPE, dims.get("structure_type", "pipeline"))
        idn = pick(StyleDimensions.INFO_DENSITY, dims.get("info_density", "moderate"))
        lines.append("7. 信息结构与叙事")
        lines.append(f"   - 结构类型：{st}")
        lines.append(f"   - 信息密度：{idn}")

        ws = pick(StyleDimensions.WHITESPACE, dims.get("whitespace", "balanced"))
        al = pick(StyleDimensions.ALIGNMENT, dims.get("alignment", "strict_grid"))
        lines.append("8. 留白与网格")
        lines.append(f"   - 留白：{ws}")
        lines.append(f"   - 对齐：{al}")

        sc = pick(StyleDimensions.SCENE_TAG, dims.get("scene_tag", "engineering_arch"))
        lines.append("9. 语气与场景标签")
        lines.append(f"   - {sc}")

        return "\n".join(lines).strip()

    @staticmethod
    def merge_style_blocks(preset_block: str, image_block: str) -> str:
        """Merge two style blocks with equal weight (preset -> image)."""
        return f"{preset_block.strip()}\n\n{image_block.strip()}".strip()

    @staticmethod
    def process_user_style(
        user_description: str,
        default_style: str = "engineering_report"
    ) -> str:
        """Parse user style and produce a description block."""
        keywords = StyleProcessor._extract_keywords(user_description)
        dimensions = StyleProcessor._map_to_dimensions(keywords)

        # Fill missing dimensions from default style preset
        preset = StyleProcessor.PREDEFINED_STYLES.get(
            default_style,
            StyleProcessor.PREDEFINED_STYLES["academic"],
        )
        for key, value in preset["dimensions"].items():
            dimensions.setdefault(key, value)

        return StyleProcessor._format_style_prompt(user_description, dimensions, preset["name"])

    @staticmethod
    def get_predefined_style(style_name: str) -> str:
        """Return predefined style prompt block."""
        if style_name not in StyleProcessor.PREDEFINED_STYLES:
            style_name = "academic"
        return StyleProcessor.PREDEFINED_STYLES[style_name]["prompt_template"]

    @staticmethod
    def _extract_keywords(text: str) -> List[str]:
        """Extract keywords from user text."""
        extracted = []
        for keyword in StyleProcessor.KEYWORD_BANK.keys():
            if keyword in text:
                extracted.append(keyword)
        return extracted

    @staticmethod
    def _map_to_dimensions(keywords: List[str]) -> Dict[str, Any]:
        """Map keywords to dimension values."""
        dimensions: Dict[str, Any] = {}
        for keyword in keywords:
            if keyword in StyleProcessor.KEYWORD_BANK:
                dim_key, dim_value = StyleProcessor.KEYWORD_BANK[keyword]
                dimensions[dim_key] = dim_value
        return dimensions

    @staticmethod
    def _format_style_prompt(
        user_desc: str,
        dimensions: Dict[str, Any],
        style_name: str,
    ) -> str:
        """Format full style description block."""

        def pick(table: Dict[str, str], key: str) -> str:
            return table.get(key, key)

        lines = []
        lines.append(f"# 用户自定义风格（基于：{style_name}）")
        lines.append(f"原始描述: {user_desc}\n")

        lines.append("# 风格维度解析")

        # 1) visual medium
        vm = pick(StyleDimensions.VISUAL_MEDIUM, dimensions.get("visual_medium", "flat"))
        sh = pick(StyleDimensions.SHADOW_STYLE, dimensions.get("shadow", "soft"))
        lines.append("1. 视觉媒介与质感")
        lines.append(f"   - {vm}")
        lines.append(f"   - 阴影：{sh}")

        # 2) color
        cs = pick(StyleDimensions.COLOR_SCHEME, dimensions.get("color_scheme", "tech_blue"))
        sa = pick(StyleDimensions.SATURATION, dimensions.get("saturation", "low"))
        lines.append("2. 配色体系")
        lines.append(f"   - 色相：{cs}")
        lines.append(f"   - 饱和度：{sa}")

        # 3) typography
        ft = pick(StyleDimensions.FONT_TYPE, dimensions.get("font_type", "sans_serif"))
        td = pick(StyleDimensions.TYPOGRAPHY_DENSITY, dimensions.get("typography_density", "normal"))
        lines.append("3. 字体与排版")
        lines.append(f"   - 字体：{ft}")
        lines.append(f"   - 排版密度：{td}")

        # 4) shape language
        ss = pick(StyleDimensions.SHAPE_STYLE, dimensions.get("shape_style", "rounded"))
        ct = pick(StyleDimensions.CONTAINER_TYPE, dimensions.get("container_type", "card"))
        lines.append("4. 形状语言")
        lines.append(f"   - 形状：{ss}")
        lines.append(f"   - 容器：{ct}")

        # 5) lines / connections
        lw = pick(StyleDimensions.LINE_WEIGHT, dimensions.get("line_weight", "medium"))
        ls = pick(StyleDimensions.LINE_STYLE, dimensions.get("line_style", "solid"))
        cn = pick(StyleDimensions.CONNECTION_TYPE, dimensions.get("connection_type", "arrow"))
        lines.append("5. 线条、边框与连接")
        lines.append(f"   - 线条粗细：{lw}")
        lines.append(f"   - 边框风格：{ls}")
        lines.append(f"   - 连接方式：{cn}")

        # 6) icon
        ic = pick(StyleDimensions.ICON_STYLE, dimensions.get("icon_style", "linear"))
        lines.append("6. 图标与插画风格")
        lines.append(f"   - 图标风格：{ic}")

        # 7) info structure
        st = pick(StyleDimensions.STRUCTURE_TYPE, dimensions.get("structure_type", "pipeline"))
        idn = pick(StyleDimensions.INFO_DENSITY, dimensions.get("info_density", "moderate"))
        lines.append("7. 信息结构与叙事")
        lines.append(f"   - 结构类型：{st}")
        lines.append(f"   - 信息密度：{idn}")

        # 8) whitespace & grid
        ws = pick(StyleDimensions.WHITESPACE, dimensions.get("whitespace", "balanced"))
        al = pick(StyleDimensions.ALIGNMENT, dimensions.get("alignment", "strict_grid"))
        lines.append("8. 留白与网格")
        lines.append(f"   - 留白：{ws}")
        lines.append(f"   - 对齐：{al}")

        # 9) tone / tag
        tag = pick(StyleDimensions.SCENE_TAG, dimensions.get("scene_tag", "corporate_tech"))
        lines.append("9. 语气与场景标签")
        lines.append(f"   - 标签：{tag}")

        lines.append("\n# 综合设计指导")
        lines.append("请严格按照上述风格维度要求进行设计，保持视觉一致性和专业性。")

        return "\n".join(lines)
