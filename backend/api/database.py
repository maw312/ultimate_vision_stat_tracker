from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional


def _connect(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db(db_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with _connect(db_path) as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS jobs (
                job_id      TEXT PRIMARY KEY,
                filename    TEXT NOT NULL,
                status      TEXT NOT NULL DEFAULT 'queued',
                progress    INTEGER NOT NULL DEFAULT 0,
                error       TEXT,
                created_at  TEXT NOT NULL,
                updated_at  TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS events (
                id                  INTEGER PRIMARY KEY AUTOINCREMENT,
                job_id              TEXT NOT NULL REFERENCES jobs(job_id),
                event_type          TEXT NOT NULL,
                frame_idx           INTEGER NOT NULL,
                track_id            INTEGER NOT NULL,
                confidence          REAL NOT NULL DEFAULT 1.0,
                needs_review        INTEGER NOT NULL DEFAULT 0,
                metadata            TEXT NOT NULL DEFAULT '{}',
                correction          TEXT,
                reviewed            INTEGER NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS stats (
                job_id  TEXT PRIMARY KEY REFERENCES jobs(job_id),
                summary TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS player_assignments (
                job_id      TEXT NOT NULL REFERENCES jobs(job_id),
                track_id    INTEGER NOT NULL,
                player_name TEXT NOT NULL,
                PRIMARY KEY (job_id, track_id)
            );
        """)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def create_job(db_path: Path, job_id: str, filename: str) -> None:
    now = _now()
    with _connect(db_path) as conn:
        conn.execute(
            "INSERT INTO jobs (job_id, filename, status, progress, created_at, updated_at) VALUES (?, ?, 'queued', 0, ?, ?)",
            (job_id, filename, now, now),
        )


def update_job_status(
    db_path: Path,
    job_id: str,
    status: str,
    progress: int,
    error: Optional[str] = None,
) -> None:
    with _connect(db_path) as conn:
        conn.execute(
            "UPDATE jobs SET status=?, progress=?, error=?, updated_at=? WHERE job_id=?",
            (status, progress, error, _now(), job_id),
        )


def get_job(db_path: Path, job_id: str) -> Optional[Dict[str, Any]]:
    with _connect(db_path) as conn:
        row = conn.execute("SELECT * FROM jobs WHERE job_id=?", (job_id,)).fetchone()
    return dict(row) if row else None


def insert_events(db_path: Path, job_id: str, events: List[Dict[str, Any]]) -> None:
    rows = [
        (
            job_id,
            e["event_type"],
            e["frame_idx"],
            e["track_id"],
            e["confidence"],
            1 if e["needs_review"] else 0,
            json.dumps(e.get("metadata", {})),
        )
        for e in events
    ]
    with _connect(db_path) as conn:
        conn.executemany(
            "INSERT INTO events (job_id, event_type, frame_idx, track_id, confidence, needs_review, metadata) VALUES (?,?,?,?,?,?,?)",
            rows,
        )


def insert_stats(db_path: Path, job_id: str, summary: Dict[str, Any]) -> None:
    with _connect(db_path) as conn:
        conn.execute(
            "INSERT OR REPLACE INTO stats (job_id, summary) VALUES (?, ?)",
            (job_id, json.dumps(summary)),
        )


def get_stats(db_path: Path, job_id: str) -> Optional[Dict[str, Any]]:
    with _connect(db_path) as conn:
        row = conn.execute("SELECT summary FROM stats WHERE job_id=?", (job_id,)).fetchone()
    return json.loads(row["summary"]) if row else None


def get_events_for_job(
    db_path: Path, job_id: str, flagged_only: bool = False
) -> List[Dict[str, Any]]:
    query = "SELECT * FROM events WHERE job_id=?"
    params: tuple = (job_id,)
    if flagged_only:
        query += " AND needs_review=1 AND reviewed=0"
    with _connect(db_path) as conn:
        rows = conn.execute(query, params).fetchall()
    result = []
    for row in rows:
        d = dict(row)
        d["metadata"] = json.loads(d["metadata"])
        d["correction"] = json.loads(d["correction"]) if d["correction"] else None
        d["needs_review"] = bool(d["needs_review"])
        d["reviewed"] = bool(d["reviewed"])
        result.append(d)
    return result


def submit_correction(
    db_path: Path, event_id: int, correction: Dict[str, Any]
) -> bool:
    correction["reviewed_at"] = _now()
    with _connect(db_path) as conn:
        cursor = conn.execute(
            "UPDATE events SET correction=?, reviewed=1 WHERE id=?",
            (json.dumps(correction), event_id),
        )
    return cursor.rowcount > 0


def get_player_assignments(db_path: Path, job_id: str) -> Dict[int, str]:
    """Returns {track_id: player_name} for the job."""
    with _connect(db_path) as conn:
        rows = conn.execute(
            "SELECT track_id, player_name FROM player_assignments WHERE job_id=?", (job_id,)
        ).fetchall()
    return {row["track_id"]: row["player_name"] for row in rows}


def set_player_assignments(db_path: Path, job_id: str, assignments: Dict[int, str]) -> None:
    """Upsert {track_id: player_name} assignments. Empty string removes the assignment."""
    with _connect(db_path) as conn:
        for track_id, player_name in assignments.items():
            if player_name.strip():
                conn.execute(
                    "INSERT OR REPLACE INTO player_assignments (job_id, track_id, player_name) VALUES (?,?,?)",
                    (job_id, track_id, player_name.strip()),
                )
            else:
                conn.execute(
                    "DELETE FROM player_assignments WHERE job_id=? AND track_id=?",
                    (job_id, track_id),
                )


def recompute_summary(db_path: Path, job_id: str) -> Dict[str, Any]:
    """
    Re-aggregate stats using corrected event types where corrections exist.
    Dismissed events are excluded. Does not re-run YOLO or tracking.
    """
    events = get_events_for_job(db_path, job_id)
    assignments = get_player_assignments(db_path, job_id)
    player_touches: Dict[str, int] = {}
    event_records = []

    for e in events:
        # Resolve effective event type
        correction = e.get("correction")
        if correction and correction.get("action") == "dismiss":
            continue
        effective_type = (
            correction.get("corrected_event_type") or e["event_type"]
            if correction and correction.get("action") == "correct"
            else e["event_type"]
        )
        # Use player name if assigned, otherwise fall back to track ID
        player_key = assignments.get(e["track_id"], f"Track {e['track_id']}")
        if effective_type == "touch":
            player_touches[player_key] = player_touches.get(player_key, 0) + 1
        event_records.append({**e, "event_type": effective_type, "player_name": player_key})

    summary = {
        "player_touches": player_touches,
        "events": event_records,
        "frames_tracked": len(set(e["frame_idx"] for e in events)),
        "assignments": {str(k): v for k, v in assignments.items()},
    }
    insert_stats(db_path, job_id, summary)
    return summary
