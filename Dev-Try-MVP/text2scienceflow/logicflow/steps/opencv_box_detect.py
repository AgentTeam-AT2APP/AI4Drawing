"""
Quick box detection using OpenCV contours.
Faster alternative to SAM for initial testing.
"""
from __future__ import annotations

import cv2
import numpy as np
from pathlib import Path
from typing import List, Dict


def detect_boxes_opencv(
    image_path: Path,
    min_area: int = 5000,
    max_boxes: int = 20,
) -> List[Dict]:
    """
    Simple box detection using OpenCV contours.
    Returns list of boxes in format: {"bbox": [x1, y1, x2, y2], "area": int}
    """
    img = cv2.imread(str(image_path))
    if img is None:
        raise ValueError(f"Cannot read image: {image_path}")

    h, w = img.shape[:2]

    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Apply adaptive threshold
    thresh = cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 11, 2
    )

    # Morphological operations to close gaps
    kernel = np.ones((5, 5), np.uint8)
    closed = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel, iterations=2)

    # Find contours
    contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # Extract bounding boxes
    boxes = []
    for cnt in contours:
        x, y, bw, bh = cv2.boundingRect(cnt)
        area = bw * bh

        if area < min_area:
            continue

        # Filter out boxes that are too close to image border (likely background)
        margin = 10
        if x < margin or y < margin or (x + bw) > (w - margin) or (y + bh) > (h - margin):
            # Allow if it's a significant box
            if area < w * h * 0.3:
                continue

        boxes.append({
            "bbox": [x, y, x + bw, y + bh],
            "area": area,
        })

    # Sort by area (descending) and take top_k
    boxes.sort(key=lambda b: b["area"], reverse=True)
    boxes = boxes[:max_boxes]

    return boxes, (w, h)
