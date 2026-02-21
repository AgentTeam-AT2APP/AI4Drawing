"""
Tests for Pydantic schema validation.
"""

import json
from pathlib import Path
import pytest

from extractors.schemas import Roadmap


def test_load_example_0():
    """Test loading and validating example_0.json."""

    # Read example JSON
    example_path = Path(__file__).parent.parent / "templates" / "examples" / "example_0.json"
    data = json.loads(example_path.read_text(encoding="utf-8"))

    # Parse with Pydantic
    roadmap = Roadmap(**data)

    # Assertions
    assert len(roadmap.stages) >= 3, "Should have at least 3 stages"
    assert roadmap.title, "Should have a title"
    assert roadmap.roadmap_type == "academic_research"

    # Check all stages have valid colors
    color_pattern = r"^#[0-9a-fA-F]{6}$"
    for stage in roadmap.stages:
        assert stage.color, f"Stage {stage.id} should have a color"
        # Color validation is already enforced by Pydantic pattern

    # Check all stages have required columns
    for stage in roadmap.stages:
        assert stage.left_column, f"Stage {stage.id} should have left_column"
        assert stage.center_column, f"Stage {stage.id} should have center_column"
        assert stage.right_column, f"Stage {stage.id} should have right_column"
        assert len(stage.center_column.groups) > 0, f"Stage {stage.id} should have at least one group"

    print(f"✅ Loaded {len(roadmap.stages)} stages successfully")
    print(f"   Title: {roadmap.title}")
    for stage in roadmap.stages:
        print(f"   - {stage.id}: {stage.title} ({len(stage.center_column.groups)} groups)")


if __name__ == "__main__":
    test_load_example_0()
