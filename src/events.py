from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List

from src.track import Track

REVIEW_THRESHOLD = 0.6


@dataclass
class Event:
    event_type: str
    frame_idx: int
    track_id: int
    metadata: Dict = field(default_factory=dict)
    confidence: float = 1.0
    needs_review: bool = False


def _derive_event_confidence(track: Track) -> float:
    """
    Derives a confidence score from track state.
    Combines YOLO detection confidence with track stability (number of hits).
    """
    stability = min(track.hits / 5.0, 1.0)
    return round(track.confidence * 0.7 + stability * 0.3, 3)


def infer_events_from_tracks(tracks_by_frame: Dict[int, List[Track]]) -> List[Event]:
    """
    Placeholder event inference that flags a 'touch' whenever a new track appears.
    Confidence is derived from YOLO score and track stability.
    """
    events: List[Event] = []
    seen_ids: Dict[int, Track] = {}
    for frame_idx, tracks in tracks_by_frame.items():
        for track in tracks:
            if track.track_id not in seen_ids:
                seen_ids[track.track_id] = track
                confidence = _derive_event_confidence(track)
                x1, y1, x2, y2 = track.bbox
                events.append(
                    Event(
                        event_type="touch",
                        frame_idx=frame_idx,
                        track_id=track.track_id,
                        metadata={"bbox": [x1, y1, x2, y2]},
                        confidence=confidence,
                        needs_review=confidence < REVIEW_THRESHOLD,
                    )
                )
    return events
