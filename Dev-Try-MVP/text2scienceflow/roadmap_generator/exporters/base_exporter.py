"""
Base exporter abstract class for multi-format export.
"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional


class BaseExporter(ABC):
    """Abstract base class for roadmap exporters."""

    def __init__(self, **config):
        """
        Initialize exporter with configuration.

        Args:
            **config: Exporter-specific configuration options
        """
        self.config = config

    @abstractmethod
    def export(self, svg_content: str, output_path: Path, **options) -> Path:
        """
        Export SVG content to target format.

        Args:
            svg_content: SVG XML string
            output_path: Output file path
            **options: Format-specific export options

        Returns:
            Path to exported file

        Raises:
            ExportError: If export fails
        """
        pass

    def _validate_svg(self, svg_content: str) -> None:
        """
        Validate SVG content before export.

        Args:
            svg_content: SVG XML string

        Raises:
            ValueError: If SVG is invalid
        """
        if not svg_content:
            raise ValueError("SVG content is empty")

        if not svg_content.strip().startswith("<svg"):
            raise ValueError("Invalid SVG: must start with <svg tag")

        if not svg_content.strip().endswith("</svg>"):
            raise ValueError("Invalid SVG: must end with </svg>")

    def _ensure_output_dir(self, output_path: Path) -> None:
        """
        Ensure output directory exists.

        Args:
            output_path: Output file path
        """
        output_path.parent.mkdir(parents=True, exist_ok=True)


class ExportError(Exception):
    """Exception raised when export fails."""
    pass
