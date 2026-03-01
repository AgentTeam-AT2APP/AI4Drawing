"""
Tests for TextExtractor (file-based validation).
"""

from pathlib import Path
import pytest

from extractors.text_extractor import TextExtractor


def test_extract_clearagent_pdf():
    pytest.importorskip("PyPDF2")

    base_dir = Path(__file__).resolve().parents[1]  # roadmap_generator
    pdf_path = base_dir.parent / "input" / "ClearAgent：AgenticBinaryAnalysisforEffective.pdf"

    if not pdf_path.exists():
        pytest.skip(f"PDF not found: {pdf_path}")

    text = TextExtractor.extract(pdf_path)
    assert len(text) > 100, "Extracted text is too short"
