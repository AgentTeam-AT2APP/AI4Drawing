from __future__ import annotations

import base64
import time
from io import BytesIO
from pathlib import Path
from typing import Any, Dict, Iterable, List, Tuple
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

from PIL import Image


def _ensure_bbox(bbox: Iterable[Any]) -> Tuple[int, int, int, int] | None:
    try:
        x1, y1, x2, y2 = bbox
        x1 = int(round(float(x1)))
        y1 = int(round(float(y1)))
        x2 = int(round(float(x2)))
        y2 = int(round(float(y2)))
        if x2 <= x1 or y2 <= y1:
            return None
        return x1, y1, x2, y2
    except Exception:
        return None


def _image_to_base64_png(image_path: str) -> str:
    img = Image.open(image_path).convert("RGBA")
    buf = BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("utf-8")


def _new_mxfile_root(page_w: int, page_h: int) -> tuple[ET.Element, ET.Element]:
    mxfile = ET.Element("mxfile", {"host": "app.diagrams.net", "type": "device"})
    diagram = ET.SubElement(
        mxfile,
        "diagram",
        {"id": "Page-1", "name": "Page-1", "compressed": "false"},
    )
    graph = ET.SubElement(
        diagram,
        "mxGraphModel",
        {
            "dx": "0",
            "dy": "0",
            "grid": "1",
            "gridSize": "10",
            "guides": "1",
            "tooltips": "1",
            "connect": "1",
            "arrows": "1",
            "fold": "1",
            "page": "1",
            "pageScale": "1",
            "pageWidth": str(page_w),
            "pageHeight": str(page_h),
            "math": "0",
            "shadow": "0",
        },
    )
    root = ET.SubElement(graph, "root")
    ET.SubElement(root, "mxCell", {"id": "0"})
    ET.SubElement(root, "mxCell", {"id": "1", "parent": "0"})
    return mxfile, graph


def _append_vertex(
    root: ET.Element,
    cell_id: str,
    x: int,
    y: int,
    w: int,
    h: int,
    style: str,
    value: str = "",
) -> None:
    cell = ET.SubElement(
        root,
        "mxCell",
        {
            "id": str(cell_id),
            "parent": "1",
            "vertex": "1",
            "value": value,
            "style": style,
        },
    )
    ET.SubElement(
        cell,
        "mxGeometry",
        {
            "x": str(x),
            "y": str(y),
            "width": str(w),
            "height": str(h),
            "as": "geometry",
        },
    )


def export_drawio(state: Any, output_dir: Path) -> str:
    output_dir.mkdir(parents=True, exist_ok=True)
    ts = int(time.time())
    out_path = output_dir / f"diagram_{ts}.drawio"

    fig_path = getattr(state, "fig_draft_path", None)
    if not fig_path or not Path(fig_path).exists():
        raise FileNotFoundError("fig_draft_path is missing; cannot export drawio.")

    img = Image.open(fig_path)
    page_w, page_h = img.size

    mxfile, graph = _new_mxfile_root(page_w, page_h)
    root = mxfile.find(".//root")
    if root is None:
        raise RuntimeError("Failed to build DrawIO root node.")

    next_id = 2

    layout_items = getattr(state, "layout_items", None) or []
    fig_mask = getattr(state, "fig_mask", None) or []

    def alloc_id() -> str:
        nonlocal next_id
        cid = str(next_id)
        next_id += 1
        return cid

    # 1) layout_items
    for item in layout_items:
        bbox = item.get("bbox_px") or item.get("bbox")
        bb = _ensure_bbox(bbox or [])
        if not bb:
            continue
        x1, y1, x2, y2 = bb
        style = "shape=rectangle;rounded=0;whiteSpace=wrap;html=1;strokeColor=#000000;fillColor=none;"
        _append_vertex(root, alloc_id(), x1, y1, x2 - x1, y2 - y1, style, "")

    # 2) images/tables
    for element in fig_mask:
        if element.get("type") not in ["image", "table"]:
            continue
        bbox = element.get("bbox")
        bb = _ensure_bbox(bbox or [])
        if not bb:
            continue
        img_path = element.get("img_path")
        if not img_path or not Path(img_path).exists():
            continue
        b64 = _image_to_base64_png(img_path)
        style = f"shape=image;image=data:image/png;base64,{b64};aspect=fixed;"
        x1, y1, x2, y2 = bb
        _append_vertex(root, alloc_id(), x1, y1, x2 - x1, y2 - y1, style, "")

    # 3) texts
    for element in fig_mask:
        if element.get("type") != "text":
            continue
        bbox = element.get("bbox")
        bb = _ensure_bbox(bbox or [])
        if not bb:
            continue
        text = escape(str(element.get("text") or ""))
        x1, y1, x2, y2 = bb
        font_size = max(10, int((y2 - y1) * 0.4))
        style = f"text;html=1;align=center;verticalAlign=middle;whiteSpace=wrap;fontSize={font_size};"
        _append_vertex(root, alloc_id(), x1, y1, x2 - x1, y2 - y1, style, text)

    # Fallback: no elements at all -> full image
    if next_id == 2:
        b64 = _image_to_base64_png(fig_path)
        style = f"shape=image;image=data:image/png;base64,{b64};aspect=fixed;"
        _append_vertex(root, alloc_id(), 0, 0, page_w, page_h, style, "")

    xml_bytes = ET.tostring(mxfile, encoding="utf-8")
    out_path.write_bytes(xml_bytes)
    return str(out_path)
