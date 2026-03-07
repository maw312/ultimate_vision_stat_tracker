from __future__ import annotations

from collections import Counter, defaultdict
from typing import Dict, List

from src.events import Event
from src.track import Track


def aggregate_player_touches(events: List[Event]) -> Dict[int, int]:
    counter = Counter()
    for event in events:
        if event.event_type == "touch":
            counter[event.track_id] += 1
    return dict(counter)


def summarize_possessions(events: List[Event]) -> Dict[str, float]:
    """
    Placeholder for team-level statistics. Currently just counts total events.
    """
    totals = defaultdict(int)
    for event in events:
        totals[event.event_type] += 1
    return dict(totals)


def build_summary(events: List[Event], tracks_by_frame: Dict[int, List[Track]]) -> Dict:
    return {
        "player_touches": aggregate_player_touches(events),
        "events": [event.__dict__ for event in events],
        "frames_tracked": len(tracks_by_frame),
    }
