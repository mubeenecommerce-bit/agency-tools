"""Antigravity Sidebar & In-Chat MCP App Server for Slow English Video Editor v12.0.

100% Isolated Family & Kids Storytelling Video Editor OS.
Exposes all 27 Slow English tools with zero stdout print pollution and strict
RULE #0 Pre-Flight Cloud-GPU & MCP Gate enforcement.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from mcp.server.mcpserver import MCPServer
from mcp.types import CallToolResult, TextContent

SCRIPTS_DIR = Path(__file__).resolve().parent
PLUGIN_ROOT = SCRIPTS_DIR.parent
GUI_DIR = PLUGIN_ROOT / "gui"
DB_DIR = PLUGIN_ROOT / "database"
LOCAL_STUDIO_ROOT = Path(r"D:\Slow_English_Editor_Studio")
ACTIVE_JOB_FILE = LOCAL_STUDIO_ROOT / "jobs" / "active_se_job.json"
JOBS_DIR = LOCAL_STUDIO_ROOT / "jobs"

for _p in (str(SCRIPTS_DIR), str(DB_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import auto_setup_and_heal as setup_heal  # noqa: E402
import hardware_gpu_detector as hw_det  # noqa: E402
import laptop_light_shield as shield  # noqa: E402
import preflight_cloud_gpu_gate as preflight_gate  # noqa: E402
import se_add_family_channel as se_adder  # noqa: E402
import se_channel_registry as se_reg  # noqa: E402
import se_day1_to_7_batch_queue as se_batch  # noqa: E402
import se_intake_and_lipsync_check as se_intake  # noqa: E402
import se_master_assembler as se_asm  # noqa: E402
import se_qc_auditor as se_qc  # noqa: E402
import se_self_learner as se_learn  # noqa: E402
import se_subtitle_karaoke_builder as se_sub  # noqa: E402
import se_ypp_prop_renderer as se_ov  # noqa: E402
from slow_english_db_adapter import SlowEnglishDBAdapter  # noqa: E402

APP_URI = "ui://slow-english-editor/studio-v12.html"
INLINE_META = {"ui": {"resourceUri": APP_URI}}
PANE_META = {
    "ui": {"resourceUri": APP_URI},
    "com.google.antigravity/ui": {
        "entrypoints": [
            {"type": "aux_pane", "title": "Slow English Video Editor"},
            {"type": "global", "title": "Slow English Video Editor"},
        ]
    },
}
BOTH_META = {"ui": {"visibility": ["model", "app"]}}

mcp = MCPServer("slow-english-video-editor")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _tool_result(summary_text: str, data: dict[str, Any]) -> CallToolResult:
    return CallToolResult(
        content=[TextContent(type="text", text=summary_text)],
        structured_content=data,
    )


def _load_json_safe(path: Path, default: Any = None) -> Any:
    if path.is_file():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return default


def _save_active_job(job: dict[str, Any]) -> Path:
    job["code_rescue_enabled"] = False
    job["updated_at"] = _now()
    ACTIVE_JOB_FILE.parent.mkdir(parents=True, exist_ok=True)
    ACTIVE_JOB_FILE.write_text(json.dumps(job, indent=2, ensure_ascii=False), encoding="utf-8")
    job_dir = JOBS_DIR / str(job.get("job_id", "se_default"))
    job_dir.mkdir(parents=True, exist_ok=True)
    jpath = job_dir / "job.json"
    jpath.write_text(json.dumps(job, indent=2, ensure_ascii=False), encoding="utf-8")
    return jpath


def _get_studio_state(emergency_local_override: bool = False) -> dict[str, Any]:
    adapter = SlowEnglishDBAdapter()
    channels = list(se_reg.load_all_se_channels().values())
    # Merge saved per-channel style overrides (like user subtitle toggles)
    for ch in channels:
        saved = adapter.get_channel_style(ch["key"])
        if isinstance(saved, dict):
            if "subtitles_enabled" in saved:
                ch["subtitles_enabled"] = bool(saved["subtitles_enabled"])
            if "ypp_prop_cap" in saved:
                ch["ypp_prop_cap"] = int(saved["ypp_prop_cap"])
            if "bgm_mood" in saved:
                ch["bgm_mood"] = str(saved["bgm_mood"])
            ch["code_rescue_enabled"] = False

    preflight = preflight_gate.run_preflight_gate(emergency_local_override=emergency_local_override)
    catalog = se_ov.load_se_overlay_catalog()
    memory = se_learn.load_se_memory()
    evo_file = LOCAL_STUDIO_ROOT / "memory" / "daily_se_evolution_log.md"
    evo_tail = ""
    if evo_file.is_file():
        evo_tail = "\n".join(evo_file.read_text(encoding="utf-8", errors="ignore").splitlines()[-25:])

    return {
        "version": "12.0.0",
        "plugin": "slow-english-video-editor",
        "track": "Slow English",
        "code_rescue_enabled": False,
        "plugin_root": str(PLUGIN_ROOT),
        "local_studio_root": str(LOCAL_STUDIO_ROOT),
        "preflight": preflight,
        "settings": se_reg.load_se_settings(),
        "channels": channels,
        "overlays": catalog.get("overlays", []),
        "active_job": _load_json_safe(ACTIVE_JOB_FILE, None),
        "batch_queue": se_batch.get_batch_status(),
        "today_completed": adapter.get_today_completed(),
        "recent_lessons": adapter.list_lessons(limit=15),
        "memory_summary": {
            "total_episodes_logged": memory.get("total_episodes_logged", 0),
            "lessons_count": len(memory.get("lessons", [])),
            "evolution_tail": evo_tail,
        },
        "hardware": hw_det.detect_hardware_encoders(),
    }


@mcp.resource(
    APP_URI,
    name="Slow English Video Editor v12.0",
    title="Slow English Video Editor",
    description="Warm Bright Family Studio GUI for Slow English Video Editor v12.0 (100% Isolated, Pre-Flight Cloud-GPU Gate, Lip-Sync Sacred Protection).",
    mime_type="text/html;profile=mcp-app",
    meta={"ui": {"prefersBorder": False}},
)
def app_html() -> str:
    return (GUI_DIR / "slow_english_editor_v12.html").read_text(encoding="utf-8")


# 1. open_slow_english_editor
@mcp.tool(
    name="open_slow_english_editor",
    title="Open Slow English Video Editor v12.0 (In-Chat)",
    description="Open the isolated Warm Bright Slow English Video Editor v12.0 Studio GUI inline in chat with live Cloud GPU & MCP Pre-Flight Verification Bar.",
    meta=INLINE_META,
)
def open_slow_english_editor(emergency_local_override: bool = False) -> CallToolResult:
    state = _get_studio_state(emergency_local_override=emergency_local_override)
    banner = state["preflight"]["roman_urdu_banner"]
    return _tool_result(
        f"Slow English Video Editor v12.0 open ho gaya hai! {banner}",
        state,
    )


# 2. open_slow_english_editor_pane
@mcp.tool(
    name="open_slow_english_editor_pane",
    title="Open Slow English Video Editor",
    description="Open Slow English Video Editor v12.0 in the Antigravity sidebar/aux pane.",
    meta=PANE_META,
)
def open_slow_english_editor_pane(emergency_local_override: bool = False) -> CallToolResult:
    return open_slow_english_editor(emergency_local_override=emergency_local_override)


# 3. setup_se_edit_job
@mcp.tool(
    name="setup_se_edit_job",
    description="Create and lock an isolated Slow English single-episode edit job (code_rescue_enabled=False, 0.15s dialogue buffer).",
    meta=BOTH_META,
)
def setup_se_edit_job(
    channel_key: str,
    title: str,
    clips_dir: str,
    output_mp4: str = "",
    bgm_path: str = "",
    subtitles_enabled: bool | None = None,
    expected_scenes: int = 0,
    day_label: str = "Day_01",
) -> CallToolResult:
    ch = se_reg.get_se_channel(channel_key)
    adapter = SlowEnglishDBAdapter()
    saved_style = adapter.get_channel_style(ch["key"]) or {}
    use_subs = (
        bool(subtitles_enabled)
        if subtitles_enabled is not None
        else bool(saved_style.get("subtitles_enabled", ch["subtitles_enabled"]))
    )
    job_id = f"se_{ch['key']}_{int(datetime.now().timestamp())}"
    out_file = output_mp4.strip() or str(JOBS_DIR / job_id / "outputs" / f"{ch['key']}_{day_label}_master.mp4")
    job: dict[str, Any] = {
        "job_id": job_id,
        "plugin": "slow-english-video-editor",
        "track": "Slow English",
        "channel_key": ch["key"],
        "channel_name": ch["name"],
        "title": title.strip() or f"{ch['name']} — {day_label}",
        "day_label": day_label,
        "clips_dir": clips_dir.strip(),
        "output_mp4": out_file,
        "bgm_path": bgm_path.strip(),
        "subtitles_enabled": use_subs,
        "expected_scenes": int(expected_scenes),
        "ypp_prop_cap": int(saved_style.get("ypp_prop_cap", ch["ypp_prop_cap"])),
        "dialogue_buffer_sec": 0.15,
        "max_lipsync_drift_ms": 80,
        "code_rescue_enabled": False,
        "status": "setup",
        "phase": "Initialized",
        "progress_pct": 5,
        "scene_timing_patches": {},
        "ypp_overlays": [],
        "created_at": _now(),
    }
    jpath = _save_active_job(job)
    return _tool_result(
        f"Slow English job '{job_id}' tayyar hai ({ch['name']} | Subtitles: {'ON' if use_subs else 'OFF'} | code_rescue_enabled=False).",
        {"job": job, "job_file": str(jpath), "state": _get_studio_state()},
    )


# 4. setup_se_day1_to_7_batch
@mcp.tool(
    name="setup_se_day1_to_7_batch",
    description="Configure a crash-safe Day 1 to Day 7 Slow English multi-episode batch queue in se_batch_state.json.",
    meta=BOTH_META,
)
def setup_se_day1_to_7_batch(
    channel_key: str,
    days_json: str,
    output_root: str = "",
) -> CallToolResult:
    days = json.loads(days_json) if isinstance(days_json, str) else days_json
    if not isinstance(days, list):
        raise ValueError("days_json must be a JSON array of day objects [{day_number, title, clips_dir, bgm_path}].")
    res = se_batch.setup_day1_to_7_batch(channel_key=channel_key, days=days, output_root=output_root)
    return _tool_result(
        f"Day 1-7 Slow English Batch Queue set ho gaya: {res['total_count']} episode(s) queued for '{channel_key}'.",
        {"batch": res, "state": _get_studio_state()},
    )


# 5. get_se_job_progress
@mcp.tool(
    name="get_se_job_progress",
    description="Read live progress of the active Slow English edit job and Day 1-7 batch queue.",
    meta=BOTH_META,
)
def get_se_job_progress(job_id: str = "") -> CallToolResult:
    job = _load_json_safe(JOBS_DIR / job_id / "job.json", None) if job_id.strip() else _load_json_safe(ACTIVE_JOB_FILE, None)
    batch = se_batch.get_batch_status()
    return _tool_result(
        f"Active job: {(job or {}).get('job_id', 'None')} ({(job or {}).get('status', 'idle')}) | Batch: {batch['completed_count']}/{batch['total_count']}.",
        {"job": job, "batch": batch},
    )


# 6. update_se_job_progress
@mcp.tool(
    name="update_se_job_progress",
    description="Update live status, phase, and percent progress for the active Slow English edit job.",
    meta=BOTH_META,
)
def update_se_job_progress(
    status: str,
    phase: str = "",
    progress_pct: int = 0,
    job_id: str = "",
    note: str = "",
) -> CallToolResult:
    job = _load_json_safe(JOBS_DIR / job_id / "job.json", None) if job_id.strip() else _load_json_safe(ACTIVE_JOB_FILE, None)
    if not job:
        job = {"job_id": job_id or "se_active", "channel_key": "robert", "code_rescue_enabled": False}
    job["status"] = status
    if phase:
        job["phase"] = phase
    job["progress_pct"] = max(0, min(100, int(progress_pct)))
    if note:
        job["last_note"] = note
    _save_active_job(job)
    return _tool_result(
        f"Updated job '{job['job_id']}': {job['status']} ({job['progress_pct']}%) — {job.get('phase', '')}.",
        {"job": job},
    )


# 7. get_se_today_completed
@mcp.tool(
    name="get_se_today_completed",
    description="List all Slow English episodes completed today from the namespaced local SQLite cache.",
    meta=BOTH_META,
)
def get_se_today_completed() -> CallToolResult:
    adapter = SlowEnglishDBAdapter()
    rows = adapter.get_today_completed()
    return _tool_result(
        f"Aaj {len(rows)} Slow English episode(s) complete hue hain.",
        {"count": len(rows), "episodes": rows},
    )


# 8. log_se_completed_edit
@mcp.tool(
    name="log_se_completed_edit",
    description="Log a completed Slow English episode into local memory, evolution log, and namespaced Shared DB.",
    meta=BOTH_META,
)
def log_se_completed_edit(
    channel_key: str,
    title: str,
    output_path: str,
    day_label: str = "Day_01",
    render_tier: str = "tier1_colab_nvidia_gpu",
    lipsync_drift_ms: float = 0.0,
    avg_luma: float = 120.0,
    lufs_measured: float = -14.0,
    subtitles_enabled: bool = True,
    ypp_props_count: int = 0,
    qc_passed: bool = True,
    notes: str = "",
) -> CallToolResult:
    res = se_learn.record_completed_episode(
        channel_key=channel_key,
        title=title,
        output_path=output_path,
        day_label=day_label,
        render_tier=render_tier,
        lipsync_drift_ms=lipsync_drift_ms,
        avg_luma=avg_luma,
        lufs_measured=lufs_measured,
        subtitles_enabled=subtitles_enabled,
        ypp_props_count=ypp_props_count,
        qc_passed=qc_passed,
        notes=notes,
    )
    return _tool_result(
        f"Logged Slow English episode '{title}' ({channel_key}) into isolated memory & Shared DB.",
        res,
    )


# 9. check_se_intake_and_lipsync
@mcp.tool(
    name="check_se_intake_and_lipsync",
    description="Inspect Slow English episode clips for stream health, 0.15s spoken dialogue margins, and <80ms baseline lip-sync.",
    meta=BOTH_META,
)
def check_se_intake_and_lipsync(clips_dir: str, expected_scenes: int = 0) -> CallToolResult:
    res = se_intake.inspect_episode_intake(clips_dir=clips_dir, expected_scenes=expected_scenes)
    verdict = "PASS" if res["ok"] else "ISSUES FOUND"
    return _tool_result(
        f"Intake & Lip-Sync Check [{verdict}]: {res['clip_count']} clip(s), {res['total_duration_sec']}s total, 0.15s dialogue buffer locked.",
        res,
    )


# 10. generate_se_karaoke_subtitles
@mcp.tool(
    name="generate_se_karaoke_subtitles",
    description="Generate spell-checked A1-A2 Word-by-Word Karaoke Subtitles (.ass with #FACC15 highlight + .srt) with 0.15s buffer.",
    meta=BOTH_META,
)
def generate_se_karaoke_subtitles(
    media_path: str,
    out_dir: str,
    base_name: str = "episode_karaoke",
    fallback_transcript: str = "",
    whisper_model: str = "tiny.en",
    whisper_device: str = "cpu",
    prefer_fallback_transcript: bool = False,
) -> CallToolResult:
    res = se_sub.build_episode_karaoke_subtitles(
        media_path=media_path,
        out_dir=out_dir,
        base_name=base_name,
        fallback_transcript=fallback_transcript,
        whisper_model=whisper_model,
        whisper_device=whisper_device,
        prefer_fallback_transcript=prefer_fallback_transcript,
    )
    return _tool_result(
        f"Karaoke Subtitles {'ready' if res.get('ok') else 'failed'}: {res.get('cue_count', 0)} cues, {res.get('word_count', 0)} words (#FACC15 active highlight).",
        res,
    )


# 11. render_se_ypp_teaching_overlay
@mcp.tool(
    name="render_se_ypp_teaching_overlay",
    description="Render a bright kid-safe YPP teaching overlay (SE_01..SE_12) to transparent 1920x1080 PNG, enforcing <=3-4 cap and face-safe zones.",
    meta=BOTH_META,
)
def render_se_ypp_teaching_overlay(
    overlay_id: str,
    params_json: str,
    out_png: str,
    episode_props_already_used: int = 0,
    max_props_cap: int = 4,
) -> CallToolResult:
    params = json.loads(params_json) if isinstance(params_json, str) else params_json
    res = se_ov.render_se_overlay_png(
        overlay_id=overlay_id,
        params=params or {},
        out_png=out_png,
        episode_props_already_used=episode_props_already_used,
        max_props_cap=max_props_cap,
    )
    return _tool_result(
        f"Rendered YPP overlay {res['overlay_id']} ({res['engine']}) -> {res['png_path']} ({res['props_used_after']}/{res['max_props_cap']}).",
        res,
    )


# 12. list_se_overlays
@mcp.tool(
    name="list_se_overlays",
    description="List all 12 bright kid-safe Slow English YPP teaching overlays and karaoke subtitle engine spec.",
    meta=BOTH_META,
)
def list_se_overlays() -> CallToolResult:
    cat = se_ov.load_se_overlay_catalog()
    return _tool_result(
        f"Loaded {len(cat.get('overlays', []))} bright kid-safe Slow English overlays (Cap <= 4 Story / <= 3 Baby).",
        cat,
    )


# 13. patch_se_scene_timing
@mcp.tool(
    name="patch_se_scene_timing",
    description="Patch safe start/end trim offsets for a specific Slow English scene while enforcing >= 0.15s spoken dialogue margin.",
    meta=BOTH_META,
)
def patch_se_scene_timing(
    scene_name: str,
    trim_start_sec: float = 0.0,
    trim_end_sec: float = 0.0,
    audio_crossfade_sec: float = 0.20,
    job_id: str = "",
) -> CallToolResult:
    if trim_start_sec < 0 or (trim_end_sec > 0 and trim_end_sec <= trim_start_sec + 0.30):
        raise ValueError("Invalid scene timing patch: must preserve >= 0.30s audible speech span.")
    job = _load_json_safe(JOBS_DIR / job_id / "job.json", None) if job_id.strip() else _load_json_safe(ACTIVE_JOB_FILE, None)
    if not job:
        raise RuntimeError("No active Slow English job found. Call setup_se_edit_job first.")
    patches = job.setdefault("scene_timing_patches", {})
    patches[scene_name] = {
        "trim_start_sec": round(float(trim_start_sec), 3),
        "trim_end_sec": round(float(trim_end_sec), 3),
        "audio_crossfade_sec": max(0.15, min(0.25, float(audio_crossfade_sec))),
        "dialogue_buffer_sec": 0.15,
        "updated_at": _now(),
    }
    _save_active_job(job)
    return _tool_result(
        f"Patched timing for '{scene_name}' in job '{job['job_id']}' (0.15s dialogue buffer protected).",
        {"job_id": job["job_id"], "patch": patches[scene_name]},
    )


# 14. render_se_episode
@mcp.tool(
    name="render_se_episode",
    description="Assemble & render a Slow English episode via Cloud-First GPU Router (blocks silent CPU fallback unless emergency_local_override=True).",
    meta=BOTH_META,
)
def render_se_episode(
    job_id: str,
    channel_key: str,
    clips_dir: str,
    output_mp4: str,
    episode_title: str = "Slow English Episode",
    subtitle_ass_path: str = "",
    ypp_overlays_json: str = "[]",
    bgm_path: str = "",
    sfx_events_json: str = "[]",
    emergency_local_override: bool = False,
    export_xml: bool = True,
    fps: int = 30,
) -> CallToolResult:
    overlays = json.loads(ypp_overlays_json) if ypp_overlays_json.strip() else []
    sfx_events = json.loads(sfx_events_json) if sfx_events_json.strip() else []
    res = se_asm.assemble_slow_english_episode(
        job_id=job_id,
        channel_key=channel_key,
        clips_dir=clips_dir,
        output_mp4=output_mp4,
        episode_title=episode_title,
        subtitle_ass_path=subtitle_ass_path,
        ypp_overlays=overlays,
        bgm_path=bgm_path,
        sfx_events=sfx_events,
        emergency_local_override=emergency_local_override,
        export_xml=export_xml,
        fps=fps,
    )
    return _tool_result(
        f"Slow English Episode '{episode_title}' routed via {res['render_tier']} ({res['video_codec']}) -> {res['output_mp4']}. {res['unit_guard_alert']}",
        res,
    )


# 15. export_se_timeline_xml
@mcp.tool(
    name="export_se_timeline_xml",
    description="Export Premiere Pro / CapCut compatible XMEML (.xml) timeline for a Slow English clips folder.",
    meta=BOTH_META,
)
def export_se_timeline_xml(
    episode_title: str,
    clips_dir: str,
    out_xml: str,
    fps: int = 30,
) -> CallToolResult:
    intake = se_intake.inspect_episode_intake(clips_dir)
    valid = [c for c in intake["clips"] if c.get("ok")]
    if not valid:
        raise RuntimeError(f"No readable video clips in '{clips_dir}' for XML export.")
    xml_path = se_asm.export_premiere_capcut_xmeml(episode_title, valid, out_xml, fps=fps)
    return _tool_result(
        f"Exported Slow English XMEML timeline ({len(valid)} clips) -> {xml_path}",
        {"ok": True, "xml_path": str(xml_path), "clips_count": len(valid)},
    )


# 16. run_se_kids_qc
@mcp.tool(
    name="run_se_kids_qc",
    description="Run real FFprobe/FFmpeg Kids & Lip-Sync QC (<80ms drift, warm luma >=55, 0 black/freeze, -14 LUFS, code_rescue_enabled=False).",
    meta=BOTH_META,
)
def run_se_kids_qc(video_path: str, channel_key: str = "robert") -> CallToolResult:
    res = se_qc.audit_slow_english_video(video_path=video_path, channel_key=channel_key, code_rescue_enabled=False)
    verdict = "PASS" if res["passed"] else "FAIL"
    return _tool_result(
        f"Slow English Kids & Lip-Sync QC [{verdict}]: Drift={res['metrics']['Lip-Sync Drift (ms)']}ms, Luma={res['metrics']['Average Warm Luma (YAVG >= 55)']}, Report={res['report_html']}",
        res,
    )


# 17. verify_se_final_video
@mcp.tool(
    name="verify_se_final_video",
    description="Final independent verification gate before uploading a Slow English episode (alias to full Kids & Lip-Sync QC + Auto-Disconnect reminder).",
    meta=BOTH_META,
)
def verify_se_final_video(video_path: str, channel_key: str = "robert") -> CallToolResult:
    res = se_qc.audit_slow_english_video(video_path=video_path, channel_key=channel_key, code_rescue_enabled=False)
    res["colab_unit_guard"] = (
        "FINAL VERIFY DONE: Agar Colab GPU abhi tak connected hai to FORAN disconnect karein taake units zaya na hon!"
    )
    verdict = "VERIFIED PASS" if res["passed"] else "VERIFICATION FAILED"
    return _tool_result(f"[{verdict}] {video_path} | {res['colab_unit_guard']}", res)


# 18. manage_se_batch_queue
@mcp.tool(
    name="manage_se_batch_queue",
    description="Manage Day 1-7 Slow English Batch Queue: action in [status, add, run, resume, clear].",
    meta=BOTH_META,
)
def manage_se_batch_queue(
    action: str = "status",
    channel_key: str = "robert",
    day_number: int = 1,
    clips_dir: str = "",
    title: str = "",
    bgm_path: str = "",
    subtitle_ass_path: str = "",
    emergency_local_override: bool = False,
    dry_run: bool = False,
) -> CallToolResult:
    act = action.strip().lower()
    if act == "add":
        res = se_batch.add_batch_item(
            channel_key=channel_key,
            day_number=day_number,
            clips_dir=clips_dir,
            title=title,
            bgm_path=bgm_path,
            subtitle_ass_path=subtitle_ass_path,
        )
        msg = f"Queued {res['item']['day_label']} ({res['item']['job_id']})."
    elif act in ("run", "resume"):
        res = se_batch.run_batch_queue(
            resume=(act == "resume"),
            emergency_local_override=emergency_local_override,
            dry_run=dry_run,
        )
        msg = f"Batch Queue {res['queue_status']}: {res['completed_count']}/{res['total_count']} completed."
    elif act == "clear":
        res = se_batch.clear_batch_queue()
        msg = "Cleared Slow English Day 1-7 Batch Queue."
    else:
        res = se_batch.get_batch_status()
        msg = f"Slow English Batch Queue ({res['queue_status']}): {res['completed_count']}/{res['total_count']} completed."
    return _tool_result(msg, {"batch": res, "state": _get_studio_state(emergency_local_override=emergency_local_override)})


# 19. scan_se_music_library
@mcp.tool(
    name="scan_se_music_library",
    description="Scan D:\\Slow_English_Editor_Studio\\sfx_and_bgm_bank (or custom folder) for warm family BGM & micro-SFX tracks.",
    meta=BOTH_META,
)
def scan_se_music_library(music_dir: str = "") -> CallToolResult:
    target = Path(music_dir.strip()) if music_dir.strip() else (LOCAL_STUDIO_ROOT / "sfx_and_bgm_bank")
    audio_exts = {".wav", ".mp3", ".m4a", ".ogg", ".flac"}
    files = []
    if target.is_dir():
        for f in sorted(target.rglob("*")):
            if f.is_file() and f.suffix.lower() in audio_exts:
                files.append({
                    "name": f.name,
                    "path": str(f),
                    "size_kb": round(f.stat().st_size / 1024, 1),
                    "ext": f.suffix.lower(),
                })
    return _tool_result(
        f"Scanned '{target}': found {len(files)} family audio/SFX track(s).",
        {"dir": str(target), "count": len(files), "tracks": files},
    )


# 20. get_se_channel_style
@mcp.tool(
    name="get_se_channel_style",
    description="Get the locked Slow English channel style, karaoke subtitle toggle state, palette, and edit skill path.",
    meta=BOTH_META,
)
def get_se_channel_style(channel_key: str) -> CallToolResult:
    ch = se_reg.get_se_channel(channel_key)
    adapter = SlowEnglishDBAdapter()
    saved = adapter.get_channel_style(ch["key"]) or {}
    merged = {**ch, **saved, "code_rescue_enabled": False}
    return _tool_result(
        f"Channel '{merged['name']}': Subtitles={'ON' if merged['subtitles_enabled'] else 'OFF'}, YPP Cap={merged['ypp_prop_cap']}, code_rescue_enabled=False.",
        {"channel": merged},
    )


# 21. save_se_channel_style
@mcp.tool(
    name="save_se_channel_style",
    description="Save per-channel Slow English settings (such as toggling Karaoke Subtitles ON/OFF, YPP cap <=4, or BGM mood) inside the isolated Slow English namespace.",
    meta=BOTH_META,
)
def save_se_channel_style(
    channel_key: str,
    subtitles_enabled: bool | None = None,
    ypp_prop_cap: int | None = None,
    bgm_mood: str = "",
    audio_crossfade_sec: float | None = None,
) -> CallToolResult:
    ch = se_reg.get_se_channel(channel_key)
    adapter = SlowEnglishDBAdapter()
    cur = {**ch, **(adapter.get_channel_style(ch["key"]) or {})}
    if subtitles_enabled is not None:
        cur["subtitles_enabled"] = bool(subtitles_enabled)
    if ypp_prop_cap is not None:
        cur["ypp_prop_cap"] = max(1, min(4, int(ypp_prop_cap)))
    if bgm_mood.strip():
        cur["bgm_mood"] = bgm_mood.strip()
    if audio_crossfade_sec is not None:
        cur["audio_crossfade_sec"] = max(0.15, min(0.25, float(audio_crossfade_sec)))
    cur["code_rescue_enabled"] = False
    cur["Editor_Plugin"] = "slow-english-video-editor"
    cur["Track"] = "Slow English"
    res = adapter.save_channel_style(ch["key"], cur)
    return _tool_result(
        f"Saved style for '{ch['name']}' (Subtitles: {'ON' if cur['subtitles_enabled'] else 'OFF'}, YPP Cap: {cur['ypp_prop_cap']}).",
        {"saved": res, "state": _get_studio_state()},
    )


# 22. add_custom_se_channel
@mcp.tool(
    name="add_custom_se_channel",
    description="1-Click Wizard to onboard a new Slow English / Kids Family channel cleanly with its own _EDIT_SKILL.md and isolated DB style.",
    meta=BOTH_META,
)
def add_custom_se_channel(
    name: str,
    key: str = "",
    pool: str = "Pool B",
    clip_duration_range: str = "8-10s",
    target_clip_seconds: float = 9.0,
    subtitles_enabled: bool = True,
    ypp_prop_cap: int = 4,
    primary_hex: str = "#0284C7",
    secondary_hex: str = "#F59E0B",
    bgm_mood: str = "Warm Acoustic Family Piano",
) -> CallToolResult:
    res = se_adder.add_custom_family_channel(
        name=name,
        key=key,
        pool=pool,
        clip_duration_range=clip_duration_range,
        target_clip_seconds=target_clip_seconds,
        subtitles_enabled=subtitles_enabled,
        ypp_prop_cap=ypp_prop_cap,
        primary_hex=primary_hex,
        secondary_hex=secondary_hex,
        bgm_mood=bgm_mood,
    )
    return _tool_result(
        f"New Slow English family channel '{res['channel']['name']}' ({res['channel']['code']}) onboarded cleanly!",
        {"created": res, "state": _get_studio_state()},
    )


# 23. add_se_editing_lesson
@mcp.tool(
    name="add_se_editing_lesson",
    description="Record a Slow English editing/lip-sync/subtitle lesson into local memory, per-channel _EDIT_SKILL.md, and namespaced Shared DB.",
    meta=BOTH_META,
)
def add_se_editing_lesson(
    channel_key: str,
    lesson_text: str,
    category: str = "pacing_and_lipsync",
) -> CallToolResult:
    res = se_learn.record_editing_lesson(channel_key=channel_key, lesson_text=lesson_text, category=category)
    return _tool_result(
        f"Recorded Slow English editing lesson for '{channel_key}' ({category}).",
        {"recorded": res, "state": _get_studio_state()},
    )


# 24. open_se_target
@mcp.tool(
    name="open_se_target",
    description="Open a Slow English output file, QC HTML report, or local folder on Windows PC.",
    meta=BOTH_META,
)
def open_se_target(target_path: str, reveal_folder: bool = False) -> CallToolResult:
    p = Path(target_path)
    if not p.exists():
        return _tool_result(f"Path not found: {p}", {"ok": False, "path": str(p)})
    if os.name == "nt":
        if reveal_folder and p.is_file():
            subprocess.Popen(["explorer", f"/select,{p}"])
        else:
            os.startfile(str(p))  # type: ignore[attr-defined]
    return _tool_result(f"Opened on PC: {p}", {"ok": True, "path": str(p)})


# 25. check_preflight_mcp_gpu_gate
@mcp.tool(
    name="check_preflight_mcp_gpu_gate",
    description="RULE #0 UNBYPASSABLE PRE-FLIGHT GATE: Verify live Colab NVIDIA GPU, Drive Persistent Auth, Slow English MCP, Flow MCP, and Laptop RAM/QuickSync telemetry.",
    meta=BOTH_META,
)
def check_preflight_mcp_gpu_gate(emergency_local_override: bool = False) -> CallToolResult:
    status = preflight_gate.run_preflight_gate(emergency_local_override=emergency_local_override)
    return _tool_result(status["roman_urdu_banner"], status)


# 26. trigger_colab_connect
@mcp.tool(
    name="trigger_colab_connect",
    description="1-Click Colab Connect: opens Google Colab in Chrome, launches persistent Keep-Alive Terminal, and returns instant Chat auto-connect prompt (or locks verified GPU heartbeat).",
    meta=BOTH_META,
)
def trigger_colab_connect(mark_connected_gpu_name: str = "", open_browser: bool = True, open_terminal: bool = True) -> CallToolResult:
    hb_path = LOCAL_STUDIO_ROOT / "inbox_bridge" / "colab_gpu_heartbeat.json"
    hb_path.parent.mkdir(parents=True, exist_ok=True)
    if mark_connected_gpu_name.strip():
        payload = {
            "connected": True,
            "gpu_name": mark_connected_gpu_name.strip(),
            "updated_at": _now(),
            "updated_at_epoch": datetime.now(timezone.utc).timestamp(),
        }
        hb_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        st = preflight_gate.run_preflight_gate(emergency_local_override=False)
        return _tool_result(
            f"Colab GPU heartbeat locked ({mark_connected_gpu_name.strip()}). {st['roman_urdu_banner']}",
            {"heartbeat_path": str(hb_path), "preflight": st, "state": _get_studio_state()},
        )

    launch = setup_heal.launch_colab_keepalive_terminal(open_browser=open_browser, open_terminal=open_terminal)
    return _tool_result(
        launch["message_ru"],
        {
            **launch,
            "action": "invoke_colab_mcp_open_colab_browser_connection",
            "heartbeat_file": str(hb_path),
            "preflight": preflight_gate.run_preflight_gate(emergency_local_override=False),
        },
    )


# 28. check_new_user_setup_health
@mcp.tool(
    name="check_new_user_setup_health",
    description="Check all dependencies a new user needs (Python, FFmpeg, uvx/colab-mcp, Drive Persistent Auth, Flow MCP, Whisper/Playwright/Kaggle) and return a clear human-friendly checklist.",
    meta=BOTH_META,
)
def check_new_user_setup_health() -> CallToolResult:
    res = setup_heal.check_new_user_setup_health(plugin_id="slow-english-video-editor")
    return _tool_result(res["summary_ru"], res)


# 29. run_auto_install_and_fix
@mcp.tool(
    name="run_auto_install_and_fix",
    description="1-Click New-User Auto-Installer & Self-Healer: installs missing Python packages, registers colab-mcp in mcp_config.json, launches persistent Keep-Alive Terminal, and returns auto-fix Chat prompt.",
    meta=BOTH_META,
)
def run_auto_install_and_fix(open_terminal: bool = True, issue_context: str = "") -> CallToolResult:
    res = setup_heal.run_auto_install_and_fix(plugin_id="slow-english-video-editor", open_terminal=open_terminal, issue_context=issue_context)
    return _tool_result(res["message_ru"], res)


# 30. browse_pc_path
@mcp.tool(
    name="browse_pc_path",
    description="Open native Windows Folder or File picker dialog so operators never have to type paths manually.",
    meta=BOTH_META,
)
def browse_pc_path(mode: str = "folder", title: str = "Select Folder", filter_str: str = "All Files (*.*)|*.*") -> CallToolResult:
    res = setup_heal.browse_pc_path(mode=mode, title=title, filter_str=filter_str)
    return _tool_result(f"Selected: {res['path']}" if res.get("ok") else "Picker cancelled.", res)


# 31. launch_colab_keepalive_terminal
@mcp.tool(
    name="launch_colab_keepalive_terminal",
    description="Open Google Colab in Chrome and launch the persistent background PowerShell Keep-Alive & Health Monitor Terminal.",
    meta=BOTH_META,
)
def launch_colab_keepalive_terminal(open_browser: bool = True, open_terminal: bool = True) -> CallToolResult:
    res = setup_heal.launch_colab_keepalive_terminal(open_browser=open_browser, open_terminal=open_terminal, plugin_id="slow-english-video-editor")
    return _tool_result(res["message_ru"], res)


# 32. launch_chat_action
@mcp.tool(
    name="launch_chat_action",
    description="Universal Sidebar-to-Chat Launcher: creates & starts a live Antigravity Chat with the given prompt via ConversationService so ALL work runs in Antigravity Chat (works from Sidebar Global View!).",
    meta=BOTH_META,
)
def launch_chat_action(prompt_text: str, title: str = "Slow English Video Editor Task", model: str = "flash") -> CallToolResult:
    res = setup_heal.launch_chat_action(prompt_text=prompt_text, title=title, plugin_tag="slow-english-video-editor", model=model)
    return _tool_result(res.get("message_ru", "Chat launcher executed."), res)


# 33. connect_service_action
@mcp.tool(
    name="connect_service_action",
    description="Universal 1-Click Connector for ANY unsigned-in or disconnected service (`colab` | `drive` | `flow` | `all_install`): launches browser/terminal helper AND starts Antigravity Chat automatically.",
    meta=BOTH_META,
)
def connect_service_action(service: str = "colab", auto_launch_chat: bool = True) -> CallToolResult:
    res = setup_heal.connect_service_action(service=service, plugin_id="slow-english-video-editor", auto_launch_chat=auto_launch_chat)
    return _tool_result(res.get("message_ru", "Connector executed."), res)


# 27. run_laptop_light_cleanup
@mcp.tool(
    name="run_laptop_light_cleanup",
    description="Run 16 GB Laptop Light Shield: inspect or safely clean stale headless render helpers and scratch temps without touching real Chrome/Edge.",
    meta=BOTH_META,
)
def run_laptop_light_cleanup(clean: bool = False) -> CallToolResult:
    res = shield.run_laptop_shield(clean=bool(clean))
    return _tool_result(
        f"Laptop Light Shield ({res['mode']}): RAM {res['telemetry']['ram_percent']}%, freed {res['freed_mb']} MB, terminated {len(res['terminated_pids'])} stale helper(s). Real Chrome untouched.",
        res,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Slow English Video Editor v12.0 MCP Server")
    parser.add_argument("--data_dir", default="")
    parser.parse_args()
    # Ensure local studio folders & SQLite WAL exist quietly (zero stdout output!)
    for sub in ("skills_vault", "sfx_and_bgm_bank", "memory", "database", "inbox_bridge", "jobs", "backups"):
        (LOCAL_STUDIO_ROOT / sub).mkdir(parents=True, exist_ok=True)
    SlowEnglishDBAdapter()
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
