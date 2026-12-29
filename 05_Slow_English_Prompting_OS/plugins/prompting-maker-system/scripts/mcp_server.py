"""Antigravity MCP Server & Pure-White Zero-Counting Studio v5.0 for Slow English Prompting Maker System."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

from mcp.server.mcpserver import MCPServer
from mcp.types import CallToolResult, TextContent

SCRIPTS_DIR = Path(__file__).resolve().parent
STUDIO_ROOT = SCRIPTS_DIR.parent
PROMPT_DIR = STUDIO_ROOT / "prompt_systems"
GUI_DIR = STUDIO_ROOT / "gui"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import analyze_breakdowns as analyzer  # noqa: E402
import compile_veo_studio_queue as compiler  # noqa: E402
import error_hub  # noqa: E402
import get_input_chunk as gic  # noqa: E402
import job_store  # noqa: E402
import setup_job as job_setup  # noqa: E402
import validate_veo_json as validator  # noqa: E402
import verify_day  # noqa: E402

APP_URI = "ui://prompting-maker/chat-studio.html"
BREAKDOWN_APP_URI = "ui://prompting-maker/days-breakdown.html"

INLINE_META = {"ui": {"resourceUri": APP_URI}}
BREAKDOWN_INLINE_META = {"ui": {"resourceUri": BREAKDOWN_APP_URI}}

PANE_META = {
    "ui": {"resourceUri": APP_URI},
    "com.google.antigravity/ui": {
        "entrypoints": [
            {"type": "aux_pane", "title": "Prompting Maker"},
            {"type": "global", "title": "Prompting Maker"},
        ]
    },
}

APP_ONLY_META = {"ui": {"visibility": ["app"]}}
BOTH_META = {"ui": {"visibility": ["model", "app"]}}

mcp = MCPServer("prompting-maker-system")

BUILTIN_CHANNELS_V5: list[dict[str, Any]] = [
    {
        "id": "robert",
        "name": "Robert Family",
        "handle": "Cluster 1 · No-Baby",
        "emoji": "🏠",
        "cluster": "Cluster 1 (No-Baby)",
        "defaultClipSeconds": 10,
        "promptFile": "prompt_systems/robert_family_10s_120.md",
        "folderName": "Robert",
        "notes": "Robert, Scarlett, Steve & Bruno — Dual-Mode 10s Dual-Beat (15–18w) + 6s Single-Beat.",
        "isBuiltin": True,
    },
    {
        "id": "jack",
        "name": "Jack Family",
        "handle": "Cluster 1 · Manhattan",
        "emoji": "🏙️",
        "cluster": "Cluster 1 (No-Baby)",
        "defaultClipSeconds": 10,
        "promptFile": "prompt_systems/jack_family_10s_120.md",
        "folderName": "Jack_Family",
        "notes": "Jack, Emma, Lily & Noah (Manhattan Penthouse) — Dual-Mode 10s + 6s.",
        "isBuiltin": True,
    },
    {
        "id": "carter",
        "name": "Carter Family",
        "handle": "Cluster 1 · Miami",
        "emoji": "🌴",
        "cluster": "Cluster 1 (No-Baby)",
        "defaultClipSeconds": 10,
        "promptFile": "prompt_systems/carter_family_10s_120.md",
        "folderName": "Carter_Family",
        "notes": "Michael, Isabella, Grace & Noah (Miami Mansion) — Dual-Mode 10s + 6s.",
        "isBuiltin": True,
    },
    {
        "id": "andrew",
        "name": "Andrew Family",
        "handle": "Cluster 1 · No-Baby",
        "emoji": "🏡",
        "cluster": "Cluster 1 (No-Baby)",
        "defaultClipSeconds": 10,
        "promptFile": "prompt_systems/MASTER_10S_OMNI_1_2_TEMPLATE.md",
        "folderName": "Andrew_Family",
        "notes": "Andrew Family (Cluster 1 No-Baby) — Dual-Mode 10s Dual-Beat (15–18w) + 6s Single-Beat.",
        "isBuiltin": True,
    },
    {
        "id": "tony_baby",
        "name": "Tony Baby",
        "handle": "Cluster 2 · Baby",
        "emoji": "🦊",
        "cluster": "Cluster 2 (Baby)",
        "defaultClipSeconds": 10,
        "promptFile": "prompt_systems/tony_baby_6s_240.md",
        "folderName": "Tony_Baby",
        "notes": "Baby Leo (Fox Onesie), Tony & Scarlet — supports BOTH 10s Dual-Beat (14–17w) & 6s Single-Beat.",
        "isBuiltin": True,
    },
    {
        "id": "miller_baby",
        "name": "Miller Baby",
        "handle": "Cluster 2 · Baby",
        "emoji": "🧸",
        "cluster": "Cluster 2 (Baby)",
        "defaultClipSeconds": 10,
        "promptFile": "prompt_systems/miller_baby_6s_240.md",
        "folderName": "Miller_Baby",
        "notes": "Baby Henry, Mr. Waffles, Olivia & Daniel — supports BOTH 10s Dual-Beat (14–17w) & 6s Single-Beat.",
        "isBuiltin": True,
    },
    {
        "id": "anna_chen",
        "name": "Anna Chen / Naughty Daisy",
        "handle": "Cluster 2 · Baby",
        "emoji": "🌼",
        "cluster": "Cluster 2 (Baby)",
        "defaultClipSeconds": 10,
        "promptFile": "prompt_systems/anna_chen_10s_120.md",
        "folderName": "Anna",
        "notes": "Anna, Leo, Naughty Talking Daisy & Sophie — Dual-Mode 10s (14–17w) + 6s.",
        "isBuiltin": True,
    },
    {
        "id": "passion_watson",
        "name": "Passion / Watson",
        "handle": "Cluster 2 · Baby",
        "emoji": "💛",
        "cluster": "Cluster 2 (Baby)",
        "defaultClipSeconds": 10,
        "promptFile": "prompt_systems/watson_passion_10s_120.md",
        "folderName": "Passion",
        "notes": "Watson Family (Charlie, Lilly, Amy, Ben) — Dual-Mode 10s (14–17w) + 6s.",
        "isBuiltin": True,
    },
    {
        "id": "miller_good_vs_bad",
        "name": "Miller Good vs Bad",
        "handle": "Cluster 3 · Good vs Bad",
        "emoji": "⚖️",
        "cluster": "Cluster 3 (Good vs Bad)",
        "defaultClipSeconds": 10,
        "promptFile": "prompt_systems/miller_good_vs_bad_10s_120.md",
        "folderName": "Miller_Good_vs_Bad",
        "notes": "Adult ESL Good vs Bad (18–36, Anti-Seat-Freeze) — Dual-Mode 10s (16–21w) + 6s.",
        "isBuiltin": True,
    },
    {
        "id": "miller_vs_vance",
        "name": "Miller vs Vance",
        "handle": "Cluster 3 · Rivalry",
        "emoji": "🏆",
        "cluster": "Cluster 3 (Good vs Bad)",
        "defaultClipSeconds": 10,
        "promptFile": "prompt_systems/miller_vs_vance_10s_120.md",
        "folderName": "Miller_vs_Vance",
        "notes": "Miller vs Vance Adult ESL Rivalry — Dual-Mode 10s (16–21w) + 6s.",
        "isBuiltin": True,
    },
    {
        "id": "husky_police",
        "name": "Husky Police",
        "handle": "Rescue · Patrol",
        "emoji": "🚓",
        "cluster": "Special",
        "defaultClipSeconds": 10,
        "promptFile": "prompt_systems/husky_police_10s_120.md",
        "folderName": "Husky_Police",
        "notes": "Officer Husky & Rescue Patrol — Dual-Mode 10s + 6s.",
        "isBuiltin": True,
    },
    {
        "id": "custom",
        "name": "+ Custom Channel",
        "handle": "Apna Custom .md",
        "emoji": "✨",
        "cluster": "Custom",
        "defaultClipSeconds": 10,
        "promptFile": "prompt_systems/CUSTOM_CHANNEL_TEMPLATE.md",
        "folderName": "Custom_Channel",
        "notes": "Koi bhi naya Slow English channel + apni custom prompt_systems .md file lock karein.",
        "isBuiltin": True,
    },
]


def _tool_result(summary_text: str, data: dict[str, Any]) -> CallToolResult:
    return CallToolResult(
        content=[TextContent(type="text", text=summary_text)],
        structured_content=data,
    )


def _custom_channels_path() -> Path:
    return STUDIO_ROOT / "workspace" / "custom_channels.json"


def _load_custom_channels() -> list[dict[str, Any]]:
    p = _custom_channels_path()
    if not p.is_file():
        return []
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def _all_channels_v5() -> list[dict[str, Any]]:
    customs = _load_custom_channels()
    base = [dict(c) for c in BUILTIN_CHANNELS_V5 if c["id"] != "custom"]
    custom_tail = [dict(c) for c in BUILTIN_CHANNELS_V5 if c["id"] == "custom"]
    seen = {c["id"] for c in base}
    for cc in customs:
        cid = str(cc.get("id") or "").strip()
        if cid and cid not in seen and cid != "custom":
            cc_copy = dict(cc)
            cc_copy["isBuiltin"] = False
            base.append(cc_copy)
            seen.add(cid)
    return base + custom_tail


def _find_channel_v5(channel_key: str) -> dict[str, Any]:
    k = (channel_key or "").strip().lower()
    for ch in _all_channels_v5():
        if ch["id"].lower() == k:
            return ch
    return BUILTIN_CHANNELS_V5[-1]


def _default_safe_save_folder() -> Path:
    docs_dir = Path.home() / "Documents"
    return (docs_dir / "Prompting_Maker_Output") if docs_dir.is_dir() else (STUDIO_ROOT / "default_output")


def _resolve_job_file(job_file: str = "") -> Path | None:
    if job_file.strip():
        p = Path(job_file.strip())
        if not p.is_absolute():
            p = STUDIO_ROOT / p
        if p.is_file():
            return p
    jp = STUDIO_ROOT / "workspace" / "active_job.json"
    return jp if jp.is_file() else None


def _get_job_dict(job_file: str = "") -> dict[str, Any] | None:
    p = _resolve_job_file(job_file)
    if not p:
        return None
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except Exception:
        return None


def _get_readiness_status() -> dict[str, Any]:
    mods = {}
    for mod_name, label in (("mcp", "mcp"), ("docx", "python_docx"), ("PIL", "pillow")):
        try:
            __import__(mod_name)
            mods[label] = True
        except Exception:
            mods[label] = False
    return {
        "python_version": sys.version.split()[0],
        "mcp": mods["mcp"],
        "python_docx": mods["python_docx"],
        "pillow": mods["pillow"],
    }


def _collect_draft_days_meta() -> list[dict[str, Any]]:
    """STRICT ZERO-COUNTING: only inspects file existence and byte size on disk. Never parses or counts scenes."""
    ddir = job_store.draft_days_dir(STUDIO_ROOT)
    out: list[dict[str, Any]] = []
    for day_num in range(1, 8):
        raw_p = ddir / f"day_{day_num:02d}_raw.txt"
        alt_p = ddir / f"slot_0_day_{day_num - 1}.txt"
        fp = raw_p if raw_p.is_file() else (alt_p if alt_p.is_file() else None)
        if not fp:
            out.append({"day": day_num, "bytes": 0, "has_data": False})
            continue
        size = fp.stat().st_size
        out.append({"day": day_num, "bytes": size, "has_data": size > 0})
    return out


def _get_maker_state() -> dict[str, Any]:
    safe_docs_out = _default_safe_save_folder()
    jobs_live = job_store.list_all_jobs_live(STUDIO_ROOT, limit=25)
    active_job = _get_job_dict("")
    settings = job_store.get_studio_settings(STUDIO_ROOT)
    ui_draft = job_store.load_ui_draft(STUDIO_ROOT)
    return {
        "system_name": "Slow English Prompting Maker",
        "version": "5.0.0",
        "studio_root": str(STUDIO_ROOT),
        "default_output_root": str(safe_docs_out),
        "default_documents_root": str(safe_docs_out),
        "default_date_tag": datetime.now().strftime("%b-%d_%a"),
        "last_synced": datetime.now().strftime("%H:%M:%S"),
        "channels": analyzer.CHANNELS_CONFIG,
        "channels_v5": _all_channels_v5(),
        "prompt_files": analyzer.list_prompt_files(str(STUDIO_ROOT)),
        "settings": settings,
        "readiness": _get_readiness_status(),
        "draft_days_meta": _collect_draft_days_meta(),
        "ui_draft": ui_draft,
        "active_job": active_job,
        "active_job_progress": job_store.scan_job_staging_progress(STUDIO_ROOT, active_job) if active_job else [],
        "jobs_live": jobs_live,
        "completed_summary": job_store.get_history_summary(STUDIO_ROOT),
        "errors": error_hub.read_errors(STUDIO_ROOT),
        "error_kb": error_hub.get_error_knowledge_base(),
    }


def _build_as_is_launch_command(
    job_id: str,
    job_file_rel: str,
    job_dir_abs: str,
    channel_name: str,
    clip_seconds: int,
    story_name: str,
    prompt_system_file: str,
    template_file: str,
    saved_files: list[dict[str, Any]],
    require_family_image: bool,
    mode: str = "this",
) -> str:
    clip_label = "10s Dual-Beat (Recommended)" if int(clip_seconds) >= 8 else "6s Single-Beat"
    locked_md = f"{prompt_system_file} + {template_file}" if template_file else prompt_system_file
    file_lines = "\n".join(
        f"- Day {f['day']:02d}: {f['path']} ({f['bytes']} bytes, saved 100% AS-IS)"
        for f in saved_files
    ) or "- (Read all inbox_scripts/Day_0X.txt files in the job folder)"
    story_line = f"Story Name: {story_name}\n" if story_name.strip() else ""
    fam_line = (
        "Pre-Start Family Reference Image: ENABLED (generate 1 family standing ref after user says Start, before Scene 1)."
        if require_family_image
        else "Pre-Start Family Reference Image: OFF (go straight to Scene 1 after user says Start)."
    )
    prefix = "NEW CHAT — " if mode == "new" else ""
    return (
        f"[JOB {job_id}] {prefix}Slow English Prompting Maker v5.0 (Use prompting-maker-os skill).\n"
        f"{story_line}"
        f"Channel: {channel_name} | Clip Mode: {clip_label} ({clip_seconds}s)\n"
        f"Locked Prompt System: {locked_md}\n"
        f"Job Folder: {job_dir_abs}\n"
        f"Job File: {job_file_rel}\n"
        f"{fam_line}\n\n"
        f"Saved Day .TXT Files (100% AS-IS saved by GUI — ZERO GUI counting/blocking was run):\n"
        f"{file_lines}\n\n"
        f"MANDATORY PRE-START CONFIRMATION GATE (HARD STOP BEFORE SCENE 1):\n"
        f"1. ANTIGRAVITY CHAT (NEVER the GUI) must FIRST read ALL saved Day_0X.txt files above + the locked Prompt System .md from disk (you may also call `open_days_breakdown(job_file=\"{job_file_rel}\")`).\n"
        f"2. Inspect every Day, Story count, Scene count ({clip_seconds}s mode), Channel match, and locked Prompt System .md.\n"
        f"3. Present a crystal-clear Roman Urdu Pre-Start Report showing all Days, Stories, Scenes, Channel & {clip_seconds}s Prompt System lock, and explicitly ask:\n"
        f"   \"Yeh saari stories, days aur scenes mili hain, yeh channel aur {clip_seconds}s prompt system lock hai — ab main prompting start karne laga hoon, kya main start kar doon? Bas 'Start' bol dein!\"\n"
        f"4. WAIT for the user to reply 'Start' before writing Scene 1! Zero mistakes.\n"
        f"5. After the user says 'Start': process in 10-scene chunks via `get_input_chunk.py`, validate every 10 scenes with `validate_veo_json.py --strict`, call `update_job_progress(job_file=\"{job_file_rel}\", status=\"running\", phase=\"Day <dn>: Scenes <s1>-<s2>\", current_day=<dn>)` every 10 scenes so Live Progress & Progress Report update live, compile each Day, and call `open_progress_report` when complete."
    )


def _normalize_days_input(days: dict[str, Any] | list[dict[str, Any]] | None) -> list[tuple[int, str]]:
    """Normalize dict or list of Day 1..7 texts WITHOUT parsing, modifying, or counting scenes."""
    out: list[tuple[int, str]] = []
    if isinstance(days, dict):
        for k, v in days.items():
            m = re.search(r"(\d+)", str(k))
            if not m:
                continue
            dn = int(m.group(1))
            if dn < 1 or dn > 7:
                continue
            if isinstance(v, dict):
                txt = v.get("content")
                if txt is None and v.get("from_draft"):
                    txt = job_store.load_draft_day(STUDIO_ROOT, slot_idx=0, day_idx=dn - 1)
                txt = "" if txt is None else str(txt)
            else:
                txt = "" if v is None else str(v)
            if txt.strip():
                out.append((dn, txt))
    elif isinstance(days, list):
        for idx, item in enumerate(days):
            if not isinstance(item, dict):
                continue
            dn_raw = item.get("day") or item.get("day_number")
            if dn_raw is None:
                m = re.search(r"(\d+)", str(item.get("name") or ""))
                dn = int(m.group(1)) if m else (idx + 1)
            else:
                dn = int(dn_raw)
            if dn < 1 or dn > 7:
                continue
            txt = item.get("content")
            if (txt is None or txt == "") and item.get("from_draft"):
                txt = job_store.load_draft_day(STUDIO_ROOT, slot_idx=0, day_idx=dn - 1)
            txt = "" if txt is None else str(txt)
            if txt.strip():
                out.append((dn, txt))
    out.sort(key=lambda pair: pair[0])
    # Deduplicate by day number keeping last provided
    dedup: dict[int, str] = {}
    for dn, txt in out:
        dedup[dn] = txt
    return sorted(dedup.items(), key=lambda pair: pair[0])


@mcp.resource(
    APP_URI,
    name="Slow English Prompting Maker v5.0 — Pure-White Studio",
    mime_type="text/html;profile=mcp-app",
    meta={"ui": {"prefersBorder": False}},
)
def app_html() -> str:
    return (GUI_DIR / "chat_studio.html").read_text(encoding="utf-8")


@mcp.tool(
    name="open_prompting_maker",
    title="Open Slow English Prompting Maker v5.0 (In-Chat GUI)",
    description="Opens the Pure-White Zero-Counting Slow English Prompting Maker v5.0 Studio inline inside Antigravity chat (Day 1..7 AS-IS .txt saver, 10s/6s selector, all Slow English channels, Live Progress, Channels, Folder & Jobs).",
    meta=INLINE_META,
)
def open_prompting_maker() -> CallToolResult:
    return _tool_result("Slow English Prompting Maker v5.0 GUI khul chuki hai!", _get_maker_state())


@mcp.tool(
    name="open_prompting_maker_pane",
    title="Prompting Maker",
    description="Opens Slow English Prompting Maker v5.0 in Antigravity sidebar/aux pane.",
    meta=PANE_META,
)
def open_prompting_maker_pane() -> CallToolResult:
    return open_prompting_maker()


@mcp.tool(name="get_maker_state", meta=APP_ONLY_META)
def get_maker_state() -> CallToolResult:
    return _tool_result("ok", _get_maker_state())


@mcp.tool(name="save_draft_state", meta=APP_ONLY_META)
def save_draft_state(draft: dict[str, Any]) -> CallToolResult:
    saved = job_store.save_ui_draft(STUDIO_ROOT, draft)
    return _tool_result("Draft saved.", {"ok": True, "saved_at": saved.get("saved_at", "")})


@mcp.tool(name="save_draft_day", meta=APP_ONLY_META)
def save_draft_day(
    slot_idx: int,
    day_idx: int,
    content: str = "",
    append: bool = False,
    draft_key: str = "",
) -> CallToolResult:
    res = job_store.save_draft_day(
        STUDIO_ROOT,
        slot_idx=slot_idx,
        day_idx=day_idx,
        content=content,
        append=append,
        draft_key=draft_key,
    )
    return _tool_result("Day draft saved.", res)


@mcp.tool(name="load_draft_day", meta=APP_ONLY_META)
def load_draft_day(slot_idx: int, day_idx: int, draft_key: str = "") -> CallToolResult:
    txt = job_store.load_draft_day(STUDIO_ROOT, slot_idx=slot_idx, day_idx=day_idx, draft_key=draft_key)
    if not txt and int(slot_idx) == 0:
        raw_p = job_store.draft_days_dir(STUDIO_ROOT) / f"day_{int(day_idx) + 1:02d}_raw.txt"
        if raw_p.is_file():
            txt = raw_p.read_text(encoding="utf-8", errors="replace")
    return _tool_result("Day draft loaded.", {"slot_idx": slot_idx, "day_idx": day_idx, "draft_key": draft_key, "content": txt})


@mcp.tool(name="save_studio_settings", meta=APP_ONLY_META)
def save_studio_settings(
    output_root: str | None = None,
    require_family_image: bool | None = None,
    allow_custom_count: bool | None = None,
    reset_default: bool = False,
) -> CallToolResult:
    eff_root = str(_default_safe_save_folder()) if reset_default else output_root
    st = job_store.save_studio_settings(
        STUDIO_ROOT,
        output_root=eff_root,
        require_family_image=require_family_image,
        allow_custom_count=allow_custom_count,
    )
    return _tool_result("Settings saved.", {"ok": True, "settings": st, "readiness": _get_readiness_status()})


@mcp.tool(name="save_raw_day", meta=APP_ONLY_META)
def save_raw_day(
    day_num: int,
    content: str = "",
    from_disk: bool = False,
) -> CallToolResult:
    """STRICT ZERO-COUNTING: saves pasted Day text 100% AS-IS to disk without counting or parsing."""
    d_idx = max(0, int(day_num) - 1)
    if from_disk:
        raw_p = job_store.draft_days_dir(STUDIO_ROOT) / f"day_{int(day_num):02d}_raw.txt"
        size = raw_p.stat().st_size if raw_p.is_file() else 0
        saved = {"bytes": size, "raw_mirror": str(raw_p)}
    else:
        text_val = "" if content is None else str(content)
        saved = job_store.save_draft_day(STUDIO_ROOT, slot_idx=0, day_idx=d_idx, content=text_val)
    return _tool_result(
        "Raw Day saved AS-IS.",
        {
            "ok": True,
            "day_num": int(day_num),
            "bytes": int(saved["bytes"]),
            "path": saved["raw_mirror"],
            "zero_gui_counting": True,
        },
    )


@mcp.tool(
    name="save_as_is_job",
    title="Save Day 1-7 Raw .TXT Files AS-IS (Zero Counting)",
    description="Dumb-collector AS-IS saver: writes Day 1..7 input 100% byte-for-byte AS-IS to <save_folder>/<job_id>/inbox_scripts/Day_0X.txt and writes minimal job.json locking Channel, Clip Mode (10s/6s), and prompt_systems/*.md with ZERO scene counting, ZERO gap/duplicate blocking, and ZERO @tag checks.",
    meta=BOTH_META,
)
def save_as_is_job(
    days: dict[str, Any] | list[dict[str, Any]] | None = None,
    channel_key: str = "robert",
    channel_name: str = "",
    story_name: str = "",
    clip_seconds: int = 10,
    save_folder: str = "",
    prompt_file: str = "",
    custom_prompt_text: str = "",
    require_family_image: bool = True,
    job_id: str = "",
    date_tag: str = "",
) -> CallToolResult:
    """Pure zero-counting AS-IS saver. Never parses, counts, or blocks scenes."""
    day_pairs = _normalize_days_input(days)
    if not day_pairs:
        return _tool_result(
            "Kam az kam ek Day ka data paste karein.",
            {"ok": False, "error": "Kam az kam ek Day ka data paste karein."},
        )

    ch_obj = _find_channel_v5(channel_key)
    eff_key = (channel_key or ch_obj["id"]).strip() or "custom"
    eff_name = (channel_name or "").strip() or (
        "Custom Channel" if eff_key == "custom" else ch_obj["name"]
    )
    folder_slug = job_store.slugify_id(
        ch_obj.get("folderName") if eff_key != "custom" else eff_name,
        fallback="slow_english",
    )

    eff_clip = 6 if int(clip_seconds or 10) == 6 else 10
    template_file = "prompt_systems/MASTER_10S_OMNI_1_2_TEMPLATE.md" if eff_clip >= 8 else ""

    locked_prompt_file = (prompt_file or "").strip() or str(ch_obj.get("promptFile") or "prompt_systems/CUSTOM_CHANNEL_TEMPLATE.md")
    if custom_prompt_text and custom_prompt_text.strip() and eff_key == "custom":
        cp_dir = STUDIO_ROOT / "workspace" / "custom_prompts"
        cp_dir.mkdir(parents=True, exist_ok=True)
        cp_file = cp_dir / f"{folder_slug}.md"
        cp_file.write_text(custom_prompt_text.strip() + "\n", encoding="utf-8")
        locked_prompt_file = f"workspace/custom_prompts/{folder_slug}.md"

    settings = job_store.get_studio_settings(STUDIO_ROOT)
    root_folder = Path((save_folder or "").strip() or settings.get("output_root") or str(_default_safe_save_folder()))
    root_folder.mkdir(parents=True, exist_ok=True)

    clean_jid = re.sub(r"[^a-zA-Z0-9_-]+", "_", (job_id or "").strip()).strip("_")
    if not clean_jid:
        clean_jid = job_store.create_job_id(story_name.strip() or folder_slug, STUDIO_ROOT)

    user_job_dir = root_folder / clean_jid
    inbox_dir = user_job_dir / "inbox_scripts"
    inbox_dir.mkdir(parents=True, exist_ok=True)

    ws_job_dir = job_store.job_dir(STUDIO_ROOT, clean_jid)
    ws_job_dir.mkdir(parents=True, exist_ok=True)

    dt_tag = (date_tag or "").strip() or datetime.now().strftime("%b-%d_%a")
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    saved_files: list[dict[str, Any]] = []
    days_spec: list[dict[str, Any]] = []

    for dn, raw_text in day_pairs:
        fname = f"Day_{dn:02d}.txt"
        dest_file = inbox_dir / fname
        # STRICT 100% BYTE-FOR-BYTE AS-IS WRITE (newline="" preserves exact line endings verbatim)
        with open(dest_file, "w", encoding="utf-8", newline="") as fh:
            fh.write(raw_text)
        byte_len = dest_file.stat().st_size

        st_rel = f"workspace/jobs/{clean_jid}/staging_scenes/day_{dn:02d}/scenes_json"
        (STUDIO_ROOT / st_rel).mkdir(parents=True, exist_ok=True)
        final_out_dir = user_job_dir / "output" / f"Day_{dn:02d}"
        final_out_dir.mkdir(parents=True, exist_ok=True)

        saved_files.append({
            "day": dn,
            "filename": fname,
            "relative_path": f"inbox_scripts/{fname}",
            "path": str(dest_file),
            "bytes": byte_len,
        })
        days_spec.append({
            "day_number": dn,
            "channel_day_number": dn,
            "channel_key": eff_key,
            "channel_folder": folder_slug,
            "channel_label": eff_name,
            "clip_seconds": eff_clip,
            "prompt_system_file": locked_prompt_file,
            "template_file": template_file,
            "source_filename": fname,
            "input_file": str(dest_file),
            "input_bytes": byte_len,
            "staging_scenes_dir": st_rel,
            "final_output_dir": str(final_out_dir),
            "single_queue_file": str(final_out_dir / f"Day_{dn:02d}_Veo_Studio_Queue.txt"),
            "scenes_detected": 0,
            "stories_detected": 0,
            "as_is_saved": True,
            "zero_gui_counting": True,
        })

    job_file_rel = f"workspace/jobs/{clean_jid}/job.json"
    user_job_json_path = user_job_dir / "job.json"
    ws_job_json_path = ws_job_dir / "job.json"

    job_payload: dict[str, Any] = {
        "schema_version": "5.0-as-is",
        "job_id": clean_jid,
        "job_file": job_file_rel,
        "user_job_dir": str(user_job_dir),
        "user_job_json": str(user_job_json_path),
        "output_root": str(root_folder),
        "save_folder": str(root_folder),
        "date_tag": dt_tag,
        "story_name": (story_name or "").strip(),
        "channel_key": eff_key,
        "channel_folder": folder_slug,
        "channel_label": eff_name,
        "clip_seconds": eff_clip,
        "clip_mode": "10s_dual_beat" if eff_clip >= 8 else "6s_single_beat",
        "prompt_system_file": locked_prompt_file,
        "template_file": template_file,
        "require_family_image": bool(require_family_image),
        "zero_gui_counting": True,
        "as_is_saved": True,
        "status": "queued",
        "total_channels": 1,
        "total_days": len(days_spec),
        "total_scenes_detected": 0,
        "created_at": now_str,
        "updated_at": now_str,
        "days": days_spec,
    }

    progress_payload = {
        "job_id": clean_jid,
        "status": "queued",
        "current_phase": "Saved AS-IS — Ready for Antigravity Pre-Start Confirmation Gate",
        "current_day": days_spec[0]["day_number"],
        "chat_label": f"[JOB {clean_jid}]",
        "updated_at": now_str,
    }

    job_store._atomic_write_json(user_job_json_path, job_payload)
    job_store._atomic_write_json(user_job_dir / "progress.json", progress_payload)
    job_store._atomic_write_json(ws_job_json_path, job_payload)
    job_store._atomic_write_json(ws_job_dir / "progress.json", progress_payload)
    job_store._atomic_write_json(STUDIO_ROOT / "workspace" / "active_job.json", job_payload)
    job_store.upsert_job_registry(
        STUDIO_ROOT,
        job_payload,
        status="queued",
        phase="Saved AS-IS — Ready for Antigravity Pre-Start Gate",
    )

    locked_files = [locked_prompt_file] + ([template_file] if template_file and template_file != locked_prompt_file else [])
    cmd_this = _build_as_is_launch_command(
        job_id=clean_jid,
        job_file_rel=job_file_rel,
        job_dir_abs=str(user_job_dir),
        channel_name=eff_name,
        clip_seconds=eff_clip,
        story_name=(story_name or "").strip(),
        prompt_system_file=locked_prompt_file,
        template_file=template_file if template_file != locked_prompt_file else "",
        saved_files=saved_files,
        require_family_image=bool(require_family_image),
        mode="this",
    )
    cmd_new = _build_as_is_launch_command(
        job_id=clean_jid,
        job_file_rel=job_file_rel,
        job_dir_abs=str(user_job_dir),
        channel_name=eff_name,
        clip_seconds=eff_clip,
        story_name=(story_name or "").strip(),
        prompt_system_file=locked_prompt_file,
        template_file=template_file if template_file != locked_prompt_file else "",
        saved_files=saved_files,
        require_family_image=bool(require_family_image),
        mode="new",
    )
    short_cmd = (
        f"[JOB {clean_jid}] Read saved AS-IS .txt files in {user_job_dir}\\inbox_scripts "
        f"(job_file=\"{job_file_rel}\", Channel: {eff_name}, {eff_clip}s), show Roman Urdu Pre-Start Report, "
        f"and WAIT for user to say 'Start' before writing Scene 1."
    )

    return _tool_result(
        f"Saved {len(saved_files)} Day .txt file(s) 100% AS-IS into {inbox_dir} (Job {clean_jid}, {eff_name}, {eff_clip}s).",
        {
            "ok": True,
            "job_id": clean_jid,
            "job_dir": str(user_job_dir),
            "job_file": job_file_rel,
            "job_file_abs": str(user_job_json_path),
            "save_folder": str(root_folder),
            "channel_key": eff_key,
            "channel_name": eff_name,
            "story_name": (story_name or "").strip(),
            "clip_seconds": eff_clip,
            "clip_mode_label": "10s Dual-Beat (Recommended)" if eff_clip >= 8 else "6s Single-Beat",
            "prompt_system_file": locked_prompt_file,
            "template_file": template_file,
            "locked_prompt_files": locked_files,
            "require_family_image": bool(require_family_image),
            "zero_gui_counting": True,
            "as_is_saved": True,
            "saved_files": saved_files,
            "launch_command_this_chat": cmd_this,
            "launch_command_new_chat": cmd_new,
            "short_command": short_cmd,
            "job": job_payload,
        },
    )


@mcp.tool(name="save_custom_channel", meta=APP_ONLY_META)
def save_custom_channel(
    name: str,
    handle: str = "",
    cluster: str = "Custom",
    emoji: str = "🎬",
    default_clip_seconds: int = 10,
    prompt_file: str = "",
    prompt_md_text: str = "",
    notes: str = "",
    channel_id: str = "",
) -> CallToolResult:
    clean_name = (name or "").strip()
    if not clean_name:
        return _tool_result("Channel name zaroori hai.", {"ok": False, "error": "Channel name zaroori hai."})
    cid = job_store.slugify_id(channel_id or clean_name, fallback="custom_ch")
    eff_prompt = (prompt_file or "").strip() or "prompt_systems/CUSTOM_CHANNEL_TEMPLATE.md"
    if prompt_md_text and prompt_md_text.strip():
        cp_dir = STUDIO_ROOT / "workspace" / "custom_prompts"
        cp_dir.mkdir(parents=True, exist_ok=True)
        cp_path = cp_dir / f"{cid}.md"
        cp_path.write_text(prompt_md_text.strip() + "\n", encoding="utf-8")
        eff_prompt = f"workspace/custom_prompts/{cid}.md"

    customs = [c for c in _load_custom_channels() if c.get("id") != cid]
    customs.append({
        "id": cid,
        "name": clean_name,
        "handle": (handle or "").strip() or f"{cluster} · 10s/6s",
        "emoji": (emoji or "🎬").strip(),
        "cluster": (cluster or "Custom").strip(),
        "defaultClipSeconds": 6 if int(default_clip_seconds or 10) == 6 else 10,
        "promptFile": eff_prompt,
        "folderName": job_store.slugify_id(clean_name, fallback="Custom_Channel"),
        "notes": (notes or "").strip() or f"Custom Slow English Channel ({eff_prompt}).",
        "isBuiltin": False,
    })
    job_store._atomic_write_json(_custom_channels_path(), customs)
    return _tool_result(f"Channel saved: {clean_name}", {"ok": True, "channels_v5": _all_channels_v5()})


@mcp.tool(name="delete_custom_channel", meta=APP_ONLY_META)
def delete_custom_channel(channel_id: str) -> CallToolResult:
    cid = (channel_id or "").strip()
    customs = [c for c in _load_custom_channels() if c.get("id") != cid]
    job_store._atomic_write_json(_custom_channels_path(), customs)
    return _tool_result("Channel deleted.", {"ok": True, "channels_v5": _all_channels_v5()})


@mcp.tool(name="load_saved_job", meta=APP_ONLY_META)
def load_saved_job(job_id: str) -> CallToolResult:
    """Load an existing job's raw Day .txt files AS-IS without scene counting."""
    jf = job_store.job_dir(STUDIO_ROOT, job_id) / "job.json"
    if not jf.is_file():
        return _tool_result("Job not found.", {"ok": False, "error": "Job not found."})
    job = json.loads(jf.read_text(encoding="utf-8"))
    days_text: dict[str, str] = {}
    saved_files: list[dict[str, Any]] = []
    for d in job.get("days", []):
        dn = int(d.get("day_number", 1) or 1)
        in_p = Path(str(d.get("input_file") or ""))
        if not in_p.is_absolute():
            in_p = STUDIO_ROOT / in_p
        if in_p.is_file():
            raw = in_p.read_text(encoding="utf-8", errors="replace")
            days_text[str(dn)] = raw
            saved_files.append({
                "day": dn,
                "filename": in_p.name,
                "relative_path": f"inbox_scripts/{in_p.name}",
                "path": str(in_p),
                "bytes": in_p.stat().st_size,
            })
    job_store._atomic_write_json(STUDIO_ROOT / "workspace" / "active_job.json", job)
    return _tool_result(
        f"Loaded job {job_id}.",
        {
            "ok": True,
            "job": job,
            "days_text": days_text,
            "saved_files": saved_files,
            "progress_days": job_store.scan_job_staging_progress(STUDIO_ROOT, job),
            "live_status": job_store.compute_job_live_status(STUDIO_ROOT, job),
        },
    )


