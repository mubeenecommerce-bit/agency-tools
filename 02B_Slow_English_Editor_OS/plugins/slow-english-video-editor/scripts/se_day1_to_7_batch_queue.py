"""Crash-Safe Day 1 to Day 7 Slow English Multi-Episode Batch Queue (v12.0).

Persists state atomically at `D:\\Slow_English_Editor_Studio\\jobs\\se_batch_state.json`.
Strictly enforces RULE #0 Pre-Flight Cloud-GPU Gate & `code_rescue_enabled = False`.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from laptop_light_shield import run_laptop_shield
from preflight_cloud_gpu_gate import run_preflight_gate
from se_channel_registry import get_se_channel
from se_intake_and_lipsync_check import inspect_episode_intake
from se_master_assembler import assemble_slow_english_episode
from se_qc_auditor import audit_slow_english_video

LOCAL_STUDIO_ROOT = Path(r"D:\Slow_English_Editor_Studio")
BATCH_STATE_FILE = LOCAL_STUDIO_ROOT / "jobs" / "se_batch_state.json"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _atomic_write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def load_batch_state() -> dict[str, Any]:
    if BATCH_STATE_FILE.is_file():
        try:
            data = json.loads(BATCH_STATE_FILE.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except Exception:
            pass
    return {
        "schema_version": "12.0",
        "plugin": "slow-english-video-editor",
        "code_rescue_enabled": False,
        "queue_status": "idle",
        "updated_at": _now(),
        "items": [],
    }


def setup_day1_to_7_batch(
    channel_key: str,
    days: list[dict[str, Any]],
    output_root: str = "",
) -> dict[str, Any]:
    """Create or replace a Day 1-7 crash-safe Slow English batch queue."""
    ch = get_se_channel(channel_key)
    state = load_batch_state()
    base_out = Path(output_root) if output_root else (LOCAL_STUDIO_ROOT / "jobs" / f"batch_{ch['key']}")
    new_items: list[dict[str, Any]] = []
    for idx, d in enumerate(days[:7], start=1):
        day_num = int(d.get("day_number") or idx)
        day_label = f"Day_{day_num:02d}"
        job_id = str(d.get("job_id") or f"se_{ch['key']}_{day_label.lower()}_{int(datetime.now().timestamp())}")
        clips_dir = str(d.get("clips_dir") or "").strip()
        title = str(d.get("title") or f"{ch['name']} — {day_label}")
        out_mp4 = str(d.get("output_mp4") or (base_out / day_label / f"{ch['key']}_{day_label}_master.mp4"))
        new_items.append(
            {
                "job_id": job_id,
                "day_number": day_num,
                "day_label": day_label,
                "channel_key": ch["key"],
                "title": title,
                "clips_dir": clips_dir,
                "subtitle_ass_path": str(d.get("subtitle_ass_path") or ""),
                "bgm_path": str(d.get("bgm_path") or ""),
                "output_mp4": out_mp4,
                "subtitles_enabled": bool(d.get("subtitles_enabled", ch["subtitles_enabled"])),
                "code_rescue_enabled": False,
                "status": "queued",
                "error": "",
                "updated_at": _now(),
            }
        )
    state["queue_status"] = "ready"
    state["updated_at"] = _now()
    state["items"] = new_items
    _atomic_write_json(BATCH_STATE_FILE, state)
    return get_batch_status()


def add_batch_item(
    channel_key: str,
    day_number: int,
    clips_dir: str,
    title: str = "",
    bgm_path: str = "",
    subtitle_ass_path: str = "",
) -> dict[str, Any]:
    ch = get_se_channel(channel_key)
    state = load_batch_state()
    day_label = f"Day_{int(day_number):02d}"
    job_id = f"se_{ch['key']}_{day_label.lower()}_{int(datetime.now().timestamp())}"
    out_mp4 = str(LOCAL_STUDIO_ROOT / "jobs" / job_id / f"{ch['key']}_{day_label}_master.mp4")
    item = {
        "job_id": job_id,
        "day_number": int(day_number),
        "day_label": day_label,
        "channel_key": ch["key"],
        "title": title or f"{ch['name']} — {day_label}",
        "clips_dir": clips_dir,
        "subtitle_ass_path": subtitle_ass_path,
        "bgm_path": bgm_path,
        "output_mp4": out_mp4,
        "subtitles_enabled": bool(ch["subtitles_enabled"]),
        "code_rescue_enabled": False,
        "status": "queued",
        "error": "",
        "updated_at": _now(),
    }
    state.setdefault("items", []).append(item)
    state["queue_status"] = "ready"
    state["updated_at"] = _now()
    _atomic_write_json(BATCH_STATE_FILE, state)
    return {"item": item, "batch": get_batch_status()}


def get_batch_status() -> dict[str, Any]:
    state = load_batch_state()
    items = state.get("items", [])
    done = sum(1 for x in items if x.get("status") == "completed")
    failed = sum(1 for x in items if x.get("status") == "failed")
    queued = sum(1 for x in items if x.get("status") not in ("completed", "failed"))
    return {
        **state,
        "state_file": str(BATCH_STATE_FILE),
        "total_count": len(items),
        "completed_count": done,
        "failed_count": failed,
        "remaining_count": queued,
    }


def clear_batch_queue() -> dict[str, Any]:
    state = {
        "schema_version": "12.0",
        "plugin": "slow-english-video-editor",
        "code_rescue_enabled": False,
        "queue_status": "idle",
        "updated_at": _now(),
        "items": [],
    }
    _atomic_write_json(BATCH_STATE_FILE, state)
    return get_batch_status()


def run_batch_queue(
    resume: bool = True,
    emergency_local_override: bool = False,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Execute Day 1-7 Slow English batch queue after RULE #0 Pre-Flight Gate passes."""
    preflight = run_preflight_gate(emergency_local_override=emergency_local_override)
    if not preflight["gate_passed"] and not dry_run:
        raise RuntimeError(
            "Day 1-7 Batch Queue BLOCKED by RULE #0 Pre-Flight Gate: "
            + " | ".join(preflight.get("blocking_reasons", []))
        )

    state = load_batch_state()
    items = state.get("items", [])
    state["queue_status"] = "running"
    state["updated_at"] = _now()
    _atomic_write_json(BATCH_STATE_FILE, state)

    for item in items:
        if resume and item.get("status") == "completed":
            continue
        if dry_run:
            item["status"] = "dry_run_validated"
            item["updated_at"] = _now()
            _atomic_write_json(BATCH_STATE_FILE, state)
            continue

        try:
            item["status"] = "intake_checking"
            item["updated_at"] = _now()
            _atomic_write_json(BATCH_STATE_FILE, state)

            intake = inspect_episode_intake(item["clips_dir"])
            if not intake["ok"]:
                raise RuntimeError("Intake check failed: " + "; ".join(intake.get("issues", [])))

            item["status"] = "rendering"
            item["updated_at"] = _now()
            _atomic_write_json(BATCH_STATE_FILE, state)

            res = assemble_slow_english_episode(
                job_id=item["job_id"],
                channel_key=item["channel_key"],
                clips_dir=item["clips_dir"],
                output_mp4=item["output_mp4"],
                episode_title=item["title"],
                subtitle_ass_path=item.get("subtitle_ass_path", ""),
                bgm_path=item.get("bgm_path", ""),
                emergency_local_override=emergency_local_override,
            )
            item["render_result"] = res

            if res.get("executed_locally") and Path(item["output_mp4"]).is_file():
                qc = audit_slow_english_video(item["output_mp4"], channel_key=item["channel_key"])
                item["qc_result"] = qc
                if not qc.get("passed"):
                    raise RuntimeError("Kids/Lip-Sync QC failed: " + "; ".join(qc.get("failures", [])))

            item["status"] = "completed"
            item["error"] = ""
            item["updated_at"] = _now()
            _atomic_write_json(BATCH_STATE_FILE, state)
            # RAM hygiene between days
            run_laptop_shield(clean=False)
        except Exception as exc:
            item["status"] = "failed"
            item["error"] = str(exc)
            item["updated_at"] = _now()
            _atomic_write_json(BATCH_STATE_FILE, state)

    all_done = all(x.get("status") in ("completed", "dry_run_validated") for x in items) if items else True
    state["queue_status"] = "completed" if all_done else "completed_with_errors"
    state["updated_at"] = _now()
    state["colab_unit_guard_notice"] = (
        "COLAB UNIT GUARD: Batch finish ho gaya hai — agar Colab GPU connected tha to FORAN disconnect karein!"
    )
    _atomic_write_json(BATCH_STATE_FILE, state)
    return get_batch_status()
