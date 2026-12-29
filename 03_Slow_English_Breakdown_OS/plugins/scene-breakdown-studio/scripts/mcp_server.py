#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
Antigravity MCP App Server for Slow English Scene Breakdown OS (v1.0).
Zero-API · Zero-Swarm · Native In-Chat & Side-Pane MCP App UI.
Single Source of Truth: D:\scene brekadwon sysetm\
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import platform
import re
import shutil
import string
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

from mcp.server.mcpserver import MCPServer
from mcp.types import CallToolResult, TextContent

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

SCRIPTS_DIR = Path(__file__).resolve().parent
PLUGIN_ROOT = SCRIPTS_DIR.parent
GUI_DIR = PLUGIN_ROOT / "gui"

# Single Source of Truth workspace
WORKSPACE_ROOT = Path(r"D:\scene brekadwon sysetm")
CHANNELS_DIR = WORKSPACE_ROOT / "channels"
JOBS_DIR = WORKSPACE_ROOT / "jobs"
DATA_DIR = WORKSPACE_ROOT / "gui_data"
MEMORY_DIR = WORKSPACE_ROOT / "memory"
SETTINGS_FILE = DATA_DIR / "settings.json"
DRAFTS_FILE = DATA_DIR / "autosave_draft.json"
LATEST_JOB_FILE = JOBS_DIR / "latest_job.json"
CUSTOM_CHANNELS_FILE = DATA_DIR / "custom_channels.json"
WS_SCRIPTS = WORKSPACE_ROOT / ".agents" / "skills" / "scene-breakdown" / "scripts"

for _d in (CHANNELS_DIR, JOBS_DIR, DATA_DIR, MEMORY_DIR):
    _d.mkdir(parents=True, exist_ok=True)

if str(WS_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(WS_SCRIPTS))

APP_URI = "ui://slow-english-breakdown/studio.html"
INLINE_META = {"ui": {"resourceUri": APP_URI}}
PANE_META = {
    "ui": {"resourceUri": APP_URI},
    "com.google.antigravity/ui": {
        "entrypoints": [
            {"type": "aux_pane", "title": "Slow English Breakdown"},
            {"type": "global", "title": "Slow English Breakdown"},
        ]
    },
}
APP_ONLY_META = {"ui": {"visibility": ["app"]}}
BOTH_META = {"ui": {"visibility": ["model", "app"]}}

DEFAULT_SETTINGS = {
    "output_folder": str(JOBS_DIR),
    "batch_size": 30,
    "auto_save_draft": True,
    "show_chat_command_popup": True,
    "strict_utf8": True,
    "default_mode": "Breakdown",
    "agent_pipeline_enabled": True,
    "hook_3pass_enabled": True,
    "filmmaker_mind_enabled": True,
    "auto_exit_on_collect_submit": True,
}

mcp = MCPServer("scene-breakdown-studio")


# -----------------------------------------------------------------------------
# HELPERS (STRICT UTF-8, ZERO AI/API LOGIC)
# -----------------------------------------------------------------------------
def _tool_result(summary_text: str, data: dict[str, Any]) -> CallToolResult:
    return CallToolResult(
        content=[TextContent(type="text", text=summary_text)],
        structured_content=data,
    )


def _safe_slug(text: str, fallback: str = "item") -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "_", (text or "").strip())
    cleaned = re.sub(r"_+", "_", cleaned).strip("_-")
    return cleaned[:64] if cleaned else fallback


def _safe_filename(name: str, fallback: str = "file.bin") -> str:
    base = Path(name or fallback).name
    cleaned = re.sub(r"[^a-zA-Z0-9._-]+", "_", base).strip("._")
    return cleaned[:100] if cleaned else fallback


def _load_json(path: Path, default: Any) -> Any:
    try:
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        pass
    return json.loads(json.dumps(default))


def _save_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def _get_channel_systems(channel_id: str) -> list[str]:
    cid = _safe_slug(channel_id, "")
    sys_dir = CHANNELS_DIR / cid / "systems"
    if not sys_dir.exists():
        return ["main"]
    names = sorted(p.stem for p in sys_dir.glob("*.md") if p.is_file())
    if "main" in names:
        names.remove("main")
        names.insert(0, "main")
    return names or ["main"]


def _get_all_channels() -> list[dict[str, Any]]:
    order = [
        "tony_baby", "anna_daisy", "robert_family", "miller_gvb",
        "miller_baby", "watson_passion", "jack_family", "carter_family", "andrew_family",
    ]
    disk_map: dict[str, dict[str, Any]] = {}
    if CHANNELS_DIR.exists():
        for entry in CHANNELS_DIR.iterdir():
            if not entry.is_dir() or entry.name.startswith("_"):
                continue
            cfg_p = entry / "channel.json"
            if cfg_p.exists():
                cfg = _load_json(cfg_p, {})
                if cfg.get("id"):
                    cfg["systems"] = _get_channel_systems(cfg["id"])
                    cfg.setdefault("default_system", cfg["systems"][0])
                    cfg.setdefault("cluster_label", cfg.get("cluster", "custom"))
                    disk_map[cfg["id"]] = cfg
    out: list[dict[str, Any]] = []
    seen: set[str] = set()
    for cid in order:
        if cid in disk_map:
            out.append(disk_map[cid])
            seen.add(cid)
    for cid in sorted(disk_map):
        if cid not in seen:
            out.append(disk_map[cid])
            seen.add(cid)
    return out


def _list_jobs() -> list[dict[str, Any]]:
    settings = _load_json(SETTINGS_FILE, DEFAULT_SETTINGS)
    roots = [JOBS_DIR, Path(settings.get("output_folder") or str(JOBS_DIR))]
    found: list[dict[str, Any]] = []
    seen: set[str] = set()
    for root in roots:
        if not root.exists() or not root.is_dir():
            continue
        for item in sorted(root.iterdir(), key=lambda x: x.stat().st_mtime, reverse=True):
            rp = str(item.resolve())
            if item.is_dir() and rp not in seen:
                if (item / "job.json").exists() or (item / "report.json").exists():
                    seen.add(rp)
                    found.append({
                        "job_id": item.name,
                        "path": rp,
                        "has_report": (item / "report.json").exists(),
                        "has_final": (item / "final" / "scenes.jsonl").exists(),
                        "modified": datetime.fromtimestamp(item.stat().st_mtime).strftime("%Y-%m-%d %H:%M"),
                    })
    return found[:60]


