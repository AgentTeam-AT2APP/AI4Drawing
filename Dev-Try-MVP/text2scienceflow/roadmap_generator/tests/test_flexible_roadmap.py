"""
Tests for FlexibleRoadmap schema.
"""

import pytest
from pydantic import ValidationError

from extractors.schemas import FlexibleRoadmap


def test_linear_flow():
    data = {
        "title": "测试流程",
        "structure_type": "linear_flow",
        "data": {
            "steps": [
                {"id": "S1", "name": "步骤1"},
                {"id": "S2", "name": "步骤2"},
            ]
        },
        "connections": [
            {"from_node": "S1", "to_node": "S2"}
        ]
    }

    roadmap = FlexibleRoadmap(**data)
    assert roadmap.structure_type == "linear_flow"
    assert len(roadmap.data["steps"]) == 2


def test_duplicate_id_detection():
    data = {
        "title": "测试",
        "structure_type": "linear_flow",
        "data": {
            "steps": [
                {"id": "S1", "name": "步骤1"},
                {"id": "S1", "name": "步骤2"},
            ]
        },
        "connections": []
    }

    roadmap = FlexibleRoadmap(**data)
    with pytest.raises(ValueError, match="发现重复ID"):
        roadmap.validate_id_uniqueness()


def test_invalid_connection_reference():
    data = {
        "title": "测试",
        "structure_type": "linear_flow",
        "data": {"steps": [{"id": "S1", "name": "步骤1"}]},
        "connections": [
            {"from_node": "S1", "to_node": "S99"}
        ]
    }

    with pytest.raises(ValidationError):
        FlexibleRoadmap(**data)
