"""
Three-column vertical template for academic research roadmaps.

Layout structure:
- Stages stack vertically
- Each stage has 3 columns: left (stages/background), center (research content with groups), right (methods)
- Center column contains dashed-box groups
- Arrows connect items within and across columns
"""

from typing import List, Dict, Tuple
from extractors.schemas import Roadmap, Stage, CenterGroup, RoadmapItem
from .base_template import BaseTemplate
from .layout_data import LayoutData, Box, TextLabel, Connection, Point


class ThreeColumnVerticalTemplate(BaseTemplate):
    """Three-column vertical layout template for academic roadmaps."""

    # Default layout constants
    DEFAULT_CONFIG = {
        "canvas_margin": 40,
        "stage_spacing": 60,  # Vertical spacing between stages
        "stage_padding": 20,  # Padding inside each stage
        "column_spacing": 40,  # Horizontal spacing between columns
        "item_height": 50,    # Height of each item box
        "item_spacing": 15,   # Vertical spacing between items
        "group_padding": 15,  # Padding inside dashed groups
        "group_spacing": 20,  # Vertical spacing between groups
        "left_column_width": 180,
        "center_column_width": 400,
        "right_column_width": 150,
        "title_height": 60,
        "title_font_size": 24,
        "stage_title_font_size": 16,
        "item_font_size": 13,
    }

    def __init__(self, **config):
        """Initialize with default config merged with user config."""
        merged_config = {**self.DEFAULT_CONFIG, **config}
        super().__init__(**merged_config)

    def calculate_layout(self, roadmap: Roadmap) -> LayoutData:
        """
        Calculate complete layout for roadmap.

        Returns LayoutData with all positioned elements.
        """
        # Initialize containers
        boxes: List[Box] = []
        labels: List[TextLabel] = []
        connections: List[Connection] = []

        # Calculate canvas dimensions
        canvas_width, canvas_height = self._calculate_canvas_size(roadmap)

        # Current Y position (starts after title)
        current_y = self._get_config("canvas_margin") + self._get_config("title_height")

        # Add title
        labels.append(TextLabel(
            x=canvas_width / 2,
            y=self._get_config("canvas_margin") + 20,
            text=roadmap.title,
            font_size=self._get_config("title_font_size"),
            font_weight="bold",
            text_anchor="middle"
        ))

        # Track item positions for connection generation
        item_positions: Dict[str, Point] = {}  # Maps element_id to center point

        # Process each stage
        for stage in sorted(roadmap.stages, key=lambda s: s.position):
            stage_boxes, stage_labels, stage_positions, stage_height = self._layout_stage(
                stage, current_y
            )

            boxes.extend(stage_boxes)
            labels.extend(stage_labels)
            item_positions.update(stage_positions)

            # Move to next stage
            current_y += stage_height + self._get_config("stage_spacing")

        # Generate connections
        stage_connections = self._generate_connections(roadmap, item_positions)
        connections.extend(stage_connections)

        return LayoutData(
            canvas_width=canvas_width,
            canvas_height=canvas_height,
            boxes=boxes,
            labels=labels,
            connections=connections,
            title=roadmap.title,
            roadmap_type=roadmap.roadmap_type
        )

    def _calculate_canvas_size(self, roadmap: Roadmap) -> Tuple[float, float]:
        """Calculate required canvas dimensions."""
        margin = self._get_config("canvas_margin")
        title_height = self._get_config("title_height")
        stage_spacing = self._get_config("stage_spacing")

        # Width: margins + 3 columns + 2 spacings
        width = (
            2 * margin +
            self._get_config("left_column_width") +
            self._get_config("center_column_width") +
            self._get_config("right_column_width") +
            2 * self._get_config("column_spacing")
        )

        # Height: calculate based on actual stage content
        total_stage_height = 0
        for stage in roadmap.stages:
            stage_height = self._estimate_stage_height(stage)
            total_stage_height += stage_height

        height = (
            2 * margin +
            title_height +
            total_stage_height +
            (len(roadmap.stages) - 1) * stage_spacing
        )

        return width, height

    def _estimate_stage_height(self, stage: Stage) -> float:
        """Estimate the height needed for a stage based on its content."""
        stage_padding = self._get_config("stage_padding")
        item_height = self._get_config("item_height")
        item_spacing = self._get_config("item_spacing")
        group_padding = self._get_config("group_padding")
        group_spacing = self._get_config("group_spacing")

        # Calculate left column height
        left_height = len(stage.left_column.items) * (item_height + item_spacing) if stage.left_column.items else 0

        # Calculate center column height (with groups)
        center_height = 0
        for group in stage.center_column.groups:
            group_items_height = len(group.items) * (item_height + item_spacing)
            group_height = group_items_height + 2 * group_padding
            center_height += group_height + group_spacing

        # Calculate right column height
        right_height = len(stage.right_column.items) * (item_height + item_spacing) if stage.right_column.items else 0

        # Stage height is max of all columns plus padding
        content_height = max(left_height, center_height, right_height)
        return content_height + 2 * stage_padding

    def _layout_stage(
        self, stage: Stage, start_y: float
    ) -> Tuple[List[Box], List[TextLabel], Dict[str, Point], float]:
        """
        Layout a single stage with 3 columns.

        Returns:
            - boxes: All boxes in this stage
            - labels: All labels in this stage
            - item_positions: Map of element_id -> center Point
            - stage_height: Total height of this stage
        """
        boxes: List[Box] = []
        labels: List[TextLabel] = []
        positions: Dict[str, Point] = {}

        margin = self._get_config("canvas_margin")
        stage_padding = self._get_config("stage_padding")
        column_spacing = self._get_config("column_spacing")

        # Column X positions
        left_x = margin
        center_x = left_x + self._get_config("left_column_width") + column_spacing
        right_x = center_x + self._get_config("center_column_width") + column_spacing

        # Layout each column
        left_boxes, left_labels, left_positions, left_height = self._layout_column_items(
            stage.left_column.items,
            f"{stage.id}_left",
            left_x,
            start_y + stage_padding,
            self._get_config("left_column_width")
        )

        center_boxes, center_labels, center_positions, center_height = self._layout_center_column(
            stage.center_column.groups,
            stage.id,
            center_x,
            start_y + stage_padding,
            self._get_config("center_column_width")
        )

        right_boxes, right_labels, right_positions, right_height = self._layout_column_items(
            stage.right_column.items,
            f"{stage.id}_right",
            right_x,
            start_y + stage_padding,
            self._get_config("right_column_width")
        )

        # Determine stage height (max of all columns)
        content_height = max(left_height, center_height, right_height)
        stage_height = content_height + 2 * stage_padding

        # Add stage background box
        stage_box_width = (
            self._get_config("left_column_width") +
            self._get_config("center_column_width") +
            self._get_config("right_column_width") +
            2 * column_spacing
        )

        boxes.append(Box(
            x=margin,
            y=start_y,
            width=stage_box_width,
            height=stage_height,
            fill_color=stage.color,
            stroke_color="#cccccc",
            stroke_width=1.0,
            element_type="stage",
            element_id=stage.id
        ))

        # Add stage title label
        labels.append(TextLabel(
            x=margin + stage_box_width / 2,
            y=start_y - 10,
            text=stage.title,
            font_size=self._get_config("stage_title_font_size"),
            font_weight="bold",
            text_anchor="middle"
        ))

        # Collect all elements
        boxes.extend(left_boxes)
        boxes.extend(center_boxes)
        boxes.extend(right_boxes)

        labels.extend(left_labels)
        labels.extend(center_labels)
        labels.extend(right_labels)

        positions.update(left_positions)
        positions.update(center_positions)
        positions.update(right_positions)

        return boxes, labels, positions, stage_height

    def _layout_column_items(
        self,
        items: List[RoadmapItem],
        id_prefix: str,
        x: float,
        start_y: float,
        width: float
    ) -> Tuple[List[Box], List[TextLabel], Dict[str, Point], float]:
        """Layout simple column items (left/right columns)."""
        boxes: List[Box] = []
        labels: List[TextLabel] = []
        positions: Dict[str, Point] = {}

        item_height = self._get_config("item_height")
        item_spacing = self._get_config("item_spacing")

        current_y = start_y

        for idx, item in enumerate(items):
            item_id = f"{id_prefix}.{idx}"

            # Add item box
            boxes.append(Box(
                x=x,
                y=current_y,
                width=width,
                height=item_height,
                fill_color="#ffffff",
                stroke_color="#666666",
                stroke_width=1.0,
                text=item.label,
                text_size=self._get_config("item_font_size"),
                text_align="center",
                element_type="item",
                element_id=item_id
            ))

            # Record center position
            positions[item_id] = Point(
                x=x + width / 2,
                y=current_y + item_height / 2
            )

            current_y += item_height + item_spacing

        total_height = len(items) * (item_height + item_spacing) if items else 0

        return boxes, labels, positions, total_height

    def _layout_center_column(
        self,
        groups: List[CenterGroup],
        stage_id: str,
        x: float,
        start_y: float,
        width: float
    ) -> Tuple[List[Box], List[TextLabel], Dict[str, Point], float]:
        """Layout center column with dashed-box groups."""
        boxes: List[Box] = []
        labels: List[TextLabel] = []
        positions: Dict[str, Point] = {}

        group_spacing = self._get_config("group_spacing")
        group_padding = self._get_config("group_padding")
        item_height = self._get_config("item_height")
        item_spacing = self._get_config("item_spacing")

        current_y = start_y

        for group in groups:
            group_start_y = current_y
            group_item_y = current_y + group_padding

            # Layout items within group
            for idx, item in enumerate(group.items):
                item_id = f"center.{group.id}.{idx}"

                boxes.append(Box(
                    x=x + group_padding,
                    y=group_item_y,
                    width=width - 2 * group_padding,
                    height=item_height,
                    fill_color="#ffffff",
                    stroke_color="#666666",
                    stroke_width=1.0,
                    text=item.label,
                    text_size=self._get_config("item_font_size"),
                    text_align="center",
                    element_type="item",
                    element_id=item_id
                ))

                positions[item_id] = Point(
                    x=x + width / 2,
                    y=group_item_y + item_height / 2
                )

                group_item_y += item_height + item_spacing

            # Calculate group box height
            group_content_height = len(group.items) * (item_height + item_spacing)
            group_height = group_content_height + 2 * group_padding

            # Add dashed group box
            boxes.append(Box(
                x=x,
                y=group_start_y,
                width=width,
                height=group_height,
                fill_color=None,
                stroke_color="#999999",
                stroke_width=1.5,
                stroke_dasharray="5,5",
                element_type="group",
                element_id=group.id
            ))

            # Add group title if exists
            if group.title:
                labels.append(TextLabel(
                    x=x + 10,
                    y=group_start_y + 12,
                    text=group.title,
                    font_size=11,
                    font_weight="bold",
                    text_anchor="start",
                    fill_color="#666666"
                ))

            current_y = group_start_y + group_height + group_spacing

        total_height = current_y - start_y

        return boxes, labels, positions, total_height

    def _generate_connections(
        self, roadmap: Roadmap, positions: Dict[str, Point]
    ) -> List[Connection]:
        """Generate all connection arrows."""
        connections: List[Connection] = []

        for stage in roadmap.stages:
            # Internal flow within center column groups
            for group in stage.center_column.groups:
                for flow in group.internal_flow:
                    from_id = f"center.{group.id}.{flow.from_}"
                    to_id = f"center.{group.id}.{flow.to}"

                    if from_id in positions and to_id in positions:
                        connections.append(Connection(
                            from_point=positions[from_id],
                            to_point=positions[to_id],
                            stroke_color="#666666",
                            stroke_width=1.5,
                            arrow_head=True,
                            connection_type="straight",
                            from_id=from_id,
                            to_id=to_id,
                            connection_category="internal"
                        ))

            # Cross-column connections
            for conn in stage.cross_column_connections:
                # Parse references like "left.0", "center.G1.0", "right.0"
                from_id = self._resolve_reference(conn.from_, stage.id)
                to_id = self._resolve_reference(conn.to, stage.id)

                if from_id in positions and to_id in positions:
                    connections.append(Connection(
                        from_point=positions[from_id],
                        to_point=positions[to_id],
                        stroke_color="#888888",
                        stroke_width=1.5,
                        arrow_head=True,
                        connection_type="straight",
                        from_id=from_id,
                        to_id=to_id,
                        connection_category="cross_column"
                    ))

        # Stage-to-stage connections
        for conn in roadmap.stage_connections:
            # For stage connections, we'll connect the bottom-center of from_stage
            # to the top-center of to_stage (simplified for now)
            # This would require tracking stage bounding boxes, which we'll add later
            pass

        return connections

    def _resolve_reference(self, ref: str, stage_id: str) -> str:
        """
        Resolve column reference to item_id.

        Examples:
            "left.0" -> "S1_left.0"
            "center.G1.0" -> "center.G1.0"
            "right.0" -> "S1_right.0"
        """
        if ref.startswith("left."):
            idx = ref.split(".")[1]
            return f"{stage_id}_left.{idx}"
        elif ref.startswith("right."):
            idx = ref.split(".")[1]
            return f"{stage_id}_right.{idx}"
        elif ref.startswith("center."):
            # Already in correct format
            return ref
        else:
            return ref
