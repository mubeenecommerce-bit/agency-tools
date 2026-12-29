"""Isolated per-job storage, live progress tracking, draft persistence, and completed history."""

from __future__ import annotations

import json
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Any


def _safe_read_json(path: Path, default: Any) -> Any:
    if not path.is_file():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def _atomic_write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def slugify_id(text: str, fallback: str = "job") -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "_", (text or "").strip().lower()).strip("_")
    return (cleaned[:32] or fallback)


def create_job_id(label: str, root_dir: str | Path) -> str:
    root = Path(root_dir)
    base = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{slugify_id(label)}"
    candidate = base
    suffix = 2
    while (root / "workspace" / "jobs" / candidate).exists():
        candidate = f"{base}_{suffix}"
        suffix += 1
    return candidate


def job_dir(root_dir: str | Path, job_id: str) -> Path:
    return Path(root_dir) / "workspace" / "jobs" / job_id


def registry_path(root_dir: str | Path) -> Path:
    return Path(root_dir) / "workspace" / "jobs_registry.json"


def history_path(root_dir: str | Path) -> Path:
    return Path(root_dir) / "workspace" / "completed_history.json"


def draft_path(root_dir: str | Path) -> Path:
    return Path(root_dir) / "workspace" / "ui_draft.json"


def draft_days_dir(root_dir: str | Path) -> Path:
    return Path(root_dir) / "workspace" / "draft_days"


def _draft_day_path(root_dir: str | Path, slot_idx: int, day_idx: int, draft_key: str = "") -> Path:
    ddir = draft_days_dir(root_dir)
    if draft_key and re.match(r"^[a-zA-Z0-9_-]{3,80}$", draft_key.strip()):
        return ddir / f"{draft_key.strip()}.txt"
    return ddir / f"slot_{int(slot_idx)}_day_{int(day_idx)}.txt"


def save_draft_day(
    root_dir: str | Path,
    slot_idx: int,
    day_idx: int,
    content: str,
    append: bool = False,
    draft_key: str = "",
) -> dict[str, Any]:
    import hashlib
    ddir = draft_days_dir(root_dir)
    ddir.mkdir(parents=True, exist_ok=True)
    fpath = _draft_day_path(root_dir, slot_idx, day_idx, draft_key=draft_key)
    raw_text = content or ""
    if append and fpath.is_file():
        with open(fpath, "a", encoding="utf-8", newline="") as f:
            f.write(raw_text)
    else:
        tmp = fpath.with_suffix(".txt.tmp")
        with open(tmp, "w", encoding="utf-8", newline="") as f:
            f.write(raw_text)
        os.replace(tmp, fpath)

    final_text = fpath.read_text(encoding="utf-8", errors="replace")
    sha256 = hashlib.sha256(final_text.encode("utf-8")).hexdigest() if final_text.strip() else ""

    # Also keep verbatim day_XX_raw.txt mirror on disk for slot 0 (1-Day = 1-Raw-File contract)
    raw_mirror = ddir / f"day_{int(day_idx) + 1:02d}_raw.txt"
    if int(slot_idx) == 0 and fpath != raw_mirror:
        tmp_m = raw_mirror.with_suffix(".txt.tmp")
        with open(tmp_m, "w", encoding="utf-8", newline="") as f:
            f.write(final_text)
        os.replace(tmp_m, raw_mirror)

    return {
        "ok": True,
        "path": str(fpath),
        "raw_mirror": str(raw_mirror) if int(slot_idx) == 0 else str(fpath),
        "bytes": fpath.stat().st_size,
        "sha256": sha256,
        "draft_key": fpath.stem,
    }


def save_draft_verified(root_dir: str | Path, day_num: int, verified_obj: dict[str, Any] | None) -> Path:
    ddir = draft_days_dir(root_dir)
    ddir.mkdir(parents=True, exist_ok=True)
    vpath = ddir / f"day_{int(day_num):02d}_verified.json"
    if verified_obj:
        _atomic_write_json(vpath, verified_obj)
    elif vpath.is_file():
        vpath.unlink()
    return vpath


