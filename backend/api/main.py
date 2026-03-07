from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional
from uuid import uuid4

from fastapi import BackgroundTasks, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from backend.api.database import (
    create_job,
    get_events_for_job,
    get_job,
    get_stats,
    init_db,
    submit_correction,
)
from backend.api.pipeline import run_pipeline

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
