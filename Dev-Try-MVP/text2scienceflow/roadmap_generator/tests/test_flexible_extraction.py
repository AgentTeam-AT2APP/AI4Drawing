"""
API-gated tests for extract_flexible().
"""

import os
import pytest

from extractors.structured_extractor import StructuredExtractor
from extractors.schemas import FlexibleRoadmap


@pytest.mark.skipif(
    not os.getenv("UNIAPI_API_KEY") or not os.getenv("UNIAPI_API_URL"),
    reason="API keys not configured (set UNIAPI_API_KEY and UNIAPI_API_URL)"
)
def test_extract_flexible_basic():
    text = "研究分三步：数据采集、数据清洗、数据分析。"

    extractor = StructuredExtractor(
        api_key=os.getenv("UNIAPI_API_KEY"),
        base_url=os.getenv("UNIAPI_API_URL"),
        model="gpt-5.1",
    )
    roadmap = extractor.extract_flexible(text)

    assert isinstance(roadmap, FlexibleRoadmap)
    assert roadmap.structure_type
    assert roadmap.data
