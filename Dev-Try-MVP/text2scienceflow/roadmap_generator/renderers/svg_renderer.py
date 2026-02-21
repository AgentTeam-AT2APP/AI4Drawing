"""
SVG renderer for roadmap layouts.

Converts LayoutData into SVG XML format.
"""

from typing import List, Set
from templates.layout_data import LayoutData, Box, TextLabel, Connection
from .utils import escape_xml, wrap_text, create_arrow_marker


class SVGRenderer:
    """Render LayoutData as SVG."""

    def __init__(self, **config):
        """
        Initialize renderer with configuration.

        Args:
            **config: Optional configuration (e.g., font_family, default colors)
        """
        self.config = {
            "font_family": "Arial, sans-serif",
            "default_font_size": 13,
            **config
        }

    def render(self, layout: LayoutData) -> str:
        """
        Render LayoutData to SVG string.

        Args:
            layout: Complete layout data with positioned elements

        Returns:
            SVG XML string
        """
        svg_parts = []

        # SVG header
        svg_parts.append(self._create_svg_header(layout))

        # Definitions (arrow markers, etc.)
        svg_parts.append(self._create_definitions(layout))

        # Render boxes (in order: stages first, then items, then groups on top)
        stage_boxes = [b for b in layout.boxes if b.element_type == "stage"]
        item_boxes = [b for b in layout.boxes if b.element_type == "item"]
        group_boxes = [b for b in layout.boxes if b.element_type == "group"]

        for box in stage_boxes:
            svg_parts.append(self._render_box(box))

        for box in item_boxes:
            svg_parts.append(self._render_box(box))

        for box in group_boxes:
            svg_parts.append(self._render_box(box))

        # Render connections
        for conn in layout.connections:
            svg_parts.append(self._render_connection(conn))

        # Render text labels
        for label in layout.labels:
            svg_parts.append(self._render_text_label(label))

        # SVG footer
        svg_parts.append("</svg>")

        return "\n".join(svg_parts)

    def _create_svg_header(self, layout: LayoutData) -> str:
        """Create SVG opening tag with dimensions."""
        return f'''<svg
  width="{layout.canvas_width}"
  height="{layout.canvas_height}"
  xmlns="http://www.w3.org/2000/svg"
  font-family="{self.config['font_family']}">'''

    def _create_definitions(self, layout: LayoutData) -> str:
        """Create SVG <defs> section with arrow markers."""
        # Collect unique arrow colors
        arrow_colors: Set[str] = set()
        for conn in layout.connections:
            if conn.arrow_head:
                arrow_colors.add(conn.stroke_color)

        if not arrow_colors:
            return ""

        defs_parts = ["<defs>"]
        for i, color in enumerate(sorted(arrow_colors)):
            marker_id = f"arrow_{i}"
            defs_parts.append(create_arrow_marker(marker_id, color))
        defs_parts.append("</defs>")

        return "\n".join(defs_parts)

    def _render_box(self, box: Box) -> str:
        """
        Render a box as SVG <rect> with optional text.

        Args:
            box: Box data with position, size, and style

        Returns:
            SVG elements as string
        """
        parts = []

        # Rectangle attributes
        fill = box.fill_color if box.fill_color else "none"
        stroke = box.stroke_color if box.stroke_color else "#000000"
        stroke_width = box.stroke_width

        rect_attrs = [
            f'x="{box.x}"',
            f'y="{box.y}"',
            f'width="{box.width}"',
            f'height="{box.height}"',
            f'fill="{fill}"',
            f'stroke="{stroke}"',
            f'stroke-width="{stroke_width}"',
        ]

        # Add stroke-dasharray if dashed
        if box.stroke_dasharray:
            rect_attrs.append(f'stroke-dasharray="{box.stroke_dasharray}"')

        parts.append(f"<rect {' '.join(rect_attrs)} />")

        # Add text if present
        if box.text:
            text_svg = self._render_box_text(box)
            parts.append(text_svg)

        return "\n".join(parts)

    def _render_box_text(self, box: Box) -> str:
        """
        Render text inside a box with word wrapping.

        Args:
            box: Box containing text

        Returns:
            SVG <text> element
        """
        # Calculate text position based on text_align
        if box.text_align == "center":
            text_x = box.x + box.width / 2
            anchor = "middle"
        elif box.text_align == "left":
            text_x = box.x + 10  # 10px padding
            anchor = "start"
        else:  # right
            text_x = box.x + box.width - 10
            anchor = "end"

        # Wrap text to fit box width
        max_text_width = box.width - 20  # 10px padding on each side
        lines = wrap_text(box.text, max_text_width, box.text_size)

        # Calculate starting Y position (vertically centered)
        line_height = box.text_size * 1.2
        total_text_height = len(lines) * line_height
        text_y = box.y + (box.height - total_text_height) / 2 + box.text_size

        # Build <text> element with <tspan> for each line
        parts = [f'<text x="{text_x}" y="{text_y}" font-size="{box.text_size}" text-anchor="{anchor}" fill="#000000">']

        for i, line in enumerate(lines):
            dy = line_height if i > 0 else 0
            escaped_line = escape_xml(line)
            parts.append(f'  <tspan x="{text_x}" dy="{dy}">{escaped_line}</tspan>')

        parts.append("</text>")

        return "\n".join(parts)

    def _render_text_label(self, label: TextLabel) -> str:
        """
        Render standalone text label.

        Args:
            label: TextLabel data

        Returns:
            SVG <text> element
        """
        weight = "font-weight=\"bold\"" if label.font_weight == "bold" else ""
        escaped_text = escape_xml(label.text)

        return f'''<text
  x="{label.x}"
  y="{label.y}"
  font-size="{label.font_size}"
  text-anchor="{label.text_anchor}"
  fill="{label.fill_color}"
  {weight}>{escaped_text}</text>'''

    def _render_connection(self, conn: Connection) -> str:
        """
        Render connection arrow.

        Args:
            conn: Connection data

        Returns:
            SVG <line> or <path> element
        """
        from_x, from_y = conn.from_point.x, conn.from_point.y
        to_x, to_y = conn.to_point.x, conn.to_point.y

        # Determine marker (arrow head)
        marker_end = ""
        if conn.arrow_head:
            # Use marker_id based on color (simplified: use first marker)
            marker_end = 'marker-end="url(#arrow_0)"'

        if conn.connection_type == "straight":
            return f'''<line
  x1="{from_x}"
  y1="{from_y}"
  x2="{to_x}"
  y2="{to_y}"
  stroke="{conn.stroke_color}"
  stroke-width="{conn.stroke_width}"
  {marker_end} />'''

        # For curved/orthogonal, we would use <path> with bezier curves
        # Simplified for now: use straight lines
        return f'''<line
  x1="{from_x}"
  y1="{from_y}"
  x2="{to_x}"
  y2="{to_y}"
  stroke="{conn.stroke_color}"
  stroke-width="{conn.stroke_width}"
  {marker_end} />'''