def load_draft_verified(root_dir: str | Path, day_num: int) -> dict[str, Any] | None:
    vpath = draft_days_dir(root_dir) / f"day_{int(day_num):02d}_verified.json"
    data = _safe_read_json(vpath, None)
    return data if isinstance(data, dict) else None


def clear_draft_workspace(root_dir: str | Path) -> dict[str, Any]:
    root = Path(root_dir)
    ddir = draft_days_dir(root)
    removed = 0
    if ddir.is_dir():
        for fp in ddir.iterdir():
            if fp.is_file():
                try:
                    fp.unlink()
                    removed += 1
                except Exception:
                    pass
    dp = draft_path(root)
    if dp.is_file():
        try:
            dp.unlink()
        except Exception:
            pass
    return {"ok": True, "removed_files": removed}


def load_draft_day(root_dir: str | Path, slot_idx: int, day_idx: int, draft_key: str = "") -> str:
    fpath = _draft_day_path(root_dir, slot_idx, day_idx, draft_key=draft_key)
    if fpath.is_file():
        return fpath.read_text(encoding="utf-8", errors="replace")
    return ""


def load_ui_draft(root_dir: str | Path) -> dict[str, Any]:
    data = _safe_read_json(draft_path(root_dir), {})
    if not isinstance(data, dict):
        return {}
    # Strip any legacy inline day content and verify real disk file bytes
    slots = data.get("slots")
    if isinstance(slots, list):
        for s_idx, sl in enumerate(slots):
            for d_idx, d in enumerate(sl.get("days") or []):
                dk = str(d.get("draft_key", "") or "")
                if "content" in d and d["content"]:
                    res = save_draft_day(root_dir, s_idx, d_idx, d["content"], draft_key=dk)
                    d["bytes"] = res.get("bytes", 0)
                else:
                    fp = _draft_day_path(root_dir, s_idx, d_idx, draft_key=dk)
                    d["bytes"] = fp.stat().st_size if fp.is_file() else 0
                d.pop("content", None)
    return data


