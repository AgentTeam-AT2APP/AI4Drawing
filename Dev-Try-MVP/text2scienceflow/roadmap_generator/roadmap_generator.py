"""
RoadmapGenerator - Main pipeline class for academic research roadmap generation.

Complete pipeline: Method Text → LLM Extraction → Layout Calculation → Multi-Format Export
"""

import json
from pathlib import Path
from typing import Optional, List, Dict, Any

from extractors.structured_extractor import StructuredExtractor
from extractors.schemas import Roadmap
from templates.three_column_vertical import ThreeColumnVerticalTemplate
from templates.layout_data import LayoutData
from renderers.svg_renderer import SVGRenderer
from exporters import PNGExporter, PDFExporter, ExportError


class RoadmapGenerator:
    """
    Main pipeline for generating academic research roadmaps.

    Usage:
        generator = RoadmapGenerator(api_key="...", base_url="...")
        outputs = generator.generate(
            method_text="研究方法...",
            output_dir="outputs/",
            formats=["svg", "png", "pdf"]
        )
    """

    def __init__(
        self,
        api_key: str,
        base_url: str,
        model: str = "gpt-5.1",
        template_config: Optional[Dict] = None,
        renderer_config: Optional[Dict] = None
    ):
        """
        Initialize RoadmapGenerator.

        Args:
            api_key: LLM API key
            base_url: LLM API base URL
            model: LLM model name (default: gpt-5.1)
            template_config: Optional template configuration
            renderer_config: Optional renderer configuration
        """
        # Initialize components
        self.extractor = StructuredExtractor(api_key, base_url, model)
        self.template = ThreeColumnVerticalTemplate(**(template_config or {}))
        self.renderer = SVGRenderer(**(renderer_config or {}))

        # Initialize exporters (lazy initialization)
        self._png_exporter = None
        self._pdf_exporter = None

    @property
    def png_exporter(self) -> PNGExporter:
        """Get or create PNG exporter."""
        if self._png_exporter is None:
            self._png_exporter = PNGExporter()
        return self._png_exporter

    @property
    def pdf_exporter(self) -> PDFExporter:
        """Get or create PDF exporter."""
        if self._pdf_exporter is None:
            self._pdf_exporter = PDFExporter()
        return self._pdf_exporter

    def generate(
        self,
        method_text: str,
        output_dir: Path,
        example_data: Optional[List[Dict[Any, Any]]] = None,
        formats: Optional[List[str]] = None,
        base_name: str = "roadmap"
    ) -> Dict[str, Path]:
        """
        Generate roadmap from method text in multiple formats.

        Args:
            method_text: Research method description text
            output_dir: Output directory for generated files
            example_data: Optional few-shot examples for LLM
            formats: List of output formats (default: ["svg", "png", "pdf"])
            base_name: Base filename for outputs (default: "roadmap")

        Returns:
            Dict mapping format to output file path

        Raises:
            ValueError: If method_text is empty or formats invalid
            ExportError: If export fails

        Pipeline:
            1. Extract roadmap structure from text (LLM)
            2. Calculate visual layout
            3. Render to SVG
            4. Export to requested formats
        """
        # Validate inputs
        if not method_text or not method_text.strip():
            raise ValueError("method_text cannot be empty")

        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        formats = formats or ["svg", "png", "pdf"]
        valid_formats = {"svg", "png", "pdf", "json"}
        invalid = set(formats) - valid_formats
        if invalid:
            raise ValueError(f"Invalid formats: {invalid}. Valid: {valid_formats}")

        example_data = example_data or []

        # Pipeline execution
        print("="*70)
        print("ROADMAP GENERATION PIPELINE")
        print("="*70)

        # Step 1: Extract roadmap
        print("\n[1/4] Extracting roadmap structure...")
        roadmap = self.extractor.extract(method_text, example_data)
        print(f"  ✓ Extracted: {roadmap.title}")
        print(f"  ✓ Stages: {len(roadmap.stages)}")

        # Step 2: Calculate layout
        print("\n[2/4] Calculating layout...")
        layout = self.template.calculate_layout(roadmap)
        print(f"  ✓ Canvas: {layout.canvas_width:.0f} × {layout.canvas_height:.0f} px")
        print(f"  ✓ Elements: {len(layout.boxes)} boxes, {len(layout.connections)} connections")

        # Step 3: Render SVG
        print("\n[3/4] Rendering SVG...")
        svg_content = self.renderer.render(layout)
        print(f"  ✓ SVG size: {len(svg_content):,} characters")

        # Step 4: Export to formats
        print("\n[4/4] Exporting to formats...")
        outputs = {}

        # Save JSON (roadmap data)
        if "json" in formats:
            json_path = output_dir / f"{base_name}.json"
            json_path.write_text(
                roadmap.model_dump_json(indent=2, by_alias=True),
                encoding="utf-8"
            )
            outputs["json"] = json_path
            print(f"  ✓ JSON: {json_path.name}")

        # Save SVG
        if "svg" in formats:
            svg_path = output_dir / f"{base_name}.svg"
            svg_path.write_text(svg_content, encoding="utf-8")
            outputs["svg"] = svg_path
            print(f"  ✓ SVG: {svg_path.name}")

        # Export PNG
        if "png" in formats:
            try:
                png_path = output_dir / f"{base_name}.png"
                self.png_exporter.export(svg_content, png_path)
                outputs["png"] = png_path
                size_kb = png_path.stat().st_size / 1024
                print(f"  ✓ PNG: {png_path.name} ({size_kb:.1f} KB)")
            except ExportError as e:
                print(f"  ⚠️  PNG export failed: {e}")

        # Export PDF
        if "pdf" in formats:
            try:
                pdf_path = output_dir / f"{base_name}.pdf"
                self.pdf_exporter.export(svg_content, pdf_path)
                outputs["pdf"] = pdf_path
                size_kb = pdf_path.stat().st_size / 1024
                print(f"  ✓ PDF: {pdf_path.name} ({size_kb:.1f} KB)")
            except ExportError as e:
                print(f"  ⚠️  PDF export failed: {e}")

        print("\n" + "="*70)
        print(f"✅ GENERATION COMPLETE! ({len(outputs)} files)")
        print("="*70)
        print(f"\nOutput directory: {output_dir}")
        for fmt, path in outputs.items():
            print(f"  - {fmt.upper()}: {path.name}")

        return outputs

    def generate_from_roadmap(
        self,
        roadmap: Roadmap,
        output_dir: Path,
        formats: Optional[List[str]] = None,
        base_name: str = "roadmap"
    ) -> Dict[str, Path]:
        """
        Generate visualizations from existing Roadmap object.

        Args:
            roadmap: Validated Roadmap object
            output_dir: Output directory
            formats: List of output formats (default: ["svg", "png", "pdf"])
            base_name: Base filename for outputs

        Returns:
            Dict mapping format to output file path
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        formats = formats or ["svg", "png", "pdf"]

        print("="*70)
        print("ROADMAP VISUALIZATION")
        print("="*70)

        # Calculate layout
        print("\n[1/3] Calculating layout...")
        layout = self.template.calculate_layout(roadmap)
        print(f"  ✓ Canvas: {layout.canvas_width:.0f} × {layout.canvas_height:.0f} px")

        # Render SVG
        print("\n[2/3] Rendering SVG...")
        svg_content = self.renderer.render(layout)
        print(f"  ✓ SVG size: {len(svg_content):,} characters")

        # Export formats
        print("\n[3/3] Exporting to formats...")
        outputs = {}

        if "svg" in formats:
            svg_path = output_dir / f"{base_name}.svg"
            svg_path.write_text(svg_content, encoding="utf-8")
            outputs["svg"] = svg_path
            print(f"  ✓ SVG: {svg_path.name}")

        if "png" in formats:
            try:
                png_path = output_dir / f"{base_name}.png"
                self.png_exporter.export(svg_content, png_path)
                outputs["png"] = png_path
                print(f"  ✓ PNG: {png_path.name}")
            except ExportError as e:
                print(f"  ⚠️  PNG export failed: {e}")

        if "pdf" in formats:
            try:
                pdf_path = output_dir / f"{base_name}.pdf"
                self.pdf_exporter.export(svg_content, pdf_path)
                outputs["pdf"] = pdf_path
                print(f"  ✓ PDF: {pdf_path.name}")
            except ExportError as e:
                print(f"  ⚠️  PDF export failed: {e}")

        print(f"\n✅ Visualization complete! ({len(outputs)} files)")
        return outputs
