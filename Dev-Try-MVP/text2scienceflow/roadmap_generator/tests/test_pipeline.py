"""
End-to-end integration test for the complete roadmap generation pipeline.

Pipeline: Method Text → LLM Extractor → Roadmap → Template → LayoutData → SVG Renderer → SVG
"""

import os
import json
from pathlib import Path
import pytest
from extractors.structured_extractor import StructuredExtractor
from templates.three_column_vertical import ThreeColumnVerticalTemplate
from renderers.svg_renderer import SVGRenderer


@pytest.mark.skipif(
    not os.getenv("UNIAPI_API_KEY") or not os.getenv("UNIAPI_API_URL"),
    reason="API keys not configured (set UNIAPI_API_KEY and UNIAPI_API_URL)"
)
def test_end_to_end_pipeline():
    """Test complete pipeline from method text to SVG."""

    print("\n" + "="*70)
    print("END-TO-END PIPELINE TEST")
    print("="*70)

    # Step 1: Load method text and example
    print("\n[Step 1/5] Loading input data...")
    text_path = Path(__file__).parent.parent / "examples" / "ai_education_research_method.txt"
    example_path = Path(__file__).parent.parent / "templates" / "examples" / "example_0.json"

    method_text = text_path.read_text(encoding="utf-8")
    example_data = json.loads(example_path.read_text(encoding="utf-8"))

    print(f"  ✓ Method text loaded: {len(method_text)} characters")
    print(f"  ✓ Example data loaded: {example_data.get('title', 'N/A')}")

    # Step 2: Extract roadmap using LLM
    print("\n[Step 2/5] Extracting roadmap structure with LLM...")
    api_key = os.getenv("UNIAPI_API_KEY")
    base_url = os.getenv("UNIAPI_API_URL")

    extractor = StructuredExtractor(api_key, base_url, model="gpt-5.1")
    roadmap = extractor.extract(method_text, [example_data])

    print(f"  ✓ Roadmap extracted: {roadmap.title}")
    print(f"  ✓ Stages: {len(roadmap.stages)}")

    # Step 3: Calculate layout
    print("\n[Step 3/5] Calculating visual layout...")
    template = ThreeColumnVerticalTemplate()
    layout = template.calculate_layout(roadmap)

    print(f"  ✓ Layout calculated: {layout.canvas_width:.0f} × {layout.canvas_height:.0f} px")
    print(f"  ✓ Elements: {len(layout.boxes)} boxes, {len(layout.labels)} labels, {len(layout.connections)} connections")

    # Step 4: Render to SVG
    print("\n[Step 4/5] Rendering to SVG...")
    renderer = SVGRenderer()
    svg_output = renderer.render(layout)

    print(f"  ✓ SVG generated: {len(svg_output):,} characters")

    # Step 5: Save outputs
    print("\n[Step 5/5] Saving outputs...")
    output_dir = Path(__file__).parent.parent / "outputs"
    output_dir.mkdir(exist_ok=True)

    # Save roadmap JSON
    roadmap_path = output_dir / "e2e_roadmap.json"
    roadmap_path.write_text(
        roadmap.model_dump_json(indent=2, by_alias=True),
        encoding="utf-8"
    )

    # Save layout JSON
    layout_path = output_dir / "e2e_layout.json"
    layout_path.write_text(
        layout.model_dump_json(indent=2, by_alias=True),
        encoding="utf-8"
    )

    # Save SVG
    svg_path = output_dir / "e2e_roadmap.svg"
    svg_path.write_text(svg_output, encoding="utf-8")

    print(f"  ✓ Roadmap JSON: {roadmap_path}")
    print(f"  ✓ Layout JSON: {layout_path}")
    print(f"  ✓ SVG file: {svg_path}")

    # Validation assertions
    assert len(roadmap.stages) >= 3, "Should have at least 3 stages"
    assert layout.canvas_width > 0, "Canvas width should be positive"
    assert layout.canvas_height > 0, "Canvas height should be positive"
    assert len(layout.boxes) > 0, "Should have boxes"
    assert svg_output.startswith("<svg"), "Should be valid SVG"
    assert svg_output.endswith("</svg>"), "Should be valid SVG"

    print("\n" + "="*70)
    print("✅ END-TO-END PIPELINE TEST PASSED!")
    print("="*70)
    print("\n📊 Pipeline Summary:")
    print(f"   Input: {len(method_text)} char method text")
    print(f"   Output: {len(svg_output):,} char SVG file")
    print(f"   Stages: {len(roadmap.stages)}")
    print(f"   Canvas: {layout.canvas_width:.0f} × {layout.canvas_height:.0f} px")
    print(f"\n🎨 View the roadmap:")
    print(f"   Open: {svg_path}")
    print(f"   in your web browser!\n")


def test_pipeline_without_llm():
    """Test pipeline using pre-extracted roadmap (no LLM call needed)."""

    print("\n" + "="*70)
    print("PIPELINE TEST (Using Pre-Extracted Roadmap)")
    print("="*70)

    # Load pre-extracted roadmap
    roadmap_path = Path(__file__).parent.parent / "outputs" / "test_extraction.json"

    if not roadmap_path.exists():
        pytest.skip("Run test_extractor.py first to generate test data")

    from extractors.schemas import Roadmap
    roadmap_data = json.loads(roadmap_path.read_text(encoding="utf-8"))
    roadmap = Roadmap(**roadmap_data)

    print(f"\n[1/3] Loaded roadmap: {roadmap.title}")

    # Calculate layout
    template = ThreeColumnVerticalTemplate()
    layout = template.calculate_layout(roadmap)

    print(f"[2/3] Layout calculated: {layout.canvas_width:.0f} × {layout.canvas_height:.0f} px")

    # Render to SVG
    renderer = SVGRenderer()
    svg_output = renderer.render(layout)

    print(f"[3/3] SVG generated: {len(svg_output):,} characters")

    # Save output
    output_path = Path(__file__).parent.parent / "outputs" / "pipeline_test.svg"
    output_path.write_text(svg_output, encoding="utf-8")

    print(f"\n✅ Pipeline test passed!")
    print(f"   Saved to: {output_path}\n")

    # Assertions
    assert svg_output.startswith("<svg")
    assert len(svg_output) > 1000


if __name__ == "__main__":
    # Run the test without LLM call
    test_pipeline_without_llm()

    # Optionally run full E2E test if API keys are set
    if os.getenv("UNIAPI_API_KEY") and os.getenv("UNIAPI_API_URL"):
        print("\n" + "="*70)
        print("Running full E2E test with LLM...")
        print("="*70)
        test_end_to_end_pipeline()
