from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Dict, List, Optional


DEFAULT_CANVAS = {"width": 1200, "height": 700}


def _get_image_size(image_path: Path) -> Dict[str, int]:
    try:
        from PIL import Image

        with Image.open(image_path) as img:
            w, h = img.size
            return {"width": int(w), "height": int(h)}
    except Exception:
        return DEFAULT_CANVAS.copy()


def _try_boxlib(boxlib_path: Path, logic_graph: Dict) -> Optional[Dict]:
    try:
        data = json.loads(boxlib_path.read_text(encoding="utf-8"))
    except Exception:
        return None

    image_size = data.get("image_size") or {}
    canvas = {
        "width": int(image_size.get("width", DEFAULT_CANVAS["width"])),
        "height": int(image_size.get("height", DEFAULT_CANVAS["height"])),
    }

    boxes = data.get("boxes") or []
    nodes: List[Dict] = logic_graph.get("nodes", [])

    items = []
    for idx, box in enumerate(boxes):
        node_label = box.get("label", "")
        if idx < len(nodes):
            node_label = nodes[idx].get("label", node_label)
        items.append({
            "id": box.get("label", f"AF{idx:02d}"),
            "label": node_label,
            "role": nodes[idx].get("role", "") if idx < len(nodes) else "",
            "bbox": [box.get("x1", 0), box.get("y1", 0), box.get("x2", 0), box.get("y2", 0)],
        })

    if not items:
        raise RuntimeError("boxlib.json parsed but produced no layout items.")

    return {"canvas": canvas, "items": items}


def _try_sam_detection(image_path: Path, logic_graph: Dict, checkpoint: str = "sam_b.pt") -> Optional[Dict]:
    """
    Use ultralytics SAM to detect boxes directly from image.
    Fallback when boxlib.json is not available.
    """
    # Dynamically import SAM tools from paper2figure workflow
    try:
        # Navigate from logicflow/steps/ -> text2scienceflow/ppt/dataflow_agent
        _text2science_root = Path(__file__).resolve().parent.parent.parent
        _dataflow_root = _text2science_root / "ppt" / "dataflow_agent"
        if not _dataflow_root.exists():
            raise ImportError(f"dataflow_agent path not found: {_dataflow_root}")
        if str(_dataflow_root) not in sys.path:
            sys.path.insert(0, str(_dataflow_root))
        from toolkits.imtool.sam_tool import segment_layout_boxes  # type: ignore
    except ImportError as e:
        print(f"[layout_from_image] Warning: Cannot import sam_tool ({e}), SAM detection unavailable.")
        return None

    if not image_path.exists():
        return None

    # Get image size
    img_size = _get_image_size(image_path)
    canvas = {"width": img_size["width"], "height": img_size["height"]}

    # Create temporary output dir for SAM crops
    output_dir = image_path.parent / "sam_detection"
    output_dir.mkdir(parents=True, exist_ok=True)

    # Run SAM detection
    try:
        items = segment_layout_boxes(
            image_path=str(image_path),
            output_dir=str(output_dir),
            checkpoint=checkpoint,
            device="cpu",
            min_area=200,
            min_score=0.0,
            iou_threshold=0.3,
            top_k=20,
            nms_by="bbox",
        )
    except Exception as e:
        print(f"[layout_from_image] SAM detection failed: {e}")
        return None

    if not items:
        return None

    # Convert SAM items to layout_plan format
    nodes: List[Dict] = logic_graph.get("nodes", [])
    layout_items = []

    for idx, item in enumerate(items):
        bbox = item.get("bbox")
        if not bbox or len(bbox) != 4:
            continue

        # Convert normalized bbox [0,1] to pixel coordinates
        x1n, y1n, x2n, y2n = bbox
        x1 = int(round(x1n * canvas["width"]))
        y1 = int(round(y1n * canvas["height"]))
        x2 = int(round(x2n * canvas["width"]))
        y2 = int(round(y2n * canvas["height"]))

        # Get label from logic_graph nodes if available
        node_label = f"Box{idx+1:02d}"
        node_role = ""
        if idx < len(nodes):
            node_label = nodes[idx].get("label", node_label)
            node_role = nodes[idx].get("role", "")

        layout_items.append({
            "id": f"SAM{idx:02d}",
            "label": node_label,
            "role": node_role,
            "bbox": [x1, y1, x2, y2],
        })

    if not layout_items:
        return None

    print(f"[layout_from_image] SAM detected {len(layout_items)} boxes from image.")
    return {"canvas": canvas, "items": layout_items}


def build_layout_plan(
    image_path: Path,
    logic_graph: Dict,
    boxlib_path: Optional[Path] = None,
    use_sam_fallback: bool = True,
    sam_checkpoint: str = "sam_b.pt",
) -> Dict:
    """
    Derive layout_plan from draft image.

    Priority:
    1. boxlib.json (if available from AutoFigure-Edit)
    2. SAM detection (if use_sam_fallback=True)
    3. Error (no fallback)
    """
    # Try boxlib.json first
    if boxlib_path and boxlib_path.exists():
        try:
            result = _try_boxlib(boxlib_path, logic_graph)
            print(f"[layout_from_image] Using boxlib.json with {len(result.get('items', []))} items.")
            return result
        except Exception as e:
            print(f"[layout_from_image] boxlib.json parsing failed: {e}")

    # Fallback to SAM detection
    if use_sam_fallback:
        result = _try_sam_detection(image_path, logic_graph, checkpoint=sam_checkpoint)
        if result:
            return result

    raise RuntimeError(
        "Cannot build layout_plan: boxlib.json unavailable and SAM detection failed/disabled."
    )
