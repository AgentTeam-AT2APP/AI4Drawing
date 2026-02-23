"""
SVG rendering utilities.
"""

from typing import List


def escape_xml(text: str) -> str:
    """Escape special XML characters in text."""
    if not text:
        return ""
    return (text
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace("\"", "&quot;")
            .replace("'", "&apos;"))


def wrap_text(text: str, max_width: float, font_size: float = 13.0) -> List[str]:
    """
    Wrap text to fit within max_width.

    Simple word-wrapping algorithm:
    - Assumes average char width ≈ font_size * 0.6
    - Splits on spaces
    - Returns list of lines

    Args:
        text: Text to wrap
        max_width: Maximum width in pixels
        font_size: Font size in pixels

    Returns:
        List of text lines
    """
    if not text:
        return [""]

    # Estimate characters per line
    avg_char_width = font_size * 0.6
    max_chars = int(max_width / avg_char_width)

    if len(text) <= max_chars:
        return [text]

    # Word-wrapping
    words = text.split()
    lines = []
    current_line = []
    current_length = 0

    for word in words:
        word_length = len(word)

        # If adding this word exceeds max, start new line
        if current_length + word_length + len(current_line) > max_chars:
            if current_line:
                lines.append(" ".join(current_line))
                current_line = [word]
                current_length = word_length
            else:
                # Single word is too long, add it anyway
                lines.append(word)
                current_length = 0
        else:
            current_line.append(word)
            current_length += word_length

    # Add remaining words
    if current_line:
        lines.append(" ".join(current_line))

    return lines


def create_arrow_marker(marker_id: str, color: str = "#666666") -> str:
    """
    Create SVG arrow marker definition.

    Args:
        marker_id: Unique ID for this marker
        color: Arrow color (hex)

    Returns:
        SVG marker element as string
    """
    return f'''<marker
      id="{marker_id}"
      viewBox="0 0 10 10"
      refX="8"
      refY="5"
      markerWidth="6"
      markerHeight="6"
      orient="auto">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="{color}" />
    </marker>'''