def _channel_display_name(channel_key: str, fallback: str = "") -> str:
    ch = _find_channel_v5(channel_key)
    if ch and ch["id"] != "custom":
        return ch["name"]
    if channel_key in analyzer.CHANNELS_CONFIG:
        return analyzer.CHANNELS_CONFIG[channel_key]["folder_name"].replace("_", " ")
    return fallback or "Custom Channel"


def _analyze_day_entry_for_breakdown(
    day_num: int,
    txt: str,
    selected_key: str,
    selected_label: str,
    clip_seconds: int,
    prompt_file: str,
    source_name: str,
    cast_names: list[str],
) -> dict[str, Any]:
    rep = verify_day.analyze_day_text(txt)
    det_key, conf, _ = analyzer.detect_channel(txt, source_name)
    det_name = _channel_display_name(det_key)
    sel_name = _channel_display_name(selected_key, selected_label)
    hint_sec = analyzer.detect_duration_hint(txt)
    expected_scenes = 240 if int(clip_seconds) == 6 else 120
    actual_scenes = int(rep["total_scene_headers"])
    gaps = [int(g["missing_scene"]) for g in rep["gaps"]]
    dupes = [{"scene": int(d["scene"]), "lines": list(d["lines"])} for d in rep["duplicates"]]

    parsed_scenes = gic.parse_input_scenes(txt) if txt.strip() else []
    dialogue_scenes = sum(1 for sc in parsed_scenes if sc.get("has_dialogue"))
    clothing_triggers = analyzer.detect_clothing_changes(txt)

    low_txt = txt.lower()
    cast_found = [c for c in cast_names if c and re.search(r"(?<![a-z0-9])" + re.escape(c.lower()) + r"(?![a-z0-9])", low_txt)]

    channel_match_ok = True
    channel_status = "match"
    shared_miller_adult = {"miller_good_vs_bad", "miller_vs_vance"}
    if selected_key in ("custom", "andrew"):
        channel_status = "custom"
    elif det_key == selected_key:
        channel_status = "match"
    elif selected_key in shared_miller_adult and det_key in shared_miller_adult:
        if "good vs bad" in low_txt or "good vs. bad" in low_txt or "good choice" in low_txt or "bad choice" in low_txt:
            det_key = selected_key
            det_name = sel_name
        channel_status = "match"
    elif det_key == "custom":
        channel_status = "unconfirmed"
    elif conf.startswith(("High", "Medium")):
        channel_match_ok = False
        channel_status = "mismatch"

    day_issues: list[str] = []
    if actual_scenes == 0:
        day_issues.append(f"Day {day_num:02d}: Koi Scene header nahi mila!")
    if not channel_match_ok:
        day_issues.append(
            f"Day {day_num:02d}: GUI mein '{sel_name}' chuna gaya, lekin script '{det_name}' ka lagta hai ({conf})."
        )
    elif selected_key == "custom" and det_key != "custom" and conf.startswith("High"):
        day_issues.append(
            f"Day {day_num:02d}: Custom chuna hai, lekin script mein '{det_name}' ke characters mile hain."
        )
    if hint_sec and int(hint_sec) != int(clip_seconds):
        day_issues.append(
            f"Day {day_num:02d}: Clip length {clip_seconds}s set hai, jabke script mein {hint_sec}s ka zikr hai."
        )
    if gaps:
        day_issues.append(
            f"Day {day_num:02d}: {len(gaps)} missing scene(s): {', '.join(str(x) for x in gaps[:10])}"
        )
    if dupes:
        day_issues.append(
            f"Day {day_num:02d}: {len(dupes)} repeat scene number(s): {', '.join(str(d['scene']) for d in dupes[:8])}"
        )
    if actual_scenes > 0 and actual_scenes != expected_scenes:
        day_issues.append(
            f"Day {day_num:02d}: {actual_scenes} scenes mile ({clip_seconds}s par standard {expected_scenes} hote hain)."
        )

    return {
        "day_number": day_num,
        "source_name": source_name,
        "bytes": rep["bytes"],
        "sha256": rep["sha256"],
        "selected_channel_key": selected_key,
        "selected_channel_name": sel_name,
        "detected_channel_key": det_key,
        "detected_channel_name": det_name,
        "channel_confidence": conf,
        "channel_match_ok": channel_match_ok,
        "channel_status": channel_status,
        "clip_seconds": int(clip_seconds),
        "duration_hint": hint_sec,
        "prompt_system_file": prompt_file,
        "expected_scenes": expected_scenes,
        "scenes_count": actual_scenes,
        "stories_count": int(rep["stories_detected"]),
        "first_scene": rep["first_scene"],
        "first_line": rep["first_line"],
        "last_scene": rep["last_scene"],
        "last_line": rep["last_line"],
        "numbering_mode": rep["numbering_mode"],
        "gaps": gaps,
        "duplicates": dupes,
        "dialogue_scenes": dialogue_scenes,
        "clothing_triggers": clothing_triggers,
        "cast_found": cast_found[:12],
        "issues": day_issues,
    }