def _get_mcp_hub_catalog() -> dict[str, Any]:
    global_cfg_path = Path.home() / ".gemini" / "config" / "mcp_config.json"
    plugins_root = Path.home() / ".gemini" / "config" / "plugins"
    global_servers: dict[str, Any] = {}
    if global_cfg_path.exists():
        global_servers = (_load_json(global_cfg_path, {}) or {}).get("mcpServers") or {}

    installed_plugins: set[str] = set()
    if plugins_root.exists():
        for pdir in plugins_root.iterdir():
            if pdir.is_dir() and (pdir / "plugin.json").exists():
                # Respect strict Owner-Only isolation (never expose owner-only plugins here)
                if "jarvis" in pdir.name.lower():
                    continue
                installed_plugins.add(pdir.name)

    import importlib.util
    has_yt_api = bool(importlib.util.find_spec("youtube_transcript_api"))
    has_ytdlp = bool(importlib.util.find_spec("yt_dlp"))
    has_whisper = bool(importlib.util.find_spec("faster_whisper"))

    def _has_global(*keys: str) -> bool:
        low_map = {k.lower(): k for k in global_servers}
        return any(k.lower() in low_map for k in keys)

    l1_mcp = _has_global("youtube-transcript", "mcp-youtube-transcript", "jkawamoto-youtube-transcript")
    l2_mcp = _has_global("yt-dlp", "yt-dlp-mcp", "ytdlp-mcp")
    l3_mcp = _has_global("youtube-whisper-mcp", "youtube-transcript-mcp", "elixir-youtube-transcript")

    layers = [
        {
            "layer": "Layer 0 — Instant Single Video",
            "name": "Native Gemini URL Context + Built-in Vision",
            "source": "Google Antigravity Built-In",
            "status": "ACTIVE",
            "when_used": "Jab sirf 1 single YouTube video link ka quick review ya summary chahiye.",
        },
        {
            "layer": "Layer 1 — Primary Fast Transcripts",
            "name": "jkawamoto/mcp-youtube-transcript + Local youtube-transcript-api",
            "source": "Global MCP + Local Python 3.14",
            "status": "MCP + LOCAL ACTIVE" if l1_mcp else ("LOCAL ENGINE READY (MCP Pending)" if has_yt_api else "PENDING"),
            "mcp_connected": l1_mcp,
            "local_ready": has_yt_api,
            "when_used": "Sabse pehle: bina API key ke paginated timestamped transcripts seconds mein nikalta hai (zero context overflow).",
        },
        {
            "layer": "Layer 2 — Heavy Channel & Auto-Caption Backup",
            "name": "manshaaazar/yt-dlp-mcp + Local yt-dlp",
            "source": "Global MCP + Local Python 3.14",
            "status": "MCP + LOCAL ACTIVE" if l2_mcp else ("LOCAL ENGINE READY (MCP Pending)" if has_ytdlp else "PENDING"),
            "mcp_connected": l2_mcp,
            "local_ready": has_ytdlp,
            "when_used": "Channel ki latest 4–6 videos list karne, YouTube search karne, aur Layer 1 rate-limit par auto-captions nikalne ke liye.",
        },
        {
            "layer": "Layer 3 — No-Captions Audio Failsafe",
            "name": "Eli-xir/youtube-transcript-mcp + Local faster-whisper",
            "source": "Global MCP + Local faster-whisper",
            "status": "MCP + LOCAL ACTIVE" if l3_mcp else ("LOCAL ENGINE READY (MCP Pending)" if has_whisper else "PENDING"),
            "mcp_connected": l3_mcp,
            "local_ready": has_whisper,
            "when_used": "Jab creator ne subtitles/captions bilkul OFF rakhe hon — audio se khud timestamped speech-to-text banata hai.",
        },
    ]

    catalog = [
        # --- YouTube & Competitor Research ---
        {
            "id": "yt_4layer_builtin",
            "name": "4-Layer YouTube Engine (Built-In Studio Tool)",
            "category": "youtube",
            "category_label": "🎥 YouTube & Research",
            "connected": has_yt_api and has_ytdlp,
            "badge": "BUILT-IN ACTIVE" if (has_yt_api and has_ytdlp) else "CHECK PYTHON",
            "use_for_breakdown": "Channel URL se latest 4 videos, 0–30s hooks, WPM aur full timestamped transcripts nikal kar naye channels/stories clone karta hai.",
            "sample_prompt": "Use fetch_youtube_4layer on <CHANNEL_OR_VIDEO_URL> (max_videos=4), extract hook pacing, WPM, character dynamics, and adapt into a Slow English Scene Breakdown plan.",
        },
        {
            "id": "youtube-transcript",
            "name": "jkawamoto/mcp-youtube-transcript (Layer 1 MCP)",
            "category": "youtube",
            "category_label": "🎥 YouTube & Research",
            "connected": l1_mcp,
            "badge": "CONNECTED" if l1_mcp else "READY TO INSTALL",
            "use_for_breakdown": "Long 15–30 min competitor videos ki paginated clean transcripts bina context overflow ke fetch karta hai.",
            "sample_prompt": "Fetch paginated transcript via youtube-transcript MCP for <VIDEO_URL> and analyze its 4-Act structure and hook lines.",
        },
        {
            "id": "yt-dlp-mcp",
            "name": "manshaaazar/yt-dlp-mcp (Layer 2 All-in-One MCP)",
            "category": "youtube",
            "category_label": "🎥 YouTube & Research",
            "connected": l2_mcp,
            "badge": "CONNECTED" if l2_mcp else "READY TO INSTALL",
            "use_for_breakdown": "Competitor channel ki latest videos list, search, metadata, aur rate-limit-proof auto-captions nikalta hai.",
            "sample_prompt": "Use yt-dlp-mcp to list the latest 4 videos of <CHANNEL_URL>, pull transcripts, and compare their hooks and pacing.",
        },
        {
            "id": "youtube-whisper-mcp",
            "name": "Eli-xir/youtube-transcript-mcp (Layer 3 Whisper MCP)",
            "category": "youtube",
            "category_label": "🎥 YouTube & Research",
            "connected": l3_mcp,
            "badge": "CONNECTED" if l3_mcp else "READY TO INSTALL",
            "use_for_breakdown": "Captions-first + local faster-whisper failsafe jab baby/cartoon competitor videos par subtitles disabled hon.",
            "sample_prompt": "Transcribe <VIDEO_URL> with Whisper fallback so we can clone its exact dialogue pacing and SFX beats.",
        },
        {
            "id": "yt-agency-intelligence",
            "name": "YT Growth Strategist v3.0 (ytai)",
            "category": "youtube",
            "category_label": "🎥 YouTube & Research",
            "connected": "yt-agency-intelligence" in installed_plugins,
            "badge": "CONNECTED" if "yt-agency-intelligence" in installed_plugins else "PLUGIN OFF",
            "use_for_breakdown": "Outlier score (>=3x), VPH, Comment Forensics aur FFmpeg contact-sheet visual audit se naye viral story angles nikalta hai.",
            "sample_prompt": "Open YT Growth Strategist and run outlier + hook forensics on <CHANNEL_URL> to feed our next Slow English batch.",
        },
        # --- Visual & Storyboard ---
        {
            "id": "flow-connector",
            "name": "Flow Connector PRO (Tier 1A)",
            "category": "visual",
            "category_label": "🎨 Visual & Storyboard",
            "connected": _has_global("flow-connector"),
            "badge": "PRO ACTIVE" if _has_global("flow-connector") else "OFFLINE",
            "use_for_breakdown": "Naye custom channel ke character outfit references aur 2K storyboard look-tests generate karta hai.",
            "sample_prompt": "Use flow-connector to generate a bright Pixar-Disney 3D character reference sheet for our new Slow English custom channel cast.",
        },
        {
            "id": "flow",
            "name": "GTAI-1/flow-mcp Free 23-Tool Studio (Tier 1B)",
            "category": "visual",
            "category_label": "🎨 Visual & Storyboard",
            "connected": _has_global("flow"),
            "badge": "CONNECTED (23 TOOLS)" if _has_global("flow") else "OFFLINE",
            "use_for_breakdown": "flow_agent_images, character sheets aur scene continuity stills test karne ke liye 0-credit parallel batch deta hai.",
            "sample_prompt": "Use flow MCP (flow_agent_images) to preview 4 character wardrobe looks before locking bible.md.",
        },
        # --- Voice & TTS Timing ---
        {
            "id": "edge-tts",
            "name": "Microsoft Edge Neural TTS MCP",
            "category": "voice",
            "category_label": "🎙️ Voice & TTS Timing",
            "connected": _has_global("edge-tts"),
            "badge": "CONNECTED" if _has_global("edge-tts") else "OFFLINE",
            "use_for_breakdown": "Slow English A1–A2 dialogue lines (<=12w / <=18w 10s Dual-Beat) ka exact spoken duration (<9.3s) audio bana kar test karta hai.",
            "sample_prompt": "Test these 10s Dual-Beat Slow English lines with edge-tts to verify Line 1 + pause + Line 2 finishes before 9.3 seconds.",
        },
        {
            "id": "ttsforfree",
            "name": "TTSForFree Multi-Voice & Dubbing MCP",
            "category": "voice",
            "category_label": "🎙️ Voice & TTS Timing",
            "connected": _has_global("ttsforfree"),
            "badge": "CONNECTED" if _has_global("ttsforfree") else "OFFLINE",
            "use_for_breakdown": "Multi-character family dialogue (`Day_XX_ElevenLabs_VO.txt`), custom voices aur SRT transcription ke liye.",
            "sample_prompt": "Use ttsforfree multi_voice_to_speech to preview our Day_01_ElevenLabs_VO.txt family dialogue.",
        },
        {
            "id": "freetts",
            "name": "FreeTTS Script-to-Tracks & Dialogue MCP",
            "category": "voice",
            "category_label": "🎙️ Voice & TTS Timing",
            "connected": _has_global("freetts"),
            "badge": "CONNECTED" if _has_global("freetts") else "OFFLINE",
            "use_for_breakdown": "dialogue_to_speech, suggest_voice aur audio transcription se character voice casting check karta hai.",
            "sample_prompt": "Use freetts suggest_voice and dialogue_to_speech for our Slow English Mom, Dad, and Toddler cast.",
        },
        {
            "id": "voicehue",
            "name": "VoiceHue Studio & Subtitle Translator MCP",
            "category": "voice",
            "category_label": "🎙️ Voice & TTS Timing",
            "connected": _has_global("voicehue"),
            "badge": "CONNECTED" if _has_global("voicehue") else "OFFLINE",
            "use_for_breakdown": "create_dialogue, dub_audio aur multi-language subtitle translation ke liye.",
            "sample_prompt": "Use voicehue create_dialogue to generate a quick timing preview for Episode 1.",
        },
        # --- Cloud, Reasoning & Browser ---
        {
            "id": "google-workspace-persistent",
            "name": "Google Workspace Persistent (Docs / Sheets / Drive)",
            "category": "cloud",
            "category_label": "☁️ Cloud & Brain",
            "connected": _has_global("google-workspace-persistent"),
            "badge": "PERSISTENT READY" if _has_global("google-workspace-persistent") else "OFFLINE",
            "use_for_breakdown": "Google Docs se team story outlines read karne, Master Sheet sync karne, aur Sharing ZIP Google Drive par bhejne ke liye.",
            "sample_prompt": "Read our latest Slow English story topics from Google Docs/Sheets via google-workspace-persistent and load them for breakdown.",
        },
        {
            "id": "sequential-thinking",
            "name": "Sequential Thinking Deep Planner MCP",
            "category": "cloud",
            "category_label": "☁️ Cloud & Brain",
            "connected": _has_global("sequential-thinking"),
            "badge": "CONNECTED" if _has_global("sequential-thinking") else "OFFLINE",
            "use_for_breakdown": "Naye competitor channel ka deep structural reverse-engineering aur 180–480 scene multi-act math plan karne ke liye.",
            "sample_prompt": "Use sequential-thinking to reverse-engineer this competitor channel's retention curve into a 10s Dual-Beat Slow English system.",
        },
        {
            "id": "playwright",
            "name": "Playwright Live Browser Automation MCP",
            "category": "cloud",
            "category_label": "☁️ Cloud & Brain",
            "connected": _has_global("playwright"),
            "badge": "CONNECTED" if _has_global("playwright") else "OFFLINE",
            "use_for_breakdown": "JS-rendered competitor channel tabs, community posts, aur thumbnails inspect karne ke liye.",
            "sample_prompt": "Use browser / playwright to inspect the competitor channel's Popular tab titles and thumbnails.",
        },
        {
            "id": "colab-mcp",
            "name": "Google Colab NVIDIA GPU MCP",
            "category": "cloud",
            "category_label": "☁️ Cloud & Brain",
            "connected": _has_global("colab-mcp"),
            "badge": "CONNECTED" if _has_global("colab-mcp") else "OFFLINE",
            "use_for_breakdown": "Heavy batch Whisper audio transcription aur downstream Slow English Video Editor GPU rendering ke liye.",
            "sample_prompt": "Check Colab GPU connection for heavy batch transcription or Slow English episode rendering.",
        },
        # --- Slow English Downstream Pipeline ---
        {
            "id": "prompting-maker-system",
            "name": "Prompting Maker System v4.0 (Veo / Omni 1.2)",
            "category": "pipeline",
            "category_label": "🎬 Slow English Pipeline",
            "connected": "prompting-maker-system" in installed_plugins,
            "badge": "CONNECTED" if "prompting-maker-system" in installed_plugins else "PLUGIN OFF",
            "use_for_breakdown": "Breakdown ke clean Day_01..Day_0N.txt files ko 6s/10s Veo & Omni 1.2 JSON prompts mein convert karta hai (Stage 2).",
            "sample_prompt": "Open Prompting Maker System to turn our completed Day_01.txt breakdown into 10s Omni 1.2 JSON prompts.",
        },
        {
            "id": "slow-english-video-editor",
            "name": "Slow English Video Editor v12.0 (0.15s Lip-Sync)",
            "category": "pipeline",
            "category_label": "🎬 Slow English Pipeline",
            "connected": "slow-english-video-editor" in installed_plugins,
            "badge": "CONNECTED (ISOLATED)" if "slow-english-video-editor" in installed_plugins else "PLUGIN OFF",
            "use_for_breakdown": "Final clips + Editor Overlay Sheet ko A1–A2 karaoke subtitles, 0.15s sacred lip-sync aur -14 LUFS ke saath render karta hai (Stage 3).",
            "sample_prompt": "Open Slow English Video Editor to assemble our clips with Day_01_Editor_Overlay.txt and A1-A2 karaoke subtitles.",
        },
        {
            "id": "progress-report",
            "name": "Slow English Progress Report Monitor",
            "category": "pipeline",
            "category_label": "🎬 Slow English Pipeline",
            "connected": "progress-report" in installed_plugins,
            "badge": "CONNECTED" if "progress-report" in installed_plugins else "PLUGIN OFF",
            "use_for_breakdown": "Multi-chat Day 1–7 prompting aur completed deliverables live track karta hai.",
            "sample_prompt": "Open Progress Report to inspect all running and completed Slow English Days.",
        },
    ]

    connected_count = sum(1 for item in catalog if item["connected"])
    return {
        "total_mcps": len(catalog),
        "connected_mcps": connected_count,
        "youtube_layers": layers,
        "catalog": catalog,
        "latest_research": _load_json(DATA_DIR / "latest_yt_research.json", None),
    }


