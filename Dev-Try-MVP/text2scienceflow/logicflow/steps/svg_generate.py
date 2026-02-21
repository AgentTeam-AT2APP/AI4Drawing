from __future__ import annotations

from pathlib import Path
from typing import Dict


SVG_HEADER = "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n"


def _rect(x1: float, y1: float, x2: float, y2: float) -> str:
    w = max(1.0, x2 - x1)
    h = max(1.0, y2 - y1)
    return f"<rect x=\"{x1}\" y=\"{y1}\" width=\"{w}\" height=\"{h}\" fill=\"none\" stroke=\"#4a6f8f\" stroke-width=\"2\" rx=\"6\" ry=\"6\"/>"


def _text(x: float, y: float, label: str) -> str:
    safe = label.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return (
        f"<text x=\"{x}\" y=\"{y}\" font-family=\"Arial, sans-serif\" "
        f"font-size=\"16\" fill=\"#1f2d3d\">{safe}</text>"
    )


def generate_svg(layout_plan: Dict, output_path: Path) -> Path:
    canvas = layout_plan["canvas"]
    items = layout_plan["items"]

    w = canvas["width"]
    h = canvas["height"]

    parts = [
        SVG_HEADER,
        f"<svg width=\"{w}\" height=\"{h}\" viewBox=\"0 0 {w} {h}\" xmlns=\"http://www.w3.org/2000/svg\">\n",
        f"<rect width=\"{w}\" height=\"{h}\" fill=\"white\"/>\n",
    ]

    for item in items:
        x1, y1, x2, y2 = item["bbox"]
        parts.append(_rect(x1, y1, x2, y2) + "\n")
        parts.append(_text(x1 + 12, y1 + 28, item.get("label", "")) + "\n")

    parts.append("</svg>\n")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("".join(parts), encoding="utf-8")
    return output_path