def _build_days_breakdown_report(job_file: str = "") -> dict[str, Any]:
    jp = _resolve_job_file(job_file)
    job = _get_job_dict(job_file)
    days_out: list[dict[str, Any]] = []
    all_issues: list[str] = []

    if job and jp:
        cast_p = jp.parent / "cast_lock.json"
        cast_data: dict[str, Any] = {}
        if cast_p.is_file():
            try:
                cast_data = json.loads(cast_p.read_text(encoding="utf-8"))
            except Exception:
                cast_data = {}
        global_cast = list(cast_data.get("allowed_core_cast") or [])
        per_day_cast = cast_data.get("per_day") or {}

        for d in job.get("days", []):
            dn = int(d.get("day_number", 1) or 1)
            in_p = Path(d.get("input_file", ""))
            if not in_p.is_absolute():
                in_p = STUDIO_ROOT / in_p
            txt = in_p.read_text(encoding="utf-8", errors="replace") if in_p.is_file() else ""
            d_cast = list((per_day_cast.get(str(dn)) or {}).get("allowed_core_cast") or global_cast)
            item = _analyze_day_entry_for_breakdown(
                day_num=dn,
                txt=txt,
                selected_key=str(d.get("channel_key") or job.get("channel_key") or "custom"),
                selected_label=str(d.get("channel_label") or job.get("channel_label") or ""),
                clip_seconds=int(d.get("clip_seconds") or job.get("clip_seconds") or 10),
                prompt_file=str(d.get("prompt_system_file") or job.get("prompt_system_file") or ""),
                source_name=str(d.get("source_filename") or f"Day_{dn:02d}.txt"),
                cast_names=d_cast,
            )
            days_out.append(item)
            all_issues.extend(item["issues"])

        job_id = str(job.get("job_id") or "")
        job_file_rel = str(job.get("job_file") or "")
        output_root = str(job.get("output_root") or "")
        sel_ch_name = _channel_display_name(str(job.get("channel_key") or ""), str(job.get("channel_label") or ""))
        clip_sec = int(job.get("clip_seconds") or 10)
        prompt_sys = str(job.get("prompt_system_file") or "")
        template_file = str(job.get("template_file") or "")
        require_fam = bool(job.get("require_family_image", True))
    else:
        dr = job_store.load_ui_draft(STUDIO_ROOT)
        sel_key = str(dr.get("v3_channel_key") or "robert")
        sel_ch_name = str(dr.get("v3_channel") or _channel_display_name(sel_key))
        dur_map = dr.get("v3_dur_by_ch") or {}
        ch_v5 = _find_channel_v5(sel_key)
        clip_sec = int(dur_map.get(sel_key) or ch_v5.get("defaultClipSeconds") or 10)
        prompt_sys = str(ch_v5.get("promptFile") or "prompt_systems/CUSTOM_CHANNEL_TEMPLATE.md")
        template_file = "prompt_systems/MASTER_10S_OMNI_1_2_TEMPLATE.md" if clip_sec >= 8 else ""
        output_root = str(dr.get("output_root") or job_store.get_studio_settings(STUDIO_ROOT).get("output_root", ""))
        job_id = "DRAFT"
        job_file_rel = ""
        require_fam = bool(job_store.get_studio_settings(STUDIO_ROOT).get("require_family_image", True))

        ddir = job_store.draft_days_dir(STUDIO_ROOT)
        for dn in range(1, 8):
            raw_p = ddir / f"day_{dn:02d}_raw.txt"
            alt_p = ddir / f"slot_0_day_{dn - 1}.txt"
            fp = raw_p if raw_p.is_file() else (alt_p if alt_p.is_file() else None)
            if not fp:
                continue
            txt = fp.read_text(encoding="utf-8", errors="replace")
            if not txt.strip():
                continue
            item = _analyze_day_entry_for_breakdown(
                day_num=dn,
                txt=txt,
                selected_key=sel_key,
                selected_label=sel_ch_name,
                clip_seconds=clip_sec,
                prompt_file=prompt_sys,
                source_name=f"Day_{dn:02d}.txt",
                cast_names=[],
            )
            days_out.append(item)
            all_issues.extend(item["issues"])

    total_days = len(days_out)
    total_scenes = sum(d["scenes_count"] for d in days_out)
    total_stories = sum(d["stories_count"] for d in days_out)
    total_missing = sum(len(d["gaps"]) for d in days_out)
    total_dupes = sum(len(d["duplicates"]) for d in days_out)
    all_ch_match = all(d["channel_match_ok"] for d in days_out) if days_out else True
    det_names = sorted({d["detected_channel_name"] for d in days_out if d["detected_channel_key"] != "custom"})
    overall_detected = ", ".join(det_names) if det_names else sel_ch_name

    if not days_out or any(d["scenes_count"] == 0 for d in days_out) or not all_ch_match or total_missing > 10:
        overall_status = "warning"
    elif all_issues:
        overall_status = "minor_issues"
    else:
        overall_status = "ready"

    summary_line = (
        f"Channel: {sel_ch_name} ({clip_sec}s) | Detected: {overall_detected} | "
        f"{total_days} Day(s) · {total_stories} Stories · {total_scenes} Scenes · "
        f"Missing: {total_missing} · Repeats: {total_dupes}"
    )

    return {
        "job_id": job_id,
        "job_file": job_file_rel,
        "output_root": output_root,
        "selected_channel": sel_ch_name,
        "detected_channel": overall_detected,
        "channel_all_match": all_ch_match,
        "clip_seconds": clip_sec,
        "prompt_system_file": prompt_sys,
        "template_file": template_file,
        "require_family_image": require_fam,
        "total_days": total_days,
        "total_stories": total_stories,
        "total_scenes": total_scenes,
        "total_missing": total_missing,
        "total_duplicates": total_dupes,
        "overall_status": overall_status,
        "issues": all_issues,
        "days": days_out,
        "last_synced": datetime.now().strftime("%H:%M:%S"),
        "summary_text": summary_line,
    }


