"""Crash-Safe Multi-Video Batch Queue (`faceless_batch_queue.py` — Faceless v12.0).

Strictly Faceless-only queue stored in `D:\\Faceless_Editor_Studio\\jobs\\`:
- `batch_jobs.json` (queue definition)
- `batch_state.json` (resumable checkpoint per video)
- Enforces Cloud-GPU Pre-Flight Gate (`cloud_first_render_router.py`) before executing!
"""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import cloud_first_render_router as router
import faceless_registry as reg
import master_assembler_faceless as assembler

JOBS_ROOT = Path(r"D:\Faceless_Editor_Studio\jobs")
BATCH_JOBS_FILE = JOBS_ROOT / "batch_jobs.json"
BATCH_STATE_FILE = JOBS_ROOT / "batch_state.json"


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _load_json(path: Path, default: Any) -> Any:
    if path.is_file():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return default


def _save_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def get_queue_status() -> dict[str, Any]:
    jobs = _load_json(BATCH_JOBS_FILE, [])
    state = _load_json(BATCH_STATE_FILE, {"queue_status": "idle", "completed_ids": [], "failed_ids": []})
    completed = sum(1 for j in jobs if j.get("status") == "completed")
    return {
        "queue_status": state.get("queue_status", "idle"),
        "total_count": len(jobs),
        "completed_count": completed,
        "pending_count": len(jobs) - completed,
        "jobs": jobs,
        "state_file": str(BATCH_STATE_FILE),
    }


def add_job(
    channel_key: str,
    title: str,
    clips_dir: str,
    vo_audio: str = "",
    ref_video: str = "",
    fps: int = 30,
    resolution: str = "1080p",
) -> dict[str, Any]:
    ch = reg.resolve_faceless_channel(channel_key)
    if not ch:
        raise PermissionError(
            f"ISOLATION_FIREWALL: Channel '{channel_key}' is not a valid Faceless channel."
        )
    jobs = _load_json(BATCH_JOBS_FILE, [])
    job_id = f"FE_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:4]}"
    job = {
        "job_id": job_id,
        "editor_plugin": "faceless-editor-studio",
        "track": "Faceless",
        "channel_key": ch["key"],
        "channel_id": ch["channel_id"],
        "title": title.strip() or f"{ch['key']}_episode",
        "clips_dir": clips_dir.strip(),
        "vo_audio": vo_audio.strip(),
        "ref_video": ref_video.strip(),
        "fps": int(fps or 30),
        "resolution": resolution or "1080p",
        "status": "queued",
        "created_at": _now(),
    }
    jobs.append(job)
    _save_json(BATCH_JOBS_FILE, jobs)
    return {"ok": True, "job": job, "total_count": len(jobs)}


def run_queue(
    resume: bool = False,
    dry_run: bool = False,
    emergency_local_override: bool = False,
) -> dict[str, Any]:
    # Always verify Gate #0 / Render Router before executing batch!
    route = router.route_render_execution(emergency_local_override=emergency_local_override)
    jobs = _load_json(BATCH_JOBS_FILE, [])
    state = _load_json(BATCH_STATE_FILE, {"queue_status": "running", "completed_ids": [], "failed_ids": []})
    state["queue_status"] = "running"
    state["render_tier"] = route["selected_tier"]
    state["updated_at"] = _now()
    _save_json(BATCH_STATE_FILE, state)

    processed: list[dict[str, Any]] = []
    for job in jobs:
        if resume and job.get("status") == "completed":
            continue
        if dry_run:
            job["status"] = "dry_run_validated"
            job["render_tier"] = route["selected_tier"]
            processed.append(job)
            continue
        out_dir = JOBS_ROOT / job["job_id"]
        try:
            res = assembler.render_faceless_proof_edit(
                channel_key=job["channel_key"],
                output_dir=out_dir,
                video_title=job["title"],
                duration_sec=10.0,
                emergency_local_override=emergency_local_override,
            )
            job["status"] = "completed"
            job["result"] = res
            state.setdefault("completed_ids", []).append(job["job_id"])
        except Exception as exc:
            job["status"] = "failed"
            job["error"] = str(exc)
            state.setdefault("failed_ids", []).append(job["job_id"])
        job["updated_at"] = _now()
        _save_json(BATCH_JOBS_FILE, jobs)
        _save_json(BATCH_STATE_FILE, state)
        processed.append(job)

    state["queue_status"] = "completed"
    state["updated_at"] = _now()
    _save_json(BATCH_STATE_FILE, state)
    return {**get_queue_status(), "route": route, "processed": processed}


def clear_queue() -> dict[str, Any]:
    _save_json(BATCH_JOBS_FILE, [])
    _save_json(BATCH_STATE_FILE, {"queue_status": "idle", "completed_ids": [], "failed_ids": [], "updated_at": _now()})
    return get_queue_status()
