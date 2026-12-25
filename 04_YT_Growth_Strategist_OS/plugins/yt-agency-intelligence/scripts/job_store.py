"""Isolated Per-Chat Job Store, Live Progress Bar Tracker & Zero-API Sequential Chat Prompt Builder
for YT Growth Strategist v3.0 (Zero External API, Zero /swarm, Pure Antigravity Chat).
"""

from __future__ import annotations

import json
import os
import re
import threading
from datetime import datetime
from pathlib import Path
from typing import Any

from env_loader import PLUGIN_ROOT, WORKSPACE_DIR, ensure_dirs

JOBS_DIR = WORKSPACE_DIR / "jobs"
ACTIVE_JOB_FILE = WORKSPACE_DIR / "active_job.json"
LINKS_JSON_FILE = WORKSPACE_DIR / "links.json"
LIVE_OPS_FILE = WORKSPACE_DIR / "live_ops.json"
LIVE_OP_FILE = WORKSPACE_DIR / "live_op.json"
UI_DRAFT_FILE = WORKSPACE_DIR / "ui_draft.json"
HISTORY_FILE = WORKSPACE_DIR / "completed_reports.json"
DEFAULT_LOCAL_ROOT = os.getenv("LOCAL_OUTPUT_DIR", r"D:\YT_Growth_Strategist")
_LIVE_OP_LOCK = threading.Lock()
_JOB_FILE_LOCK = threading.Lock()


def _atomic_write_json(path: Path, data: Any) -> None:
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def _ensure_ws() -> None:
    ensure_dirs()
    JOBS_DIR.mkdir(parents=True, exist_ok=True)


def _slug(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "_", (s or "Job").strip()).strip("_")[:28] or "Audit"


def save_links_mirror(group_key: str, my_urls: list[str], comp_urls: list[str], keywords: list[str]) -> str:
    """Keep workspace/links.json cleanly updated for Links-Only / Weekly workflows."""
    _ensure_ws()
    data: dict[str, Any] = {}
    if LINKS_JSON_FILE.is_file():
        try:
            data = json.loads(LINKS_JSON_FILE.read_text(encoding="utf-8"))
        except Exception:
            data = {}
    data[group_key] = {
        "updated_at": datetime.now().isoformat(timespec="seconds"),
        "my_channels": my_urls,
        "competitors": comp_urls,
        "niche_keywords": keywords,
    }
    with _JOB_FILE_LOCK:
        _atomic_write_json(LINKS_JSON_FILE, data)
    return str(LINKS_JSON_FILE)


def create_agency_job(
    group_key: str,
    group_name: str,
    niche: str,
    my_urls: list[str],
    competitor_urls: list[str],
    local_video_or_script_paths: list[str] | None = None,
    niche_keywords: list[str] | None = None,
    studio_metrics_notes: str = "",
    discover_new_competitors: bool = True,
    deep_watch_ours: bool = True,
    deep_watch_competitors: bool = True,
    use_whisper: bool = False,
    use_swarm: bool = False,  # Ignored / always forced False in v3.0
    local_root: str = DEFAULT_LOCAL_ROOT,
) -> dict[str, Any]:
    _ensure_ws()
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    job_id = f"{_slug(group_key)}_{stamp}"
    job_dir = JOBS_DIR / job_id
    job_dir.mkdir(parents=True, exist_ok=True)
    job_file = job_dir / "job.json"

    run_no = 1
    out_parent = Path(local_root or DEFAULT_LOCAL_ROOT) / _slug(group_key)
    if out_parent.is_dir():
        nums = [int(m.group(1)) for p in out_parent.iterdir() if (m := re.match(r"^WeeklyAudit-(\d+)__", p.name))]
        if nums:
            run_no = max(nums) + 1
    local_output_dir = str(out_parent / f"WeeklyAudit-{run_no:02d}__{stamp}")

    kw_list = [k.strip() for k in (niche_keywords or []) if k.strip()]
    save_links_mirror(group_key, my_urls, competitor_urls, kw_list)

    job: dict[str, Any] = {
        "job_id": job_id,
        "job_file": f"workspace/jobs/{job_id}/job.json",
        "synthesis_file": f"workspace/jobs/{job_id}/chat_synthesis.json",
        "group_key": group_key,
        "group_name": group_name,
        "niche": niche,
        "my_urls": my_urls,
        "competitor_urls": competitor_urls,
        "niche_keywords": kw_list,
        "studio_metrics_notes": (studio_metrics_notes or "").strip(),
        "local_inputs": local_video_or_script_paths or [],
        "discover_new_competitors": bool(discover_new_competitors),
        "deep_watch_ours": bool(deep_watch_ours),
        "deep_watch_competitors": bool(deep_watch_competitors),
        "use_whisper": bool(use_whisper),
        "use_swarm": False,
        "engine_mode": "ZERO_API_SEQUENTIAL_CHAT",
        "local_output_dir": local_output_dir,
        "status": "queued",
        "current_phase": "Stage 01 Pending — Launch in Antigravity Chat",
        "percent": 0,
        "error": "",
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "updated_at": datetime.now().isoformat(timespec="seconds"),
        "visual_guide_html": "",
        "strategy_playbook_html": "",
        "html_report_path": "",
        "bridge_paths": {},
    }
    job["master_chat_prompt"] = build_master_chat_prompt(job)
    with _JOB_FILE_LOCK:
        _atomic_write_json(job_file, job)
        _atomic_write_json(ACTIVE_JOB_FILE, job)
    return job


