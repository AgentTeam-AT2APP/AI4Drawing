"""
PNG exporter for roadmap SVGs.

Converts SVG to PNG using cairosvg library.
"""

from pathlib import Path
from typing import Optional
from .base_exporter import BaseExporter, ExportError


class PNGExporter(BaseExporter):
    """Export roadmap SVG to PNG format."""

    def __init__(self, **config):
        """
        Initialize PNG exporter.

        Args:
            **config: Configuration options
                - dpi: DPI for PNG output (default: 96)
                - scale: Scale factor for output (default: 1.0)
        """
        default_config = {
            "dpi": 96,
            "scale": 1.0,
        }
        super().__init__(**{**default_config, **config})

    def export(
        self,
        svg_content: str,
        output_path: Path,
        dpi: Optional[int] = None,
        scale: Optional[float] = None
    ) -> Path:
        """
        Export SVG to PNG.

        Args:
            svg_content: SVG XML string
            output_path: Output PNG file path
            dpi: DPI for PNG output (overrides config)
            scale: Scale factor (overrides config)

        Returns:
            Path to exported PNG file

        Raises:
            ExportError: If export fails
        """
        # Validate SVG
        self._validate_svg(svg_content)

        # Ensure output directory exists
        self._ensure_output_dir(output_path)

        # Get export parameters
        export_dpi = dpi or self.config["dpi"]
        export_scale = scale or self.config["scale"]

        # Try to import cairosvg
        try:
            import cairosvg
        except ImportError:
            raise ExportError(
                "cairosvg is not installed. Install with: pip install cairosvg"
            )

        # Export to PNG
        try:
            cairosvg.svg2png(
                bytestring=svg_content.encode('utf-8'),
                write_to=str(output_path),
                dpi=export_dpi,
                scale=export_scale
            )
        except Exception as e:
            raise ExportError(f"PNG export failed: {e}")

        return output_path

    def export_with_size(
        self,
        svg_content: str,
        output_path: Path,
        width: Optional[int] = None,
        height: Optional[int] = None
    ) -> Path:
        """
        Export SVG to PNG with specific dimensions.

        Args:
            svg_content: SVG XML string
            output_path: Output PNG file path
            width: Output width in pixels (optional)
            height: Output height in pixels (optional)

        Returns:
            Path to exported PNG file

        Raises:
            ExportError: If export fails
        """
        # Validate SVG
        self._validate_svg(svg_content)

        # Ensure output directory exists
        self._ensure_output_dir(output_path)

        # Try to import cairosvg
        try:
            import cairosvg
        except ImportError:
            raise ExportError(
                "cairosvg is not installed. Install with: pip install cairosvg"
            )

        # Export to PNG with specific dimensions
        try:
            kwargs = {}
            if width is not None:
                kwargs['output_width'] = width
            if height is not None:
                kwargs['output_height'] = height

            cairosvg.svg2png(
                bytestring=svg_content.encode('utf-8'),
                write_to=str(output_path),
                **kwargs
            )
        except Exception as e:
            raise ExportError(f"PNG export failed: {e}")

        return output_path
