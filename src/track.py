from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Tuple

import numpy as np


BBox = Tuple[float, float, float, float]


@dataclass
class Track:
    track_id: int
    bbox: BBox
    class_id: int
    confidence: float
    last_seen: int
    hits: int = 0
    history: List[BBox] = field(default_factory=list)

    def update(self, bbox: BBox, frame_idx: int, confidence: float) -> None:
        self.bbox = bbox
        self.confidence = confidence
        self.last_seen = frame_idx
        self.hits += 1
        self.history.append(bbox)


def _iou(box_a: BBox, box_b: BBox) -> float:
    ax1, ay1, ax2, ay2 = box_a
    bx1, by1, bx2, by2 = box_b
    inter_x1, inter_y1 = max(ax1, bx1), max(ay1, by1)
    inter_x2, inter_y2 = min(ax2, bx2), min(ay2, by2)
    inter_w, inter_h = max(0.0, inter_x2 - inter_x1), max(0.0, inter_y2 - inter_y1)
    inter_area = inter_w * inter_h
    if inter_area == 0:
        return 0.0
    area_a = (ax2 - ax1) * (ay2 - ay1)
    area_b = (bx2 - bx1) * (by2 - by1)
    union = area_a + area_b - inter_area
    return inter_area / union if union > 0 else 0.0


class SimpleTracker:
    """
    Minimal tracker intended as a placeholder for ByteTrack integration.
    """

    def __init__(self, iou_threshold: float = 0.3, max_age: int = 30):
        self.iou_threshold = iou_threshold
        self.max_age = max_age
        self.next_id = 1
        self.tracks: Dict[int, Track] = {}

    def update(self, detections: List[Dict], frame_idx: int) -> List[Track]:
        matched_ids = set()
        for det in detections:
            bbox: BBox = tuple(det["bbox"])  # type: ignore
            cls = int(det.get("class_id", -1))
            conf = float(det.get("confidence", 0.0))

            best_track_id = None
            best_iou = 0.0
            for track_id, track in self.tracks.items():
                iou = _iou(track.bbox, bbox)
                if iou > best_iou:
                    best_iou, best_track_id = iou, track_id

            if best_iou >= self.iou_threshold and best_track_id is not None:
                track = self.tracks[best_track_id]
                track.update(bbox, frame_idx, conf)
                matched_ids.add(best_track_id)
            else:
                new_track = Track(track_id=self.next_id, bbox=bbox, class_id=cls, confidence=conf, last_seen=frame_idx)
                new_track.history.append(bbox)
                self.tracks[self.next_id] = new_track
                matched_ids.add(self.next_id)
                self.next_id += 1

        # Mark old tracks and prune
        dead_ids = [tid for tid, t in self.tracks.items() if frame_idx - t.last_seen > self.max_age]
        for dead_id in dead_ids:
            self.tracks.pop(dead_id, None)

        return list(self.tracks.values())


def run_tracking(detections: List[Dict]) -> Dict[int, List[Track]]:
    """
    Convert frame-level detections into track histories keyed by frame index.
    """
    tracker = SimpleTracker()
    tracks_by_frame: Dict[int, List[Track]] = {}
    for frame_idx, frame_dets in enumerate(detections):
        tracks = tracker.update(frame_dets.get("detections", []), frame_idx)
        tracks_by_frame[frame_idx] = tracks
    return tracks_by_frame
