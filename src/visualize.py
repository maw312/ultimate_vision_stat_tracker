from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Sequence

import cv2
import matplotlib.pyplot as plt
import numpy as np


def draw_detections_on_frame(frame: np.ndarray, detections: Sequence[Dict]) -> np.ndarray:
    """
    Overlay bounding boxes on a frame.
    """
    output = frame.copy()
    for det in detections:
        x1, y1, x2, y2 = [int(v) for v in det["bbox"]]
        label = str(det.get("class_id", "obj"))
        cv2.rectangle(output, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(output, label, (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1, cv2.LINE_AA)
    return output


def save_detection_preview(image_path: Path, detections: Sequence[Dict], output_path: Path) -> None:
    frame = cv2.imread(str(image_path))
    if frame is None:
        raise ValueError(f"Could not read frame at {image_path}")
    annotated = draw_detections_on_frame(frame, detections)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(output_path), annotated)


def plot_trajectories(tracks: Dict[int, List]) -> None:
    """
    Plot simple trajectories per track id.
    """
    plt.figure(figsize=(8, 6))
    for track_id, track_list in tracks.items():
        centers = []
        for track in track_list:
            x1, y1, x2, y2 = track.bbox
            centers.append(((x1 + x2) / 2, (y1 + y2) / 2))
        if centers:
            xs, ys = zip(*centers)
            plt.plot(xs, ys, label=f"track {track_id}")
    plt.legend()
    plt.xlabel("x")
    plt.ylabel("y")
    plt.title("Trajectories")
    plt.tight_layout()
    plt.show()