def _get_studio_state(initial_view: str = "collect", review_job_dir: str = "") -> dict[str, Any]:
    settings = _load_json(SETTINGS_FILE, DEFAULT_SETTINGS)
    return {
        "version": "1.2.0",
        "initial_view": initial_view,
        "review_job_dir": review_job_dir,
        "workspace_root": str(WORKSPACE_ROOT),
        "default_output_folder": settings.get("output_folder") or str(JOBS_DIR),
        "settings": settings,
        "channels": _get_all_channels(),
        "draft": _load_json(DRAFTS_FILE, None),
        "jobs": _list_jobs(),
        "mcp_hub": _get_mcp_hub_catalog(),
    }


def _resolve_job_dir(raw_path: str) -> Path:
    if not (raw_path or "").strip():
        latest = _load_json(LATEST_JOB_FILE, {})
        if latest.get("job_dir"):
            return Path(latest["job_dir"])
        return Path("")
    p = Path(raw_path.strip())
    if not p.is_absolute():
        p = (WORKSPACE_ROOT / p).resolve()
    return p


def _build_master_chat_prompt(job: dict[str, Any], job_json_path: Path) -> str:
    q = job.get("channels_queue") or []
    lines = [
        f"RUN JOB: {job_json_path}",
        "",
        f"Job ID: {job['job_id']}",
        "STRICT LAW: Read D:\\scene brekadwon sysetm\\AGENTS.md & .agents\\skills\\scene-breakdown\\SKILL.md FIRST.",
        "Mode: Zero /swarm · Zero External APIs · 5-Agent + Filmmaker Mind Sequential Pipeline.",
        "",
        "LOCKED CHANNELS & STRICT SYSTEM ISOLATION (NEVER MIX CLUSTERS!):",
    ]
    for ch in q:
        cid = ch.get("channel_id", "")
        cname = ch.get("channel_name") or cid
        sys_name = ch.get("system") or "main"
        mode = ch.get("mode") or "Breakdown"
        cluster = ch.get("cluster") or "custom"
        card_fmt = ch.get("card_format") or "Custom Cards"
        lighting = ch.get("lighting_codes") or "Custom"
        sys_path = ch.get("system_prompt_path") or ""
        master_file = ch.get("master_file") or ""
        lines.append(
            f"  - {cname} [{cid}] | Cluster: {cluster} | Mode: {mode} | System: {sys_name}.md"
        )
        if master_file:
            lines.append(f"    -> ONLY READ: {sys_path} (verbatim copy of {master_file})")
        lines.append(
            f"    -> Card Format: {card_fmt} | Lighting: {lighting} | Word Cap: <={ch.get('word_cap', 12)}w"
        )
        forbidden = ch.get("forbidden_master_files") or []
        if forbidden:
            lines.append(f"    -> DO NOT LOAD / DO NOT MIX: {', '.join(forbidden)}")
        m10 = ch.get("mode_10s") or {}
        m6 = ch.get("mode_6s") or {}
        for d in ch.get("days") or []:
            csec = int(d.get("clip_duration_sec", 10) or 10)
            dm = str(d.get("duration_mode") or ("10s" if csec >= 8 else "6s")).lower()
            if dm == "10s":
                cap = ch.get("word_cap_10s") or m10.get("word_cap") or 18
                dm_lbl = f"MODE 10S DUAL-BEAT | <= {cap}w (2 complete thoughts + 4.5-6.0s SFX bridge + 5.0s cut + Danger=1 sc + Zero-Leak!)"
            else:
                cap = m6.get("word_cap") or ch.get("word_cap") or 12
                dm_lbl = f"MODE 6S SINGLE-BEAT | <= {cap}w (1 smooth move + Danger<=2 sc)"
            lines.append(
                f"    -> Day {d.get('day_number', 1)}: {d.get('target_scenes', 0)} scenes ({d.get('count_scope', 'per_story')}, {csec}s/clip) — {dm_lbl}"
            )
    if job.get("extra_instructions"):
        lines.append(f"\nExtra Instructions: {job['extra_instructions']}")
    lines.append("\n10s Dual-Beat Law (auto when >=8s): D:\\scene brekadwon sysetm\\.agents\\skills\\scene-breakdown\\references\\mode_10s_dual_beat.md")
    lines.append("Pipeline: Agent 1 (bible.md) -> Agent 2 (3-Pass Hooks + plan.md + beat_map.json) -> Agent 3+4 (30-sc chunks + world_state.json) -> Agent 5 (validate.py + merge.py + open_breakdown_review).")
    return "\n".join(lines)


