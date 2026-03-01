"""
Pydantic schemas for structured roadmap data extraction.

These schemas define the hierarchical structure of academic research roadmaps:
Roadmap → Stages → Columns → Groups → Items
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, ConfigDict, field_validator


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


class Connection(BaseModel):
    """Generic connection between nodes (flexible schema)."""

    from_node: str = Field(..., description="Source node ID")
    to_node: str = Field(..., description="Target node ID")
    relation_type: Optional[str] = Field(
        None,
        description="Relation type: sequential/dependency/hierarchy/parallel"
    )
    label: Optional[str] = Field(None, description="Connection label")

    @field_validator("from_node", "to_node")
    def validate_node_id(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Node ID cannot be empty")
        return v


class FlexibleRoadmap(BaseModel):
    """Flexible roadmap structure (v2.0)."""

    title: str = Field(..., description="Roadmap title")
    structure_type: str = Field(
        ...,
        description="Structure type: linear_flow/layered/parallel/three_column/"
                    "radial/matrix/custom"
    )
    description: Optional[str] = Field(None, description="Overall description")

    # Flexible payload
    data: Dict[str, Any] = Field(
        ...,
        description="Structured data organized per structure_type"
    )

    connections: List[Connection] = Field(
        default_factory=list,
        description="Connections between nodes"
    )

    @field_validator("data")
    def validate_data_not_empty(cls, v: Dict[str, Any]) -> Dict[str, Any]:
        if not v or len(v) == 0:
            raise ValueError("data字段不能为空")
        return v

    @field_validator("connections")
    def validate_connection_references(cls, v: List[Connection], info):
        if not v:
            return v

        data = info.data.get("data", {})
        all_ids = cls._collect_all_ids(data)
        id_set = set(all_ids)

        for conn in v:
            if conn.from_node not in id_set:
                raise ValueError(f"连接引用了不存在的节点：{conn.from_node}")
            if conn.to_node not in id_set:
                raise ValueError(f"连接引用了不存在的节点：{conn.to_node}")

        return v

    @staticmethod
    def _collect_all_ids(data: Dict[str, Any]) -> List[str]:
        """Recursively collect all 'id' values (keeps duplicates)."""
        ids: List[str] = []

        def traverse(obj):
            if isinstance(obj, dict):
                if "id" in obj:
                    ids.append(obj["id"])
                for value in obj.values():
                    traverse(value)
            elif isinstance(obj, list):
                for item in obj:
                    traverse(item)

        traverse(data)
        return ids

    def validate_id_uniqueness(self) -> None:
        """Validate ID uniqueness across all nodes."""
        all_ids = self._collect_all_ids(self.data)
        seen = set()
        duplicates = set()
        for node_id in all_ids:
            if node_id in seen:
                duplicates.add(node_id)
            else:
                seen.add(node_id)
        if duplicates:
            raise ValueError(f"发现重复ID: {sorted(duplicates)}")
