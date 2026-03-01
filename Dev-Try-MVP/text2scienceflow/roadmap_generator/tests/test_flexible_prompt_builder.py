"""
Tests for FlexiblePromptBuilder.
"""

from extractors.schemas import FlexibleRoadmap
from prompt_builder import FlexiblePromptBuilder, TextOnlyPromptBuilder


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


def test_generic_fallback_for_mismatched_structure_type():
    roadmap = FlexibleRoadmap(**{
        "title": "Test",
        "structure_type": "layered",
        "data": {
            "id": "n0",
            "type": "root",
            "children": [{"id": "n1", "text": "A"}, {"id": "n2", "text": "B"}],
        },
        "connections": [{"from_node": "n1", "to_node": "n2", "relation_type": "sequential"}],
    })

    builder = FlexiblePromptBuilder()
    prompt = builder.build_prompt(roadmap, "style")

    assert "Total Nodes: 3" in prompt
    assert "n0" in prompt and "n1" in prompt and "n2" in prompt
    assert "n1 → n2" in prompt


def test_text_only_builder():
    builder = TextOnlyPromptBuilder()
    prompt = builder.build_prompt("Title: X\n- Section 1: A", "style")
    assert "STRUCTURED OUTLINE" in prompt
    assert "Section 1" in prompt