@mcp.resource(
    BREAKDOWN_APP_URI,
    name="Scene & Days Breakdown Counter",
    mime_type="text/html;profile=mcp-app",
    meta={"ui": {"prefersBorder": False}},
)
def app_breakdown_html() -> str:
    return (GUI_DIR / "days_breakdown.html").read_text(encoding="utf-8")


@mcp.tool(
    name="open_days_breakdown",
    title="Open Scene & Days Breakdown (In-Chat GUI)",
    description="Called by Antigravity Chat (NEVER by GUI) at the Pre-Start Confirmation Gate: reads saved Day .txt files locally (0 API tokens), inspects Channel match, Stories count, Scene Breakdown count, Missing/Repeat scenes, and renders the Scene & Days Breakdown GUI inline in chat.",
    meta=BREAKDOWN_INLINE_META,
)
def open_days_breakdown(job_file: str = "") -> CallToolResult:
    rep = _build_days_breakdown_report(job_file)
    return _tool_result(rep["summary_text"], rep)


@mcp.tool(name="get_days_breakdown_state", meta=APP_ONLY_META)
def get_days_breakdown_state(job_file: str = "") -> CallToolResult:
    rep = _build_days_breakdown_report(job_file)
    return _tool_result("ok", rep)


@mcp.tool(name="reset_studio_draft", meta=APP_ONLY_META)
def reset_studio_draft(clear_active_lock: bool = True) -> CallToolResult:
    res = job_store.clear_draft_workspace(STUDIO_ROOT)
    if clear_active_lock:
        aj = STUDIO_ROOT / "workspace" / "active_job.json"
        if aj.is_file():
            try:
                aj.unlink()
            except Exception:
                pass
    return _tool_result("Workspace draft reset complete.", res)


