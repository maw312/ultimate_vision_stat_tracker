from __future__ import annotations

import sys
import traceback
from pathlib import Path

# Ensure project root is on the path regardless of working directory.
_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from src.detect import detect_in_folder, load_model  # noqa: E402
from src.events import infer_events_from_tracks  # noqa: E402
from src.extract_frames import extract_frames  # noqa: E402
from src.stats import build_summary  # noqa: E402
from src.track import run_tracking  # noqa: E402

from backend.api.database import (  # noqa: E402
    insert_events,
    insert_stats,
    update_job_status,
)

JOBS_DATA_DIR = _ROOT / "data" / "jobs"


def run_pipeline(job_id: str, video_path: Path, db_path: Path, stride: int = 3) -> None:
    """
    Full CV pipeline: extract frames → detect → track → events → stats.
    Persists results to SQLite and updates job progress at each stage.
    """
    frames_dir = JOBS_DATA_DIR / job_id / "frames"

    try:
        # ── Stage 1: Extract frames ───────────────────────────────────────────
        update_job_status(db_path, job_id, "processing", 0)
        extract_frames(video_path, frames_dir, stride=stride)
        update_job_status(db_path, job_id, "processing", 10)

        # ── Stage 2: Detect ───────────────────────────────────────────────────
        model = load_model()
        raw_detections = detect_in_folder(model, frames_dir)
        update_job_status(db_path, job_id, "processing", 40)

        # ── Stage 3: Track ────────────────────────────────────────────────────
        tracks_by_frame = run_tracking(raw_detections)
        update_job_status(db_path, job_id, "processing", 60)

        # ── Stage 4: Infer events ─────────────────────────────────────────────
        events = infer_events_from_tracks(tracks_by_frame)
        update_job_status(db_path, job_id, "processing", 75)

        # ── Stage 5: Build stats ──────────────────────────────────────────────
        summary = build_summary(events, tracks_by_frame)
        update_job_status(db_path, job_id, "processing", 90)

        # ── Stage 6: Persist ──────────────────────────────────────────────────
        event_dicts = [
            {
                "event_type": e.event_type,
                "frame_idx": e.frame_idx,
                "track_id": e.track_id,
                "confidence": e.confidence,
                "needs_review": e.needs_review,
                "metadata": e.metadata,
            }
            for e in events
        ]
        insert_events(db_path, job_id, event_dicts)
        insert_stats(db_path, job_id, summary)
        update_job_status(db_path, job_id, "completed", 100)

    except Exception:
        error_msg = traceback.format_exc()
        update_job_status(db_path, job_id, "failed", 0, error=error_msg)
