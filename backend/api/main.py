from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional
from uuid import uuid4

import cv2
from fastapi import BackgroundTasks, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response

from backend.api.database import (
    create_job,
    get_events_for_job,
    get_job,
    get_player_assignments,
    get_stats,
    init_db,
    recompute_summary,
    set_player_assignments,
    submit_correction,
)
from backend.api.pipeline import JOBS_DATA_DIR, run_pipeline

_ROOT = Path(__file__).resolve().parents[2]
RAW_VIDEO_DIR = _ROOT / "data" / "raw_videos"
RAW_VIDEO_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = _ROOT / "data" / "autostat.db"

app = FastAPI(title="AutoStat API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup() -> None:
    init_db(DB_PATH)


# ── Health ────────────────────────────────────────────────────────────────────

@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


# ── Video upload ──────────────────────────────────────────────────────────────

@app.post("/upload-video")
async def upload_video(
    background_tasks: BackgroundTasks, file: UploadFile = File(...)
) -> Dict[str, str]:
    if not file.filename:
        raise HTTPException(status_code=400, detail="Missing filename")

    job_id = str(uuid4())
    dest_path = RAW_VIDEO_DIR / file.filename
    with dest_path.open("wb") as out_file:
        shutil.copyfileobj(file.file, out_file)

    create_job(DB_PATH, job_id, file.filename)
    background_tasks.add_task(run_pipeline, job_id, dest_path, DB_PATH)
    return {"job_id": job_id, "status": "queued"}


# ── Job status ────────────────────────────────────────────────────────────────

@app.get("/jobs/{job_id}")
def job_status(job_id: str) -> Dict[str, Any]:
    job = get_job(DB_PATH, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


# ── Stats ─────────────────────────────────────────────────────────────────────

@app.get("/stats/{job_id}")
def fetch_stats(job_id: str) -> Dict[str, Any]:
    job = get_job(DB_PATH, job_id)
    if not job or job["status"] != "completed":
        raise HTTPException(status_code=404, detail="Stats not ready")
    summary = get_stats(DB_PATH, job_id)
    if summary is None:
        raise HTTPException(status_code=404, detail="Stats not found")
    return summary


# ── Events ────────────────────────────────────────────────────────────────────

@app.get("/jobs/{job_id}/events")
def list_events(job_id: str, flagged_only: bool = False) -> List[Dict[str, Any]]:
    job = get_job(DB_PATH, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return get_events_for_job(DB_PATH, job_id, flagged_only=flagged_only)


# ── Corrections ───────────────────────────────────────────────────────────────

@app.post("/events/{event_id}/correction")
def correct_event(event_id: int, body: Dict[str, Any]) -> Dict[str, str]:
    action = body.get("action")
    if action not in {"confirm", "correct", "dismiss"}:
        raise HTTPException(status_code=400, detail="action must be confirm, correct, or dismiss")
    correction: Dict[str, Any] = {
        "action": action,
        "corrected_event_type": body.get("corrected_event_type"),
        "notes": body.get("notes"),
    }
    ok = submit_correction(DB_PATH, event_id, correction)
    if not ok:
        raise HTTPException(status_code=404, detail="Event not found")
    return {"status": "ok"}


# ── Frame serving (Phase 3) ───────────────────────────────────────────────────

@app.get("/jobs/{job_id}/frames/{frame_idx}")
def get_frame(
    job_id: str,
    frame_idx: int,
    x1: Optional[float] = None,
    y1: Optional[float] = None,
    x2: Optional[float] = None,
    y2: Optional[float] = None,
) -> Response:
    frames_dir = JOBS_DATA_DIR / job_id / "frames"
    frame_path = frames_dir / f"frame_{frame_idx:06d}.jpg"
    if not frame_path.exists():
        raise HTTPException(status_code=404, detail="Frame not found")

    frame = cv2.imread(str(frame_path))
    if frame is None:
        raise HTTPException(status_code=500, detail="Could not read frame")

    # Draw bbox overlay if coordinates were provided
    if all(v is not None for v in (x1, y1, x2, y2)):
        from src.visualize import draw_detections_on_frame
        frame = draw_detections_on_frame(
            frame, [{"bbox": [x1, y1, x2, y2], "class_id": "event"}]
        )

    _, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
    return Response(content=buf.tobytes(), media_type="image/jpeg")


# ── Recompute stats (Phase 3) ─────────────────────────────────────────────────

@app.post("/jobs/{job_id}/recompute-stats")
def recompute_stats(job_id: str) -> Dict[str, Any]:
    job = get_job(DB_PATH, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return recompute_summary(DB_PATH, job_id)


# ── Player assignments ────────────────────────────────────────────────────────

@app.get("/jobs/{job_id}/assignments")
def get_assignments(job_id: str) -> Dict[str, str]:
    job = get_job(DB_PATH, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    raw = get_player_assignments(DB_PATH, job_id)
    return {str(k): v for k, v in raw.items()}


@app.post("/jobs/{job_id}/assignments")
def save_assignments(job_id: str, body: Dict[str, str]) -> Dict[str, str]:
    """
    Body: { "1": "Alice", "3": "Alice", "5": "Bob" }
    Maps track IDs to player names. Same name on multiple tracks merges them in stats.
    Empty string removes an assignment.
    """
    job = get_job(DB_PATH, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    try:
        int_keyed = {int(k): v for k, v in body.items()}
    except ValueError:
        raise HTTPException(status_code=400, detail="Track IDs must be integers")
    set_player_assignments(DB_PATH, job_id, int_keyed)
    # Recompute stats immediately so the stats page reflects the new names
    recompute_summary(DB_PATH, job_id)
    raw = get_player_assignments(DB_PATH, job_id)
    return {str(k): v for k, v in raw.items()}