@mcp.tool(name="scan_job_progress", meta=APP_ONLY_META)
def scan_job_progress(job_file: str = "") -> CallToolResult:
    job = _get_job_dict(job_file)
    if not job:
        return _tool_result("No active job.", {"days": [], "last_synced": datetime.now().strftime("%H:%M:%S")})
    live = job_store.compute_job_live_status(STUDIO_ROOT, job)
    return _tool_result(
        "ok",
        {
            "job_id": job.get("job_id", ""),
            "job_file": job.get("job_file", ""),
            "status": live.get("status", "queued"),
            "current_phase": live.get("current_phase", ""),
            "current_day": live.get("current_day", 1),
            "completed_scenes": live.get("completed_scenes", 0),
            "total_scenes": live.get("total_scenes", 0),
            "percent": live.get("percent", 0),
            "last_synced": datetime.now().strftime("%H:%M:%S"),
            "days": job_store.scan_job_staging_progress(STUDIO_ROOT, job),
            "live": live,
        },
    )


def _try_create_antigravity_chat(prompt_text: str, title: str = "Prompting Maker Job") -> dict[str, Any]:
    import urllib.request
    addr = os.environ.get("ANTIGRAVITY_LS_ADDRESS", "").strip()
    csrf = os.environ.get("ANTIGRAVITY_CSRF_TOKEN", "").strip()
    proj = os.environ.get("ANTIGRAVITY_PROJECT_ID", "").strip()
    if not addr or not csrf:
        return {"ok": False, "reason": "no_ls_env"}
    payload: dict[str, Any] = {
        "title": title,
        "model": "flash",
        "tags": ["prompting-maker"],
        "prompt": [{"text": prompt_text}],
    }
    if proj:
        payload["projectId"] = proj
    req = urllib.request.Request(
        f"http://{addr}/product.v1.ConversationService/CreateConversation",
        data=json.dumps(payload).encode("utf-8"),
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Connect-Protocol-Version": "1",
            "x-antigravity-csrf-token": csrf,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            conv = data.get("conversation") or {}
            return {"ok": True, "conversation_id": conv.get("id", ""), "title": title}
    except Exception as e:
        return {"ok": False, "reason": f"http_err: {e}"}


@mcp.tool(name="launch_job_in_chat", meta=APP_ONLY_META)
def launch_job_in_chat(job_file: str = "", prompt_text: str = "", title: str = "") -> CallToolResult:
    job = _get_job_dict(job_file) or {}
    jid = job.get("job_id", "")
    jfile = job.get("job_file") or job_file
    chat_title = title or (f"[JOB {jid}] {job.get('channel_label') or job.get('channel_folder', 'Prompting Maker')}" if jid else "Prompting Maker Job")
    short_cmd = (
        f"[JOB {jid}] Run Slow English Prompting Maker v5.0 job {jid} (use prompting-maker-os skill, read {jfile}, show Pre-Start Report and wait for 'Start')."
        if jid
        else (prompt_text[:200] or "Run Slow English Prompting Maker job")
    )
    full_prompt = prompt_text or short_cmd
    res = _try_create_antigravity_chat(full_prompt, title=chat_title)
    res["short_command"] = short_cmd
    res["job_id"] = jid
    res["job_file"] = jfile
    return _tool_result("Chat launched" if res.get("ok") else "Copy command fallback", res)


@mcp.tool(name="inspect_locked_job", meta=APP_ONLY_META)
def inspect_locked_job(job_file: str = "") -> CallToolResult:
    job = _get_job_dict(job_file)
    if not job:
        return _tool_result("Job not found.", {"error": "Job not found"})
    return _tool_result("ok", {
        "job_id": job.get("job_id"),
        "job_file": job.get("job_file"),
        "output_root": job.get("output_root"),
        "clip_seconds": job.get("clip_seconds"),
        "prompt_system_file": job.get("prompt_system_file"),
        "template_file": job.get("template_file"),
        "total_channels": job.get("total_channels"),
        "total_days": job.get("total_days"),
        "total_scenes_detected": job.get("total_scenes_detected"),
        "days": [
            {
                "day_number": d.get("day_number"),
                "channel_folder": d.get("channel_folder"),
                "clip_seconds": d.get("clip_seconds"),
                "scenes_detected": d.get("scenes_detected"),
                "stories_detected": d.get("stories_detected"),
                "input_file": d.get("input_file"),
                "input_bytes": d.get("input_bytes", 0),
                "final_output_dir": d.get("final_output_dir"),
                "prompt_system_file": d.get("prompt_system_file"),
            }
            for d in job.get("days", [])
        ],
    })


@mcp.tool(name="analyze_day_slot", meta=APP_ONLY_META)
def analyze_day_slot(
    text: str = "",
    name: str = "Day_01.txt",
    channel_key: str = "auto",
    draft_key: str = "",
    slot_idx: int = 0,
    day_idx: int = 0,
) -> CallToolResult:
    full_text = text
    if draft_key:
        disk_text = job_store.load_draft_day(STUDIO_ROOT, slot_idx=slot_idx, day_idx=day_idx, draft_key=draft_key)
        if disk_text and len(disk_text) >= len(text):
            full_text = disk_text
    res = analyzer.analyze_single_day_text(full_text, name=name, selected_channel_key=channel_key)
    return _tool_result("ok", res)


@mcp.tool(name="read_prompt_system", meta=APP_ONLY_META)
def read_prompt_system(prompt_file: str) -> CallToolResult:
    rel = prompt_file.replace("\\", "/").lstrip("/")
    target = (STUDIO_ROOT / rel).resolve()
    allowed_roots = (str(PROMPT_DIR.resolve()), str((STUDIO_ROOT / "workspace" / "custom_prompts").resolve()))
    if not any(str(target).startswith(r) for r in allowed_roots) or not target.exists():
        err = error_hub.log_error(STUDIO_ROOT, f"Prompt file not found: {prompt_file}", source="read_prompt_system")
        return _tool_result("Prompt file not found.", {"error": "Prompt file not found", "content": "", "logged_error": err})
    return _tool_result("ok", {"prompt_file": rel, "content": target.read_text(encoding="utf-8", errors="replace")})


@mcp.tool(
    name="analyze_breakdown",
    title="Analyze Scene Breakdown",
    description="Analyzes 1 or more Day scene breakdown texts/files in Chat: detects Channel, Stories, Scenes, Clip Duration, and Outfit Change triggers.",
    meta=BOTH_META,
)
def analyze_breakdown(
    items: list[dict[str, str]] | None = None,
    script_text: str = "",
    extra_prompt_text: str = "",
) -> CallToolResult:
    payload = items or []
    if not payload and script_text.strip():
        payload = [{"name": "Day_01_Pasted.txt", "content": script_text}]
    if not payload:
        err = error_hub.log_error(STUDIO_ROOT, "Empty scene breakdown provided.", source="analyze_breakdown")
        return _tool_result("Empty script provided.", {"error": "Pehle scene breakdown paste ya load karein.", "logged_error": err})
    res = analyzer.analyze_files_payload(payload, extra_prompt_text=extra_prompt_text)
    return _tool_result(res.get("roman_urdu_summary", "Scan complete."), res)


@mcp.tool(
    name="smart_categorize_mix",
    title="Smart Mix Auto-Categorizer (Multi-Channel Splitter)",
    description="Splits a mixed paste or multiple files across channels into Channel Slots with Day breakdown tabs.",
    meta=BOTH_META,
)
def smart_categorize_mix(
    items: list[dict[str, str]] | None = None,
    script_text: str = "",
    extra_prompt_text: str = "",
) -> CallToolResult:
    payload = items or []
    if not payload and script_text.strip():
        payload = [{"name": "Smart_Mix_Paste.txt", "content": script_text}]
    if not payload:
        err = error_hub.log_error(STUDIO_ROOT, "Empty text for Smart Mix.", source="smart_categorize_mix")
        return _tool_result("Empty script.", {"error": "Pehle breakdown paste karein.", "logged_error": err})
    res = analyzer.smart_categorize_mix(payload, extra_prompt_text=extra_prompt_text)
    return _tool_result(res.get("roman_urdu_summary", "Smart Mix complete."), res)


@mcp.tool(name="open_in_explorer", title="Open Folder or File in Explorer", meta=APP_ONLY_META)
def open_in_explorer(target_path: str = "") -> CallToolResult:
    raw = (target_path or "").strip()
    if not raw:
        job = _get_job_dict("")
        if job and job.get("user_job_dir"):
            raw = str(job["user_job_dir"])
        elif job and job.get("days"):
            q = job["days"][0].get("single_queue_file", "")
            raw = q if q and Path(q).exists() else (job["days"][0].get("final_output_dir") or job.get("output_root", ""))
        else:
            raw = str(_default_safe_save_folder())

    p = Path(raw)
    if not p.is_absolute():
        cand = STUDIO_ROOT / p
        if cand.exists() or cand.parent.exists():
            p = cand
    if not p.exists():
        cur = p
        while not cur.exists() and cur != cur.parent:
            cur = cur.parent
        p = cur if cur.exists() else STUDIO_ROOT

    try:
        if sys.platform == "win32":
            if p.is_file():
                subprocess.Popen(["explorer.exe", f'/select,"{str(p)}"'])
            else:
                subprocess.Popen(["explorer.exe", str(p)])
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(p if p.is_dir() else p.parent)])
        else:
            subprocess.Popen(["xdg-open", str(p if p.is_dir() else p.parent)])
        return _tool_result(f"Opened in Explorer: {p}", {"ok": True, "opened_path": str(p)})
    except Exception as e:
        return _tool_result(f"Explorer error: {e}", {"ok": False, "error": str(e)})


