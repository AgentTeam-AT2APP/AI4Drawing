"""
Test SVG renderer.
"""

import json
from pathlib import Path
from templates.layout_data import LayoutData
from renderers.svg_renderer import SVGRenderer


def test_svg_rendering():
    """Test that renderer generates valid SVG from layout data."""

    # Load test layout data
    layout_path = Path(__file__).parent.parent / "outputs" / "test_layout.json"
    assert layout_path.exists(), "Run test_template.py first to generate layout data"

    layout_data = json.loads(layout_path.read_text(encoding="utf-8"))
    layout = LayoutData(**layout_data)

    # Create renderer
    renderer = SVGRenderer()

    # Render to SVG
    print("\n" + "="*60)
    print("Testing SVGRenderer")
    print("="*60)

    svg_output = renderer.render(layout)

    # Basic validations
    assert svg_output.startswith("<svg"), "Should start with <svg tag"
    assert svg_output.endswith("</svg>"), "Should end with </svg>"
    assert "xmlns=\"http://www.w3.org/2000/svg\"" in svg_output, "Should have SVG namespace"

    # Check for key elements
    assert "<rect" in svg_output, "Should have rectangles"
    assert "<text" in svg_output, "Should have text elements"
    assert "<line" in svg_output, "Should have connection lines"

    # Check for arrow markers
    if layout.connections:
        assert "<marker" in svg_output or "marker-end" in svg_output, "Should have arrow markers"

    # Count elements (rough check)
    rect_count = svg_output.count("<rect")
    text_count = svg_output.count("<text")
    line_count = svg_output.count("<line")

    print(f"\n✅ SVG rendered successfully!")
    print(f"   SVG size: {len(svg_output):,} characters")
    print(f"   Elements:")
    print(f"     - Rectangles: {rect_count}")
    print(f"     - Text elements: {text_count}")
    print(f"     - Lines/connections: {line_count}")

    # Save SVG output
    output_path = Path(__file__).parent.parent / "outputs" / "test_roadmap.svg"
    output_path.write_text(svg_output, encoding="utf-8")
    print(f"\n💾 Saved SVG to: {output_path}")
    print(f"   Open it in a browser to view the roadmap!")

    # Validate SVG structure
    assert rect_count >= len([b for b in layout.boxes]), "Should have at least as many rects as boxes"
    assert line_count >= len(layout.connections), f"Should have {len(layout.connections)} lines"

    print("✅ All SVG validations passed!")


if __name__ == "__main__":
    test_svg_rendering()
