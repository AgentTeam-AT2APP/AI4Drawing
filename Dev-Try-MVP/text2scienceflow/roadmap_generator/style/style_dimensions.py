"""
9-dimensional style system for RoadmapGenerator v2.0.
"""

from __future__ import annotations


class StyleDimensions:
    """Canonical style dimensions and value options."""

    # 1) Visual medium & texture
    VISUAL_MEDIUM = {
        "flat": "扁平化设计",
        "skeuomorphic": "拟物化设计",
        "glassmorphism": "玻璃拟态",
        "neumorphism": "新拟态",
        "vectorial": "矢量感强",
        "textured": "纹理丰富",
    }

    SHADOW_STYLE = {
        "none": "无阴影",
        "soft": "轻柔投影",
        "hard": "强投影",
        "inner": "内阴影",
    }

    # 2) Color system
    COLOR_SCHEME = {
        "tech_blue": "科技蓝",
        "medical_green": "医疗绿",
        "warm_orange": "暖橙",
        "morandi": "莫兰迪",
        "neon": "霓虹",
        "monochrome": "黑白灰",
    }

    SATURATION = {
        "pastel": "清淡粉彩",
        "high": "高饱和",
        "low": "低饱和",
        "grayscale": "灰度",
    }

    # 3) Typography & layout
    FONT_TYPE = {
        "sans_serif": "无衬线",
        "serif": "衬线",
        "monospace": "等宽",
        "handwritten": "手写",
    }

    TYPOGRAPHY_DENSITY = {
        "loose": "疏松",
        "normal": "适中",
        "tight": "紧凑",
    }

    # 4) Shape language
    SHAPE_STYLE = {
        "rounded": "圆角",
        "sharp": "直角",
        "mixed": "混合",
    }

    CONTAINER_TYPE = {
        "card": "卡片",
        "pill": "胶囊",
        "tag": "标签",
        "circle": "圆形节点",
        "frame": "分区大框",
    }

    # 5) Lines / borders / connections
    LINE_WEIGHT = {
        "thin": "细线",
        "medium": "中等线宽",
        "thick": "粗线",
    }

    LINE_STYLE = {
        "solid": "实线",
        "dashed": "虚线",
        "dotted": "点划线",
    }

    CONNECTION_TYPE = {
        "straight": "直线",
        "polyline": "折线",
        "curved": "曲线",
        "arrow": "箭头",
    }

    # 6) Icon / illustration
    ICON_STYLE = {
        "linear": "线性图标",
        "filled": "面型图标",
        "3d": "3D图标",
        "hand_drawn": "手绘涂鸦",
    }

    # 7) Information structure
    STRUCTURE_TYPE = {
        "pipeline": "流程",
        "architecture": "架构",
        "comparison": "对比",
        "matrix": "矩阵",
        "layered": "分层",
    }

    INFO_DENSITY = {
        "minimal": "极简",
        "moderate": "适中",
        "dense": "密集",
    }

    # 8) Whitespace & grid
    WHITESPACE = {
        "generous": "呼吸感强",
        "balanced": "平衡",
        "compact": "紧凑",
    }

    ALIGNMENT = {
        "strict_grid": "严格网格对齐",
        "loose_grid": "松散网格",
        "free": "自由排布",
    }

    # 9) Tone / scene tag
    SCENE_TAG = {
        "corporate_tech": "企业级科技汇报风",
        "engineering_arch": "工程架构信息图",
        "flat_vector": "扁平化矢量流程图",
        "modular_system": "模块化系统框图",
        "academic_paper": "学术论文配图",
        "startup_pitch": "创业路演风",
        "creative_infographic": "创意信息图",
    }

    DIMENSIONS = [
        "visual_medium",
        "shadow",
        "color_scheme",
        "saturation",
        "font_type",
        "typography_density",
        "shape_style",
        "container_type",
        "line_weight",
        "line_style",
        "connection_type",
        "icon_style",
        "structure_type",
        "info_density",
        "whitespace",
        "alignment",
        "scene_tag",
    ]