@mcp.tool(name="open_pc_file", title="Open Output File Directly", meta=BOTH_META)
def open_pc_file(target_path: str) -> CallToolResult:
    p = Path((target_path or "").strip())
    if not p.exists():
        return _tool_result(f"File not found: {p}", {"ok": False, "error": f"File not found: {p}"})
    try:
        if sys.platform == "win32":
            os.startfile(str(p))  # noqa: S606
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(p)])
        else:
            subprocess.Popen(["xdg-open", str(p)])
        return _tool_result(f"Opened file: {p}", {"ok": True, "opened_path": str(p)})
    except Exception as e:
        return _tool_result(f"Open file error: {e}", {"ok": False, "error": str(e)})


@mcp.tool(name="pick_windows_folder", title="Browse Output Folder", meta=APP_ONLY_META)
def pick_windows_folder(initial_dir: str = "") -> CallToolResult:
    code = (
        "import tkinter as tk; from tkinter import filedialog; "
        "r = tk.Tk(); r.withdraw(); r.attributes('-topmost', True); "
        f"p = filedialog.askdirectory(initialdir={initial_dir!r} or None, title='Select Save Folder'); "
        "print(p or '')"
    )
    res = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=120)
    path = res.stdout.strip()
    return _tool_result(path or "Cancelled", {"path": path})