# -----------------------------------------------------------------------------
# MCP APP RESOURCE (NATIVE IN-CHAT / SIDE-PANE UI)
# -----------------------------------------------------------------------------
@mcp.resource(
    APP_URI,
    name="Slow English Scene Breakdown",
    title="Slow English Scene Breakdown",
    description="Zero-API, Zero-Swarm 5-Agent Scene Breakdown Collector & Review Studio (inline chat & side pane).",
    mime_type="text/html;profile=mcp-app",
    meta={"ui": {"prefersBorder": False}},
)
def app_html() -> str:
    return (GUI_DIR / "studio_app.html").read_text(encoding="utf-8")


# -----------------------------------------------------------------------------
# ENTRYPOINT TOOLS (MODEL + UI)
# -----------------------------------------------------------------------------
@mcp.tool(
    name="open_breakdown_studio",
    title="Open Slow English Scene Breakdown (In-Chat)",
    description="Opens the Slow English Scene Breakdown v1.0 multi-channel collector & QA dashboard inline inside Antigravity Chat (Zero-API, Zero-Swarm, Supreme Rule #0).",
    meta=INLINE_META,
)
def open_breakdown_studio() -> CallToolResult:
    return _tool_result(
        "Slow English Scene Breakdown Studio open ho gaya hai! Apne Channel, Days aur Stories save karke seedha chat mein 5-Agent pipeline start karein.",
        _get_studio_state(initial_view="collect"),
    )


@mcp.tool(
    name="open_breakdown_pane",
    title="Slow English Breakdown",
    description="Opens Slow English Scene Breakdown Studio inside the Antigravity side pane / sidebar.",
    meta=PANE_META,
)
def open_breakdown_pane() -> CallToolResult:
    return open_breakdown_studio()


