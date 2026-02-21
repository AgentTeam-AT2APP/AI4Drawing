"""
Layout data structures for roadmap rendering.

These classes represent the visual layout of roadmap elements with coordinates.
"""

from typing import List, Optional, Literal
from pydantic import BaseModel, Field


class Point(BaseModel):
    """2D coordinate point."""
    x: float
    y: float


class Box(BaseModel):
    """Rectangular box with position and size."""

    x: float = Field(..., description="Left position")
    y: float = Field(..., description="Top position")
    width: float
    height: float

    # Visual properties
    fill_color: Optional[str] = Field(None, description="Fill color (hex)")
    stroke_color: Optional[str] = Field("#000000", description="Border color")
    stroke_width: float = Field(1.0, description="Border width")
    stroke_dasharray: Optional[str] = Field(None, description="Dash pattern (e.g., '5,5')")

    # Content
    text: Optional[str] = Field(None, description="Text label")
    text_size: float = Field(14.0, description="Font size")
    text_align: Literal["left", "center", "right"] = Field("center")

    # Metadata
    element_type: str = Field(..., description="Type: stage, item, group, etc.")
    element_id: str = Field(..., description="Unique identifier")


class TextLabel(BaseModel):
    """Standalone text label."""

    x: float
    y: float
    text: str
    font_size: float = 14.0
    font_weight: Literal["normal", "bold"] = "normal"
    text_anchor: Literal["start", "middle", "end"] = "middle"
    fill_color: str = "#000000"


class Connection(BaseModel):
    """Arrow/line connection between elements."""

    from_point: Point = Field(..., description="Start point")
    to_point: Point = Field(..., description="End point")

    # Visual properties
    stroke_color: str = "#666666"
    stroke_width: float = 1.5
    arrow_head: bool = Field(True, description="Show arrow head")

    # Style
    connection_type: Literal["straight", "curved", "orthogonal"] = "straight"

    # Metadata
    from_id: str = Field(..., description="Source element ID")
    to_id: str = Field(..., description="Target element ID")
    connection_category: str = Field(..., description="Category: internal, cross_column, stage")


class LayoutData(BaseModel):
    """Complete layout data for roadmap rendering."""

    # Canvas dimensions
    canvas_width: float
    canvas_height: float

    # Visual elements
    boxes: List[Box] = Field(default_factory=list, description="All boxes (stages, items, groups)")
    labels: List[TextLabel] = Field(default_factory=list, description="Standalone text labels")
    connections: List[Connection] = Field(default_factory=list, description="All arrows/connections")

    # Metadata
    title: str = Field(..., description="Roadmap title")
    roadmap_type: str = Field(default="academic_research")
