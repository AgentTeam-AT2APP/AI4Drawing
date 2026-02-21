"""
Test three-column vertical template layout calculation.
"""

import json
from pathlib import Path
from extractors.schemas import Roadmap
from templates.three_column_vertical import ThreeColumnVerticalTemplate


def test_template_layout():
    """Test that template calculates valid layout from roadmap."""

    # Load test extraction data
    extraction_path = Path(__file__).parent.parent / "outputs" / "test_extraction.json"
    assert extraction_path.exists(), "Run test_extractor.py first to generate test data"

    roadmap_data = json.loads(extraction_path.read_text(encoding="utf-8"))
    roadmap = Roadmap(**roadmap_data)

    # Create template
    template = ThreeColumnVerticalTemplate()

    # Calculate layout
    print("\n" + "="*60)
    print("Testing ThreeColumnVerticalTemplate")
    print("="*60)

    layout = template.calculate_layout(roadmap)

    # Assertions
    assert layout.canvas_width > 0, "Canvas width should be positive"
    assert layout.canvas_height > 0, "Canvas height should be positive"
    assert len(layout.boxes) > 0, "Should have boxes"
    assert len(layout.labels) > 0, "Should have labels"
    assert layout.title == roadmap.title, "Title should match"

    # Count element types
    stage_boxes = [b for b in layout.boxes if b.element_type == "stage"]
    item_boxes = [b for b in layout.boxes if b.element_type == "item"]
    group_boxes = [b for b in layout.boxes if b.element_type == "group"]

    assert len(stage_boxes) == len(roadmap.stages), f"Should have {len(roadmap.stages)} stage boxes"
    assert len(item_boxes) > 0, "Should have item boxes"
    assert len(group_boxes) > 0, "Should have group boxes"

    # Count connections
    internal_connections = [c for c in layout.connections if c.connection_category == "internal"]
    cross_column_connections = [c for c in layout.connections if c.connection_category == "cross_column"]

    # Print results
    print(f"\n✅ Layout calculated successfully!")
    print(f"   Canvas: {layout.canvas_width:.0f} × {layout.canvas_height:.0f} px")
    print(f"   Boxes: {len(layout.boxes)} total")
    print(f"     - Stages: {len(stage_boxes)}")
    print(f"     - Items: {len(item_boxes)}")
    print(f"     - Groups: {len(group_boxes)}")
    print(f"   Labels: {len(layout.labels)}")
    print(f"   Connections: {len(layout.connections)} total")
    print(f"     - Internal flow: {len(internal_connections)}")
    print(f"     - Cross-column: {len(cross_column_connections)}")

    # Save layout data
    output_path = Path(__file__).parent.parent / "outputs" / "test_layout.json"
    output_path.write_text(
        layout.model_dump_json(indent=2, by_alias=True),
        encoding="utf-8"
    )
    print(f"\n💾 Saved layout to: {output_path}")

    # Verify some specific layout properties
    # Stage boxes should be ordered vertically
    stage_y_positions = sorted([b.y for b in stage_boxes])
    assert stage_y_positions == sorted(stage_y_positions), "Stages should be vertically ordered"

    # All boxes should be within canvas bounds
    for box in layout.boxes:
        assert 0 <= box.x <= layout.canvas_width, f"Box {box.element_id} x out of bounds"
        assert 0 <= box.y <= layout.canvas_height, f"Box {box.element_id} y out of bounds"

    print("✅ All layout validations passed!")


if __name__ == "__main__":
    test_template_layout()