@mcp.tool(
    name="open_breakdown_review",
    title="Open Scene Breakdown Review & QA",
    description="Opens the Slow English Scene Breakdown Review & QA Dashboard (GUI 2) inline in chat for a completed or active job.",
    meta=INLINE_META,
)
def open_breakdown_review(job_dir: str = "") -> CallToolResult:
    jp = _resolve_job_dir(job_dir)
    jstr = str(jp) if jp and jp.exists() else ""
    return _tool_result(
        f"Review & QA Dashboard open ho gaya hai{': ' + jp.name if jstr else ''}.",
        _get_studio_state(initial_view="review", review_job_dir=jstr),
    )


# -----------------------------------------------------------------------------
# APP-ONLY DATA & PC HELPER TOOLS (STRICT DUMB COLLECTOR/VIEWER)
# -----------------------------------------------------------------------------
@mcp.tool(name="get_studio_state", meta=APP_ONLY_META)
def get_studio_state() -> CallToolResult:
    return _tool_result("Loaded studio state.", _get_studio_state())


@mcp.tool(name="get_mcp_hub_state", meta=APP_ONLY_META)
def get_mcp_hub_state() -> CallToolResult:
    return _tool_result("Refreshed MCP Hub & 4-Layer YouTube status.", {"ok": True, "mcp_hub": _get_mcp_hub_catalog()})


@mcp.tool(
    name="fetch_youtube_4layer",
    description="4-Layer 'Never-Stuck' YouTube fetcher: takes a channel URL (@handle) or 1-6 video URLs and returns latest video metadata, 0-30s hooks, WPM, and clean timestamped transcripts (Layer 1 youtube-transcript-api -> Layer 2 yt-dlp captions -> Layer 3 faster-whisper failsafe).",
    meta=BOTH_META,
)
def fetch_youtube_4layer(raw_input: str, max_videos: int = 4, allow_whisper: bool = True) -> CallToolResult:
    import yt_4layer_fetch as yt4  # noqa: E402

    res = yt4.run_4layer_pipeline(
        raw_input=raw_input,
        max_videos=max(1, min(8, int(max_videos or 4))),
        allow_whisper=bool(allow_whisper),
        max_chars_per_video=16000,
    )
    _save_json(DATA_DIR / "latest_yt_research.json", res)
    summary = f"4-Layer YouTube Fetch: {res.get('succeeded_count', 0)}/{res.get('requested_count', 0)} video(s) ready."
    return _tool_result(summary, res)


@mcp.tool(name="build_adaptation_prompt", meta=APP_ONLY_META)
def build_adaptation_prompt(
    raw_urls: str,
    goal: str = "clone_channel",
    target_channel_id: str = "robert_family",
    new_channel_name: str = "",
    max_videos: int = 4,
    clip_mode: str = "10s",
    notes: str = "",
) -> CallToolResult:
    urls_clean = (raw_urls or "").strip()
    if not urls_clean:
        return _tool_result("YouTube URL required.", {"ok": False, "error": "Paste at least 1 YouTube channel or video URL."})
    ch_map = {c["id"]: c for c in _get_all_channels()}
    tgt = ch_map.get(target_channel_id) or {"id": target_channel_id, "name": target_channel_id, "cluster": "custom"}
    goal_labels = {
        "clone_channel": "CLONE COMPETITOR CHANNEL -> CREATE NEW CUSTOM SLOW ENGLISH SYSTEM (.md)",
        "adapt_stories": "ADAPT COMPETITOR STORIES -> ORIGINAL YPP-SAFE SLOW ENGLISH STORIES + SCENE BREAKDOWN",
        "upgrade_system": "ADDITIVE SYSTEM UPGRADE -> RESEARCH OUTLIER HOOKS & PACING (PRESERVE SUPREME RULE #0 BACKUP)",
    }
    lines = [
        f"4-LAYER YOUTUBE ADAPTATION LAB — {goal_labels.get(goal, goal_labels['adapt_stories'])}",
        "",
        f"Target URLs / Channel: {urls_clean}",
        f"Max Latest Videos to Fetch: {max(1, min(8, int(max_videos or 4)))}",
        f"Duration Mode: {'MODE 10S DUAL-BEAT' if clip_mode == '10s' else 'MODE 6S SINGLE-BEAT'}",
        f"Target Slow English Channel: {tgt.get('name')} [{tgt.get('id')}] (Cluster: {tgt.get('cluster')})",
    ]
    if new_channel_name.strip():
        lines.append(f"New Custom Channel Name: {new_channel_name.strip()}")
    if notes.strip():
        lines.append(f"Owner Notes: {notes.strip()}")
    lines.extend([
        "",
        "MANDATORY 4-LAYER 'NEVER-STUCK' YOUTUBE ROUTING PROTOCOL:",
        "  1. Layer 0 (Single Video Quick Context): Native URL understanding if 1 short link.",
        "  2. Layer 1 (Primary Fast MCP): Use `youtube-transcript` (`jkawamoto/mcp-youtube-transcript`) — or built-in `fetch_youtube_4layer` — for paginated clean transcripts.",
        "  3. Layer 2 (Channel List & Rate-Limit Backup): Use `yt-dlp-mcp` (`manshaaazar/yt-dlp-mcp`) / `fetch_youtube_4layer` to list latest N channel videos & pull auto-captions.",
        "  4. Layer 3 (No-Captions Failsafe): Use `youtube-whisper-mcp` (`Eli-xir/youtube-transcript-mcp`) / local `faster-whisper` when subtitles are OFF.",
        "",
        "EXECUTION STEPS IN CHAT:",
        "  - Read D:\\scene brekadwon sysetm\\AGENTS.md and .agents\\skills\\scene-breakdown\\SKILL.md.",
        "  - Fetch all transcripts & 0-30s hooks across the target video(s) without stopping.",
        "  - Analyze Hook pattern, WPM, dialogue length, character chemistry, conflict escalation, and payoff.",
    ])
    if goal == "clone_channel":
        lines.append("  - Design an original silhouette-distinct cast + complete Slow English Scene Breakdown Master `.md` system (Zero IP copy, YPP/COPPA safe, 10s Dual-Beat ready) and register it via `add_custom_channel` after owner review!")
    elif goal == "upgrade_system":
        lines.append("  - Propose ONLY additive retention/hook/gag upgrades (NEVER delete or tamper with immutable `_master_systems/*.md` — save any new variant as a separate `systems/<variant>.md` file with backup!).")
    else:
        lines.append("  - Transform the competitor video premise(s) into 100% original, YPP-safe Slow English story outlines locked to our target channel's cast, show the Pre-Flight summary in Roman Urdu, and ask to start the 5-Agent Scene Breakdown!")
    prompt = "\n".join(lines)
    return _tool_result("Adaptation command ready.", {"ok": True, "prompt": prompt})


@mcp.tool(name="save_folder_setting", meta=APP_ONLY_META)
def save_folder_setting(output_folder: str) -> CallToolResult:
    settings = _load_json(SETTINGS_FILE, DEFAULT_SETTINGS)
    clean = (output_folder or "").strip()
    if clean:
        Path(clean).mkdir(parents=True, exist_ok=True)
        settings["output_folder"] = clean
        _save_json(SETTINGS_FILE, settings)
    return _tool_result(f"Output folder saved: {settings['output_folder']}", {"ok": True, "settings": settings})


