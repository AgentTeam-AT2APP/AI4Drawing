"""
End-to-end test for flexible pipeline (API required).
"""

import os
import pytest

from extractors.structured_extractor import StructuredExtractor
from style.style_processor import StyleProcessor
from prompt_builder import FlexiblePromptBuilder


@pytest.mark.skipif(
    not os.getenv("UNIAPI_API_KEY") or not os.getenv("UNIAPI_API_URL"),
    reason="API keys not configured (set UNIAPI_API_KEY and UNIAPI_API_URL)"
)
def test_complete_pipeline():
    text = "研究分三步：数据采集、数据清洗、数据分析。"

    extractor = StructuredExtractor(
        api_key=os.getenv("UNIAPI_API_KEY"),
        base_url=os.getenv("UNIAPI_API_URL"),
        model="gpt-5.1",
    )
    roadmap = extractor.extract_flexible(text)

    # Should not be forced to three_column
    assert roadmap.structure_type != "three_column"

    style_desc = StyleProcessor.process_style(default_style="engineering_report")
    builder = FlexiblePromptBuilder()
    prompt = builder.build_prompt(roadmap, style_desc)

    assert "数据采集" in prompt
    assert "数据清洗" in prompt
    assert len(prompt) > 500
