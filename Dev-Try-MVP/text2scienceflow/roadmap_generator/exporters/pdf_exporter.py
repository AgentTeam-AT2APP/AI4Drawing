"""
PDF exporter for roadmap SVGs.

Converts SVG to PDF using cairosvg library.
"""

from pathlib import Path
from typing import Optional
from .base_exporter import BaseExporter, ExportError


class PDFExporter(BaseExporter):
    """Export roadmap SVG to PDF format."""

    def __init__(self, **config):
        """
        Initialize PDF exporter.

        Args:
            **config: Configuration options
                - dpi: DPI for PDF output (default: 96)
        """
        default_config = {
            "dpi": 96,
        }
        super().__init__(**{**default_config, **config})

    def export(
        self,
        svg_content: str,
        output_path: Path,
        dpi: Optional[int] = None
    ) -> Path:
        """
        Export SVG to PDF.

        Args:
            svg_content: SVG XML string
            output_path: Output PDF file path
            dpi: DPI for PDF output (overrides config)

        Returns:
            Path to exported PDF file

        Raises:
            ExportError: If export fails
        """
        # Validate SVG
        self._validate_svg(svg_content)

        # Ensure output directory exists
        self._ensure_output_dir(output_path)

        # Get export parameters
        export_dpi = dpi or self.config["dpi"]

        # Try to import cairosvg
        try:
            import cairosvg
        except ImportError:
            raise ExportError(
                "cairosvg is not installed. Install with: pip install cairosvg"
            )

        # Export to PDF
        try:
            cairosvg.svg2pdf(
                bytestring=svg_content.encode('utf-8'),
                write_to=str(output_path),
                dpi=export_dpi
            )
        except Exception as e:
            raise ExportError(f"PDF export failed: {e}")

        return output_path
