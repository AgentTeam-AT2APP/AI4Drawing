"""
Test prompt generation.
"""

import json
from pathlib import Path
from extractors.prompts import build_extraction_prompt


def test_prompt_generation():
    """Test generating extraction prompt with example data."""

    # Read example text
    text_path = Path(__file__).parent.parent / "examples" / "ai_education_research_method.txt"
    method_text = text_path.read_text(encoding="utf-8")

    # Read example JSON
    example_path = Path(__file__).parent.parent / "templates" / "examples" / "example_0.json"
    example_data = json.loads(example_path.read_text(encoding="utf-8"))

    # Generate prompt
    prompt = build_extraction_prompt(method_text, [example_data])

    # Assertions
    assert len(prompt) > 0, "Prompt should not be empty"
    assert "OUTPUT JSON SCHEMA" in prompt, "Should contain schema documentation"
    assert "CRITICAL RULES" in prompt, "Should contain critical rules"
    assert "REFERENCE EXAMPLES" in prompt, "Should contain examples"
    assert "METHOD TEXT" in prompt, "Should contain method text"
    assert len(prompt) < 20000, f"Prompt should be < 20000 chars (got {len(prompt)})"

    # Print stats
    print("✅ Prompt generated successfully")
    print(f"   Length: {len(prompt)} characters")
    print(f"   Contains schema: ✓")
    print(f"   Contains rules: ✓")
    print(f"   Contains examples: ✓")
    print(f"   Contains method text: ✓")

    # Optionally save for inspection
    output_path = Path(__file__).parent.parent / "outputs"
    output_path.mkdir(exist_ok=True)
    (output_path / "test_prompt.txt").write_text(prompt, encoding="utf-8")
    print(f"   Saved to: outputs/test_prompt.txt")


if __name__ == "__main__":
    test_prompt_generation()
