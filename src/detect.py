from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Sequence

import numpy as np

try:
    from ultralytics import YOLO
except ImportError as exc:  # pragma: no cover - dependency hint
    raise ImportError("Ultralytics not installed. Add it to requirements and install dependencies.") from exc


Detection = Dict[str, Any]

# COCO class 0 = person. Only track persons, ignore everything else.
PERSON_CLASS_ID = 0

# Minimum YOLO confidence to accept a detection. Higher = fewer false positives.
DEFAULT_CONF = 0.45


def load_model(weights: str | Path = "yolov8n.pt") -> YOLO:
    return YOLO(str(weights))


def detect_frames(
    model: YOLO,
    image_paths: Sequence[Path],
    conf: float = DEFAULT_CONF,
    person_only: bool = True,
) -> List[Detection]:
    """
    Run detection over a list of images and return lightweight results.
    By default only returns person detections (COCO class 0).
    """
    results: List[Detection] = []
    for img_path in image_paths:
        prediction = model(str(img_path), conf=conf, classes=[PERSON_CLASS_ID] if person_only else None)[0]
        frame_boxes = []
        for box in prediction.boxes:
            x1, y1, x2, y2 = box.xyxy[0].tolist()
            frame_boxes.append(
                {
                    "bbox": [float(x1), float(y1), float(x2), float(y2)],
                    "confidence": float(box.conf),
                    "class_id": int(box.cls),
                }
            )
        results.append({"frame": img_path.name, "detections": frame_boxes})
    return results


def detect_in_folder(
    model: YOLO,
    folder: Path,
    conf: float = DEFAULT_CONF,
    person_only: bool = True,
) -> List[Detection]:
    image_paths = sorted([p for p in folder.iterdir() if p.suffix.lower() in {".jpg", ".png", ".jpeg"}])
    if not image_paths:
        raise ValueError(f"No images found in {folder}")
    return detect_frames(model, image_paths, conf=conf, person_only=person_only)


def detections_to_numpy(detections: List[Detection]) -> np.ndarray:
    """
    Convert detection dicts to a simple numpy array for downstream processing.
    shape: (N, 6) -> frame_idx, x1, y1, x2, y2, class_id
    """
    rows = []
    for frame_idx, detection in enumerate(detections):
        for det in detection["detections"]:
            x1, y1, x2, y2 = det["bbox"]
            rows.append([frame_idx, x1, y1, x2, y2, det["class_id"]])
    return np.asarray(rows, dtype=float)
