from __future__ import annotations

from pathlib import Path
from typing import Dict, List
import importlib.util
import sys


def _load_module(module_path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, str(module_path))
    if spec is None or spec.loader is None:
        return None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _ppt_base_dir() -> Path:
    # steps/ -> logicflow/ -> text2scienceflow/
    return Path(__file__).resolve().parents[2]


def export_drawio(layout_plan: Dict, fig_path: Path, output_path: Path) -> Path:
    """
    Use existing drawio_exporter to generate a real .drawio file.
    """
    ppt_dir = _ppt_base_dir() / "ppt"
    if str(ppt_dir) not in sys.path:
        sys.path.insert(0, str(ppt_dir))
    drawio_path = ppt_dir / "dataflow_agent" / "toolkits" / "imtool" / "drawio_exporter.py"
    drawio_mod = _load_module(drawio_path, "drawio_exporter")
    if drawio_mod is None:
        raise RuntimeError("Failed to load drawio_exporter module")
    _export_drawio = drawio_mod.export_drawio

    class _State:
        pass

    state = _State()
    state.fig_draft_path = str(fig_path)
    state.layout_items = [
        {"bbox_px": item["bbox"]}
        for item in layout_plan.get("items", [])
    ]
    state.fig_mask = []

    output_dir = output_path.parent
    out_path = Path(_export_drawio(state, output_dir))
    if out_path != output_path:
        output_path.write_bytes(out_path.read_bytes())
    return output_path


def export_ppt(layout_plan: Dict, output_path: Path) -> Path:
    """
    Create a real PPTX using existing ppt utils (basic layout + text).
    """
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.util import Inches

    ppt_dir = _ppt_base_dir() / "ppt"
    if str(ppt_dir) not in sys.path:
        sys.path.insert(0, str(ppt_dir))
    utils_path = ppt_dir / "dataflow_agent" / "utils.py"
    utils_mod = _load_module(utils_path, "ppt_utils")
    if utils_mod is None:
        raise RuntimeError("Failed to load ppt utils module")
    setup_presentation_size = utils_mod.setup_presentation_size
    pixels_to_inches = utils_mod.pixels_to_inches
    add_text_element = utils_mod.add_text_element

    prs = Presentation()
    canvas = layout_plan.get("canvas", {"width": 1024, "height": 768})
    slide_width_px = int(canvas["width"])
    slide_height_px = int(canvas["height"])
    setup_presentation_size(prs, slide_width_px, slide_height_px)
    blank_slide_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank_slide_layout)

    for item in layout_plan.get("items", []):
        x1, y1, x2, y2 = item["bbox"]
        left = pixels_to_inches(x1)
        top = pixels_to_inches(y1)
        width = pixels_to_inches(x2 - x1)
        height = pixels_to_inches(y2 - y1)
        shape = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(left), Inches(top), Inches(width), Inches(height),
        )
        shape.fill.solid()
        shape.fill.fore_color.rgb = RGBColor(255, 255, 255)
        shape.line.color.rgb = RGBColor(74, 111, 143)

        add_text_element(slide, {"bbox": item["bbox"], "text": item.get("label", "")})

    output_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(output_path))
    return output_path
