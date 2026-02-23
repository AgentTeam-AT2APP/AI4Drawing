"""
Pydantic schemas for structured roadmap data extraction.

These schemas define the hierarchical structure of academic research roadmaps:
Roadmap → Stages → Columns → Groups → Items
"""

from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict


class RoadmapItem(BaseModel):
    """Individual item within a roadmap (node/module)."""

    label: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="Display label for the item"
    )
    description: Optional[str] = Field(
        None,
        description="Optional detailed description"
    )


class InternalFlow(BaseModel):
    """Flow connection between items within a group."""

    from_: int = Field(
        ...,
        alias="from",
        ge=0,
        description="Source item index within the group"
    )
    to: int = Field(
        ...,
        ge=0,
        description="Target item index within the group"
    )

    model_config = ConfigDict(populate_by_name=True)


class ColumnItems(BaseModel):
    """Simple column (left/right) containing a list of items."""

    title: str = Field(
        ...,
        description="Column title (e.g., '基本思路', '研究方法')"
    )
    items: List[RoadmapItem] = Field(
        default_factory=list,
        description="List of items in this column"
    )


class CenterGroup(BaseModel):
    """Group of items within center column (dashed box)."""

    id: str = Field(
        ...,
        description="Unique identifier for this group (e.g., 'G1', 'G2_1')"
    )
    title: Optional[str] = Field(
        None,
        description="Optional group title"
    )
    items: List[RoadmapItem] = Field(
        ...,
        min_length=1,
        description="Items within this group"
    )
    internal_flow: List[InternalFlow] = Field(
        default_factory=list,
        description="Flow connections between items in this group"
    )


class CenterColumn(BaseModel):
    """Center column containing multiple groups (dashed boxes)."""

    title: str = Field(
        ...,
        description="Column title (e.g., '研究内容', '研究思路')"
    )
    groups: List[CenterGroup] = Field(
        ...,
        min_length=1,
        description="Groups (dashed boxes) in this column"
    )


class CrossColumnConnection(BaseModel):
    """Connection between items across different columns within a stage."""

    from_: str = Field(
        ...,
        alias="from",
        description="Source reference (e.g., 'left.0', 'center.G1.0')"
    )
    to: str = Field(
        ...,
        description="Target reference (e.g., 'right.0', 'center.G1.2')"
    )

    model_config = ConfigDict(populate_by_name=True)


class Stage(BaseModel):
    """Individual stage in the research roadmap."""

    id: str = Field(
        ...,
        description="Unique stage identifier (e.g., 'S1', 'S2')"
    )
    title: str = Field(
        ...,
        description="Stage title (e.g., '理论框架奠定基础')"
    )
    color: str = Field(
        ...,
        pattern=r"^#[0-9a-fA-F]{6}$",
        description="Stage background color (hex format)"
    )
    position: int = Field(
        ...,
        ge=1,
        description="Vertical position in the roadmap (1-based)"
    )
    left_column: ColumnItems = Field(
        ...,
        description="Left column (e.g., '基本思路')"
    )
    center_column: CenterColumn = Field(
        ...,
        description="Center column with grouped research content"
    )
    right_column: ColumnItems = Field(
        ...,
        description="Right column (e.g., '研究方法')"
    )
    cross_column_connections: List[CrossColumnConnection] = Field(
        default_factory=list,
        description="Arrows connecting items across columns"
    )


class StageConnection(BaseModel):
    """Connection between stages (vertical flow in roadmap)."""

    from_: str = Field(
        ...,
        alias="from",
        description="Source stage ID (e.g., 'S1')"
    )
    to: str = Field(
        ...,
        description="Target stage ID (e.g., 'S2')"
    )
    type: str = Field(
        default="vertical",
        description="Connection type (typically 'vertical')"
    )

    model_config = ConfigDict(populate_by_name=True)


class Roadmap(BaseModel):
    """Complete academic research roadmap."""

    title: str = Field(
        ...,
        description="Roadmap title (e.g., '生成式AI+作业设计与评价【技术路线图】')"
    )
    roadmap_type: str = Field(
        default="academic_research",
        description="Type of roadmap"
    )
    stages: List[Stage] = Field(
        ...,
        min_length=1,
        description="Research stages in vertical sequence"
    )
    stage_connections: List[StageConnection] = Field(
        default_factory=list,
        description="Connections between stages"
    )
