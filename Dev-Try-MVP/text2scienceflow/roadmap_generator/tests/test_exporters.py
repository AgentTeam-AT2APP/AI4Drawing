"""
Test multi-format exporters (PNG, PDF).
"""

from pathlib import Path
import pytest


def test_png_export():
    """Test PNG export from SVG."""

    # Load SVG from previous test
    svg_path = Path(__file__).parent.parent / "outputs" / "test_roadmap.svg"

    if not svg_path.exists():
        pytest.skip("Run test_renderer.py first to generate SVG")

    svg_content = svg_path.read_text(encoding="utf-8")

    # Test PNG exporter
    print("\n" + "="*60)
    print("Testing PNG Exporter")
    print("="*60)

    try:
        from exporters.png_exporter import PNGExporter
    except ImportError as e:
        pytest.skip(f"PNG exporter dependencies missing: {e}")

    exporter = PNGExporter(dpi=96)

    # Export to PNG
    output_path = Path(__file__).parent.parent / "outputs" / "test_roadmap.png"

    try:
        result_path = exporter.export(svg_content, output_path)

        assert result_path.exists(), "PNG file should be created"
        assert result_path.suffix == ".png", "Should have .png extension"

        # Check file size (should be reasonably large)
        file_size = result_path.stat().st_size
        assert file_size > 1000, f"PNG file too small: {file_size} bytes"

        print(f"\n✅ PNG export successful!")
        print(f"   Output: {result_path}")
        print(f"   Size: {file_size:,} bytes ({file_size/1024:.1f} KB)")

    except Exception as e:
        if "cairosvg" in str(e).lower():
            pytest.skip("cairosvg not installed (pip install cairosvg)")
        raise


def test_pdf_export():
    """Test PDF export from SVG."""

    # Load SVG from previous test
    svg_path = Path(__file__).parent.parent / "outputs" / "test_roadmap.svg"

    if not svg_path.exists():
        pytest.skip("Run test_renderer.py first to generate SVG")

    svg_content = svg_path.read_text(encoding="utf-8")

    # Test PDF exporter
    print("\n" + "="*60)
    print("Testing PDF Exporter")
    print("="*60)

    try:
        from exporters.pdf_exporter import PDFExporter
    except ImportError as e:
        pytest.skip(f"PDF exporter dependencies missing: {e}")

    exporter = PDFExporter(dpi=96)

    # Export to PDF
    output_path = Path(__file__).parent.parent / "outputs" / "test_roadmap.pdf"

    try:
        result_path = exporter.export(svg_content, output_path)

        assert result_path.exists(), "PDF file should be created"
        assert result_path.suffix == ".pdf", "Should have .pdf extension"

        # Check file size
        file_size = result_path.stat().st_size
        assert file_size > 1000, f"PDF file too small: {file_size} bytes"

        print(f"\n✅ PDF export successful!")
        print(f"   Output: {result_path}")
        print(f"   Size: {file_size:,} bytes ({file_size/1024:.1f} KB)")

    except Exception as e:
        if "cairosvg" in str(e).lower():
            pytest.skip("cairosvg not installed (pip install cairosvg)")
        raise


def test_png_export_with_size():
    """Test PNG export with custom dimensions."""

    svg_path = Path(__file__).parent.parent / "outputs" / "test_roadmap.svg"

    if not svg_path.exists():
        pytest.skip("Run test_renderer.py first to generate SVG")

    svg_content = svg_path.read_text(encoding="utf-8")

    print("\n" + "="*60)
    print("Testing PNG Export with Custom Size")
    print("="*60)

    try:
        from exporters.png_exporter import PNGExporter
    except ImportError as e:
        pytest.skip(f"PNG exporter dependencies missing: {e}")

    exporter = PNGExporter()

    # Export with specific width
    output_path = Path(__file__).parent.parent / "outputs" / "test_roadmap_small.png"

    try:
        result_path = exporter.export_with_size(
            svg_content,
            output_path,
            width=800  # Resize to 800px width
        )

        assert result_path.exists(), "PNG file should be created"

        file_size = result_path.stat().st_size
        print(f"\n✅ Resized PNG export successful!")
        print(f"   Output: {result_path}")
        print(f"   Size: {file_size:,} bytes ({file_size/1024:.1f} KB)")
        print(f"   Width: 800px (resized)")

    except Exception as e:
        if "cairosvg" in str(e).lower():
            pytest.skip("cairosvg not installed (pip install cairosvg)")
        raise


def test_multi_format_export():
    """Test exporting to all formats."""

    svg_path = Path(__file__).parent.parent / "outputs" / "test_roadmap.svg"

    if not svg_path.exists():
        pytest.skip("Run test_renderer.py first to generate SVG")

    svg_content = svg_path.read_text(encoding="utf-8")

    print("\n" + "="*60)
    print("Testing Multi-Format Export")
    print("="*60)

    try:
        from exporters import PNGExporter, PDFExporter
    except ImportError as e:
        pytest.skip(f"Exporter dependencies missing: {e}")

    output_dir = Path(__file__).parent.parent / "outputs"

    formats_exported = []
    total_size = 0

    # Export PNG
    try:
        png_exporter = PNGExporter(dpi=96)
        png_path = output_dir / "multi_export.png"
        png_exporter.export(svg_content, png_path)
        png_size = png_path.stat().st_size
        formats_exported.append(("PNG", png_path, png_size))
        total_size += png_size
    except Exception as e:
        if "cairosvg" not in str(e).lower():
            raise
        print(f"  ⚠️  PNG export skipped: {e}")

    # Export PDF
    try:
        pdf_exporter = PDFExporter(dpi=96)
        pdf_path = output_dir / "multi_export.pdf"
        pdf_exporter.export(svg_content, pdf_path)
        pdf_size = pdf_path.stat().st_size
        formats_exported.append(("PDF", pdf_path, pdf_size))
        total_size += pdf_size
    except Exception as e:
        if "cairosvg" not in str(e).lower():
            raise
        print(f"  ⚠️  PDF export skipped: {e}")

    # Report results
    if formats_exported:
        print(f"\n✅ Multi-format export successful!")
        print(f"   Formats: {len(formats_exported)}")
        for fmt, path, size in formats_exported:
            print(f"     - {fmt}: {path.name} ({size/1024:.1f} KB)")
        print(f"   Total size: {total_size/1024:.1f} KB")
    else:
        pytest.skip("cairosvg not installed (pip install cairosvg)")


if __name__ == "__main__":
    print("Running export tests...\n")

    try:
        test_png_export()
    except Exception as e:
        print(f"PNG test: {e}")

    try:
        test_pdf_export()
    except Exception as e:
        print(f"PDF test: {e}")

    try:
        test_png_export_with_size()
    except Exception as e:
        print(f"PNG resize test: {e}")

    try:
        test_multi_format_export()
    except Exception as e:
        print(f"Multi-format test: {e}")