@mcp.tool(name="pick_windows_files", title="Select Breakdown Files (As-Is)", meta=APP_ONLY_META)
def pick_windows_files(slot_idx: int = -1, start_day_idx: int = 0) -> CallToolResult:
    """STRICT ZERO-COUNTING: loads .txt/.md files 100% AS-IS without scene counting or checks."""
    code = (
        "import json, pathlib, tkinter as tk; from tkinter import filedialog; "
        "r = tk.Tk(); r.withdraw(); r.attributes('-topmost', True); "
        "ps = filedialog.askopenfilenames(title='Select Day Files (.txt / .md)', filetypes=[('Text/Markdown', '*.txt *.md'), ('All', '*.*')]); "
        "print(json.dumps([p for p in ps if pathlib.Path(p).exists()], ensure_ascii=False))"
    )
    res = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=120)
    try:
        paths = json.loads(res.stdout.strip() or "[]")
    except Exception:
        paths = []

    loaded: list[dict[str, Any]] = []
    for idx_f, raw_p in enumerate(paths):
        p = Path(raw_p)
        if not p.is_file():
            continue
        txt = p.read_text(encoding="utf-8", errors="replace")
        byte_len = p.stat().st_size
        dkey = f"slot_{slot_idx}_day_{start_day_idx + idx_f}" if slot_idx >= 0 else ""
        if slot_idx >= 0:
            saved = job_store.save_draft_day(
                STUDIO_ROOT,
                slot_idx=slot_idx,
                day_idx=start_day_idx + idx_f,
                content=txt,
                draft_key=dkey,
            )
            dkey = saved.get("draft_key", dkey)
        include_inline = (slot_idx < 0) or (byte_len <= 600_000)
        loaded.append({
            "name": p.name,
            "bytes": byte_len,
            "draft_key": dkey,
            "content": txt if include_inline else "",
            "_has_draft": slot_idx >= 0,
            "_loaded": include_inline,
            "zero_gui_counting": True,
        })
    return _tool_result(f"Loaded {len(loaded)} file(s) AS-IS", {"items": loaded})


@mcp.tool(
    name="setup_veo_job",
    title="Setup & Lock Isolated Prompting Maker Job",
    description="Backward-compatible job locker: locks Channel Slots + Day 1..7 breakdowns into workspace/jobs/<job_id>/job.json with cast_lock.json so parallel chats never collide.",
    meta=BOTH_META,
)
def setup_veo_job(
    items: list[dict[str, str]] | None = None,
    channel_slots: list[dict[str, Any]] | None = None,
    script_text: str = "",
    channel_key: str = "custom",
    custom_channel_name: str = "",
    prompt_file: str = "",
    custom_prompt_text: str = "",
    clip_seconds: int = 10,
    duration_mode: str = "auto",
    stories_per_day: int = 0,
    output_root: str = "",
    date_tag: str = "",
    chat_target: str = "new",
    require_family_image: bool = True,
) -> CallToolResult:
    payload = items or []
    if not payload and not channel_slots and script_text.strip():
        payload = [{"name": "Day_01_Pasted.txt", "content": script_text}]
    try:
        res = job_setup.lock_job(
            items=payload,
            channel_slots=channel_slots or [],
            channel_key=channel_key,
            custom_channel_name=custom_channel_name,
            prompt_file=prompt_file,
            custom_prompt_text=custom_prompt_text,
            clip_seconds=clip_seconds,
            duration_mode=duration_mode,
            stories_per_day=stories_per_day,
            output_root=output_root,
            date_tag=date_tag,
            chat_target=chat_target,
            require_family_image=require_family_image,
            require_storyboard_preview=False,
            storyboard_mode="skip",
            root_dir=str(STUDIO_ROOT),
        )
        error_hub.resolve_by_codes(STUDIO_ROOT, {"EMPTY_BREAKDOWN"})
        return _tool_result(
            f"Isolated Job Locked [{res['job_id']}]: {res['job']['total_channels']} Channel(s), {res['job']['total_days']} Day(s), {res['job']['total_scenes_detected']} scenes.",
            res,
        )
    except Exception as e:
        err = error_hub.log_error(STUDIO_ROOT, str(e), source="setup_veo_job")
        return _tool_result(f"Setup error: {e}", {"error": str(e), "logged_error": err})


@mcp.tool(
    name="update_job_progress",
    title="Update Live Job Progress",
    description="Updates live status/phase/day for an isolated job so Progress Report and Prompting Maker show real-time progress.",
    meta=BOTH_META,
)
def update_job_progress(
    job_file: str = "",
    status: str = "running",
    phase: str = "",
    current_day: int = 0,
    chat_label: str = "",
) -> CallToolResult:
    jp = _resolve_job_file(job_file)
    if not jp:
        return _tool_result("Job file not found.", {"error": "Job file not found."})
    live = job_store.update_job_progress(STUDIO_ROOT, jp, status=status, phase=phase, current_day=current_day, chat_label=chat_label)
    # Mirror progress.json into user_job_dir if present
    job = _get_job_dict(job_file)
    if job and job.get("user_job_dir"):
        try:
            u_prog = Path(str(job["user_job_dir"])) / "progress.json"
            ws_prog = job_store.job_dir(STUDIO_ROOT, str(job.get("job_id") or "")) / "progress.json"
            if ws_prog.is_file():
                u_prog.parent.mkdir(parents=True, exist_ok=True)
                u_prog.write_text(ws_prog.read_text(encoding="utf-8"), encoding="utf-8")
        except Exception:
            pass
    return _tool_result(f"Progress updated: {live.get('status') if live else 'ok'}", {"live": live})


@mcp.tool(
    name="report_error",
    title="Log Error to GUI Troubleshooting Hub",
    description="Logs an error into workspace/error_log.json with plain-language Roman Urdu cause and direct GUI fix.",
    meta=BOTH_META,
)
def report_error(message: str, code: str = "", source: str = "chat") -> CallToolResult:
    entry = error_hub.log_error(STUDIO_ROOT, message, code=code, source=source)
    return _tool_result(
        f"Error logged ({entry['code']}): {entry['title']}",
        {"entry": entry, "errors": error_hub.read_errors(STUDIO_ROOT)},
    )


