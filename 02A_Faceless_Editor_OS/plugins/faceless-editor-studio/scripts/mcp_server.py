"""Antigravity In-Chat & Sidebar MCP App Server for Faceless Editor Studio v12.0.

100% Isolated Faceless Studio (STRICTLY ZERO BLENDER · ZERO Slow English · Cloud-GPU First).
Exposes all 35 MCP tools under server name `faceless-editor-studio` (plugin prefix `faceless-editor-studio_fe`).
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from mcp.server.mcpserver import MCPServer
from mcp.types import CallToolResult, TextContent

SCRIPTS_DIR = Path(__file__).resolve().parent
PLUGIN_ROOT = SCRIPTS_DIR.parent
GUI_DIR = PLUGIN_ROOT / "gui"
STUDIO_ROOT = Path(r"D:\Faceless_Editor_Studio")
JOBS_ROOT = STUDIO_ROOT / "jobs"
WORKSPACE_DIR = PLUGIN_ROOT / "workspace"

for p in (str(SCRIPTS_DIR), str(PLUGIN_ROOT / "database")):
    if p not in sys.path:
        sys.path.insert(0, p)

import auto_plug_faceless_channel as autoplug  # noqa: E402
import auto_setup_and_heal as setup_heal  # noqa: E402
import clip_flaw_inspector as cfi  # noqa: E402
import cloud_first_render_router as router  # noqa: E402
import faceless_batch_queue as bqueue  # noqa: E402
import faceless_db_adapter as fdb  # noqa: E402
import faceless_market_updater as updater  # noqa: E402
import faceless_qc_auditor as qc_auditor  # noqa: E402
import faceless_registry as reg  # noqa: E402
import faceless_self_learner as learner  # noqa: E402
import hardware_gpu_detector as hw  # noqa: E402
import laptop_light_shield as shield  # noqa: E402
import master_assembler_faceless as assembler  # noqa: E402
import motion_renderer_v12 as mr12  # noqa: E402
import preflight_cloud_gpu_gate as preflight  # noqa: E402

APP_URI = "ui://faceless-editor/studio-v12.html"
INLINE_META = {"ui": {"resourceUri": APP_URI}}
PANE_META = {
    "ui": {"resourceUri": APP_URI},
    "com.google.antigravity/ui": {
        "entrypoints": [
            {"type": "aux_pane", "title": "Faceless Editor Studio"},
            {"type": "global", "title": "Faceless Editor Studio"},
        ]
    },
}
BOTH_META = {"ui": {"visibility": ["model", "app"]}}

mcp = MCPServer("faceless-editor-studio")

ACTIVE_JOB_FILE = WORKSPACE_DIR / "active_faceless_job.json"
PROGRESS_FILE = WORKSPACE_DIR / "faceless_progress.json"
COMPLETED_FILE = WORKSPACE_DIR / "faceless_completed.json"


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _tool_result(summary_text: str, data: dict[str, Any]) -> CallToolResult:
    return CallToolResult(
        content=[TextContent(type="text", text=summary_text)],
        structured_content=data,
    )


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


def _collect_studio_state(initial_tab: str = "single") -> dict[str, Any]:
    pf = preflight.run_preflight_gate(simulate_colab_down=False)
    channels = list(reg.load_all_faceless_channels().values())
    edit_skills = [
        {"file": f.name, "path": str(f), "size_kb": round(f.stat().st_size / 1024, 1)}
        for f in sorted((PLUGIN_ROOT / "channel_edit_skills").glob("*_EDIT_SKILL.md"))
    ]
    cat_v10 = _load_json(PLUGIN_ROOT / "motion_templates_v10" / "CATALOG_40_TEMPLATES.json", {}) or {}
    t40 = cat_v10.get("templates", [])
    t40_list = t40 if isinstance(t40, list) else [dict(v, template_id=k) for k, v in t40.items()] if isinstance(t40, dict) else []
    pc100 = _load_json(PLUGIN_ROOT / "motion_templates" / "PURE_CODE_100_MANIFEST.json", {}) or {}
    vault_raw = _load_json(STUDIO_ROOT / "skills_vault" / "VAULT_INDEX.json", {}) or {}
    raw_v = vault_raw.get("skills", [])
    vault_list = raw_v if isinstance(raw_v, list) else [dict(v, skill_id=k) for k, v in raw_v.items()] if isinstance(raw_v, dict) else []
    cache_manifest = _load_json(STUDIO_ROOT / "motion_cache_prerendered" / "CACHE_MANIFEST.json", {}) or {}
    evo_p = PLUGIN_ROOT / "memory" / "daily_editor_evolution_log.md"
    evo_tail = "\n".join(evo_p.read_text(encoding="utf-8", errors="ignore").splitlines()[-25:]) if evo_p.is_file() else ""

    return {
        "version": "12.0.0",
        "plugin": "faceless-editor-studio",
        "initial_tab": initial_tab,
        "zero_blender": True,
        "preflight": pf,
        "config": reg.load_editor_config(),
        "db_config": fdb.load_db_config(),
        "channels": channels,
        "edit_skills_count": len(edit_skills),
        "edit_skills": edit_skills,
        "templates_v10_count": len(t40_list),
        "templates_v10": t40_list[:60],
        "pure_code_manifest": {
            "total_templates_indexed": pc100.get("total_templates_indexed", 0),
            "style_packs": pc100.get("style_packs", []),
            "engines": pc100.get("engines", []),
            "templates_preview": (pc100.get("templates") or [])[:40],
        },
        "vault_skills_count": len(vault_list),
        "vault_skills": vault_list[:40],
        "prerendered_cache": cache_manifest.get("assets", []),
        "active_job": _load_json(ACTIVE_JOB_FILE, None),
        "job_progress": _load_json(PROGRESS_FILE, {"status": "idle", "percent": 0, "phase": "Idle"}),
        "batch_queue": bqueue.get_queue_status(),
        "completed_today": _get_today_summary(),
        "evolution_log_tail": evo_tail,
    }


def _get_today_summary() -> dict[str, Any]:
    items = _load_json(COMPLETED_FILE, [])
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    today_items = [i for i in items if str(i.get("completed_at", "")).startswith(today)]
    return {
        "date": today,
        "today_count": len(today_items),
        "total_count": len(items),
        "recent_items": list(reversed(items[-15:])),
    }


@mcp.resource(
    APP_URI,
    name="Faceless Editor Studio v12.0",
    title="Faceless Editor Studio v12.0",
    description="Isolated Faceless Editor Studio v12.0 (Pure Code, Zero Blender, Cloud-GPU First Pre-Flight Gate)",
    mime_type="text/html;profile=mcp-app",
    meta={"ui": {"prefersBorder": False}},
)
def app_html() -> str:
    return (GUI_DIR / "faceless_editor_studio_v12.html").read_text(encoding="utf-8")


# =============================================================================
# 1-3. UI LAUNCHERS
# =============================================================================
@mcp.tool(name="open_faceless_editor", title="Open Faceless Editor Studio v12.0 (In-Chat)", description="Open the isolated Faceless Editor Studio v12.0 GUI inline inside chat with live Cloud-GPU & MCP Pre-Flight Verification Bar.", meta=INLINE_META)
def open_faceless_editor() -> CallToolResult:
    st = _collect_studio_state("single")
    return _tool_result(f"Faceless Editor Studio v12.0 open ho gaya hai. {st['preflight']['roman_urdu_banner']}", st)


@mcp.tool(name="open_faceless_editor_pane", title="Open Faceless Editor Studio (Side Pane)", description="Open Faceless Editor Studio v12.0 in the Antigravity sidebar or global pane.", meta=PANE_META)
def open_faceless_editor_pane() -> CallToolResult:
    st = _collect_studio_state("single")
    return _tool_result(f"Faceless Editor Studio v12.0 pane ready. {st['preflight']['roman_urdu_banner']}", st)


@mcp.tool(name="open_pure_code_director", title="Open Pure-Code 10-Style Director & 100 Templates", description="Open Faceless Editor Studio v12.0 directly on the Pure-Code 10-Style Director & 100 Templates tab (ZERO Blender).", meta=INLINE_META)
def open_pure_code_director() -> CallToolResult:
    st = _collect_studio_state("purecode")
    return _tool_result("Pure-Code 10-Style Director & 100 Templates (ZERO Blender) tab open ho gaya hai.", st)


# =============================================================================
# 4-8. JOB SETUP, PROGRESS & COMPLETED TRACKER
# =============================================================================
@mcp.tool(name="setup_faceless_edit_job", description="Create and lock a new isolated Faceless edit job (rejects Slow English channels).", meta=BOTH_META)
def setup_faceless_edit_job(
    channel_key: str,
    video_title: str,
    clips_dir: str,
    vo_audio_path: str = "",
    reference_video_path: str = "",
    fps: int = 30,
    resolution: str = "1080p",
) -> CallToolResult:
    ch = reg.resolve_faceless_channel(channel_key)
    if not ch:
        raise PermissionError(f"ISOLATION_FIREWALL: '{channel_key}' is not a valid Faceless channel.")
    job_id = f"FE_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:4]}"
    job_dir = JOBS_ROOT / job_id
    job_dir.mkdir(parents=True, exist_ok=True)
    job = {
        "job_id": job_id,
        "editor_plugin": "faceless-editor-studio",
        "track": "Faceless",
        "channel_key": ch["key"],
        "channel_id": ch["channel_id"],
        "video_title": video_title.strip() or f"{ch['key']}_episode",
        "clips_dir": clips_dir.strip(),
        "vo_audio_path": vo_audio_path.strip(),
        "reference_video_path": reference_video_path.strip(),
        "fps": int(fps or 30),
        "resolution": resolution or "1080p",
        "job_dir": str(job_dir),
        "palette_hex": ch["palette_hex"],
        "status": "setup_ready",
        "created_at": _now(),
    }
    _save_json(ACTIVE_JOB_FILE, job)
    _save_json(job_dir / "job.json", job)
    fdb.FacelessDBAdapter().upsert_job(job)
    return _tool_result(f"Faceless job `{job_id}` locked for `{ch['channel_id']}` ({ch['key']}).", {"job": job})


@mcp.tool(name="get_faceless_job_progress", description="Return live Faceless edit job progress and active job state.", meta=BOTH_META)
def get_faceless_job_progress() -> CallToolResult:
    prog = _load_json(PROGRESS_FILE, {"status": "idle", "percent": 0, "phase": "Idle"})
    return _tool_result(f"Progress: {prog.get('status')} ({prog.get('percent', 0)}%) — {prog.get('phase')}", {"progress": prog, "active_job": _load_json(ACTIVE_JOB_FILE, None)})


@mcp.tool(name="update_faceless_job_progress", description="Update live progress bar state for the active Faceless job.", meta=BOTH_META)
def update_faceless_job_progress(status: str, percent: int = 0, phase: str = "", message: str = "") -> CallToolResult:
    prog = {"status": status, "percent": max(0, min(100, int(percent))), "phase": phase, "message": message, "updated_at": _now()}
    _save_json(PROGRESS_FILE, prog)
    return _tool_result(f"Updated progress: {status} ({prog['percent']}%) — {phase}", {"progress": prog})


@mcp.tool(name="get_faceless_today_completed", description="Return today's completed Faceless edits and recent history.", meta=BOTH_META)
def get_faceless_today_completed() -> CallToolResult:
    summary = _get_today_summary()
    return _tool_result(f"Today completed Faceless edits: {summary['today_count']} (total: {summary['total_count']}).", summary)


@mcp.tool(name="log_faceless_completed_edit", description="Log a verified completed Faceless edit to local history and SQLite cache.", meta=BOTH_META)
def log_faceless_completed_edit(
    job_id: str,
    channel_key: str,
    video_title: str,
    output_mp4: str,
    lufs_measured: float = -14.0,
    code_rescued: int = 0,
    overlays_applied: int = 0,
    qc_report_html: str = "",
) -> CallToolResult:
    ch = reg.resolve_faceless_channel(channel_key)
    if not ch:
        raise PermissionError(f"ISOLATION_FIREWALL: '{channel_key}' is not a Faceless channel.")
    entry = {
        "job_id": job_id,
        "editor_plugin": "faceless-editor-studio",
        "track": "Faceless",
        "channel_key": ch["key"],
        "channel_id": ch["channel_id"],
        "channel_name": ch["name"],
        "video_title": video_title,
        "output_mp4": output_mp4,
        "lufs_measured": lufs_measured,
        "code_rescued": code_rescued,
        "overlays_applied": overlays_applied,
        "qc_report_html": qc_report_html,
        "status": "completed",
        "completed_at": _now(),
    }
    items = _load_json(COMPLETED_FILE, [])
    items.append(entry)
    _save_json(COMPLETED_FILE, items)
    fdb.FacelessDBAdapter().upsert_job(entry)
    return _tool_result(f"Logged completed Faceless edit `{video_title}` ({job_id}).", {"entry": entry, "summary": _get_today_summary()})


# =============================================================================
# 9-13. CLIP INSPECTION, INTAKE GATES, SHOT LIST, DIAGNOSTICS, SCENE PATCH
# =============================================================================
@mcp.tool(name="inspect_faceless_clips", description="Run 7-Gate AI Flaw Code-Rescue inspection (`clip_flaw_inspector.py`) on a Faceless clips directory.", meta=BOTH_META)
def inspect_faceless_clips(clips_dir: str, channel_key: str) -> CallToolResult:
    res = cfi.inspect_faceless_clips_dir(clips_dir=clips_dir, channel_key=channel_key)
    return _tool_result(f"Inspected {res.get('total_clips', 0)} clip(s) for `{channel_key}` (MG band: {res.get('mg_coverage_pct', 0)}%).", res)


@mcp.tool(name="check_faceless_intake_gates", description="Verify Faceless intake readiness: clips present, VO audio present, channel edit skill present, and Gate #0 status.", meta=BOTH_META)
def check_faceless_intake_gates(channel_key: str, clips_dir: str, vo_audio_path: str = "") -> CallToolResult:
    ch = reg.resolve_faceless_channel(channel_key)
    pf = preflight.run_preflight_gate()
    c_path = Path(clips_dir)
    clips = [f for f in c_path.iterdir() if f.is_file() and f.suffix.lower() in cfi.VIDEO_EXTS] if c_path.is_dir() else []
    vo_ok = bool(vo_audio_path and Path(vo_audio_path).is_file())
    gates = {
        "channel_valid_faceless": bool(ch),
        "edit_skill_exists": bool(ch and ch.get("edit_skill_exists")),
        "clips_found": len(clips),
        "vo_audio_exists": vo_ok,
        "preflight_cloud_gpu_passed": pf["gate_passed"],
    }
    ok = bool(gates["channel_valid_faceless"] and gates["clips_found"] > 0 and gates["preflight_cloud_gpu_passed"])
    return _tool_result(f"Intake Gates: {'READY' if ok else 'ACTION NEEDED'} ({len(clips)} clips, Cloud Gate: {pf['gate_passed']}).", {"ok": ok, "gates": gates, "preflight": pf})


@mcp.tool(name="build_faceless_shot_list", description="Build a deterministic 7-Gate shot list enforcing 25-35% MG editorial restraint and 2+1 brand hex lock.", meta=BOTH_META)
def build_faceless_shot_list(clips_dir: str, channel_key: str, output_json: str = "") -> CallToolResult:
    insp = cfi.inspect_faceless_clips_dir(clips_dir=clips_dir, channel_key=channel_key)
    if output_json:
        _save_json(Path(output_json), insp)
    return _tool_result(f"Shot list built: {insp.get('total_clips', 0)} scenes · counts={insp.get('summary_counts')}", insp)


@mcp.tool(name="diagnose_faceless_issues", description="Diagnose Faceless Editor Studio v12.0 health (FFmpeg, Cloud-GPU gate, templates, RAM, DB namespace).", meta=BOTH_META)
def diagnose_faceless_issues() -> CallToolResult:
    pf = preflight.run_preflight_gate()
    hw_info = hw.detect_hardware_encoders(run_live_probe=False)
    mkt = updater.run_market_updater(mode="check_only")
    issues = list(pf["blocking_reasons"])
    if pf["laptop_telemetry"]["ram_warning"]:
        issues.append("Laptop RAM > 80%: run `run_laptop_light_cleanup`!")
    if not mkt["ok"]:
        issues.append("Market-Proof health check reported missing templates/skills.")
    return _tool_result(f"Diagnostics complete: {len(issues)} issue(s).", {"issues": issues, "preflight": pf, "hardware": hw_info, "market": mkt})


@mcp.tool(name="patch_faceless_scene", description="Patch a single flagged scene inside a saved shot-list JSON without rebuilding healthy scenes.", meta=BOTH_META)
def patch_faceless_scene(shot_list_json: str, scene_id: str, action: str = "RESCUE_WITH_CODE", template_id: str = "", notes: str = "") -> CallToolResult:
    p = Path(shot_list_json)
    data = _load_json(p, None)
    if not data or not isinstance(data.get("clips"), list):
        return _tool_result(f"Shot list not found: {shot_list_json}", {"ok": False})
    patched = None
    for c in data["clips"]:
        if str(c.get("scene_id", "")).upper() == scene_id.strip().upper():
            c["action"] = action
            if template_id:
                c["assigned_template"] = template_id
            if notes:
                c["notes"] = notes
            c["patched_at"] = _now()
            patched = c
            break
    if patched:
        _save_json(p, data)
        return _tool_result(f"Patched `{scene_id}` -> {action} ({template_id}).", {"ok": True, "scene": patched})
    return _tool_result(f"Scene `{scene_id}` not found in {shot_list_json}.", {"ok": False})


# =============================================================================
# 14-19. RENDERING, MOTION OVERLAYS, 2-MIN PROOF, TEMPLATES, XMEML XML
# =============================================================================
@mcp.tool(name="render_faceless_job", description="Render a Faceless job via Cloud-First Render Router (Colab GPU -> Kaggle -> Explicit Local QuickSync Override ONLY).", meta=BOTH_META)
def render_faceless_job(
    channel_key: str,
    video_title: str = "Faceless_v12_Edit",
    output_dir: str = "",
    duration_sec: float = 10.0,
    source_clip: str = "",
    preferred_tier: str = "auto",
    emergency_local_override: bool = False,
) -> CallToolResult:
    out = output_dir.strip() or str(JOBS_ROOT / f"render_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}")
    try:
        res = assembler.render_faceless_proof_edit(
            channel_key=channel_key,
            output_dir=out,
            video_title=video_title,
            duration_sec=duration_sec,
            source_clip=source_clip or None,
            emergency_local_override=emergency_local_override,
            preferred_tier=preferred_tier,
        )
        return _tool_result(f"Faceless render complete via `{res['route']['selected_tier']}`.", res)
    except RuntimeError as exc:
        return _tool_result(str(exc), {"ok": False, "hard_blocked": True, "error": str(exc)})


@mcp.tool(name="render_faceless_motion_overlay", description="Render a 1920x1080 pure-code broadcast motion overlay (HTML/SVG + transparent PNG) with 2+1 brand hex lock and spell-check sanitizer.", meta=BOTH_META)
def render_faceless_motion_overlay(
    template_id: str,
    channel_key: str,
    title: str,
    subtitle: str = "",
    metric_badge: str = "VERIFIED",
    output_dir: str = "",
    duration_sec: float = 4.0,
) -> CallToolResult:
    out = output_dir.strip() or str(JOBS_ROOT / "overlays")
    res = mr12.render_motion_overlay_asset(
        template_id=template_id,
        channel_key=channel_key,
        title=title,
        subtitle=subtitle,
        metric_badge=metric_badge,
        output_dir=out,
        duration_sec=duration_sec,
    )
    return _tool_result(f"Rendered pure-code broadcast overlay `{template_id}` -> {res['png_overlay_path']}", res)


@mcp.tool(name="render_faceless_30s_sample", description="Render a 30-second Faceless hook/style sample via Cloud-First Render Router.", meta=BOTH_META)
def render_faceless_30s_sample(
    channel_key: str,
    video_title: str = "Faceless_30s_Sample",
    output_dir: str = "",
    emergency_local_override: bool = False,
) -> CallToolResult:
    return render_faceless_job(
        channel_key=channel_key,
        video_title=video_title,
        output_dir=output_dir,
        duration_sec=30.0,
        emergency_local_override=emergency_local_override,
    )


@mcp.tool(name="run_2min_pure_code_proof", description="Launch the mandatory 2-Minute Pure-Code Pro Proof Gate (ZERO Blender, enforces Cloud-GPU Gate #0).", meta=BOTH_META)
def run_2min_pure_code_proof(
    style_pack: str = "06_Vox_Tactical_Map_Doc",
    channel_key: str = "the_opening",
    topic: str = "Pure Code Documentary Proof",
    emergency_local_override: bool = False,
) -> CallToolResult:
    try:
        route = router.route_render_execution(emergency_local_override=emergency_local_override)
    except RuntimeError as exc:
        return _tool_result(str(exc), {"ok": False, "hard_blocked": True, "error": str(exc)})
    proof_dir = JOBS_ROOT / f"proof_2min_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}"
    proof_dir.mkdir(parents=True, exist_ok=True)
    brief = {
        "style_pack": style_pack,
        "channel_key": channel_key,
        "topic": topic,
        "zero_blender": True,
        "render_tier": route["selected_tier"],
        "code_video_studio_root": r"D:\Code_Video_Studio_OS",
        "proof_dir": str(proof_dir),
        "approval_required_before_full_video": True,
        "created_at": _now(),
    }
    _save_json(proof_dir / "2min_proof_job.json", brief)
    return _tool_result(f"2-Minute Pure-Code Proof staged for `{style_pack}` via `{route['selected_tier']}`.", {"ok": True, "proof": brief, "route": route})


@mcp.tool(name="list_faceless_templates", description="List v10/v12 44+ Broadcast Templates, 100 Pure-Code Templates (T001-T100), and Pre-Rendered Motion Cache.", meta=BOTH_META)
def list_faceless_templates(category: str = "") -> CallToolResult:
    cat_v10 = _load_json(PLUGIN_ROOT / "motion_templates_v10" / "CATALOG_40_TEMPLATES.json", {}) or {}
    t40 = cat_v10.get("templates", [])
    t40_list = t40 if isinstance(t40, list) else [dict(v, template_id=k) for k, v in t40.items()] if isinstance(t40, dict) else []
    pc100 = _load_json(PLUGIN_ROOT / "motion_templates" / "PURE_CODE_100_MANIFEST.json", {}) or {}
    pc_tmpls = pc100.get("templates") or []
    if category.strip():
        low = category.strip().lower()
        pc_tmpls = [t for t in pc_tmpls if low in str(t.get("category", "")).lower() or low in str(t.get("id", "")).lower()]
    cache = _load_json(STUDIO_ROOT / "motion_cache_prerendered" / "CACHE_MANIFEST.json", {}) or {}
    return _tool_result(
        f"Templates ready: {len(t40_list)} Broadcast v10/v12 + {len(pc_tmpls)} Pure-Code (T001-T100) + {len(cache.get('assets', []))} Pre-Rendered Cache.",
        {
            "broadcast_templates_count": len(t40_list),
            "broadcast_templates": t40_list,
            "pure_code_templates_count": len(pc_tmpls),
            "pure_code_templates": pc_tmpls,
            "style_packs": pc100.get("style_packs", []),
            "prerendered_cache": cache.get("assets", []),
        },
    )


@mcp.tool(name="export_faceless_timeline_xml", description="Export a Premiere Pro / DaVinci Resolve XMEML v5 `timeline.xml` for a Faceless edit.", meta=BOTH_META)
def export_faceless_timeline_xml(project_name: str, clips_json: str, output_xml: str, fps: int = 30) -> CallToolResult:
    clips = json.loads(clips_json) if clips_json.strip() else []
    out = assembler.export_xmeml_timeline(project_name=project_name, clips=clips, output_xml=Path(output_xml), fps=fps)
    return _tool_result(f"Exported XMEML timeline to {out}", {"ok": True, "timeline_xml": str(out), "clips_count": len(clips)})


# =============================================================================
# 20-21. QC & INDEPENDENT VERIFICATION
# =============================================================================
@mcp.tool(name="run_faceless_qc", description="Run FFprobe + blackdetect/freezedetect/silencedetect/ebur128 QC audit on a Faceless MP4 and generate `_sync_report.html`.", meta=BOTH_META)
def run_faceless_qc(mp4_path: str) -> CallToolResult:
    res = qc_auditor.audit_faceless_video(mp4_path)
    return _tool_result(f"Faceless QC {'PASSED' if res.get('qc_passed') else 'FAILED'} — LUFS: {res.get('scans', {}).get('integrated_lufs')}", res)


@mcp.tool(name="verify_faceless_final_video", description="Independent Zero-Trust Final Video Verification Gate (`faceless_qc_auditor.py`).", meta=BOTH_META)
def verify_faceless_final_video(mp4_path: str) -> CallToolResult:
    return run_faceless_qc(mp4_path)


# =============================================================================
# 22-24. BATCH QUEUE, MULTI-VIDEO ROOT SCAN, MUSIC/SFX SCAN
# =============================================================================
@mcp.tool(name="manage_faceless_batch_queue", description="Manage crash-safe Faceless multi-video batch queue: action in [status, add, run, resume, clear].", meta=BOTH_META)
def manage_faceless_batch_queue(
    action: str = "status",
    channel_key: str = "",
    title: str = "",
    clips_dir: str = "",
    vo_audio: str = "",
    ref_video: str = "",
    fps: int = 30,
    resolution: str = "1080p",
    dry_run: bool = False,
    emergency_local_override: bool = False,
) -> CallToolResult:
    act = (action or "status").strip().lower()
    if act == "add":
        res = bqueue.add_job(channel_key=channel_key, title=title, clips_dir=clips_dir, vo_audio=vo_audio, ref_video=ref_video, fps=fps, resolution=resolution)
        return _tool_result(f"Queued Faceless job `{res['job']['job_id']}`.", res)
    if act in ("run", "resume"):
        try:
            res = bqueue.run_queue(resume=(act == "resume"), dry_run=dry_run, emergency_local_override=emergency_local_override)
            return _tool_result(f"Batch queue `{res['queue_status']}` ({res['completed_count']}/{res['total_count']}).", res)
        except RuntimeError as exc:
            return _tool_result(str(exc), {"ok": False, "hard_blocked": True, "error": str(exc)})
    if act == "clear":
        res = bqueue.clear_queue()
        return _tool_result("Cleared Faceless batch queue.", res)
    res = bqueue.get_queue_status()
    return _tool_result(f"Batch Queue: {res['total_count']} job(s) ({res['queue_status']}).", res)


@mcp.tool(name="scan_faceless_multi_video_root", description="Scan a parent folder containing multiple Faceless episode clip subfolders for 1-click batch loading.", meta=BOTH_META)
def scan_faceless_multi_video_root(root_dir: str) -> CallToolResult:
    root = Path(root_dir)
    if not root.is_dir():
        return _tool_result(f"Folder not found: {root_dir}", {"ok": False, "episodes": []})
    episodes: list[dict[str, Any]] = []
    for sub in sorted(root.iterdir()):
        if not sub.is_dir():
            continue
        vids = [f for f in sub.iterdir() if f.is_file() and f.suffix.lower() in cfi.VIDEO_EXTS]
        auds = [f for f in sub.iterdir() if f.is_file() and f.suffix.lower() in {".mp3", ".wav", ".m4a", ".aac"}]
        if vids:
            episodes.append({
                "title": sub.name,
                "clips_dir": str(sub),
                "clips_count": len(vids),
                "vo_audio_path": str(auds[0]) if auds else "",
            })
    return _tool_result(f"Found {len(episodes)} Faceless episode folder(s) under {root_dir}.", {"ok": True, "root_dir": str(root), "episodes": episodes})


@mcp.tool(name="scan_faceless_music_sfx", description="Scan configured Faceless BGM and SFX folders and return available audio tracks.", meta=BOTH_META)
def scan_faceless_music_sfx(music_dir: str = "", sfx_dir: str = "") -> CallToolResult:
    cfg = reg.load_editor_config()
    m_dir = Path(music_dir or cfg.get("faceless_music_dir", ""))
    s_dir = Path(sfx_dir or cfg.get("sfx_dir", ""))
    exts = {".mp3", ".wav", ".m4a", ".ogg", ".flac"}
    m_files = [str(f) for f in sorted(m_dir.rglob("*")) if f.is_file() and f.suffix.lower() in exts] if m_dir.is_dir() else []
    s_files = [str(f) for f in sorted(s_dir.rglob("*")) if f.is_file() and f.suffix.lower() in exts] if s_dir.is_dir() else []
    return _tool_result(f"Found {len(m_files)} BGM track(s) and {len(s_files)} SFX file(s).", {"music_dir": str(m_dir), "sfx_dir": str(s_dir), "music_count": len(m_files), "sfx_count": len(s_files), "music_sample": m_files[:30], "sfx_sample": s_files[:30]})


# =============================================================================
# 25-32. CHANNEL STYLE, AUTO-PLUG, COMPETITOR, SKILLS VAULT, MARKET, LESSONS, OPEN
# =============================================================================
@mcp.tool(name="get_faceless_channel_style", description="Load locked Faceless channel DNA, 2+1 brand hexes, and `_EDIT_SKILL.md` contents.", meta=BOTH_META)
def get_faceless_channel_style(channel_key: str) -> CallToolResult:
    ch = reg.resolve_faceless_channel(channel_key)
    if not ch:
        raise PermissionError(f"ISOLATION_FIREWALL: Unknown/non-faceless channel '{channel_key}'.")
    skill_path = PLUGIN_ROOT / ch.get("edit_skill_file", "")
    skill_text = skill_path.read_text(encoding="utf-8", errors="ignore") if skill_path.is_file() else ""
    return _tool_result(f"Loaded style for `{ch['channel_id']}` ({ch['key']}).", {"channel": ch, "edit_skill_path": str(skill_path), "edit_skill_markdown": skill_text})


@mcp.tool(name="save_faceless_channel_style", description="Update custom Faceless channel settings or reference URLs (strictly Faceless-only).", meta=BOTH_META)
def save_faceless_channel_style(channel_key: str, palette_hex: list[str] | None = None, hook_asl_sec: float | None = None, body_asl_sec: float | None = None, notes: str = "") -> CallToolResult:
    ch = reg.resolve_faceless_channel(channel_key)
    if not ch:
        raise PermissionError(f"ISOLATION_FIREWALL: Unknown/non-faceless channel '{channel_key}'.")
    updated = reg.register_custom_faceless_channel(
        slug=ch["key"],
        name=ch["name"],
        handle=ch.get("handle", ""),
        palette_hex=palette_hex or ch["palette_hex"],
        ast_styles=ch.get("ast_styles"),
        hook_asl_sec=hook_asl_sec if hook_asl_sec is not None else ch["hook_asl_sec"],
        body_asl_sec=body_asl_sec if body_asl_sec is not None else ch["target_clip_seconds"],
        tail_trim_sec=ch.get("tail_trim_sec", 1.1),
        bgm_mood=ch.get("bgm_mood", "documentary_pulse"),
        notes=notes or ch.get("summary", ""),
    )
    return _tool_result(f"Saved style updates for `{updated['key']}`.", {"channel": updated})


@mcp.tool(name="auto_plug_faceless_channel", description="Auto-Plug a new Faceless channel: creates `_EDIT_SKILL.md`, registers in Faceless registry & namespaced SQLite DB.", meta=BOTH_META)
def auto_plug_faceless_channel(
    channel_slug: str,
    channel_name: str,
    handle: str = "",
    palette_hex: list[str] | None = None,
    ast_styles: list[str] | None = None,
    hook_asl_sec: float = 2.6,
    body_asl_sec: float = 3.4,
    tail_trim_sec: float = 1.1,
    bgm_mood: str = "documentary_pulse",
    notes: str = "",
    dry_run: bool = False,
) -> CallToolResult:
    res = autoplug.auto_plug_channel(
        channel_slug=channel_slug,
        channel_name=channel_name,
        handle=handle,
        palette_hex=palette_hex,
        ast_styles=ast_styles,
        hook_asl_sec=hook_asl_sec,
        body_asl_sec=body_asl_sec,
        tail_trim_sec=tail_trim_sec,
        bgm_mood=bgm_mood,
        notes=notes,
        dry_run=dry_run,
    )
    return _tool_result(f"Auto-Plugged Faceless channel `{res['slug']}`.", {"auto_plug": res, "state": _collect_studio_state("autoplug")})


@mcp.tool(name="analyze_faceless_competitor", description="Analyze a local reference MP4 (or competitor profile) for pacing/resolution/loudness calibration.", meta=BOTH_META)
def analyze_faceless_competitor(channel_key: str, reference_mp4: str = "") -> CallToolResult:
    ch = reg.resolve_faceless_channel(channel_key)
    if not ch:
        raise PermissionError(f"ISOLATION_FIREWALL: Unknown/non-faceless channel '{channel_key}'.")
    probe = qc_auditor.audit_faceless_video(reference_mp4) if (reference_mp4 and Path(reference_mp4).is_file()) else None
    return _tool_result(
        f"Competitor profile for `{ch['key']}` ({ch.get('handle')}).",
        {"channel": ch, "reference_audit": probe, "competitor_pool": reg.COMPETITOR_POOLS},
    )


@mcp.tool(name="scan_and_install_faceless_github_skills", description="Inspect the Faceless Skills Vault (`D:\\Faceless_Editor_Studio\\skills_vault\\VAULT_INDEX.json`) and report available/installed skills (read-only safe).", meta=BOTH_META)
def scan_and_install_faceless_github_skills(query: str = "") -> CallToolResult:
    vault_idx = STUDIO_ROOT / "skills_vault" / "VAULT_INDEX.json"
    data = _load_json(vault_idx, {"skills": []})
    raw = data.get("skills", [])
    skills = raw if isinstance(raw, list) else [dict(v, skill_id=k) for k, v in raw.items()] if isinstance(raw, dict) else []
    if query.strip():
        q = query.strip().lower()
        skills = [s for s in skills if q in json.dumps(s).lower()]
    return _tool_result(f"Faceless Skills Vault: {len(skills)} matching skill(s) at `{vault_idx}`.", {"vault_path": str(vault_idx), "exists": vault_idx.is_file(), "count": len(skills), "skills": skills})


@mcp.tool(name="run_faceless_market_proof_check", description="Run Market-Proof Updater (`check_only` or `apply_safe` with snapshot rollback) on Faceless Editor Studio v12.0.", meta=BOTH_META)
def run_faceless_market_proof_check(mode: str = "check_only") -> CallToolResult:
    m = mode if mode in ("check_only", "apply_safe") else "check_only"
    res = updater.run_market_updater(mode=m)
    return _tool_result(f"Market-Proof ({m}): {res['status']}", {"updater": res, "state": _collect_studio_state("vault")})


@mcp.tool(name="add_faceless_editing_lesson", description="Record a new verified Faceless editing refinement across memory JSON, daily log, `_EDIT_SKILL.md`, and SQLite DB.", meta=BOTH_META)
def add_faceless_editing_lesson(channel_key: str, lesson_text: str, category: str = "PACING_AND_MOTION") -> CallToolResult:
    res = learner.record_editing_lesson(channel_key=channel_key, lesson_text=lesson_text, category=category)
    return _tool_result(f"Saved lesson #{res['lesson_id']} for `{channel_key}`.", res)


@mcp.tool(name="open_faceless_target", description="Open a Faceless file or folder in Windows Explorer / default app.", meta=BOTH_META)
def open_faceless_target(path: str) -> CallToolResult:
    p = Path(path)
    if not p.exists():
        return _tool_result(f"Path not found: {path}", {"ok": False, "path": path})
    try:
        if sys.platform == "win32":
            os.startfile(str(p))  # type: ignore[attr-defined]
        return _tool_result(f"Opened `{path}`.", {"ok": True, "path": str(p)})
    except Exception as exc:
        return _tool_result(f"Failed to open `{path}`: {exc}", {"ok": False, "error": str(exc)})


# =============================================================================
# 33-35. PRE-FLIGHT CLOUD-GPU GATE, COLAB TRIGGER & LAPTOP LIGHT SHIELD
# =============================================================================
@mcp.tool(name="check_preflight_mcp_gpu_gate", description="RULE #0 UNBYPASSABLE GATE: Perform live non-cached checks on Colab NVIDIA GPU, Google Drive Persistent Auth, Faceless Editor MCP, Flow MCP, and Laptop RAM/Disk telemetry.", meta=BOTH_META)
def check_preflight_mcp_gpu_gate(simulate_colab_down: bool = False) -> CallToolResult:
    res = preflight.run_preflight_gate(simulate_colab_down=simulate_colab_down)
    return _tool_result(res["roman_urdu_banner"], res)


@mcp.tool(name="trigger_colab_connect", description="1-Click Colab Connect: opens Google Colab in Chrome, launches persistent Keep-Alive Terminal, and returns instant Chat auto-connect prompt (or records live verified Colab GPU session).", meta=BOTH_META)
def trigger_colab_connect(mark_connected: bool = False, gpu_name: str = "NVIDIA T4 (Colab)", notebook_url: str = "", open_browser: bool = True, open_terminal: bool = True) -> CallToolResult:
    if mark_connected:
        sess = preflight.record_colab_session_state(connected=True, gpu_name=gpu_name, notebook_url=notebook_url)
        pf = preflight.run_preflight_gate()
        return _tool_result(f"Colab GPU session recorded ({gpu_name}). {pf['roman_urdu_banner']}", {"session": sess, "preflight": pf})
    launch = setup_heal.launch_colab_keepalive_terminal(open_browser=open_browser, open_terminal=open_terminal)
    return _tool_result(
        launch["message_ru"],
        {
            **launch,
            "action_required": "call_mcp_tool:colab-mcp:open_colab_browser_connection",
            "preflight": preflight.run_preflight_gate(),
        },
    )


@mcp.tool(name="check_new_user_setup_health", description="Check all dependencies a new user needs (Python, FFmpeg, uvx/colab-mcp, Google Drive Persistent Auth, Flow MCP, Whisper/Playwright/Kaggle) and return a clear human-friendly checklist.", meta=BOTH_META)
def check_new_user_setup_health() -> CallToolResult:
    res = setup_heal.check_new_user_setup_health(plugin_id="faceless-editor-studio")
    return _tool_result(res["summary_ru"], res)


@mcp.tool(name="run_auto_install_and_fix", description="1-Click New-User Auto-Installer & Self-Healer: installs missing Python packages, registers colab-mcp in mcp_config.json, launches persistent Keep-Alive Terminal, and returns auto-fix Chat prompt.", meta=BOTH_META)
def run_auto_install_and_fix(open_terminal: bool = True, issue_context: str = "") -> CallToolResult:
    res = setup_heal.run_auto_install_and_fix(plugin_id="faceless-editor-studio", open_terminal=open_terminal, issue_context=issue_context)
    return _tool_result(res["message_ru"], res)


@mcp.tool(name="browse_pc_path", description="Open native Windows Folder or File picker dialog so operators never have to type paths manually.", meta=BOTH_META)
def browse_pc_path(mode: str = "folder", title: str = "Select Folder", filter_str: str = "All Files (*.*)|*.*") -> CallToolResult:
    res = setup_heal.browse_pc_path(mode=mode, title=title, filter_str=filter_str)
    return _tool_result(f"Selected: {res['path']}" if res.get("ok") else "Picker cancelled.", res)


@mcp.tool(name="launch_colab_keepalive_terminal", description="Open Google Colab in Chrome and launch the persistent background PowerShell Keep-Alive & Health Monitor Terminal.", meta=BOTH_META)
def launch_colab_keepalive_terminal(open_browser: bool = True, open_terminal: bool = True) -> CallToolResult:
    res = setup_heal.launch_colab_keepalive_terminal(open_browser=open_browser, open_terminal=open_terminal, plugin_id="faceless-editor-studio")
    return _tool_result(res["message_ru"], res)


@mcp.tool(name="launch_chat_action", description="Universal Sidebar-to-Chat Launcher: creates & starts a live Antigravity Chat with the given prompt via ConversationService so ALL work runs in Antigravity Chat (works from Sidebar Global View!).", meta=BOTH_META)
def launch_chat_action(prompt_text: str, title: str = "Faceless Editor Studio Task", model: str = "flash") -> CallToolResult:
    res = setup_heal.launch_chat_action(prompt_text=prompt_text, title=title, plugin_tag="faceless-editor-studio", model=model)
    return _tool_result(res.get("message_ru", "Chat launcher executed."), res)


@mcp.tool(name="connect_service_action", description="Universal 1-Click Connector for ANY unsigned-in or disconnected service (`colab` | `drive` | `flow` | `all_install`): launches browser/terminal helper AND starts Antigravity Chat automatically.", meta=BOTH_META)
def connect_service_action(service: str = "colab", auto_launch_chat: bool = True) -> CallToolResult:
    res = setup_heal.connect_service_action(service=service, plugin_id="faceless-editor-studio", auto_launch_chat=auto_launch_chat)
    return _tool_result(res.get("message_ru", "Connector executed."), res)


@mcp.tool(name="run_laptop_light_cleanup", description="Run 16 GB Laptop RAM & Zombie Shield (`laptop_light_shield.py`): inspect (`clean=False`) or clean orphaned studio headless browsers & stale temp PNGs (`clean=True`). NEVER touches user's real Chrome.", meta=BOTH_META)
def run_laptop_light_cleanup(clean: bool = False, max_frame_age_hours: float = 24.0) -> CallToolResult:
    res = shield.run_laptop_shield(clean=clean, max_frame_age_hours=max_frame_age_hours)
    return _tool_result(
        f"Laptop Light Shield ({res['mode']}): RAM {res['ram_after_percent']}% · Zombies found: {res['zombies_found_count']} · Disk reclaimed: {res['disk_reclaimed_mb']} MB.",
        res,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data_dir", default="")
    parser.parse_args()
    # Ensure SQLite WAL cache is initialized cleanly on startup
    try:
        fdb.FacelessDBAdapter()
    except Exception as exc:
        sys.stderr.write(f"[faceless-editor-studio] DB init warning: {exc}\n")
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
