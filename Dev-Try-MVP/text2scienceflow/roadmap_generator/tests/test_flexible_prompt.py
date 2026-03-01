"""
Tests for build_flexible_prompt.
"""

from extractors.prompts import build_flexible_prompt


def test_prompt_contains_core_principles():
    text = "测试文本"
    prompt = build_flexible_prompt(text)

    assert "忠实性" in prompt
    assert "linear_flow" in prompt
    assert "layered" in prompt
    assert "parallel" in prompt


def test_prompt_no_forced_structure():
    text = "测试文本"
    prompt = build_flexible_prompt(text)

    assert "必须有左中右三栏" not in prompt
    assert "强制" not in prompt
