"""
Text extraction utilities for RoadmapGenerator.

Supported formats:
- .txt
- .pdf (PyPDF2)
- .docx (python-docx)
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Optional


class TextExtractor:
    """Extract plain text from common document formats."""

    @staticmethod
    def extract(file_path: Path) -> str:
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"Input file not found: {path}")

        suffix = path.suffix.lower()
        if suffix == ".txt":
            text = TextExtractor._extract_txt(path)
        elif suffix == ".pdf":
            text = TextExtractor._extract_pdf(path)
        elif suffix == ".docx":
            text = TextExtractor._extract_docx(path)
        elif suffix == ".doc":
            raise ValueError("Unsupported .doc format. Please convert to .docx.")
        else:
            raise ValueError(f"Unsupported file type: {suffix}")

        text = TextExtractor._clean_text(text)
        if len(text.strip()) == 0:
            raise ValueError(f"No text extracted from: {path}")

        return text

    @staticmethod
    def _extract_txt(path: Path) -> str:
        encodings = ["utf-8", "gbk", "gb18030", "latin1"]
        for encoding in encodings:
            try:
                return path.read_text(encoding=encoding)
            except UnicodeDecodeError:
                continue
        raise ValueError(f"Unable to decode text file: {path}")

    @staticmethod
    def _extract_pdf(path: Path) -> str:
        try:
            import PyPDF2
        except ImportError as exc:
            raise ImportError("PyPDF2 is required for PDF extraction.") from exc

        parts = []
        with path.open("rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text and page_text.strip():
                    parts.append(page_text)

        return "\n\n".join(parts)

    @staticmethod
    def _extract_docx(path: Path) -> str:
        try:
            import docx
        except ImportError as exc:
            raise ImportError("python-docx is required for DOCX extraction.") from exc

        doc = docx.Document(path)
        parts = []
        for paragraph in doc.paragraphs:
            text = paragraph.text.strip()
            if text:
                parts.append(text)

        return "\n\n".join(parts)

    @staticmethod
    def _clean_text(text: str) -> str:
        # Normalize newlines
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        # Trim line whitespace
        lines = [line.strip() for line in text.split("\n")]
        text = "\n".join(lines)
        # Collapse excessive blank lines (3+ -> 2)
        text = re.sub(r"\n{3,}", "\n\n", text)
        # Remove control characters
        text = re.sub(r"[\x00-\x08\x0B-\x0C\x0E-\x1F\x7F]", "", text)
        return text