def build_master_chat_prompt(job: dict[str, Any]) -> str:
    my_list = "\n".join(f"  - {u}" for u in job.get("my_urls", [])) or "  - (None provided — inspect vault or ask)"
    comp_list = "\n".join(f"  - {u}" for u in job.get("competitor_urls", [])) or "  - (Auto-discover from niche keywords)"
    kw_list = ", ".join(job.get("niche_keywords") or []) or "(Use group defaults)"
    studio_note = job.get("studio_metrics_notes") or "(Not provided — rely honestly on Comment Forensics, VPH, V/S & Outlier >= 3x proxies)"
    whisper_flag = " --whisper" if job.get("use_whisper") else ""
    disc_flag = " --discover" if job.get("discover_new_competitors", True) else ""

    return (
        f"Use the `yt-agency-os` skill — **YT Growth Strategist v3.0 (ZERO-API, ZERO-/swarm, Pure Antigravity Chat Sequential Mode)**.\n"
        f"Communicate with me in brutally honest, actionable **Roman Urdu** (using standard English terms: CTR, Retention, AVD, V/S Ratio, Outlier, VPH, YPP, COPPA, Hook, WPM, A2).\n"
        f"LOCKED JOB ID: `{job['job_id']}` | JOB FILE: `{job['job_file']}`\n"
        f"GROUP: `{job['group_name']}` (`{job['group_key']}` | `{job['niche']}`)\n"
        f"NICHE DISCOVERY KEYWORDS: {kw_list}\n"
        f"OPTIONAL YT STUDIO GROUND-TRUTH (CTR/AVD/Drop): {studio_note}\n"
        f"LOCAL OUTPUT FOLDER: `{job['local_output_dir']}`\n\n"
        f"MY CHANNELS:\n{my_list}\n\n"
        f"COMPETITORS:\n{comp_list}\n\n"
        "STRICT RULES:\n"
        "- **NO `/swarm`**, **NO external Gemini/OpenAI/YouTube API calls**! Use local CLI tools (`yt-dlp` + `ffmpeg` + captions/`whisper`) + Antigravity's own tokens only.\n"
        "- Update GUI live status bar via `update_intelligence_progress(job_id=..., phase=..., percent=..., status=...)` after EVERY stage.\n"
        "- Inspect the generated FFmpeg contact sheets (`hook_grid.jpg`, `timeline_grid.jpg`, `flagged_grid.jpg`) & thumbnails via `read_file` so visual mistakes cite REAL frames & timestamps.\n\n"
        "EXECUTE ALL 5 STAGES SEQUENTIALLY:\n"
        f"1. **Stage 01 (Auto-Fetcher & Outlier Radar):** `python main.py check-tools` then `python main.py sync-job --job \"{job['job_file']}\"{disc_flag}` (update progress 20%).\n"
        f"2. **Stage 02 (Local Video Forensics & Visual Watch):** `python main.py analyze-job --job \"{job['job_file']}\" --max-ours 2 --max-comp 2{whisper_flag}` → inspect extracted contact sheets & thumbnails via `read_file` + read JSON comments/cuts/silence/WPM (update progress 45%).\n"
        f"3. **Stage 03 (Weekly Memory Delta & Strategy):** Compare with `memory/{job['group_key']}/weekly_history.json` and write genuine Roman Urdu critique + Keep/Kill/Test + Before/After hook & story rewrites + Anti-Cannibalization + YPP/COPPA Verdict into `{job['synthesis_file']}` (update progress 70%).\n"
        f"4. **Stage 04 (Dual Long-Coded HTMLs + Bridge):** `python main.py build-dual-html --job \"{job['job_file']}\" --synthesis \"{job['synthesis_file']}\"` → builds **BOTH** `01_Visual_Mistakes_Guide.html` AND `02_Growth_Strategy_Playbook.html` + `exports/*` Bridge (update progress 90%).\n"
        f"5. **Stage 05 (QA & Live Debrief):** Mark `update_intelligence_progress(..., percent=100, status='completed', visual_guide_html=..., strategy_playbook_html=...)`, call `open_yt_intelligence(group_key='{job['group_key']}')`, give me the crisp Roman Urdu Debrief (Keep/Kill/Test, top timestamp mistakes, WoW delta, YPP verdict, clickable file links), and stay ready for my cross-questions!"
    )