@mcp.tool(name="save_studio_settings", meta=APP_ONLY_META)
def save_studio_settings(updates: dict[str, Any]) -> CallToolResult:
    settings = _load_json(SETTINGS_FILE, DEFAULT_SETTINGS)
    if isinstance(updates, dict):
        settings.update(updates)
    _save_json(SETTINGS_FILE, settings)
    return _tool_result("Settings saved.", {"ok": True, "settings": settings})


@mcp.tool(name="save_draft", meta=APP_ONLY_META)
def save_draft(draft: dict[str, Any]) -> CallToolResult:
    _save_json(DRAFTS_FILE, draft)
    return _tool_result("Draft saved.", {"ok": True, "saved_at": datetime.now().strftime("%H:%M:%S")})


@mcp.tool(name="pick_windows_folder", meta=APP_ONLY_META)
def pick_windows_folder(initial_dir: str = "") -> CallToolResult:
    settings = _load_json(SETTINGS_FILE, DEFAULT_SETTINGS)
    init = (initial_dir or "").strip() or settings.get("output_folder") or str(WORKSPACE_ROOT)
    selected = ""
    try:
        import tkinter as tk
        from tkinter import filedialog
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        selected = filedialog.askdirectory(
            initialdir=init if os.path.isdir(init) else str(WORKSPACE_ROOT),
            title="Select Output Folder — Slow English Scene Breakdown",
        ) or ""
        root.destroy()
    except Exception as e:
        return _tool_result("Folder picker unavailable.", {"ok": False, "path": "", "error": str(e)})
    if selected:
        settings["output_folder"] = selected
        _save_json(SETTINGS_FILE, settings)
    return _tool_result(selected or "Cancelled", {"ok": bool(selected), "path": selected, "settings": settings})


@mcp.tool(name="pick_text_files", meta=APP_ONLY_META)
def pick_text_files() -> CallToolResult:
    try:
        import tkinter as tk
        from tkinter import filedialog
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        paths = filedialog.askopenfilenames(
            title="Select Story / Outline File (.txt / .md)",
            filetypes=[("Text / Markdown", "*.txt *.md *.json"), ("All Files", "*.*")],
        )
        root.destroy()
        contents = []
        for p in paths:
            fp = Path(p)
            if fp.is_file():
                contents.append({"name": fp.name, "path": str(fp), "text": fp.read_text(encoding="utf-8", errors="replace")})
        return _tool_result(f"Loaded {len(contents)} file(s).", {"ok": True, "files": contents})
    except Exception as e:
        return _tool_result("File picker error.", {"ok": False, "files": [], "error": str(e)})


@mcp.tool(name="list_pc_folders", meta=APP_ONLY_META)
def list_pc_folders(path: str = "") -> CallToolResult:
    quick_places = [
        {"name": "Scene Breakdown Root", "path": str(WORKSPACE_ROOT)},
        {"name": "Jobs", "path": str(JOBS_DIR)},
        {"name": "Desktop", "path": str(Path.home() / "Desktop")},
        {"name": "Downloads", "path": str(Path.home() / "Downloads")},
    ]
    quick_places = [q for q in quick_places if os.path.isdir(q["path"])]
    if not (path or "").strip():
        drives = []
        if platform.system() == "Windows":
            for letter in string.ascii_uppercase:
                dp = f"{letter}:\\"
                if os.path.exists(dp):
                    try:
                        u = shutil.disk_usage(dp)
                        drives.append({"name": f"Local Disk ({letter}:) — {round(u.free/(1024**3),1)} GB free", "path": dp})
                    except Exception:
                        drives.append({"name": f"Drive ({letter}:)", "path": dp})
        return _tool_result("PC Drives", {"current_path": "", "parent_path": "", "drives": drives, "folders": [], "quick_places": quick_places})
    p = Path(path)
    if not p.exists() or not p.is_dir():
        p = WORKSPACE_ROOT
    folders = []
    try:
        for e in sorted(p.iterdir(), key=lambda x: x.name.lower()):
            if e.is_dir() and not e.name.startswith("."):
                folders.append({"name": e.name, "path": str(e)})
    except PermissionError:
        pass
    parent = str(p.parent) if p.parent != p else ""
    return _tool_result(str(p), {"current_path": str(p), "parent_path": parent, "drives": [], "folders": folders[:200], "quick_places": quick_places})


@mcp.tool(name="create_pc_folder", meta=APP_ONLY_META)
def create_pc_folder(parent_path: str, folder_name: str) -> CallToolResult:
    parent = Path(parent_path or "")
    name = _safe_filename(folder_name, "")
    if not name or not parent.exists() or not parent.is_dir():
        return _tool_result("Invalid folder.", {"ok": False, "error": "Invalid parent or folder name"})
    target = parent / name
    target.mkdir(parents=True, exist_ok=True)
    return _tool_result(str(target), {"ok": True, "path": str(target)})


@mcp.tool(name="open_pc_file", meta=APP_ONLY_META)
def open_pc_file(path: str) -> CallToolResult:
    p = Path((path or "").strip())
    if not p.exists():
        return _tool_result("File not found.", {"ok": False, "error": "File not found"})
    try:
        if platform.system() == "Windows":
            os.startfile(str(p))
        elif platform.system() == "Darwin":
            subprocess.Popen(["open", str(p)])
        else:
            subprocess.Popen(["xdg-open", str(p)])
        return _tool_result(f"Opened {p.name}", {"ok": True, "opened": str(p)})
    except Exception as e:
        return _tool_result(f"Error: {e}", {"ok": False, "error": str(e)})


@mcp.tool(name="open_pc_folder", meta=APP_ONLY_META)
def open_pc_folder(path: str) -> CallToolResult:
    p = Path((path or "").strip() or str(WORKSPACE_ROOT))
    if not p.exists():
        p.mkdir(parents=True, exist_ok=True)
    try:
        if platform.system() == "Windows":
            os.startfile(str(p))
        elif platform.system() == "Darwin":
            subprocess.Popen(["open", str(p)])
        else:
            subprocess.Popen(["xdg-open", str(p)])
        return _tool_result(f"Opened {p}", {"ok": True, "opened": str(p)})
    except Exception as e:
        return _tool_result(f"Error: {e}", {"ok": False, "error": str(e)})


@mcp.tool(name="get_channel_prompt", meta=APP_ONLY_META)
def get_channel_prompt(channel_id: str, system_name: str = "main") -> CallToolResult:
    cid = _safe_slug(channel_id, "")
    sname = _safe_slug(system_name, "main")
    fp = CHANNELS_DIR / cid / "systems" / f"{sname}.md"
    txt = fp.read_text(encoding="utf-8") if fp.exists() else ""
    return _tool_result(f"Loaded {cid}/{sname}.md", {"ok": True, "channel_id": cid, "system": sname, "systems": _get_channel_systems(cid), "prompt": txt})


