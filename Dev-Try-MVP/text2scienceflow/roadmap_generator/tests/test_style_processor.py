"""
Unit tests for style processor.
"""

from style.style_processor import StyleProcessor


def test_predefined_academic_style():
    prompt = StyleProcessor.get_predefined_style("academic")
    assert "学术" in prompt
    assert "学术论文配图" in prompt


def test_predefined_engineering_report_style():
    prompt = StyleProcessor.get_predefined_style("engineering_report")
    assert "工程技术汇报" in prompt


def test_predefined_business_style():
    prompt = StyleProcessor.get_predefined_style("business")
    assert "商务" in prompt or "企业" in prompt


def test_predefined_hand_drawn_style():
    prompt = StyleProcessor.get_predefined_style("hand_drawn")
    assert "手绘" in prompt


def test_user_style_parsing_keywords():
    user_desc = "科技蓝配色，扁平化风格，圆角设计，曲线连接"
    prompt = StyleProcessor.process_user_style(user_desc, default_style="academic")

    assert "科技蓝" in prompt
    assert "扁平" in prompt
    assert "圆角" in prompt
    assert "曲线" in prompt


def test_process_style_fallback():
    prompt = StyleProcessor.process_style("", default_style="academic")
    assert "学术论文配图" in prompt


def test_process_style_default_engineering():
    prompt = StyleProcessor.process_style("")
    assert "工程技术汇报" in prompt


def test_format_style_from_dimensions():
    dims = {
        "visual_medium": "flat",
        "shadow": "none",
        "color_scheme": "tech_blue",
        "font_type": "sans_serif",
        "line_style": "solid",
        "structure_type": "pipeline",
    }
    block = StyleProcessor.format_style_from_dimensions(dims, source_name="ref.png", summary="示例")
    assert "风格参考图" in block
    assert "示例" in block
    assert "扁平化" in block


def test_merge_style_blocks():
    preset = "PRESET"
    image = "IMAGE"
    merged = StyleProcessor.merge_style_blocks(preset, image)
    assert merged.startswith("PRESET")
    assert merged.endswith("IMAGE")