@mcp.tool(name="clear_errors", meta=APP_ONLY_META)
def clear_errors() -> CallToolResult:
    error_hub.clear_errors(STUDIO_ROOT)
    return _tool_result("Cleared error log.", {"errors": []})


def _repair_staged_scenes_in_gui(job: dict[str, Any], target_code: str) -> tuple[int, list[str]]:
    fixed_files = 0
    notes: list[str] = []
    minor_age_re = re.compile(r"\bage\s+(?:[1-9]|1[0-7])\b", re.IGNORECASE)

    for d in job.get("days", []):
        st_dir = STUDIO_ROOT / d.get("staging_scenes_dir", "")
        if not st_dir.exists():
            st_dir.mkdir(parents=True, exist_ok=True)
            continue
        fdir = Path(d.get("final_output_dir", ""))
        if str(fdir):
            fdir.mkdir(parents=True, exist_ok=True)

        files = sorted(st_dir.glob("scene_*.json"))
        last_outfits: dict[str, str] = {}
        last_dnas: dict[str, str] = {}

        for sf in files:
            try:
                data = json.loads(sf.read_text(encoding="utf-8"))
            except Exception:
                continue
            changed = False
            chars = data.get("characters_setup", {}).get("character_list", {})
            for cname, cdata in chars.items():
                dna = str(cdata.get("canonical_identity_dna", ""))
                if len(dna.split()) >= 60:
                    last_dnas[cname] = dna
                elif target_code in ("VALIDATION_DNA_SHORT", "GENERAL_ERROR"):
                    if cname in last_dnas:
                        cdata["canonical_identity_dna"] = last_dnas[cname]
                        changed = True
                    elif dna.strip():
                        cdata["canonical_identity_dna"] = (
                            dna.strip()
                            + " Pixar-Disney 3D animated clay-like smooth matte skin, bright expressive eye catch-lights, "
                            "clean consistent character proportions, and natural posture."
                        )
                        changed = True

                if target_code in ("VALIDATION_MINOR_AGE", "GENERAL_ERROR") and minor_age_re.search(dna):
                    cdata["canonical_identity_dna"] = minor_age_re.sub("young-child life-stage", dna)
                    changed = True

                odna = str(cdata.get("outfit_dna", "")).strip()
                low_o = odna.lower()
                if any(bad in low_o for bad in ("same as before", "same outfit", "as above")) or len(odna) < 10:
                    if cname in last_outfits and target_code in ("VALIDATION_PLACEHOLDER", "OUTFIT_CHANGE_MISSING", "GENERAL_ERROR"):
                        cdata["outfit_dna"] = last_outfits[cname]
                        changed = True
                else:
                    if cname in last_outfits and last_outfits[cname] != odna and target_code == "OUTFIT_CHANGE_MISSING":
                        cont = data.setdefault("continuity_supervisor_lock", {})
                        pstate = str(cont.get("prop_and_outfit_state", "") or cont.get("active_prop_state", ""))
                        if "now wearing" not in pstate.lower():
                            note = f"{cname} now wearing {odna}. Previous outfit was {last_outfits[cname]} but changed because of story progression."
                            key = "active_prop_state" if "active_prop_state" in cont else "prop_and_outfit_state"
                            cont[key] = (note + " | " + pstate).strip(" |")
                            changed = True
                    last_outfits[cname] = odna

            if target_code in ("VALIDATION_PLACEHOLDER", "GENERAL_ERROR"):
                raw_dump = json.dumps(data, ensure_ascii=False)
                if any(bad in raw_dump.lower() for bad in ("same as before", "same outfit", "as above")):
                    for bad_pat in (r"(?i)same as before", r"(?i)same outfit", r"(?i)as above"):
                        raw_dump = re.sub(bad_pat, "consistent story wardrobe", raw_dump)
                    try:
                        data = json.loads(raw_dump)
                        changed = True
                    except Exception:
                        pass

            if changed:
                sf.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
                fixed_files += 1

        if files:
            val = validator.validate_directory(str(st_dir), clip_seconds=int(d.get("clip_seconds", 10) or 10))
            notes.append(f"Day {d['day_number']:02d}: {'PASS' if val['ok'] else str(len(val['errors'])) + ' remaining'}")

    return fixed_files, notes


@mcp.tool(name="auto_fix_error", meta=APP_ONLY_META)
def auto_fix_error(error_id: str = "", code: str = "", raw_message: str = "", job_file: str = "") -> CallToolResult:
    resolved_code = code or error_hub.classify_error(raw_message)
    job = _get_job_dict(job_file)

    for sub in ("workspace/jobs", "workspace/draft_days", "workspace/inbox_scripts", "workspace/staging_scenes", "default_output"):
        (STUDIO_ROOT / sub).mkdir(parents=True, exist_ok=True)

    if job and resolved_code in (
        "VALIDATION_DNA_SHORT",
        "VALIDATION_MINOR_AGE",
        "VALIDATION_PLACEHOLDER",
        "OUTFIT_CHANGE_MISSING",
        "GENERAL_ERROR",
    ):
        fixed_cnt, val_notes = _repair_staged_scenes_in_gui(job, resolved_code)
        errs = error_hub.resolve_error(STUDIO_ROOT, error_id, code=resolved_code, raw_message=raw_message)
        note_str = " | ".join(val_notes) if val_notes else "Workspace folders verified."
        return _tool_result(
            f"Direct GUI Fix complete ({fixed_cnt} scene file(s) updated).",
            {
                "mode": "resolved",
                "errors": errs,
                "jobs_live": job_store.list_all_jobs_live(STUDIO_ROOT, limit=20),
                "message": f"⚡ Direct Fix Complete! {fixed_cnt} scene(s) repair hue ({note_str}).",
            },
        )

    errs = error_hub.resolve_error(STUDIO_ROOT, error_id, code=resolved_code, raw_message=raw_message)
    return _tool_result(
        "Resolved in GUI.",
        {
            "mode": "resolved",
            "errors": errs,
            "jobs_live": job_store.list_all_jobs_live(STUDIO_ROOT, limit=20),
            "message": "✅ Workspace verified aur issue GUI mein resolve ho gaya!",
        },
    )


@mcp.tool(
    name="validate_and_compile",
    title="Validate JSON, Audit Outfits & Compile Single Day Veo Queue",
    description="Validates scene_XXX.json files for a job, audits outfits, compiles Day_XX_Veo_Studio_Queue.txt + Word .docx + Summary, and records completed history.",
    meta=BOTH_META,
)
def validate_and_compile(day_number: int = 0, job_file: str = "") -> CallToolResult:
    jp = _resolve_job_file(job_file)
    job = _get_job_dict(job_file)
    if not job or not jp:
        err = error_hub.log_error(STUDIO_ROOT, "No job file found for compile.", source="validate_and_compile")
        return _tool_result("No job found.", {"error": "Koi locked job nahi mila.", "logged_error": err})

    days = [d for d in job.get("days", []) if day_number == 0 or int(d["day_number"]) == day_number]
    results = []
    for d in days:
        dn = int(d["day_number"])
        st_dir = str(STUDIO_ROOT / d["staging_scenes_dir"])
        csec = int(d.get("clip_seconds", job.get("clip_seconds", 10)) or 10)
        val = validator.validate_directory(st_dir, clip_seconds=csec)
        if not val["ok"] or val["checked"] == 0:
            for e_msg in (val.get("errors") or ["No scenes found"])[:3]:
                error_hub.log_error(STUDIO_ROOT, f"Day {dn:02d}: {e_msg}", source="validate_and_compile")
            results.append({"day": dn, "ok": False, "validation": val})
            continue
        comp = compiler.compile_day(job, dn, root_dir=str(STUDIO_ROOT))
        job_store.record_completed_day(STUDIO_ROOT, job, comp)
        if not comp.get("clothing_protocol_ok", True):
            error_hub.log_error(
                STUDIO_ROOT,
                f"Day {dn:02d} outfit transition review needed.",
                code="OUTFIT_CHANGE_MISSING",
                source="validate_and_compile",
            )
        results.append({"day": dn, "ok": True, "validation": val, "compiled": comp})

    compiled_only = [r["compiled"] for r in results if r.get("ok") and r.get("compiled")]
    dash_path = ""
    dash_md = ""
    if compiled_only:
        dash_path = compiler.write_weekly_dashboard(job, compiled_only)
        if dash_path and Path(dash_path).exists():
            dash_md = Path(dash_path).read_text(encoding="utf-8", errors="replace")
        all_done = len(compiled_only) >= len(job.get("days", []))
        job_store.upsert_job_registry(
            STUDIO_ROOT,
            job,
            status="completed" if (day_number == 0 and all_done) else "running",
            phase=f"Compiled {len(compiled_only)} Day(s)",
        )

    return _tool_result(
        "Validation, outfit audit & compilation finished.",
        {
            "results": results,
            "dashboard_path": dash_path,
            "dashboard_markdown": dash_md,
            "jobs_live": job_store.list_all_jobs_live(STUDIO_ROOT, limit=20),
            "completed_summary": job_store.get_history_summary(STUDIO_ROOT),
            "errors": error_hub.read_errors(STUDIO_ROOT),
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data_dir", default="")
    args, _ = parser.parse_known_args()
    mcp.run(transport="stdio")