@mcp.tool(name="save_channel_prompt", meta=APP_ONLY_META)
def save_channel_prompt(channel_id: str, prompt: str, system_name: str = "main") -> CallToolResult:
    cid = _safe_slug(channel_id, "")
    sname = _safe_slug(system_name, "main")
    sys_dir = CHANNELS_DIR / cid / "systems"
    sys_dir.mkdir(parents=True, exist_ok=True)
    fp = sys_dir / f"{sname}.md"
    if fp.exists() and fp.read_text(encoding="utf-8") != prompt:
        bdir = sys_dir / "backups"
        bdir.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(fp, bdir / f"{sname}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md")
    fp.write_text(prompt, encoding="utf-8")
    return _tool_result(f"Saved {cid}/{sname}.md verbatim.", {"ok": True, "channel_id": cid, "system": sname, "systems": _get_channel_systems(cid)})


@mcp.tool(name="add_custom_channel", meta=BOTH_META)
def add_custom_channel(
    name: str,
    handle: str = "",
    default_scenes: int = 120,
    default_clip_sec: int = 10,
    word_cap: int = 12,
    word_cap_10s: int = 18,
    system_prompt: str = "",
) -> CallToolResult:
    raw = (name or "").strip()
    if not raw:
        return _tool_result("Channel name required.", {"ok": False, "error": "Channel name required"})
    cid = _safe_slug(raw.lower(), "")
    if not cid:
        # Support Urdu/Hindi/non-ASCII-only channel names cleanly!
        cid = "ch_" + hashlib.md5(raw.encode("utf-8")).hexdigest()[:8]
    csec = max(1, min(60, int(default_clip_sec or 10)))
    cap6 = max(3, min(40, int(word_cap or 12)))
    cap10 = max(6, min(50, int(word_cap_10s or max(cap6, 18))))
    entry = {
        "id": cid,
        "name": raw,
        "handle": (handle or f"@{cid}").strip(),
        "cluster": "custom",
        "cluster_label": "Custom Channel System",
        "family_tag": cid.upper(),
        "core": False,
        "default_system": "main",
        "systems": ["main"],
        "default_scenes": max(1, min(2000, int(default_scenes or 120))),
        "daily_target_scenes": max(1, min(2000, int(default_scenes or 120))),
        "default_clip_sec": csec,
        "default_duration_mode": "10s" if csec >= 8 else "6s",
        "default_stories_per_day": 2,
        "default_duration_label": f"{default_scenes} sc · {csec}s",
        "workflow_tag": "Custom Antigravity",
        "word_cap": cap6,
        "word_cap_10s": cap10,
        "mode_6s": {"word_target": f"5-{max(6, cap6-2)}w", "word_cap": cap6, "action_talk_ratio": "55:45", "wpm": "95-105", "scenes_6m": 60, "scenes_10m": "110-120", "danger_max_scenes": 2, "dual_beat": False},
        "mode_10s": {"word_target": f"12-{max(14, cap10-2)}w", "word_cap": cap10, "action_talk_ratio": "55:45", "wpm": "95-105", "scenes_6m": 36, "scenes_10m": "60-65", "danger_max_scenes": 1, "last_word_by_sec": 9.3, "cut_at_sec": 5.0, "dual_beat": True},
        "max_chars_per_frame": 3,
        "lighting_codes": "Custom",
        "hook_type": "custom",
        "card_format": "Custom Scene Cards",
        "outputs_preview": "bible.md · plan.md · final/scenes.md/.csv/.jsonl · Overlay · ElevenLabs",
    }
    ch_dir = CHANNELS_DIR / cid
    (ch_dir / "systems").mkdir(parents=True, exist_ok=True)
    (ch_dir / "references").mkdir(parents=True, exist_ok=True)
    _save_json(ch_dir / "channel.json", entry)
    if (system_prompt or "").strip():
        (ch_dir / "systems" / "main.md").write_text(system_prompt, encoding="utf-8")
    return _tool_result(f"Custom channel '{raw}' saved.", {"ok": True, "channel": entry, "state": _get_studio_state()})


@mcp.tool(name="save_breakdown_job", meta=APP_ONLY_META)
def save_breakdown_job(
    channels_queue: list[dict[str, Any]],
    batch_label: str = "Day_1",
    output_folder: str = "",
    extra_instructions: str = "",
    references: list[dict[str, Any]] | None = None,
) -> CallToolResult:
    settings = _load_json(SETTINGS_FILE, DEFAULT_SETTINGS)
    out_root = Path((output_folder or "").strip() or settings.get("output_folder") or str(JOBS_DIR))
    out_root.mkdir(parents=True, exist_ok=True)
    settings["output_folder"] = str(out_root)
    _save_json(SETTINGS_FILE, settings)

    ts = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    job_id = f"{_safe_slug(batch_label, 'Day_1')}_{ts}"
    job_dir = out_root / job_id
    (job_dir / "batches").mkdir(parents=True, exist_ok=True)
    (job_dir / "final").mkdir(parents=True, exist_ok=True)

    saved_refs = []
    for idx, ref in enumerate(references or []):
        fname = _safe_filename(ref.get("name", f"ref_{idx+1}.png"), f"ref_{idx+1}.png")
        b64 = ref.get("data_url", "")
        scope = ref.get("scope", "job")
        cid = _safe_slug(ref.get("channel_id", "shared"), "shared")
        if "," in b64:
            b64 = b64.split(",", 1)[1]
        try:
            raw_bytes = base64.b64decode(b64)
            tdir = (CHANNELS_DIR / cid / "references") if scope == "channel" else (job_dir / "references")
            tdir.mkdir(parents=True, exist_ok=True)
            fp = tdir / fname
            fp.write_bytes(raw_bytes)
            saved_refs.append({"name": fname, "scope": scope, "channel_id": cid, "path": str(fp)})
        except Exception:
            pass

    # Enrich EVERY queue entry with strict locked master system path + forbidden list
    all_masters = [
        "cluster1_non_baby_v11.md",
        "cluster2_baby_multi_v8.md",
        "cluster3_gvb_adult_v11.md",
    ]
    ch_index = {c["id"]: c for c in _get_all_channels()}
    enriched_queue = []
    for item in channels_queue:
        cid = _safe_slug(item.get("channel_id", ""), "custom")
        meta = ch_index.get(cid, {})
        sys_name = _safe_slug(item.get("system") or meta.get("default_system") or "main", "main")
        sys_path = CHANNELS_DIR / cid / "systems" / f"{sys_name}.md"
        master_file = meta.get("master_file", "")
        forbidden = [m for m in all_masters if m != master_file] if master_file else []
        m6 = meta.get("mode_6s") or {}
        m10 = meta.get("mode_10s") or {}
        def_dm = meta.get("default_duration_mode") or ("10s" if int(meta.get("default_clip_sec", 10)) >= 8 else "6s")
        norm_days = []
        for d in item.get("days") or []:
            csec = int(d.get("clip_duration_sec") or meta.get("default_clip_sec") or 10)
            dm_raw = str(d.get("duration_mode") or "").strip().lower()
            dm = dm_raw if dm_raw in ("10s", "6s") else ("10s" if csec >= 8 else def_dm)
            if dm == "10s" and csec < 8:
                csec = 10
            elif dm == "6s" and csec > 6:
                csec = 6
            norm_days.append({**d, "clip_duration_sec": csec, "duration_mode": dm})
        enriched_queue.append({
            **item,
            "days": norm_days,
            "channel_id": cid,
            "channel_name": item.get("channel_name") or meta.get("name") or cid,
            "cluster": meta.get("cluster") or item.get("cluster") or "custom",
            "cluster_label": meta.get("cluster_label") or item.get("cluster_label") or "Custom",
            "family_tag": meta.get("family_tag") or cid.upper(),
            "system": sys_name,
            "system_prompt_path": str(sys_path),
            "master_file": master_file,
            "forbidden_master_files": forbidden,
            "card_format": meta.get("card_format") or "Custom Scene Cards",
            "lighting_codes": meta.get("lighting_codes") or "Custom",
            "hook_type": meta.get("hook_type") or "custom",
            "default_duration_mode": def_dm,
            "word_cap": meta.get("word_cap") or item.get("word_cap") or 12,
            "word_cap_10s": meta.get("word_cap_10s") or m10.get("word_cap") or 18,
            "mode_6s": m6,
            "mode_10s": m10,
            "mode_10s_guide": str(WORKSPACE_ROOT / ".agents" / "skills" / "scene-breakdown" / "references" / "mode_10s_dual_beat.md"),
        })

    job_payload = {
        "job_id": job_id,
        "created_at": datetime.now().isoformat(),
        "system_name": "Antigravity Scene Breakdown System v1.0",
        "execution_mode": "Zero-API Zero-Swarm Pure Antigravity Chat (5-Agent + Filmmaker Mind)",
        "output_folder": str(job_dir),
        "settings_snapshot": settings,
        "channels_queue": enriched_queue,
        "extra_instructions": extra_instructions,
        "references": saved_refs,
    }
    job_json_path = job_dir / "job.json"
    _save_json(job_json_path, job_payload)
    _save_json(LATEST_JOB_FILE, {
        "job_id": job_id,
        "job_json": str(job_json_path),
        "job_dir": str(job_dir),
        "updated_at": datetime.now().isoformat(),
    })
    master_prompt = _build_master_chat_prompt(job_payload, job_json_path)
    return _tool_result(
        f"Job saved: {job_id}",
        {
            "ok": True,
            "job": {
                **job_payload,
                "job_json": str(job_json_path),
                "job_dir": str(job_dir),
                "master_chat_prompt": master_prompt,
            },
            "jobs": _list_jobs(),
        },
    )


