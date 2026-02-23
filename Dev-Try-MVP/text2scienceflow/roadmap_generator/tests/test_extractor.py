"""
Tests for StructuredExtractor.
"""

import os
import json
from pathlib import Path
import pytest

from extractors.structured_extractor import StructuredExtractor
from extractors.schemas import Roadmap


@pytest.mark.skipif(
    not os.getenv("UNIAPI_API_KEY") or not os.getenv("UNIAPI_API_URL"),
    reason="API keys not configured (set UNIAPI_API_KEY and UNIAPI_API_URL)"
)
def test_extract_example():
    """Test extracting roadmap from example text."""

    # Get API credentials from environment
    api_key = os.getenv("UNIAPI_API_KEY")
    base_url = os.getenv("UNIAPI_API_URL")

    # Create extractor
    extractor = StructuredExtractor(api_key, base_url, model="gpt-5.1")

    # Read example text
    text_path = Path(__file__).parent.parent / "examples" / "ai_education_research_method.txt"
    method_text = text_path.read_text(encoding="utf-8")

    # Read example JSON for few-shot
    example_path = Path(__file__).parent.parent / "templates" / "examples" / "example_0.json"
    example_data = json.loads(example_path.read_text(encoding="utf-8"))

    # Extract roadmap
    print("\n" + "="*60)
    print("Testing StructuredExtractor with LLM")
    print("="*60)

    roadmap = extractor.extract(method_text, [example_data])

    # Assertions
    assert isinstance(roadmap, Roadmap), "Should return Roadmap object"
    assert len(roadmap.stages) >= 3, f"Should have at least 3 stages (got {len(roadmap.stages)})"
    assert roadmap.title, "Should have a title"

    # Check all stages have groups
    for stage in roadmap.stages:
        assert len(stage.center_column.groups) > 0, f"Stage {stage.id} should have groups"

    # Print results
    print("\n" + "="*60)
    print("✅ Extraction successful!")
    print("="*60)
    print(f"Title: {roadmap.title}")
    print(f"Stages: {len(roadmap.stages)}")
    for stage in roadmap.stages:
        num_groups = len(stage.center_column.groups)
        num_items = sum(len(g.items) for g in stage.center_column.groups)
        print(f"  - {stage.id}: {stage.title} ({num_groups} groups, {num_items} items)")

    # Save result for inspection
    output_dir = Path(__file__).parent.parent / "outputs"
    output_dir.mkdir(exist_ok=True)

    output_path = output_dir / "test_extraction.json"
    output_path.write_text(
        roadmap.model_dump_json(indent=2, by_alias=True),
        encoding="utf-8"
    )
    print(f"\n💾 Saved to: {output_path}")


if __name__ == "__main__":
    test_extract_example()