def save_ui_draft(root_dir: str | Path, draft: dict[str, Any]) -> dict[str, Any]:
    payload = dict(draft or {})
    slots = payload.get("slots")
    if isinstance(slots, list):
        clean_slots = []
        for s_idx, sl in enumerate(slots):
            sl_copy = dict(sl)
            clean_days = []
            for d_idx, d in enumerate(sl.get("days") or []):
                d_copy = dict(d)
                dk = str(d_copy.get("draft_key", "") or "")
                if "content" in d_copy:
                    res = save_draft_day(root_dir, s_idx, d_idx, d_copy.get("content", ""), draft_key=dk)
                    d_copy["bytes"] = res.get("bytes", 0)
                    d_copy.pop("content", None)
                else:
                    fp = _draft_day_path(root_dir, s_idx, d_idx, draft_key=dk)
                    if fp.is_file():
                        d_copy["bytes"] = fp.stat().st_size
                clean_days.append(d_copy)
            sl_copy["days"] = clean_days
            clean_slots.append(sl_copy)
        payload["slots"] = clean_slots
    payload["saved_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    _atomic_write_json(draft_path(root_dir), payload)
    return payload


def read_jobs_registry(root_dir: str | Path) -> list[dict[str, Any]]:
    data = _safe_read_json(registry_path(root_dir), [])
    return data if isinstance(data, list) else []


def _resolve_studio_path(root: Path, rel_or_abs: str) -> Path:
    p = Path(rel_or_abs)
    return p if p.is_absolute() else (root / p)


def compute_job_live_status(root_dir: str | Path, job: dict[str, Any]) -> dict[str, Any]:
    """Scan disk staging + outputs for a single job without mutating other jobs."""
    root = Path(root_dir)
    jid = job.get("job_id", "")
    days_out: list[dict[str, Any]] = []
    total_expected = 0
    total_done = 0
    all_queues_ready = True

    for d in job.get("days", []):
        dn = int(d.get("day_number", 1) or 1)
        ldn = int(d.get("channel_day_number", dn) or dn)
        st_dir = _resolve_studio_path(root, d.get("staging_scenes_dir", ""))
        done_cnt = 0
        mx_sc = 0
        if st_dir.is_dir():
            for fp in st_dir.glob("scene_*.json"):
                done_cnt += 1
                m = re.search(r"(\d+)", fp.name)
                if m:
                    mx_sc = max(mx_sc, int(m.group(1)))
        expected_cnt = int(d.get("scenes_detected", 0) or 0)
        q_path = Path(d.get("single_queue_file", "")) if d.get("single_queue_file") else Path("")
        f_dir = Path(d.get("final_output_dir", "")) if d.get("final_output_dir") else Path("")
        docx_path = f_dir / f"Day_{ldn:02d}_Master.docx" if str(f_dir) else Path("")
        sum_path = f_dir / f"Day_{ldn:02d}_Summary_Report.md" if str(f_dir) else Path("")

        q_ready = bool(d.get("single_queue_file")) and q_path.is_file()
        docx_ready = bool(str(f_dir)) and docx_path.is_file()
        sum_ready = bool(str(f_dir)) and sum_path.is_file()
        if not q_ready:
            all_queues_ready = False

        eff_total = expected_cnt if expected_cnt > 0 else max(done_cnt, 1)
        remaining = max(0, expected_cnt - done_cnt) if expected_cnt > 0 else 0
        pct = min(100, round((done_cnt / eff_total) * 100)) if eff_total > 0 else 0

        total_expected += expected_cnt if expected_cnt > 0 else done_cnt
        total_done += done_cnt

        days_out.append({
            "day_number": dn,
            "channel_day_number": ldn,
            "channel_folder": d.get("channel_folder", job.get("channel_folder", "")),
            "channel_label": d.get("channel_label", job.get("channel_label", "")),
            "clip_seconds": int(d.get("clip_seconds", job.get("clip_seconds", 10)) or 10),
            "completed_scenes": done_cnt,
            "scenes_detected": expected_cnt,
            "remaining_scenes": remaining,
            "resume_from": mx_sc + 1 if done_cnt < expected_cnt else expected_cnt,
            "percent": 100 if q_ready else pct,
            "stories_detected": int(d.get("stories_detected", 1) or 1),
            "queue_ready": q_ready,
            "single_queue_file": str(q_path) if q_ready or d.get("single_queue_file") else "",
            "docx_ready": docx_ready,
            "docx_path": str(docx_path) if docx_ready else "",
            "summary_ready": sum_ready,
            "summary_path": str(sum_path) if sum_ready else "",
            "final_output_dir": str(f_dir),
        })

    # Determine status from saved progress.json + actual disk artifacts
    prog_file = job_dir(root, jid) / "progress.json" if jid else None
    saved_prog = _safe_read_json(prog_file, {}) if prog_file else {}
    saved_status = str(saved_prog.get("status", job.get("status", "queued")) or "queued")

    if days_out and all_queues_ready and total_done > 0:
        status = "completed"
    elif saved_status == "completed":
        status = "completed"
    elif saved_status == "error":
        status = "error"
    elif total_done > 0 or saved_status == "running":
        status = "running"
    else:
        status = "queued"

    eff_tot = max(1, total_expected) if total_expected > 0 else max(1, total_done)
    overall_pct = 100 if status == "completed" else min(99 if total_done < total_expected else 100, round((total_done / eff_tot) * 100)) if total_done > 0 else 0
    remaining_total = max(0, total_expected - total_done) if total_expected > 0 else 0

    updated_str = str(saved_prog.get("updated_at") or job.get("updated_at") or job.get("created_at", "") or "")
    stall_seconds = 0
    stalled = False
    if status == "running" and updated_str:
        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
            try:
                dt_up = datetime.strptime(updated_str.strip(), fmt)
                stall_seconds = max(0, int((datetime.now() - dt_up).total_seconds()))
                stalled = stall_seconds >= 180
                break
            except Exception:
                pass

    next_day = next((x for x in days_out if not x.get("queue_ready") and x.get("completed_scenes", 0) < max(1, x.get("scenes_detected", 0))), days_out[0] if days_out else None)
    resume_day = int(next_day.get("day_number", 1)) if next_day else 1
    resume_scene = int(next_day.get("resume_from", 1)) if next_day else 1

    return {
        "job_id": jid,
        "job_file": job.get("job_file", ""),
        "title": job.get("channel_label") or job.get("channel_folder") or "Prompting Job",
        "channel_folder": job.get("channel_folder", ""),
        "chat_target": job.get("chat_target", "new"),
        "chat_label": saved_prog.get("chat_label") or f"[JOB {jid}]",
        "status": status,
        "current_phase": saved_prog.get("current_phase") or (
            "All Days Compiled" if status == "completed" else ("Generating Scenes" if status == "running" else "Locked — Ready in Chat")
        ),
        "current_day": saved_prog.get("current_day", 1),
        "resume_day": resume_day,
        "resume_scene": resume_scene,
        "stall_seconds": stall_seconds,
        "stalled": stalled,
        "total_channels": int(job.get("total_channels", 1) or 1),
        "total_days": int(job.get("total_days", len(days_out)) or len(days_out)),
        "total_scenes": total_expected,
        "completed_scenes": total_done,
        "remaining_scenes": remaining_total,
        "percent": overall_pct,
        "output_root": job.get("output_root", ""),
        "created_at": job.get("created_at", ""),
        "updated_at": updated_str,
        "days": days_out,
    }


def upsert_job_registry(root_dir: str | Path, job: dict[str, Any], status: str = "", phase: str = "") -> dict[str, Any]:
    root = Path(root_dir)
    jid = job.get("job_id", "")
    if jid:
        pfile = job_dir(root, jid) / "progress.json"
        cur = _safe_read_json(pfile, {})
        if status:
            cur["status"] = status
        elif "status" not in cur:
            cur["status"] = job.get("status", "queued")
        if phase:
            cur["current_phase"] = phase
        cur["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        _atomic_write_json(pfile, cur)

    live = compute_job_live_status(root, job)
    items = [x for x in read_jobs_registry(root) if x.get("job_id") != jid]
    items.insert(0, {
        "job_id": jid,
        "job_file": job.get("job_file", f"workspace/jobs/{jid}/job.json"),
        "title": live["title"],
        "channel_folder": live["channel_folder"],
        "chat_target": live["chat_target"],
        "status": live["status"],
        "total_channels": live["total_channels"],
        "total_days": live["total_days"],
        "total_scenes": live["total_scenes"],
        "completed_scenes": live["completed_scenes"],
        "remaining_scenes": live["remaining_scenes"],
        "percent": live["percent"],
        "output_root": live["output_root"],
        "created_at": live["created_at"],
        "updated_at": live["updated_at"],
    })
    _atomic_write_json(registry_path(root), items[:80])
    return live


def update_job_progress(
    root_dir: str | Path,
    job_path: str | Path,
    status: str = "",
    phase: str = "",
    current_day: int = 0,
    chat_label: str = "",
) -> dict[str, Any] | None:
    jp = Path(job_path)
    if not jp.is_file():
        return None
    job = _safe_read_json(jp, None)
    if not isinstance(job, dict):
        return None
    root = Path(root_dir)
    jid = job.get("job_id", "")
    if jid:
        pfile = job_dir(root, jid) / "progress.json"
        cur = _safe_read_json(pfile, {})
        if status:
            cur["status"] = status
        if phase:
            cur["current_phase"] = phase
        if current_day > 0:
            cur["current_day"] = current_day
        if chat_label:
            cur["chat_label"] = chat_label
        cur["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        _atomic_write_json(pfile, cur)
    return upsert_job_registry(root, job, status=status, phase=phase)


def list_all_jobs_live(root_dir: str | Path, limit: int = 25) -> list[dict[str, Any]]:
    root = Path(root_dir)
    reg = read_jobs_registry(root)
    out: list[dict[str, Any]] = []
    seen: set[str] = set()

    for entry in reg[:limit]:
        jid = entry.get("job_id", "")
        if not jid or jid in seen:
            continue
        seen.add(jid)
        jf = _resolve_studio_path(root, entry.get("job_file") or f"workspace/jobs/{jid}/job.json")
        job = _safe_read_json(jf, None)
        if isinstance(job, dict):
            out.append(compute_job_live_status(root, job))

    # Fallback: include legacy active_job.json if registry is empty
    if not out:
        leg = _safe_read_json(root / "workspace" / "active_job.json", None)
        if isinstance(leg, dict) and leg.get("days"):
            out.append(compute_job_live_status(root, leg))
    return out


def read_completed_history(root_dir: str | Path) -> list[dict[str, Any]]:
    data = _safe_read_json(history_path(root_dir), [])
    return data if isinstance(data, list) else []


def record_completed_day(
    root_dir: str | Path,
    job: dict[str, Any],
    compile_res: dict[str, Any],
) -> dict[str, Any]:
    root = Path(root_dir)
    today = datetime.now().strftime("%Y-%m-%d")
    jid = job.get("job_id", "")
    ldn = int(compile_res.get("channel_day_number", compile_res.get("day_number", 1)) or 1)
    ch_name = compile_res.get("channel_folder") or job.get("channel_folder", "Channel")
    qpath = compile_res.get("queue_path", "")
    entry_key = f"{jid}__{ch_name}__day_{ldn:02d}"

    entry = {
        "id": entry_key,
        "job_id": jid,
        "date": today,
        "completed_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "channel_folder": ch_name,
        "day_number": ldn,
        "stories_count": int(compile_res.get("stories_covered", 1) or 1),
        "story_breakdown": compile_res.get("story_breakdown", []),
        "scenes_count": int(compile_res.get("scenes_compiled", 0) or 0),
        "expected_scenes": int(compile_res.get("expected_scenes", compile_res.get("scenes_compiled", 0)) or 0),
        "qc_passed": bool(compile_res.get("all_checks_ok", True)),
        "dialogue_ok": bool(compile_res.get("dialogue_ok", True)),
        "family_lock_ok": bool(compile_res.get("family_lock_ok", True)),
        "richness_ok": bool(compile_res.get("richness_ok", True)),
        "clothing_ok": bool(compile_res.get("clothing_protocol_ok", True)),
        "output_dir": str(Path(qpath).parent) if qpath else "",
        "queue_path": qpath,
        "docx_path": compile_res.get("docx_path", ""),
        "summary_path": compile_res.get("summary_path", ""),
        "input_script_path": compile_res.get("input_script_path", ""),
        "scenes_json_dir": compile_res.get("scenes_json_dir", ""),
    }
    items = [x for x in read_completed_history(root) if x.get("id") != entry_key]
    items.insert(0, entry)
    _atomic_write_json(history_path(root), items[:250])
    return entry


def get_history_summary(root_dir: str | Path) -> dict[str, Any]:
    today = datetime.now().strftime("%Y-%m-%d")
    all_items = read_completed_history(root_dir)
    today_items = [x for x in all_items if x.get("date") == today]
    by_channel: dict[str, int] = {}
    for x in today_items:
        cn = x.get("channel_folder") or "Unknown"
        by_channel[cn] = by_channel.get(cn, 0) + 1
    return {
        "today_date": today,
        "today_count": len(today_items),
        "total_all_time": len(all_items),
        "by_channel_today": [{"channel": k, "count": v} for k, v in by_channel.items()],
        "today_items": today_items,
        "recent_items": all_items[:40],
    }


def archive_job_record(root_dir: str | Path, job_id: str, new_status: str = "") -> list[dict[str, Any]]:
    root = Path(root_dir)
    reg = read_jobs_registry(root)
    if new_status == "delete":
        reg = [x for x in reg if x.get("job_id") != job_id]
        _atomic_write_json(registry_path(root), reg)
    elif new_status:
        jf = job_dir(root, job_id) / "job.json"
        update_job_progress(root, jf, status=new_status, phase=f"Marked {new_status} by user")
    return list_all_jobs_live(root)


def scan_job_staging_progress(root_dir: str | Path, job: dict[str, Any]) -> list[dict[str, Any]]:
    root = Path(root_dir)
    jid = job.get("job_id", "")
    pfile = job_dir(root, jid) / "progress.json" if jid else None
    saved_prog = _safe_read_json(pfile, {}) if pfile else {}
    out: list[dict[str, Any]] = []
    for d in job.get("days", []):
        dn = int(d.get("day_number", 1) or 1)
        st_rel = d.get("staging_scenes_dir", "")
        st_dir = _resolve_studio_path(root, st_rel)
        done = 0
        mx = 0
        if st_dir.is_dir():
            for fp in st_dir.glob("scene_*.json"):
                m = re.search(r"(\d+)", fp.name)
                if m:
                    done += 1
                    mx = max(mx, int(m.group(1)))
        tot = int(d.get("scenes_detected", 0) or 0)
        out.append({
            "day_number": dn,
            "channel_day_number": int(d.get("channel_day_number", dn) or dn),
            "channel_folder": d.get("channel_folder", ""),
            "done": done,
            "total": tot,
            "max_scene": mx,
            "resume_from": mx + 1 if done < tot else tot,
            "complete": bool(tot > 0 and done >= tot),
            "staging_rel": st_rel,
            "staging_dir": str(st_dir),
            "current_phase": saved_prog.get("current_phase", ""),
            "updated_at": saved_prog.get("updated_at", ""),
        })
    return out


def settings_path(root_dir: str | Path) -> Path:
    return Path(root_dir) / "workspace" / "studio_settings.json"


def get_studio_settings(root_dir: str | Path) -> dict[str, Any]:
    root = Path(root_dir)
    saved = _safe_read_json(settings_path(root), {})
    if not isinstance(saved, dict):
        saved = {}
    docs_dir = Path.home() / "Documents"
    default_out = str((docs_dir / "Prompting_Maker_Output") if docs_dir.is_dir() else (root / "default_output"))
    return {
        "output_root": str(saved.get("output_root") or default_out),
        "require_family_image": saved.get("require_family_image", True) is not False,
        "allow_custom_count": saved.get("allow_custom_count", True) is not False,
    }


def save_studio_settings(
    root_dir: str | Path,
    output_root: str | None = None,
    require_family_image: bool | None = None,
    allow_custom_count: bool | None = None,
) -> dict[str, Any]:
    root = Path(root_dir)
    sp = settings_path(root)
    cur = _safe_read_json(sp, {})
    if not isinstance(cur, dict):
        cur = {}
    if output_root is not None:
        cur["output_root"] = output_root.strip()
    if require_family_image is not None:
        cur["require_family_image"] = bool(require_family_image)
    if allow_custom_count is not None:
        cur["allow_custom_count"] = bool(allow_custom_count)
    # Strip legacy Gemini API fields if present
    cur.pop("model", None)
    cur.pop("auto_verify_on_paste", None)
    _atomic_write_json(sp, cur)
    return get_studio_settings(root)