@mcp.tool(name="load_review_job", meta=APP_ONLY_META)
def load_review_job(job_dir: str = "", limit: int = 1500, offset: int = 0) -> CallToolResult:
    jp = _resolve_job_dir(job_dir)
    if not str(jp) or not jp.exists():
        return _tool_result("No job found.", {"ok": False, "error": "Job folder not found", "jobs": _list_jobs()})
    scenes = []
    jf = jp / "final" / "scenes.jsonl"
    if jf.exists():
        with open(jf, "r", encoding="utf-8") as f:
            for line in f:
                s = line.strip()
                if s:
                    try:
                        scenes.append(json.loads(s))
                    except Exception:
                        pass
    total = len(scenes)
    safe_off = max(0, int(offset or 0))
    safe_lim = max(1, min(2000, int(limit or 1500)))
    sliced = scenes[safe_off:safe_off + safe_lim]
    manifest = _load_json(jp / "final" / "days_manifest.json", {})
    ov_f = jp / "final" / "editor_overlay_sheet.txt"
    vo_f = jp / "final" / "elevenlabs_dialogue.txt"
    return _tool_result(
        f"Loaded {jp.name} ({len(sliced)}/{total} scenes).",
        {
            "ok": True,
            "job_path": str(jp),
            "job_id": jp.name,
            "job": _load_json(jp / "job.json", {}),
            "report": _load_json(jp / "report.json", {}),
            "days_manifest": manifest,
            "scenes": sliced,
            "total_scenes_loaded": total,
            "truncated": (safe_off + len(sliced)) < total,
            "overlay_sheet": ov_f.read_text(encoding="utf-8") if ov_f.exists() else "",
            "voiceover_script": vo_f.read_text(encoding="utf-8") if vo_f.exists() else "",
            "jobs": _list_jobs(),
        },
    )


@mcp.tool(name="save_revision", meta=APP_ONLY_META)
def save_revision(job_dir: str, action: str = "revise", revisions: list[dict[str, Any]] | None = None, note: str = "") -> CallToolResult:
    jp = _resolve_job_dir(job_dir)
    if not str(jp) or not jp.exists():
        return _tool_result("Job folder missing.", {"ok": False, "error": "Job folder missing"})
    act = action if action in ("revise", "approve") else "revise"
    rev_path = jp / "revision.json"
    _save_json(rev_path, {
        "created_at": datetime.now().isoformat(),
        "action": act,
        "revisions": revisions or [],
        "note": note,
    })
    prompt = f"APPLY REVISION: {rev_path}" if act == "revise" else f"Job {jp.name} APPROVED! ({note})"
    return _tool_result(
        f"Saved revision.json ({act}).",
        {"ok": True, "action": act, "revision_json": str(rev_path), "trigger_prompt": prompt},
    )


# -----------------------------------------------------------------------------
# MODEL HELPER TOOLS (0-TOKEN VALIDATION, MERGE & INTEGRITY CHECK)
# -----------------------------------------------------------------------------
@mcp.tool(name="check_master_integrity", description="Verify Supreme Rule #0 SHA-256 hashes of all 3 master breakdown .md files.", meta=BOTH_META)
def check_master_integrity() -> CallToolResult:
    import validate as val_mod  # noqa: E402
    res = val_mod.check_master_integrity()
    return _tool_result(f"Master Integrity: {res['status']}", res)


@mcp.tool(name="validate_breakdown_target", description="Run 0-token validate.py check on a batch JSONL or full job directory.", meta=BOTH_META)
def validate_breakdown_target(job_dir: str = "", batch_file: str = "", channel_id: str = "custom", expected_start: int = 0, expected_end: int = 0, write_report: bool = True) -> CallToolResult:
    args = [sys.executable, str(WS_SCRIPTS / "validate.py")]
    if batch_file:
        args += ["--batch", batch_file, "--channel", channel_id]
        if expected_start and expected_end:
            args += ["--expected-start", str(expected_start), "--expected-end", str(expected_end)]
    elif job_dir:
        args += ["--job", job_dir]
        if write_report:
            args.append("--write-report")
    else:
        return _tool_result("Provide job_dir or batch_file.", {"ok": False})
    r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8")
    return _tool_result(r.stdout.strip() or r.stderr.strip(), {"ok": r.returncode == 0, "returncode": r.returncode, "output": r.stdout, "stderr": r.stderr})


@mcp.tool(name="merge_breakdown_job", description="Run merge.py to generate all 5 final files + sync wardrobe_history.json.", meta=BOTH_META)
def merge_breakdown_job(job_dir: str) -> CallToolResult:
    r = subprocess.run([sys.executable, str(WS_SCRIPTS / "merge.py"), "--job", job_dir], capture_output=True, text=True, encoding="utf-8")
    return _tool_result(r.stdout.strip() or r.stderr.strip(), {"ok": r.returncode == 0, "returncode": r.returncode, "output": r.stdout, "stderr": r.stderr})


if __name__ == "__main__":
    mcp.run()