def update_job_progress(
    job_id: str = "",
    phase: str = "",
    percent: int = 0,
    status: str = "running",
    html_report_path: str = "",
    visual_guide_html: str = "",
    strategy_playbook_html: str = "",
    bridge_paths: dict[str, str] | None = None,
    error: str = "",
) -> dict[str, Any] | None:
    _ensure_ws()
    jf = (JOBS_DIR / job_id / "job.json") if job_id else ACTIVE_JOB_FILE
    if not jf.is_file():
        return None
    data = json.loads(jf.read_text(encoding="utf-8"))
    if phase:
        data["current_phase"] = phase
    if percent:
        data["percent"] = max(0, min(100, int(percent)))
    if status:
        data["status"] = status
    if error:
        data["error"] = error
    if html_report_path:
        data["html_report_path"] = html_report_path
    if visual_guide_html:
        data["visual_guide_html"] = visual_guide_html
        if not data.get("html_report_path"):
            data["html_report_path"] = visual_guide_html
    if strategy_playbook_html:
        data["strategy_playbook_html"] = strategy_playbook_html
    if bridge_paths:
        data["bridge_paths"] = bridge_paths
    data["updated_at"] = datetime.now().isoformat(timespec="seconds")
    with _JOB_FILE_LOCK:
        _atomic_write_json(jf, data)
        if ACTIVE_JOB_FILE.is_file():
            try:
                act = json.loads(ACTIVE_JOB_FILE.read_text(encoding="utf-8"))
                if act.get("job_id") == data.get("job_id"):
                    _atomic_write_json(ACTIVE_JOB_FILE, data)
            except Exception:
                pass
    return data


def list_jobs_live(limit: int = 12) -> list[dict[str, Any]]:
    _ensure_ws()
    items = []
    now_ts = datetime.now().timestamp()
    for jf in sorted(JOBS_DIR.glob("*/job.json"), key=lambda p: p.stat().st_mtime, reverse=True)[:limit]:
        try:
            d = json.loads(jf.read_text(encoding="utf-8"))
            if d.get("status") == "running" and (now_ts - jf.stat().st_mtime) > 2400:
                d["status"] = "interrupted"
                d["current_phase"] = "Interrupted / idle > 40m"
            items.append(d)
        except Exception:
            continue
    return items


def log_completed_report(
    job: dict[str, Any],
    visual_html: str,
    playbook_html: str,
    brief_md: str,
    editor_json: str = "",
) -> None:
    _ensure_ws()
    hist: list[dict[str, Any]] = []
    if HISTORY_FILE.is_file():
        try:
            hist = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        except Exception:
            hist = []
    # Deduplicate same job_id
    hist = [h for h in hist if h.get("job_id") != job.get("job_id")]
    hist.insert(0, {
        "job_id": job.get("job_id", ""),
        "group_key": job.get("group_key", ""),
        "group_name": job.get("group_name", ""),
        "niche": job.get("niche", ""),
        "my_count": len(job.get("my_urls", [])),
        "comp_count": len(job.get("competitor_urls", [])),
        "visual_guide_html": visual_html,
        "strategy_playbook_html": playbook_html,
        "html_path": visual_html or playbook_html,
        "brief_md": brief_md,
        "editor_spec_json": editor_json,
        "local_output_dir": job.get("local_output_dir", ""),
        "completed_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    })
    with _JOB_FILE_LOCK:
        _atomic_write_json(HISTORY_FILE, hist[:30])


def load_completed_history() -> list[dict[str, Any]]:
    if not HISTORY_FILE.is_file():
        return []
    try:
        return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    except Exception:
        return []


def save_ui_draft(draft: dict[str, Any]) -> dict[str, Any]:
    _ensure_ws()
    draft["saved_at"] = datetime.now().isoformat(timespec="seconds")
    with _JOB_FILE_LOCK:
        _atomic_write_json(UI_DRAFT_FILE, draft)
    return draft


def load_ui_draft() -> dict[str, Any]:
    if not UI_DRAFT_FILE.is_file():
        return {}
    try:
        return json.loads(UI_DRAFT_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}


# Legacy live_ops helpers retained for full backward compatibility
def _read_ops_unlocked() -> list[dict[str, Any]]:
    if LIVE_OPS_FILE.is_file():
        try:
            ops = json.loads(LIVE_OPS_FILE.read_text(encoding="utf-8"))
            if isinstance(ops, list):
                return ops
        except Exception:
            pass
    return []


def list_live_ops() -> list[dict[str, Any]]:
    with _LIVE_OP_LOCK:
        return _read_ops_unlocked()


def clear_finished_live_ops() -> list[dict[str, Any]]:
    with _LIVE_OP_LOCK:
        ops = [o for o in _read_ops_unlocked() if o.get("status") == "running"]
        _atomic_write_json(LIVE_OPS_FILE, ops)
        return ops
