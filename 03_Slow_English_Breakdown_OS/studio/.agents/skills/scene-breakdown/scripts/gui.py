#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
===============================================================================
  ANTIGRAVITY SCENE BREAKDOWN SYSTEM — HARDENED MASTER GUI (v1.0 PRODUCTION)
  Pure Python 3 Standard Library · 127.0.0.1 Auto Free Port · Strict UTF-8
  Modes:
    python gui.py collect                 -> GUI 1 (Collects job.json & exits)
    python gui.py collect --stay-open     -> GUI 1 (Stays open after submit)
    python gui.py review "jobs/<job-id>"  -> GUI 2 (Read-only QA & Revisions)
    Flags: --no-browser (for headless testing)
  STRICT DUMB-GUI LAW:
    - ZERO AI / LLM / external API calls
    - ZERO scene counting, story splitting, or heuristic decisions
    - Pure local JSON collector, viewer, downloader & revision exporter
===============================================================================
"""

import os
import re
import sys
import json
import time
import base64
import shutil
import socket
import string
import platform
import subprocess
import webbrowser
import threading
import mimetypes
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from http.server import HTTPServer, BaseHTTPRequestHandler

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

# -----------------------------------------------------------------------------
# BASE PATHS (4 levels up from .agents/skills/scene-breakdown/scripts/gui.py)
# -----------------------------------------------------------------------------
SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = Path(__file__).resolve().parents[4]
DATA_DIR = BASE_DIR / "gui_data"
CHANNELS_DIR = BASE_DIR / "channels"
JOBS_DIR = BASE_DIR / "jobs"
MEMORY_DIR = BASE_DIR / "memory"
DRAFTS_FILE = DATA_DIR / "autosave_draft.json"
SETTINGS_FILE = DATA_DIR / "settings.json"
CUSTOM_CHANNELS_FILE = DATA_DIR / "custom_channels.json"
LATEST_JOB_FILE = JOBS_DIR / "latest_job.json"

for _d in (DATA_DIR, CHANNELS_DIR, JOBS_DIR, MEMORY_DIR):
    _d.mkdir(parents=True, exist_ok=True)

ALLOWED_DOWNLOAD_FILES = {
    "scenes.jsonl": "final/scenes.jsonl",
    "scenes.md": "final/scenes.md",
    "scenes.csv": "final/scenes.csv",
    "editor_overlay_sheet.txt": "final/editor_overlay_sheet.txt",
    "elevenlabs_dialogue.txt": "final/elevenlabs_dialogue.txt",
    "report.json": "report.json",
    "bible.md": "bible.md",
    "plan.md": "plan.md",
    "beat_map.json": "beat_map.json",
    "world_state.json": "world_state.json",
    "progress.json": "progress.json",
    "job.json": "job.json",
}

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

# -----------------------------------------------------------------------------
# SANITIZATION & JSON STORAGE HELPERS (STRICT UTF-8)
# -----------------------------------------------------------------------------
def safe_slug(text: str, fallback: str = "item") -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "_", (text or "").strip())
    cleaned = re.sub(r"_+", "_", cleaned).strip("_-")
    return cleaned[:64] if cleaned else fallback


def safe_filename(name: str, fallback: str = "file.bin") -> str:
    base = Path(name or fallback).name
    cleaned = re.sub(r"[^a-zA-Z0-9._-]+", "_", base).strip("._")
    return cleaned[:100] if cleaned else fallback


def load_json(path: Path, default):
    try:
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return json.loads(json.dumps(default))


def save_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_channel_systems(channel_id: str) -> list:
    cid = safe_slug(channel_id, "")
    sys_dir = CHANNELS_DIR / cid / "systems"
    if not sys_dir.exists():
        return ["main"]
    names = sorted(p.stem for p in sys_dir.glob("*.md") if p.is_file())
    if "main" in names:
        names.remove("main")
        names.insert(0, "main")
    return names if names else ["main"]


def get_all_channels() -> list:
    channels = []
    seen = set()
    preferred_order = [
        "tony_baby", "anna_daisy", "robert_family", "miller_gvb",
        "miller_baby", "watson_passion", "jack_family", "carter_family", "andrew_family"
    ]
    disk_map = {}
    if CHANNELS_DIR.exists():
        for entry in CHANNELS_DIR.iterdir():
            if not entry.is_dir() or entry.name.startswith("_"):
                continue
            cfg_path = entry / "channel.json"
            if cfg_path.exists():
                cfg = load_json(cfg_path, {})
                if cfg.get("id"):
                    cfg["systems"] = get_channel_systems(cfg["id"])
                    if not cfg.get("default_system"):
                        cfg["default_system"] = cfg["systems"][0]
                    if not cfg.get("cluster_label") and cfg.get("cluster"):
                        cfg["cluster_label"] = cfg["cluster"]
                    disk_map[cfg["id"]] = cfg
    for pid in preferred_order:
        if pid in disk_map:
            channels.append(disk_map[pid])
            seen.add(pid)
    for cid in sorted(disk_map.keys()):
        if cid not in seen:
            channels.append(disk_map[cid])
            seen.add(cid)
    # Fallback for any custom channels registered only in custom_channels.json
    for c in load_json(CUSTOM_CHANNELS_FILE, []):
        cid = c.get("id")
        if cid and cid not in seen:
            c["systems"] = get_channel_systems(cid)
            channels.append(c)
            seen.add(cid)
    return channels


def get_channel_system_prompt(channel_id: str, system_name: str = "main") -> str:
    cid = safe_slug(channel_id, "")
    sname = safe_slug(system_name, "main")
    sys_file = CHANNELS_DIR / cid / "systems" / f"{sname}.md"
    if sys_file.exists():
        return sys_file.read_text(encoding="utf-8")
    return ""


def save_channel_system_prompt(channel_id: str, text: str, system_name: str = "main") -> str:
    cid = safe_slug(channel_id, "")
    sname = safe_slug(system_name, "main")
    sys_dir = CHANNELS_DIR / cid / "systems"
    sys_dir.mkdir(parents=True, exist_ok=True)
    sys_file = sys_dir / f"{sname}.md"
    # Ironclad Backup: preserve verbatim prior version before overwriting
    if sys_file.exists() and sys_file.read_text(encoding="utf-8") != text:
        bdir = sys_dir / "backups"
        bdir.mkdir(parents=True, exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        shutil.copyfile(sys_file, bdir / f"{sname}_{ts}.md")
    sys_file.write_text(text, encoding="utf-8")
    return str(sys_file)


# -----------------------------------------------------------------------------
# OS FILESYSTEM, DRIVES & NATIVE FOLDER HELPERS
# -----------------------------------------------------------------------------
def list_system_drives():
    drives = []
    sys_os = platform.system()
    if sys_os == "Windows":
        for letter in string.ascii_uppercase:
            p = f"{letter}:\\"
            if os.path.exists(p):
                try:
                    usage = shutil.disk_usage(p)
                    drives.append({
                        "path": p,
                        "label": f"Local Disk ({letter}:)",
                        "free_gb": round(usage.free / (1024 ** 3), 1),
                        "total_gb": round(usage.total / (1024 ** 3), 1),
                    })
                except Exception:
                    drives.append({"path": p, "label": f"Drive ({letter}:)", "free_gb": 0, "total_gb": 0})
    else:
        for c in ("/", str(Path.home()), "/mnt", "/media"):
            if os.path.exists(c):
                try:
                    usage = shutil.disk_usage(c)
                    drives.append({
                        "path": c,
                        "label": "Home Directory" if c == str(Path.home()) else c,
                        "free_gb": round(usage.free / (1024 ** 3), 1),
                        "total_gb": round(usage.total / (1024 ** 3), 1),
                    })
                except Exception:
                    drives.append({"path": c, "label": c, "free_gb": 0, "total_gb": 0})
    return drives


def list_directory_folders(dir_path: str):
    p = Path(dir_path) if dir_path else BASE_DIR
    if not p.exists() or not p.is_dir():
        p = BASE_DIR
    parent = str(p.parent) if p.parent != p else ""
    folders = []
    try:
        for entry in sorted(p.iterdir(), key=lambda x: x.name.lower()):
            if entry.is_dir() and not entry.name.startswith("."):
                folders.append({"name": entry.name, "path": str(entry)})
    except PermissionError:
        pass
    return {"current": str(p), "parent": parent, "folders": folders[:250]}


def open_folder_native(folder_path: str):
    p = Path(folder_path)
    p.mkdir(parents=True, exist_ok=True)
    sys_os = platform.system()
    if sys_os == "Windows":
        os.startfile(str(p))
    elif sys_os == "Darwin":
        subprocess.Popen(["open", str(p)])
    else:
        subprocess.Popen(["xdg-open", str(p)])


def native_browse_folder(initial_dir: str):
    """Attempts native tkinter folder dialog; returns None if headless/unavailable."""
    try:
        import tkinter as tk
        from tkinter import filedialog
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        selected = filedialog.askdirectory(
            initialdir=initial_dir if os.path.isdir(initial_dir) else str(BASE_DIR),
            title="Select Output Folder — Scene Breakdown System"
        )
        root.destroy()
        return selected if selected else None
    except Exception:
        return None


def resolve_job_dir(raw_path: str) -> Path:
    if not raw_path:
        return Path("")
    p = Path(raw_path)
    if not p.is_absolute():
        p = (BASE_DIR / p).resolve()
    return p


# -----------------------------------------------------------------------------
# HTTP API HANDLER (LOCALHOST 127.0.0.1 ONLY — ZERO EXTERNAL API CALLS)
# -----------------------------------------------------------------------------
SERVER_STATE = {
    "mode": "collect",
    "last_job_path": "",
    "submitted": False,
    "review_job_dir": "",
    "stay_open": False,
    "server_ref": None,
}


def schedule_graceful_exit(delay_sec: float = 2.5):
    def _stop():
        time.sleep(delay_sec)
        srv = SERVER_STATE.get("server_ref")
        if srv:
            try:
                srv.shutdown()
            except Exception:
                pass
    threading.Thread(target=_stop, daemon=True).start()


class StudioRequestHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _send_json(self, payload, status=200):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_html(self, html_str):
        body = html_str.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self):
        length = int(self.headers.get("Content-Length", 0))
        if length <= 0:
            return {}
        if length > 64 * 1024 * 1024:
            raise ValueError("Payload too large (>64MB)")
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)

        if path == "/" or path == "/index.html":
            return self._send_html(build_html_app())

        if path == "/api/health":
            return self._send_json({"ok": True, "mode": SERVER_STATE["mode"], "base_dir": str(BASE_DIR)})

        if path == "/api/bootstrap":
            settings = load_json(SETTINGS_FILE, DEFAULT_SETTINGS)
            channels = get_all_channels()
            draft = load_json(DRAFTS_FILE, None)
            return self._send_json({
                "ok": True,
                "mode": SERVER_STATE["mode"],
                "os": platform.system(),
                "python_version": platform.python_version(),
                "base_dir": str(BASE_DIR),
                "settings": settings,
                "channels": channels,
                "draft": draft,
                "jobs_dir": str(JOBS_DIR),
                "review_job_dir": SERVER_STATE.get("review_job_dir", ""),
            })

        if path == "/api/fs/drives":
            return self._send_json({"ok": True, "drives": list_system_drives()})

        if path == "/api/fs/list":
            target = qs.get("path", [""])[0]
            return self._send_json({"ok": True, **list_directory_folders(target)})

        if path == "/api/channel/prompt":
            cid = qs.get("id", [""])[0]
            sname = qs.get("system", ["main"])[0]
            return self._send_json({
                "ok": True,
                "channel_id": cid,
                "system": sname,
                "systems": get_channel_systems(cid),
                "prompt": get_channel_system_prompt(cid, sname),
            })

        if path == "/api/review/jobs":
            settings = load_json(SETTINGS_FILE, DEFAULT_SETTINGS)
            search_roots = [JOBS_DIR, Path(settings.get("output_folder", str(JOBS_DIR)))]
            found = []
            seen = set()
            for root in search_roots:
                if root.exists() and root.is_dir():
                    for item in sorted(root.iterdir(), key=lambda x: x.stat().st_mtime, reverse=True):
                        if item.is_dir() and str(item.resolve()) not in seen:
                            if (item / "job.json").exists() or (item / "report.json").exists():
                                seen.add(str(item.resolve()))
                                found.append({
                                    "job_id": item.name,
                                    "path": str(item.resolve()),
                                    "has_report": (item / "report.json").exists(),
                                    "has_final": (item / "final" / "scenes.jsonl").exists(),
                                    "modified": datetime.fromtimestamp(item.stat().st_mtime).strftime("%Y-%m-%d %H:%M"),
                                })
            return self._send_json({"ok": True, "jobs": found[:100]})

        if path == "/api/review/load":
            raw_jpath = qs.get("path", [SERVER_STATE.get("review_job_dir", "")])[0]
            jpath = resolve_job_dir(raw_jpath)
            if not raw_jpath or not jpath.exists() or not jpath.is_dir():
                return self._send_json({"ok": False, "error": "Job folder not found."}, 404)
            job_data = load_json(jpath / "job.json", {})
            report = load_json(jpath / "report.json", {})
            progress = load_json(jpath / "progress.json", {})
            scenes = []
            jsonl_file = jpath / "final" / "scenes.jsonl"
            if jsonl_file.exists():
                with open(jsonl_file, "r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if line:
                            try:
                                scenes.append(json.loads(line))
                            except Exception:
                                pass
            ov_file = jpath / "final" / "editor_overlay_sheet.txt"
            vo_file = jpath / "final" / "elevenlabs_dialogue.txt"
            available_files = []
            for label, rel in ALLOWED_DOWNLOAD_FILES.items():
                fp = jpath / rel
                if fp.exists() and fp.is_file():
                    available_files.append({"key": label, "size": fp.stat().st_size})
            return self._send_json({
                "ok": True,
                "job_path": str(jpath),
                "job": job_data,
                "report": report,
                "progress": progress,
                "scenes": scenes,
                "overlay_sheet": ov_file.read_text(encoding="utf-8") if ov_file.exists() else "",
                "voiceover_script": vo_file.read_text(encoding="utf-8") if vo_file.exists() else "",
                "available_files": available_files,
            })

        if path == "/api/review/download":
            raw_jpath = qs.get("path", [""])[0]
            fkey = qs.get("file", [""])[0]
            if fkey not in ALLOWED_DOWNLOAD_FILES:
                return self._send_json({"ok": False, "error": "File not allowed"}, 403)
            jpath = resolve_job_dir(raw_jpath)
            fp = (jpath / ALLOWED_DOWNLOAD_FILES[fkey]).resolve()
            if not str(fp).startswith(str(jpath.resolve())) or not fp.exists():
                return self._send_json({"ok": False, "error": "File not found"}, 404)
            data = fp.read_bytes()
            ctype = mimetypes.guess_type(fp.name)[0] or "application/octet-stream"
            if ctype.startswith("text/") or fp.suffix in (".md", ".json", ".jsonl", ".csv", ".txt"):
                ctype = f"{ctype}; charset=utf-8"
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Disposition", f'attachment; filename="{fp.name}"')
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return

        return self._send_json({"ok": False, "error": "Not found"}, 404)

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        try:
            data = self._read_json_body()
        except Exception as e:
            return self._send_json({"ok": False, "error": f"Invalid JSON: {e}"}, 400)

        if path == "/api/settings/save":
            current = load_json(SETTINGS_FILE, DEFAULT_SETTINGS)
            current.update(data)
            save_json(SETTINGS_FILE, current)
            return self._send_json({"ok": True, "settings": current})

        if path == "/api/draft/save":
            save_json(DRAFTS_FILE, data)
            return self._send_json({"ok": True, "saved_at": datetime.now().strftime("%H:%M:%S")})

        if path == "/api/fs/browse":
            initial = data.get("path", "")
            selected = native_browse_folder(initial)
            if selected:
                return self._send_json({"ok": True, "path": selected, "native": True})
            return self._send_json({"ok": False, "native": False, "fallback": True})

        if path == "/api/fs/open":
            target = data.get("path", "")
            if not target:
                return self._send_json({"ok": False, "error": "Empty path"}, 400)
            try:
                open_folder_native(target)
                return self._send_json({"ok": True})
            except Exception as e:
                return self._send_json({"ok": False, "error": str(e)}, 500)

        if path == "/api/fs/mkdir":
            parent = Path(data.get("parent", ""))
            name = safe_filename(data.get("name", "").strip(), "")
            if not name or not parent.exists() or not parent.is_dir():
                return self._send_json({"ok": False, "error": "Invalid folder name or parent"}, 400)
            new_dir = parent / name
            new_dir.mkdir(parents=True, exist_ok=True)
            return self._send_json({"ok": True, "path": str(new_dir)})

        if path == "/api/channel/custom":
            raw_name = data.get("name", "").strip()
            cid = safe_slug(data.get("id", "") or raw_name.lower(), "")
            if not cid or not raw_name:
                return self._send_json({"ok": False, "error": "Channel name required"}, 400)
            clip_sec = max(1, min(60, int(data.get("default_clip_sec", 10))))
            def_sc = max(1, min(2000, int(data.get("default_scenes", 120))))
            word_cap = max(3, min(40, int(data.get("word_cap", 12))))
            new_ch = {
                "id": cid,
                "name": raw_name,
                "handle": data.get("handle", f"@{cid}").strip() or f"@{cid}",
                "cluster": data.get("cluster", "custom"),
                "cluster_label": data.get("cluster_label", "Custom Channel System"),
                "family_tag": cid.upper(),
                "core": False,
                "default_system": "main",
                "systems": ["main"],
                "default_scenes": def_sc,
                "daily_target_scenes": def_sc,
                "default_clip_sec": clip_sec,
                "default_duration_mode": "10s" if clip_sec >= 8 else "6s",
                "default_stories_per_day": int(data.get("default_stories_per_day", 2)),
                "default_duration_label": f"{def_sc} sc · {clip_sec}s",
                "workflow_tag": data.get("workflow_tag", "Custom Antigravity"),
                "word_cap": word_cap,
                "word_cap_10s": max(6, min(50, int(data.get("word_cap_10s", max(word_cap, 18))))),
                "word_target": f"5-{max(6, word_cap-2)}w",
                "mode_6s": {"word_target": f"5-{max(6, word_cap-2)}w", "word_cap": word_cap, "action_talk_ratio": "55:45", "wpm": "95-105", "scenes_6m": 60, "scenes_10m": "110-120", "danger_max_scenes": 2, "dual_beat": False},
                "mode_10s": {"word_target": f"12-{max(14, max(word_cap, 18)-2)}w", "word_cap": max(word_cap, 18), "action_talk_ratio": "55:45", "wpm": "95-105", "scenes_6m": 36, "scenes_10m": "60-65", "danger_max_scenes": 1, "last_word_by_sec": 9.3, "cut_at_sec": 5.0, "dual_beat": True},
                "max_chars_per_frame": 3,
                "lighting_codes": data.get("lighting_codes", "Custom"),
                "hook_type": "custom",
                "card_format": data.get("card_format", "Custom Scene Cards"),
                "outputs_preview": "bible.md · plan.md · final/scenes.md/.csv/.jsonl · Overlay · ElevenLabs",
            }
            ch_dir = CHANNELS_DIR / cid
            (ch_dir / "systems").mkdir(parents=True, exist_ok=True)
            (ch_dir / "references").mkdir(parents=True, exist_ok=True)
            save_json(ch_dir / "channel.json", new_ch)
            customs = [c for c in load_json(CUSTOM_CHANNELS_FILE, []) if c.get("id") != cid]
            customs.append(new_ch)
            save_json(CUSTOM_CHANNELS_FILE, customs)
            if data.get("system_prompt", "").strip():
                save_channel_system_prompt(cid, data["system_prompt"], "main")
            return self._send_json({"ok": True, "channel": new_ch, "channels": get_all_channels()})

        if path == "/api/channel/prompt/save":
            cid = safe_slug(data.get("channel_id", ""), "")
            sname = safe_slug(data.get("system_name", "main"), "main")
            prompt_text = data.get("prompt", "")
            if not cid:
                return self._send_json({"ok": False, "error": "Missing channel_id"}, 400)
            saved_path = save_channel_system_prompt(cid, prompt_text, sname)
            return self._send_json({
                "ok": True,
                "system": sname,
                "systems": get_channel_systems(cid),
                "saved_path": saved_path,
            })

        if path == "/api/job/submit":
            settings = load_json(SETTINGS_FILE, DEFAULT_SETTINGS)
            out_root = Path(data.get("output_folder") or settings.get("output_folder") or str(JOBS_DIR))
            out_root.mkdir(parents=True, exist_ok=True)
            settings["output_folder"] = str(out_root)
            save_json(SETTINGS_FILE, settings)

            ts = datetime.now().strftime("%Y-%m-%d_%H%M%S")
            batch_tag = safe_slug(data.get("batch_label") or "Day_Batch", "Day_Batch")
            job_id = f"{batch_tag}_{ts}"
            job_dir = out_root / job_id
            job_dir.mkdir(parents=True, exist_ok=True)
            (job_dir / "batches").mkdir(exist_ok=True)
            (job_dir / "final").mkdir(exist_ok=True)

            saved_refs = []
            for idx, ref in enumerate(data.get("references", [])):
                fname = safe_filename(ref.get("name", f"ref_{idx+1}.png"), f"ref_{idx+1}.png")
                b64 = ref.get("data_url", "")
                scope = ref.get("scope", "job")
                ch_id = safe_slug(ref.get("channel_id", "shared"), "shared")
                if "," in b64:
                    b64 = b64.split(",", 1)[1]
                try:
                    raw_bytes = base64.b64decode(b64)
                    target_dir = (CHANNELS_DIR / ch_id / "references") if scope == "channel" else (job_dir / "references")
                    target_dir.mkdir(parents=True, exist_ok=True)
                    fpath = target_dir / fname
                    fpath.write_bytes(raw_bytes)
                    saved_refs.append({"name": fname, "scope": scope, "channel_id": ch_id, "path": str(fpath)})
                except Exception:
                    pass

            job_payload = {
                "job_id": job_id,
                "created_at": datetime.now().isoformat(),
                "system_name": "Antigravity Scene Breakdown System v1.0",
                "execution_mode": "Zero-API Zero-Swarm Pure Antigravity Chat (5-Agent + Filmmaker Mind)",
                "output_folder": str(job_dir),
                "settings_snapshot": settings,
                "channels_queue": data.get("channels_queue", []),
                "extra_instructions": data.get("extra_instructions", ""),
                "references": saved_refs,
            }

            job_json_path = job_dir / "job.json"
            save_json(job_json_path, job_payload)
            save_json(LATEST_JOB_FILE, {
                "job_id": job_id,
                "job_json": str(job_json_path),
                "job_dir": str(job_dir),
                "updated_at": datetime.now().isoformat(),
            })

            SERVER_STATE["last_job_path"] = str(job_json_path)
            SERVER_STATE["submitted"] = True

            trigger_cmd = f"RUN JOB: {job_json_path}"
            auto_exit = (
                SERVER_STATE["mode"] == "collect"
                and not SERVER_STATE.get("stay_open", False)
                and bool(settings.get("auto_exit_on_collect_submit", True))
            )
            print(f"\n[JOB_SAVED] {job_json_path}", flush=True)
            if auto_exit:
                schedule_graceful_exit(2.5)
            return self._send_json({
                "ok": True,
                "job_id": job_id,
                "job_json": str(job_json_path),
                "job_dir": str(job_dir),
                "trigger_command": trigger_cmd,
                "auto_closing": auto_exit,
            })

        if path == "/api/review/revision":
            jdir = resolve_job_dir(data.get("job_dir", ""))
            if not str(jdir) or not jdir.exists() or not jdir.is_dir():
                return self._send_json({"ok": False, "error": "Job folder missing"}, 404)
            rev_path = jdir / "revision.json"
            action = data.get("action", "revise")
            if action not in ("revise", "approve"):
                action = "revise"
            payload = {
                "created_at": datetime.now().isoformat(),
                "action": action,
                "revisions": data.get("revisions", []),
                "note": data.get("note", ""),
            }
            save_json(rev_path, payload)
            print(f"\n[REVISION_SAVED] {rev_path} (action={action})", flush=True)
            return self._send_json({
                "ok": True,
                "action": action,
                "revision_json": str(rev_path),
                "trigger_command": f"APPLY REVISION: {rev_path}",
            })

        return self._send_json({"ok": False, "error": "Unknown endpoint"}, 404)



# -----------------------------------------------------------------------------
# EMBEDDED CSS DESIGN SYSTEM (PREMIUM DARK STUDIO THEME)
# -----------------------------------------------------------------------------
APP_CSS = r"""
:root {
  --bg-main: #090e1a;
  --bg-card: #0f172a;
  --bg-panel: #131d35;
  --bg-input: #0b1222;
  --bg-hover: #1a2744;
  --border: #1e2d4a;
  --border-bright: #2c4168;
  --text-main: #e2e8f0;
  --text-muted: #94a3b8;
  --text-dim: #64748b;
  --emerald: #10b981;
  --emerald-bg: rgba(16, 185, 129, 0.14);
  --cyan: #06b6d4;
  --cyan-bg: rgba(6, 182, 212, 0.14);
  --amber: #f59e0b;
  --amber-bg: rgba(245, 158, 11, 0.14);
  --rose: #f43f5e;
  --rose-bg: rgba(244, 63, 94, 0.14);
  --purple: #8b5cf6;
  --purple-bg: rgba(139, 92, 246, 0.16);
  --radius: 12px;
  --radius-sm: 8px;
  --shadow: 0 12px 32px rgba(0, 0, 0, 0.45);
}

* { box-sizing: border-box; margin: 0; padding: 0; }
html, body {
  background: radial-gradient(circle at top left, #0e1a33 0%, var(--bg-main) 55%);
  color: var(--text-main);
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
  font-size: 14px;
  line-height: 1.5;
  min-height: 100vh;
}

/* TOP NAVIGATION BAR */
.topbar {
  position: sticky;
  top: 0;
  z-index: 90;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 24px;
  background: rgba(9, 14, 26, 0.92);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--border);
  gap: 12px;
  flex-wrap: wrap;
}
.brand-group { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
.brand-title { font-size: 17px; font-weight: 800; letter-spacing: 0.2px; color: #f8fafc; }
.brand-title span { color: var(--cyan); }
.pill {
  display: inline-flex; align-items: center; gap: 6px;
  padding: 4px 10px; border-radius: 999px;
  font-size: 11.5px; font-weight: 600;
  border: 1px solid var(--border-bright);
  background: var(--bg-panel); color: var(--text-muted);
}
.pill.ready { color: var(--emerald); background: var(--emerald-bg); border-color: rgba(16,185,129,0.35); }
.pill.zero-api { color: var(--cyan); background: var(--cyan-bg); border-color: rgba(6,182,212,0.35); }
.pill.agent5 { color: #c4b5fd; background: var(--purple-bg); border-color: rgba(139,92,246,0.35); }
.dot { width: 7px; height: 7px; border-radius: 50%; background: var(--emerald); box-shadow: 0 0 8px var(--emerald); }

.top-actions { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.mode-switch {
  display: inline-flex; background: var(--bg-input);
  border: 1px solid var(--border); border-radius: 9px; padding: 3px;
}
.mode-switch button {
  background: transparent; border: none; color: var(--text-muted);
  padding: 6px 12px; border-radius: 7px; font-weight: 600; font-size: 12.5px; cursor: pointer;
  transition: all 0.18s;
}
.mode-switch button.active {
  background: linear-gradient(135deg, #0d9488, #0284c7);
  color: #fff; box-shadow: 0 2px 10px rgba(6,182,212,0.3);
}

/* BUTTONS */
.btn {
  display: inline-flex; align-items: center; justify-content: center; gap: 6px;
  padding: 7px 13px; border-radius: var(--radius-sm);
  border: 1px solid var(--border-bright); background: var(--bg-panel);
  color: var(--text-main); font-size: 12.5px; font-weight: 600;
  cursor: pointer; transition: all 0.16s ease; white-space: nowrap;
}
.btn:hover { background: var(--bg-hover); border-color: #3b5585; transform: translateY(-1px); }
.btn:active { transform: translateY(0); }
.btn.sm { padding: 5px 10px; font-size: 12px; }
.btn.primary {
  background: linear-gradient(135deg, #0f766e, #059669);
  border-color: #10b981; color: #fff;
}
.btn.primary:hover { filter: brightness(1.12); box-shadow: 0 4px 18px rgba(16,185,129,0.28); }
.btn.cyan { background: rgba(6,182,212,0.16); border-color: rgba(6,182,212,0.45); color: #67e8f9; }
.btn.cyan:hover { background: rgba(6,182,212,0.26); }
.btn.purple { background: var(--purple-bg); border-color: rgba(139,92,246,0.45); color: #ddd6fe; }
.btn.amber { background: var(--amber-bg); border-color: rgba(245,158,11,0.45); color: #fcd34d; }
.btn.danger { background: var(--rose-bg); border-color: rgba(244,63,94,0.38); color: #fda4af; }
.btn.danger:hover { background: rgba(244,63,94,0.26); }
.btn.dashed { border-style: dashed; border-color: #38bdf8; color: #7dd3fc; background: rgba(56,189,248,0.06); }
.btn.dashed:hover { background: rgba(56,189,248,0.14); }
.btn.big-submit {
  width: 100%; padding: 14px 20px; font-size: 15px; font-weight: 700;
  background: linear-gradient(135deg, #065f46, #0d9488);
  border: 1px solid #10b981; color: #ecfdf5; border-radius: 10px;
}
.btn.big-submit:hover { filter: brightness(1.12); box-shadow: 0 8px 24px rgba(16,185,129,0.25); }

/* MAIN CONTAINER & CARDS */
.container { max-width: 1220px; margin: 22px auto 60px; padding: 0 18px; display: flex; flex-direction: column; gap: 18px; }
.card {
  background: var(--bg-card); border: 1px solid var(--border);
  border-radius: var(--radius); padding: 18px 20px; box-shadow: var(--shadow);
}
.card-header {
  display: flex; align-items: center; justify-content: space-between;
  gap: 12px; flex-wrap: wrap; margin-bottom: 14px;
}
.step-title { display: flex; align-items: center; gap: 10px; font-size: 15.5px; font-weight: 700; color: #f1f5f9; }
.step-badge {
  width: 24px; height: 24px; border-radius: 50%;
  background: var(--emerald); color: #052e16; font-weight: 800; font-size: 13px;
  display: inline-flex; align-items: center; justify-content: center;
}

/* TABS BAR (CHANNELS & DAYS) */
.tabs-strip {
  display: flex; align-items: center; gap: 8px; flex-wrap: wrap;
  padding: 10px; background: var(--bg-input); border: 1px solid var(--border);
  border-radius: 10px; margin-bottom: 14px;
}
.ch-tab {
  display: inline-flex; align-items: center; gap: 7px;
  padding: 7px 13px; border-radius: 8px; cursor: pointer;
  background: var(--bg-panel); border: 1px solid var(--border);
  color: var(--text-muted); font-weight: 600; font-size: 12.5px; transition: all 0.15s;
}
.ch-tab:hover { border-color: var(--cyan); color: #fff; }
.ch-tab.active {
  background: linear-gradient(135deg, rgba(6,182,212,0.22), rgba(16,185,129,0.18));
  border-color: var(--cyan); color: #f0fdfa;
}
.ch-tab .mini-count {
  font-size: 11px; padding: 1px 6px; border-radius: 6px;
  background: rgba(15,23,42,0.8); color: var(--emerald);
}

.day-strip { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; margin: 12px 0 14px; }
.day-pill {
  display: inline-flex; align-items: center; gap: 6px;
  padding: 6px 12px; border-radius: 999px; cursor: pointer;
  background: var(--bg-input); border: 1px solid var(--border);
  color: var(--text-muted); font-size: 12px; font-weight: 600;
}
.day-pill.active {
  background: rgba(16,185,129,0.16); border-color: var(--emerald); color: #ecfdf5;
}
.day-pill .day-dot { width: 6px; height: 6px; border-radius: 50%; background: var(--text-dim); }
.day-pill.filled .day-dot { background: var(--emerald); }

/* WORKSPACE PANEL INSIDE CARD 1 */
.inner-panel {
  background: var(--bg-panel); border: 1px solid var(--border);
  border-radius: 10px; padding: 16px;
}
.grid-3 { display: grid; grid-template-columns: 1.5fr 1fr 0.7fr; gap: 12px; align-items: end; }
.grid-4 { display: grid; grid-template-columns: 1.4fr 0.8fr 0.8fr 0.8fr; gap: 12px; align-items: end; }
.grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
@media (max-width: 860px) {
  .grid-3, .grid-4, .grid-2 { grid-template-columns: 1fr; }
}

.field-label {
  display: block; font-size: 11px; font-weight: 700; letter-spacing: 0.6px;
  text-transform: uppercase; color: var(--text-muted); margin-bottom: 6px;
}
.input, .select, .textarea {
  width: 100%; background: var(--bg-input); color: var(--text-main);
  border: 1px solid var(--border-bright); border-radius: 8px;
  padding: 9px 12px; font-size: 13.5px; font-family: inherit; outline: none;
  transition: border-color 0.15s, box-shadow 0.15s;
}
.input:focus, .select:focus, .textarea:focus {
  border-color: var(--cyan); box-shadow: 0 0 0 3px rgba(6,182,212,0.14);
}
.textarea { min-height: 155px; resize: vertical; line-height: 1.55; }

.estimate-box {
  padding: 9px 12px; border-radius: 8px; text-align: center; font-weight: 700; font-size: 12.5px;
  background: rgba(6,182,212,0.12); border: 1px solid rgba(6,182,212,0.45); color: #67e8f9;
}

.seg-toggle {
  display: flex; background: var(--bg-input); border: 1px solid var(--border);
  border-radius: 8px; padding: 3px; gap: 3px;
}
.seg-toggle button {
  flex: 1; padding: 7px 10px; border: none; border-radius: 6px;
  background: transparent; color: var(--text-muted); font-size: 12px; font-weight: 600; cursor: pointer;
}
.seg-toggle button.active { background: #0f766e; color: #fff; }

/* STORY LIST CARDS INSIDE DAY */
.story-item {
  background: var(--bg-input); border: 1px solid var(--border);
  border-radius: 9px; padding: 12px; margin-bottom: 10px;
}
.story-item-head {
  display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;
}

/* FOLDER ROW */
.folder-row { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
.folder-row .input { flex: 1; min-width: 240px; font-family: ui-monospace, SFMono-Regular, monospace; font-size: 13px; color: #7dd3fc; }

/* INFO FOOTER BAR */
.meta-row {
  display: flex; justify-content: space-between; align-items: center;
  margin-top: 8px; font-size: 12px; color: var(--text-muted); flex-wrap: wrap; gap: 8px;
}
.output-preview-box {
  margin-top: 10px; padding: 10px 12px; border-radius: 8px;
  background: rgba(6, 182, 212, 0.06); border: 1px solid rgba(6, 182, 212, 0.2);
  font-size: 12px; color: #93c5fd;
}

/* MODALS / POPUPS */
.modal-backdrop {
  position: fixed; inset: 0; z-index: 200;
  background: rgba(2, 6, 23, 0.78); backdrop-filter: blur(6px);
  display: none; align-items: center; justify-content: center; padding: 18px;
}
.modal-backdrop.open { display: flex; animation: fadeIn 0.16s ease; }
.modal {
  width: 100%; max-width: 680px; max-height: 88vh; overflow-y: auto;
  background: #0f172a; border: 1px solid var(--border-bright);
  border-radius: 14px; box-shadow: 0 24px 60px rgba(0,0,0,0.7);
}
.modal-head {
  display: flex; align-items: center; justify-content: space-between;
  padding: 15px 20px; border-bottom: 1px solid var(--border);
  position: sticky; top: 0; background: #0f172a; z-index: 2;
}
.modal-title { font-size: 15.5px; font-weight: 700; color: #f8fafc; }
.modal-body { padding: 18px 20px; display: flex; flex-direction: column; gap: 14px; }
.modal-foot {
  display: flex; justify-content: flex-end; gap: 10px;
  padding: 14px 20px; border-top: 1px solid var(--border);
  position: sticky; bottom: 0; background: #0f172a;
}

.fs-list {
  border: 1px solid var(--border); border-radius: 8px; max-height: 280px; overflow-y: auto;
  background: var(--bg-input);
}
.fs-row {
  display: flex; align-items: center; justify-content: space-between;
  padding: 9px 12px; border-bottom: 1px solid rgba(30,45,74,0.5);
  cursor: pointer; font-size: 13px;
}
.fs-row:hover { background: var(--bg-hover); }

/* TOAST NOTIFICATIONS */
.toast-wrap {
  position: fixed; bottom: 22px; right: 22px; z-index: 300;
  display: flex; flex-direction: column; gap: 8px; max-width: 380px;
}
.toast {
  padding: 11px 16px; border-radius: 10px; font-size: 13px; font-weight: 600;
  background: #131d35; color: #f8fafc; border-left: 4px solid var(--emerald);
  box-shadow: 0 10px 30px rgba(0,0,0,0.5); animation: slideUp 0.2s ease;
}
.toast.warn { border-left-color: var(--amber); }
.toast.err { border-left-color: var(--rose); }

/* GUI 2 REVIEW CARDS */
.scene-card {
  background: var(--bg-input); border: 1px solid var(--border);
  border-radius: 9px; padding: 12px 14px; margin-bottom: 10px;
}
.scene-card-head {
  display: flex; justify-content: space-between; align-items: center; gap: 10px;
  margin-bottom: 6px; flex-wrap: wrap;
}
.code-box {
  background: #060a14; border: 1px solid var(--border-bright); border-radius: 8px;
  padding: 12px; font-family: ui-monospace, SFMono-Regular, monospace;
  font-size: 12.5px; color: #a7f3d0; white-space: pre-wrap; word-break: break-all;
}

.hidden { display: none !important; }
@keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
@keyframes slideUp { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
"""


# -----------------------------------------------------------------------------
# EMBEDDED HTML APPLICATION (GUI 1 COLLECTOR + GUI 2 REVIEW + 6 MODALS)
# -----------------------------------------------------------------------------
APP_HTML_BODY = r"""
<!-- TOP NAVIGATION BAR -->
<header class="topbar">
  <div class="brand-group">
    <div class="brand-title">🎬 Slow English <span>Scene Breakdown System</span></div>
    <span class="pill ready"><span class="dot"></span> Ready</span>
    <span class="pill zero-api">⚡ Zero-API · Pure Chat</span>
    <span class="pill agent5">🧠 5-Agent + Filmmaker Mind</span>
  </div>
  <div class="top-actions">
    <div class="mode-switch">
      <button id="btnViewCollect" class="active" onclick="switchAppView('collect')">📥 Collector (GUI 1)</button>
      <button id="btnViewReview" onclick="switchAppView('review')">📊 Review & QA (GUI 2)</button>
    </div>
    <button class="btn sm" onclick="openFolderDirect()">📁 Folder</button>
    <button class="btn sm purple" onclick="openModal('modalPrompt')">📜 System Prompt</button>
    <button class="btn sm" onclick="openModal('modalSettings')">⚙️ Settings</button>
  </div>
</header>

<!-- ======================================================================= -->
<!-- VIEW 1: COLLECTOR GUI (GUI 1 — DUMB DATA COLLECTOR)                     -->
<!-- ======================================================================= -->
<main id="viewCollect" class="container">

  <!-- CARD 1: CHANNELS, DAYS & STORIES COLLECTOR -->
  <section class="card">
    <div class="card-header">
      <div class="step-title">
        <span class="step-badge">1</span>
        Channels, Days & Stories (Topics Collector)
      </div>
      <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center;">
        <button class="btn sm cyan" onclick="addCoreChannels()">+ 4 Core Channels</button>
        <button id="btnAddAllCh" class="btn sm" onclick="addAllChannels()">+ All</button>
        <button class="btn sm purple" onclick="openModal('modalCustomChannel')">+ New Custom Channel</button>
        <span id="badgeChannelSummary" class="pill ready">1 Channel(s) · 0 filled</span>
      </div>
    </div>

    <!-- CHANNEL TABS STRIP -->
    <div id="channelTabsStrip" class="tabs-strip"></div>

    <!-- ACTIVE CHANNEL WORKSPACE -->
    <div class="inner-panel">
      <div class="grid-3">
        <div>
          <label class="field-label" id="lblChannelIndex">CHANNEL 1 OF 1</label>
          <select id="selChannelPreset" class="select" onchange="onChannelPresetChange()"></select>
          <div style="margin-top:6px; display:flex; gap:6px; align-items:center;">
            <label class="field-label" style="margin:0; white-space:nowrap;">SYSTEM:</label>
            <select id="selChannelSystem" class="select" style="padding:4px 8px; font-size:12px;" onchange="onSystemPromptChange()"></select>
          </div>
        </div>
        <div>
          <label class="field-label">MODE (ALL WORK IN CHAT)</label>
          <div class="seg-toggle">
            <button id="btnModeBreakdown" class="active" onclick="setChannelMode('Breakdown')">🎬 Breakdown</button>
            <button id="btnModePhase0" onclick="setChannelMode('Phase 0')">🔍 Phase 0</button>
          </div>
        </div>
        <div>
          <label class="field-label">REMOVE TAB</label>
          <button class="btn danger" style="width:100%;" onclick="removeActiveChannel()">✕ Remove Channel</button>
        </div>
      </div>

      <!-- DAY TABS STRIP (DAY 1, DAY 2, DAY 3...) -->
      <div id="dayTabsStrip" class="day-strip"></div>

      <!-- DAY SETTINGS ROW -->
      <div class="grid-4" style="margin-bottom:14px;">
        <div>
          <label class="field-label" id="lblDayTitle">DAY 1 OPTIONAL BATCH TITLE</label>
          <input id="inpDayTitle" class="input" type="text" placeholder="e.g., Day 1 — 8 Tony Baby Viral Stories..." oninput="onDayFieldChange()" />
        </div>
        <div>
          <label class="field-label">SCENE COUNT</label>
          <select id="selSceneCount" class="select" onchange="onSceneCountSelectChange()">
            <option value="auto">⭐ Auto Default</option>
            <option value="60">60 Scenes (Single)</option>
            <option value="120">120 Scenes (60+60 / GvB)</option>
            <option value="180">180 Scenes (30m)</option>
            <option value="240">240 Scenes (20m · 6s)</option>
            <option value="480">480 Scenes (40m · 6s)</option>
            <option value="custom">✏️ Custom Manual...</option>
          </select>
        </div>
        <div id="wrapCustomScenes" class="hidden">
          <label class="field-label">CUSTOM SCENES</label>
          <input id="inpCustomScenes" class="input" type="number" min="10" max="2000" placeholder="e.g., 360" oninput="onDayFieldChange()" />
        </div>
        <div>
          <label class="field-label">COUNT SCOPE</label>
          <select id="selCountScope" class="select" onchange="onDayFieldChange()">
            <option value="per_story">Per Story (Default)</option>
            <option value="total_day">Total Across Day</option>
          </select>
        </div>
        <div>
          <label class="field-label">ESTIMATE</label>
          <div id="boxEstimate" class="estimate-box">480 sc · 6s</div>
        </div>
      </div>

      <!-- INPUT STYLE TOGGLE: BULK PASTE VS STRUCTURED STORIES -->
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; margin-bottom:10px;">
        <label class="field-label" id="lblDayTopic" style="margin:0;">DAY 1 STORIES / TOPICS / OUTLINES</label>
        <div style="display:flex; gap:6px; flex-wrap:wrap;">
          <button class="btn sm cyan" onclick="addStoryCard()">+ Add Story Card</button>
          <button class="btn sm" onclick="triggerLoadTxt()">📄 Load .txt/.md</button>
          <button class="btn sm" onclick="duplicateActiveDay()">📋 Duplicate Day</button>
          <button class="btn sm danger" onclick="clearActiveDay()">🧹 Clear</button>
          <input id="fileLoadTxt" type="file" accept=".txt,.md,.json" class="hidden" onchange="handleLoadTxtFile(event)" />
        </div>
      </div>

      <!-- STRUCTURED STORY CARDS CONTAINER -->
      <div id="storyCardsContainer"></div>

      <!-- BULK RAW PASTE BOX (AGENT SPLITS IT, NOT GUI) -->
      <label class="field-label" style="margin-top:8px;">BULK RAW PASTE (SAARI STORIES EK SAATH PASTE KAREIN — AGENT KHUD SPLIT KAREGA)</label>
      <textarea id="txtDayRawPaste" class="textarea"
        placeholder="Yahan is channel ke Day ka topic, outline, ya 4–8 stories ek saath paste karein...&#10;&#10;• Ek hi channel mein Day 2, Day 3 chahiye? Upar '+ Add Day' dabayein.&#10;• Multiple channels ek saath chahiye? Upar '+ Add Channel' ya '+ 4 Core Channels' dabayein!&#10;• Alag-alag story boxes chahiye? Upar '+ Add Story Card' dabayein."
        oninput="onDayFieldChange()"></textarea>

      <div class="meta-row">
        <span>Pure input collector — Zero API, Zero AI inside GUI. Saara kaam Antigravity Chat (5-Agent) mein clean hoga.</span>
        <span id="badgeCharCount" class="pill">0 chars</span>
      </div>

      <!-- CHANNEL OUTPUTS PREVIEW -->
      <div id="boxOutputsPreview" class="output-preview-box"></div>
    </div>
  </section>

  <!-- CARD 1.5: OPTIONAL REFERENCE IMAGES & EXTRA INSTRUCTIONS -->
  <section class="card">
    <div class="card-header" style="margin-bottom:10px;">
      <div class="step-title">
        <span class="step-badge" style="background:var(--purple); color:#fff;">+</span>
        Reference Images & Extra Chat Instructions (Optional)
      </div>
      <div style="display:flex; gap:8px; align-items:center;">
        <select id="selRefScope" class="select" style="width:auto; padding:5px 10px; font-size:12px;">
          <option value="job">Save for This Job Only</option>
          <option value="channel">Save Permanently in Channel</option>
        </select>
        <button class="btn sm purple" onclick="document.getElementById('fileRefImages').click()">🖼️ Upload Images</button>
        <input id="fileRefImages" type="file" accept="image/*" multiple class="hidden" onchange="handleRefImages(event)" />
      </div>
    </div>
    <div id="refImagesList" style="display:flex; gap:10px; flex-wrap:wrap; margin-bottom:10px;"></div>
    <label class="field-label">EXTRA INSTRUCTIONS FOR ANTIGRAVITY AGENTS (OPTIONAL)</label>
    <input id="inpExtraInstructions" class="input" type="text"
      placeholder="e.g., Story 3 ko beach setting mein rakho, ya Hook mein countdown timer lazmi lagao..."
      oninput="scheduleAutosave()" />
  </section>

  <!-- CARD 2: OUTPUT FOLDER & START IN CHAT -->
  <section class="card">
    <div class="card-header">
      <div class="step-title">
        <span class="step-badge">2</span>
        Output Folder & Start in Antigravity Chat
      </div>
      <div style="display:flex; gap:8px; align-items:center;">
        <span id="badgeAutosave" class="pill ready">Saved</span>
        <button class="btn sm" onclick="saveDraftNow()">💾 Save Draft</button>
      </div>
    </div>

    <div id="queueSummaryPills" style="display:flex; gap:8px; flex-wrap:wrap; margin-bottom:12px;"></div>

    <div class="grid-2" style="margin-bottom:12px;">
      <div>
        <label class="field-label">BATCH / DAY LABEL (FOLDER PREFIX)</label>
        <input id="inpBatchLabel" class="input" type="text" value="Day_1" placeholder="e.g., Day_1" oninput="scheduleAutosave()" />
      </div>
      <div>
        <label class="field-label">SAVE FOLDER SETTING (PERMANENTLY SAVED)</label>
        <div class="folder-row">
          <input id="inpOutputFolder" class="input" type="text" placeholder="D:/Faceless_Agency_Studio/ALL_SCENES_BREAKDOWN" onchange="saveOutputFolderSetting()" />
          <button class="btn sm amber" onclick="browseOutputFolder()">📁 Browse</button>
          <button class="btn sm cyan" onclick="openDrivesModal()">💾 Drives</button>
          <button class="btn sm" onclick="openFolderDirect()">📂 Open</button>
        </div>
      </div>
    </div>

    <button id="btnSubmitJob" class="btn big-submit" onclick="submitJobToAntigravity()">
      💾 Save Input & Prepare Antigravity Chat
    </button>
    <div id="lblSubmitHint" style="margin-top:8px; font-size:12px; color:var(--text-muted);">
      Kam az kam 1 Channel ke Day 1 mein koi topic ya story likhein.
    </div>
  </section>
</main>

<!-- ======================================================================= -->
<!-- VIEW 2: REVIEW & QA DASHBOARD (GUI 2 — READ-ONLY REPORT + REVISIONS)    -->
<!-- ======================================================================= -->
<main id="viewReview" class="container hidden">
  <section class="card">
    <div class="card-header">
      <div class="step-title">
        <span class="step-badge" style="background:var(--cyan); color:#042f2e;">✓</span>
        Completed Jobs & QA Review Dashboard (GUI 2)
      </div>
      <div style="display:flex; gap:8px; flex-wrap:wrap;">
        <select id="selReviewJob" class="select" style="width:280px;" onchange="loadSelectedReviewJob()"></select>
        <button class="btn sm cyan" onclick="refreshReviewJobs()">🔄 Refresh Jobs</button>
        <button class="btn sm" onclick="openReviewJobFolder()">📂 Open Job Folder</button>
      </div>
    </div>

    <!-- QA & RHYTHM HEATMAP SUMMARY -->
    <div id="reviewMetricsRow" style="display:flex; gap:10px; flex-wrap:wrap; margin-bottom:10px;"></div>
    <div id="reviewStoriesRow" style="display:grid; grid-template-columns:repeat(auto-fill, minmax(240px, 1fr)); gap:10px; margin-bottom:12px;"></div>
    <div id="reviewDownloadsRow" style="display:flex; gap:8px; flex-wrap:wrap; align-items:center; margin-bottom:12px;"></div>

    <!-- REVIEW SUB-TABS -->
    <div class="tabs-strip" style="justify-content:space-between;">
      <div style="display:flex; gap:8px; flex-wrap:wrap;">
        <button id="tabRevScenes" class="btn sm primary" onclick="switchReviewTab('scenes')">🎬 Scenes Viewer</button>
        <button id="tabRevOverlay" class="btn sm" onclick="switchReviewTab('overlay')">🏷️ Editor Overlay Sheet</button>
        <button id="tabRevVO" class="btn sm" onclick="switchReviewTab('vo')">🎙️ ElevenLabs Script</button>
        <button id="tabRevReport" class="btn sm" onclick="switchReviewTab('report')">📊 Raw report.json</button>
      </div>
      <div style="display:flex; gap:8px; align-items:center;">
        <input id="inpSearchScenes" class="input" style="width:210px; padding:5px 10px; font-size:12px;" placeholder="🔍 Search scene / dialogue..." oninput="renderReviewScenes()" />
        <select id="selStoryFilter" class="select" style="width:150px; padding:5px 8px; font-size:12px;" onchange="renderReviewScenes()"><option value="">All Stories</option></select>
        <button class="btn sm primary" onclick="approveCurrentJob()">✅ Approve</button>
        <button class="btn sm amber" onclick="openRevisionModal()">✏️ Changes (<span id="cntFlagged">0</span>)</button>
      </div>
    </div>

    <div id="revPanelScenes"></div>
    <div id="revPanelOverlay" class="hidden">
      <div style="margin-bottom:8px;"><button class="btn sm cyan" onclick="copyTextEl('boxOverlayText')">📋 Copy Overlay Sheet</button></div>
      <div id="boxOverlayText" class="code-box">No editor_overlay_sheet.txt found yet.</div>
    </div>
    <div id="revPanelVO" class="hidden">
      <div style="margin-bottom:8px;"><button class="btn sm cyan" onclick="copyTextEl('boxVOText')">📋 Copy ElevenLabs Dialogue</button></div>
      <div id="boxVOText" class="code-box">No elevenlabs_dialogue.txt found yet.</div>
    </div>
    <div id="revPanelReport" class="hidden">
      <div id="boxReportJson" class="code-box">{}</div>
    </div>
  </section>
</main>

<!-- ======================================================================= -->
<!-- MODAL 1: DRIVES & DIRECTORY EXPLORER                                    -->
<!-- ======================================================================= -->
<div id="modalDrives" class="modal-backdrop">
  <div class="modal">
    <div class="modal-head">
      <div class="modal-title">💾 System Drives & Folder Picker</div>
      <button class="btn sm" onclick="closeModal('modalDrives')">✕</button>
    </div>
    <div class="modal-body">
      <div id="drivesButtonsRow" style="display:flex; gap:8px; flex-wrap:wrap;"></div>
      <div class="folder-row">
        <input id="inpExplorerPath" class="input" type="text" readonly />
        <button class="btn sm" onclick="explorerGoUp()">⬆️ Up</button>
        <button class="btn sm cyan" onclick="explorerCreateFolder()">+ New Folder</button>
      </div>
      <div id="explorerList" class="fs-list"></div>
    </div>
    <div class="modal-foot">
      <button class="btn" onclick="closeModal('modalDrives')">Cancel</button>
      <button class="btn primary" onclick="confirmExplorerFolder()">✅ Select This Folder</button>
    </div>
  </div>
</div>

<!-- ======================================================================= -->
<!-- MODAL 2: ADD NEW CUSTOM CHANNEL                                         -->
<!-- ======================================================================= -->
<div id="modalCustomChannel" class="modal-backdrop">
  <div class="modal">
    <div class="modal-head">
      <div class="modal-title">➕ Add New Custom Channel</div>
      <button class="btn sm" onclick="closeModal('modalCustomChannel')">✕</button>
    </div>
    <div class="modal-body">
      <div class="grid-2">
        <div>
          <label class="field-label">CHANNEL NAME *</label>
          <input id="ccName" class="input" type="text" placeholder="e.g., Jack Family Stories" />
        </div>
        <div>
          <label class="field-label">YOUTUBE HANDLE</label>
          <input id="ccHandle" class="input" type="text" placeholder="@JackSlowEnglish" />
        </div>
      </div>
      <div class="grid-3">
        <div>
          <label class="field-label">DEFAULT SCENES</label>
          <input id="ccScenes" class="input" type="number" value="120" />
        </div>
        <div>
          <label class="field-label">CLIP DURATION (SEC)</label>
          <select id="ccClip" class="select">
            <option value="6">6 Seconds</option>
            <option value="8">8 Seconds</option>
            <option value="10" selected>10 Seconds</option>
          </select>
        </div>
        <div>
          <label class="field-label">WORD CAP</label>
          <input id="ccWordCap" class="input" type="number" value="12" />
        </div>
      </div>
      <div>
        <label class="field-label">CUSTOM SCENE BREAKDOWN SYSTEM PROMPT (.MD — VERBATIM)</label>
        <textarea id="ccPrompt" class="textarea" placeholder="Paste your channel's exact Scene Breakdown rules here (optional — can also add later)..."></textarea>
      </div>
    </div>
    <div class="modal-foot">
      <button class="btn" onclick="closeModal('modalCustomChannel')">Cancel</button>
      <button class="btn primary" onclick="saveCustomChannel()">💾 Save Custom Channel</button>
    </div>
  </div>
</div>

<!-- ======================================================================= -->
<!-- MODAL 3: CHANNEL SYSTEM PROMPT VIEWER / EDITOR                          -->
<!-- ======================================================================= -->
<div id="modalPrompt" class="modal-backdrop">
  <div class="modal">
    <div class="modal-head">
      <div class="modal-title" id="lblPromptModalTitle">📜 Channel System Prompt (.md)</div>
      <button class="btn sm" onclick="closeModal('modalPrompt')">✕</button>
    </div>
    <div class="modal-body">
      <p style="font-size:12px; color:var(--text-muted);">
        Har save se pehle purani file ka automatic backup <code>systems/backups/</code> mein banta hai. Naya system name likh kar alag prompt bhi save kar sakte hain.
      </p>
      <div class="grid-2">
        <div>
          <label class="field-label">LOAD SYSTEM</label>
          <select id="selModalSystemName" class="select" onchange="loadPromptModalByName()"></select>
        </div>
        <div>
          <label class="field-label">SAVE AS SYSTEM NAME</label>
          <input id="inpModalSystemSaveAs" class="input" type="text" placeholder="main (or v2_custom)" />
        </div>
      </div>
      <textarea id="txtChannelPromptEditor" class="textarea" style="min-height:300px; font-family:monospace; font-size:12px;" placeholder="Paste your channel's master Scene Breakdown .md prompt here..."></textarea>
    </div>
    <div class="modal-foot">
      <button class="btn" onclick="closeModal('modalPrompt')">Close</button>
      <button class="btn primary" onclick="saveChannelPromptFromModal()">💾 Save Prompt Verbatim</button>
    </div>
  </div>
</div>

<!-- ======================================================================= -->
<!-- MODAL 4: GLOBAL SETTINGS                                                -->
<!-- ======================================================================= -->
<div id="modalSettings" class="modal-backdrop">
  <div class="modal">
    <div class="modal-head">
      <div class="modal-title">⚙️ System Settings (Saved Permanently)</div>
      <button class="btn sm" onclick="closeModal('modalSettings')">✕</button>
    </div>
    <div class="modal-body">
      <div class="grid-2">
        <div>
          <label class="field-label">BATCH SIZE (SCENES PER CHUNK)</label>
          <select id="setBatchSize" class="select">
            <option value="20">20 Scenes / Batch</option>
            <option value="30">30 Scenes / Batch (Recommended)</option>
            <option value="40">40 Scenes / Batch</option>
          </select>
        </div>
        <div>
          <label class="field-label">DEFAULT CHANNEL MODE</label>
          <select id="setDefaultMode" class="select">
            <option value="Breakdown">🎬 Breakdown</option>
            <option value="Phase 0">🔍 Phase 0</option>
          </select>
        </div>
      </div>
      <label style="display:flex; align-items:center; gap:10px; cursor:pointer;">
        <input id="setAgent5" type="checkbox" checked />
        <span>Enable 5-Agent Pipeline (Wardrobe + 3-Pass Hook + Architect + Netflix + QA)</span>
      </label>
      <label style="display:flex; align-items:center; gap:10px; cursor:pointer;">
        <input id="setMindLayer" type="checkbox" checked />
        <span>Enable Filmmaker Mind Layer (beat_map.json + world_state.json + Mute Test)</span>
      </label>
      <label style="display:flex; align-items:center; gap:10px; cursor:pointer;">
        <input id="setAutosave" type="checkbox" checked />
        <span>Auto-Save Draft (Data never lost on browser refresh)</span>
      </label>
    </div>
    <div class="modal-foot">
      <button class="btn" onclick="closeModal('modalSettings')">Cancel</button>
      <button class="btn primary" onclick="saveSettingsFromModal()">💾 Save Settings</button>
    </div>
  </div>
</div>

<!-- ======================================================================= -->
<!-- MODAL 5: JOB SAVED & ANTIGRAVITY CHAT HANDOFF POPUP                     -->
<!-- ======================================================================= -->
<div id="modalSuccess" class="modal-backdrop">
  <div class="modal">
    <div class="modal-head">
      <div class="modal-title">🚀 Job Saved — Ready for Antigravity Chat!</div>
      <button class="btn sm" onclick="closeModal('modalSuccess')">✕</button>
    </div>
    <div class="modal-body">
      <p style="color:#a7f3d0; font-weight:600;">Saara data clean UTF-8 <code>job.json</code> mein save ho gaya hai. Neeche di gayi command copy karke Antigravity Chat mein paste karein:</p>
      <div id="boxTriggerCmd" class="code-box"></div>
      <div id="boxJobPathInfo" style="font-size:12px; color:var(--text-muted);"></div>
    </div>
    <div class="modal-foot">
      <button class="btn" onclick="openLastJobFolder()">📂 Open Job Folder</button>
      <button class="btn primary" onclick="copyTextEl('boxTriggerCmd')">📋 Copy Command for Chat</button>
    </div>
  </div>
</div>

<!-- ======================================================================= -->
<!-- MODAL 6: SURGICAL REVISION REQUEST (GUI 2 -> revision.json)             -->
<!-- ======================================================================= -->
<div id="modalRevision" class="modal-backdrop">
  <div class="modal">
    <div class="modal-head">
      <div class="modal-title">✏️ Export Surgical Revision Request</div>
      <button class="btn sm" onclick="closeModal('modalRevision')">✕</button>
    </div>
    <div class="modal-body">
      <p style="font-size:12.5px; color:var(--text-muted);">Sirf neeche di gayi scenes ya range update hogi — baaki poora breakdown untouched rahega.</p>
      <div id="revisionListWrap"></div>
      <div class="grid-3">
        <div>
          <label class="field-label">STORY ID (OPTIONAL)</label>
          <input id="revManualStory" class="input" type="text" placeholder="e.g., s01" />
        </div>
        <div>
          <label class="field-label">SCENE / RANGE</label>
          <input id="revManualRange" class="input" type="text" placeholder="e.g., 14-16 or 42" />
        </div>
        <div>
          <label class="field-label">INSTRUCTION</label>
          <input id="revManualNote" class="input" type="text" placeholder="e.g., Make the comedy gag funnier + add Face-Zoom" />
        </div>
      </div>
    </div>
    <div class="modal-foot">
      <button class="btn" onclick="closeModal('modalRevision')">Cancel</button>
      <button class="btn amber" onclick="submitRevisions()">🚀 Save revision.json</button>
    </div>
  </div>
</div>

<!-- TOAST CONTAINER -->
<div id="toastWrap" class="toast-wrap"></div>
"""


# -----------------------------------------------------------------------------
# EMBEDDED JAVASCRIPT ENGINE (100% WORKING BUTTONS, STATE, MODALS & API)
# -----------------------------------------------------------------------------
APP_JS = r"""
let STATE = {
  presets: [],
  settings: {},
  tabs: [],          // [{ uid, channel_id, mode, activeDayIdx, days: [{ dayNum, title, sceneMode, customScenes, countScope, rawPaste, stories: [] }] }]
  activeTabIdx: 0,
  references: [],    // [{ name, scope, channel_id, data_url }]
  lastJobDir: "",
  explorerCurrent: "",
  explorerParent: "",
  review: {
    jobs: [],
    currentJobDir: "",
    scenes: [],
    report: {},
    showAllScenes: false,
    flagged: {}      // { "s01#12": { story_id, scene, instruction } }
  }
};

let autosaveTimer = null;

// ---------------- UTILITY & TOAST ----------------
function toast(msg, type = "ok") {
  const wrap = document.getElementById("toastWrap");
  const el = document.createElement("div");
  el.className = "toast" + (type === "warn" ? " warn" : type === "err" ? " err" : "");
  el.textContent = msg;
  wrap.appendChild(el);
  setTimeout(() => { el.style.opacity = "0"; setTimeout(() => el.remove(), 220); }, 3200);
}

async function apiGet(url) {
  const res = await fetch(url);
  return await res.json();
}

async function apiPost(url, body) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body || {})
  });
  return await res.json();
}

function uid() { return "t_" + Math.random().toString(36).slice(2, 9); }

function getPreset(cid) {
  return STATE.presets.find(p => p.id === cid) || STATE.presets[0];
}

function getActiveTab() { return STATE.tabs[STATE.activeTabIdx]; }
function getActiveDay() {
  const t = getActiveTab();
  if (!t) return null;
  return t.days[t.activeDayIdx] || t.days[0];
}

function createEmptyDay(dayNum = 1) {
  return {
    dayNum,
    title: "",
    sceneMode: "auto",
    customScenes: "",
    countScope: "per_story",
    rawPaste: "",
    stories: []
  };
}

function createChannelTab(channelId) {
  const preset = getPreset(channelId);
  return {
    uid: uid(),
    channel_id: preset.id,
    mode: STATE.settings.default_mode || "Breakdown",
    activeDayIdx: 0,
    days: [createEmptyDay(1)]
  };
}

// ---------------- BOOTSTRAP ----------------
async function initApp() {
  const data = await apiGet("/api/bootstrap");
  STATE.presets = data.channels || [];
  STATE.settings = data.settings || {};

  // Populate settings inputs
  document.getElementById("inpOutputFolder").value = STATE.settings.output_folder || data.jobs_dir || "";
  document.getElementById("setBatchSize").value = String(STATE.settings.batch_size || 30);
  document.getElementById("setDefaultMode").value = STATE.settings.default_mode || "Breakdown";
  document.getElementById("setAgent5").checked = STATE.settings.agent_pipeline_enabled !== false;
  document.getElementById("setMindLayer").checked = STATE.settings.filmmaker_mind_enabled !== false;
  document.getElementById("setAutosave").checked = STATE.settings.auto_save_draft !== false;

  // Restore draft if present
  if (data.draft && Array.isArray(data.draft.tabs) && data.draft.tabs.length > 0) {
    STATE.tabs = data.draft.tabs;
    STATE.activeTabIdx = Math.min(data.draft.activeTabIdx || 0, STATE.tabs.length - 1);
    document.getElementById("inpBatchLabel").value = data.draft.batch_label || "Day_1";
    document.getElementById("inpExtraInstructions").value = data.draft.extra_instructions || "";
  } else {
    STATE.tabs = [createChannelTab(STATE.presets[0].id)];
    STATE.activeTabIdx = 0;
  }

  renderAll();
  if (data.mode === "review") {
    switchAppView("review");
  }
}

// ---------------- VIEW SWITCHER (GUI 1 <-> GUI 2) ----------------
function switchAppView(view) {
  const isCollect = view === "collect";
  document.getElementById("viewCollect").classList.toggle("hidden", !isCollect);
  document.getElementById("viewReview").classList.toggle("hidden", isCollect);
  document.getElementById("btnViewCollect").classList.toggle("active", isCollect);
  document.getElementById("btnViewReview").classList.toggle("active", !isCollect);
  if (!isCollect) refreshReviewJobs();
}

// ---------------- CHANNEL & DAY TABS ----------------
function isDayFilled(day) {
  if (!day) return false;
  if ((day.rawPaste || "").trim().length > 0) return true;
  if (Array.isArray(day.stories) && day.stories.some(s => (s.title || "").trim() || (s.idea || "").trim())) return true;
  return false;
}

function addChannelTab(channelId = null) {
  let cid = channelId;
  if (!cid) {
    const used = new Set(STATE.tabs.map(t => t.channel_id));
    const next = STATE.presets.find(p => !used.has(p.id)) || STATE.presets[0];
    cid = next.id;
  }
  STATE.tabs.push(createChannelTab(cid));
  STATE.activeTabIdx = STATE.tabs.length - 1;
  renderAll();
  scheduleAutosave();
}

function addCoreChannels() {
  const used = new Set(STATE.tabs.map(t => t.channel_id));
  let added = 0;
  STATE.presets.filter(p => p.core).forEach(p => {
    if (!used.has(p.id)) {
      STATE.tabs.push(createChannelTab(p.id));
      used.add(p.id);
      added++;
    }
  });
  renderAll();
  scheduleAutosave();
  toast(added > 0 ? `Added ${added} Core Channel(s)!` : "All 4 Core Channels already added.", "ok");
}

function addAllChannels() {
  const used = new Set(STATE.tabs.map(t => t.channel_id));
  let added = 0;
  STATE.presets.forEach(p => {
    if (!used.has(p.id)) {
      STATE.tabs.push(createChannelTab(p.id));
      used.add(p.id);
      added++;
    }
  });
  renderAll();
  scheduleAutosave();
  toast(added > 0 ? `Added ${added} Channel(s)!` : "All channels already added.", "ok");
}

function removeActiveChannel() {
  if (STATE.tabs.length <= 1) {
    toast("Kam az kam 1 channel tab rehna zaroori hai.", "warn");
    return;
  }
  STATE.tabs.splice(STATE.activeTabIdx, 1);
  STATE.activeTabIdx = Math.max(0, STATE.activeTabIdx - 1);
  renderAll();
  scheduleAutosave();
}

function onChannelPresetChange() {
  const t = getActiveTab();
  t.channel_id = document.getElementById("selChannelPreset").value;
  const _np = getPreset(t.channel_id);
  t.system = (_np.default_system || (_np.systems && _np.systems[0]) || "main");
  renderAll();
  scheduleAutosave();
}

function onSystemPromptChange() {
  const t = getActiveTab();
  t.system = document.getElementById("selChannelSystem").value;
  scheduleAutosave();
}

function setChannelMode(mode) {
  const t = getActiveTab();
  t.mode = mode;
  renderActiveWorkspace();
  scheduleAutosave();
}

function addDayToActiveChannel() {
  const t = getActiveTab();
  const nextNum = t.days.length + 1;
  t.days.push(createEmptyDay(nextNum));
  t.activeDayIdx = t.days.length - 1;
  renderAll();
  scheduleAutosave();
}

function duplicateActiveDay() {
  const t = getActiveTab();
  const d = getActiveDay();
  const copy = JSON.parse(JSON.stringify(d));
  copy.dayNum = t.days.length + 1;
  t.days.push(copy);
  t.activeDayIdx = t.days.length - 1;
  renderAll();
  scheduleAutosave();
  toast(`Duplicated to Day ${copy.dayNum}!`);
}

function clearActiveDay() {
  const d = getActiveDay();
  d.title = "";
  d.rawPaste = "";
  d.stories = [];
  renderAll();
  scheduleAutosave();
  toast("Active Day cleared.", "warn");
}

// ---------------- STRUCTURED STORY CARDS ----------------
function addStoryCard() {
  const d = getActiveDay();
  d.stories.push({ title: "", idea: "", notes: "" });
  renderStoryCards();
  updateQueueSummary();
  scheduleAutosave();
}

function removeStoryCard(idx) {
  const d = getActiveDay();
  d.stories.splice(idx, 1);
  renderStoryCards();
  updateQueueSummary();
  scheduleAutosave();
}

function updateStoryCardField(idx, field, val) {
  const d = getActiveDay();
  if (d.stories[idx]) {
    d.stories[idx][field] = val;
    updateQueueSummary();
    scheduleAutosave();
  }
}

function renderStoryCards() {
  const d = getActiveDay();
  const wrap = document.getElementById("storyCardsContainer");
  if (!d || !d.stories.length) {
    wrap.innerHTML = "";
    return;
  }
  wrap.innerHTML = d.stories.map((s, idx) => `
    <div class="story-item">
      <div class="story-item-head">
        <span style="font-weight:700; font-size:12px; color:#67e8f9;">📖 Story ${idx + 1}</span>
        <button class="btn sm danger" onclick="removeStoryCard(${idx})">✕</button>
      </div>
      <div class="grid-2" style="margin-bottom:8px;">
        <input class="input" type="text" placeholder="Story ${idx + 1} Title..." value="${escapeAttr(s.title)}"
          oninput="updateStoryCardField(${idx}, 'title', this.value)" />
        <input class="input" type="text" placeholder="Optional Notes / Special Twist..." value="${escapeAttr(s.notes)}"
          oninput="updateStoryCardField(${idx}, 'notes', this.value)" />
      </div>
      <textarea class="textarea" style="min-height:70px;" placeholder="Story ${idx + 1} Plot / Idea..."
        oninput="updateStoryCardField(${idx}, 'idea', this.value)">${escapeHtml(s.idea)}</textarea>
    </div>
  `).join("");
}

// ---------------- SCENE COUNT & DAY FIELDS ----------------
function onSceneCountSelectChange() {
  const d = getActiveDay();
  d.sceneMode = document.getElementById("selSceneCount").value;
  document.getElementById("wrapCustomScenes").classList.toggle("hidden", d.sceneMode !== "custom");
  updateEstimateBox();
  scheduleAutosave();
}

function onDayFieldChange() {
  const d = getActiveDay();
  d.title = document.getElementById("inpDayTitle").value;
  d.customScenes = document.getElementById("inpCustomScenes").value;
  d.countScope = document.getElementById("selCountScope").value;
  d.rawPaste = document.getElementById("txtDayRawPaste").value;
  document.getElementById("badgeCharCount").textContent = `${d.rawPaste.length} chars`;
  updateEstimateBox();
  updateQueueSummary();
  renderTabsOnly();
  scheduleAutosave();
}

function getEffectiveSceneCount(preset, day) {
  if (day.sceneMode === "auto") return preset.default_scenes;
  if (day.sceneMode === "custom") return parseInt(day.customScenes || preset.default_scenes, 10) || preset.default_scenes;
  return parseInt(day.sceneMode, 10) || preset.default_scenes;
}

function updateEstimateBox() {
  const t = getActiveTab();
  const d = getActiveDay();
  const preset = getPreset(t.channel_id);
  const sc = getEffectiveSceneCount(preset, d);
  const sec = preset.default_clip_sec || 10;
  const mins = Math.round((sc * sec) / 60);
  document.getElementById("boxEstimate").textContent = `${mins}m est · ${sc} sc (${sec}s)`;
}

// ---------------- LOAD .TXT / .MD FILE ----------------
function triggerLoadTxt() {
  document.getElementById("fileLoadTxt").value = "";
  document.getElementById("fileLoadTxt").click();
}

function handleLoadTxtFile(ev) {
  const file = ev.target.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = () => {
    const d = getActiveDay();
    d.rawPaste = (d.rawPaste ? d.rawPaste + "\n\n" : "") + String(reader.result || "");
    document.getElementById("txtDayRawPaste").value = d.rawPaste;
    onDayFieldChange();
    toast(`Loaded ${file.name}!`);
  };
  reader.readAsText(file, "UTF-8");
}

// ---------------- REFERENCE IMAGES ----------------
function handleRefImages(ev) {
  const files = Array.from(ev.target.files || []);
  const scope = document.getElementById("selRefScope").value;
  const activeCh = getActiveTab().channel_id;
  files.forEach(file => {
    const reader = new FileReader();
    reader.onload = () => {
      STATE.references.push({ name: file.name, scope, channel_id: activeCh, data_url: reader.result });
      renderRefImages();
    };
    reader.readAsDataURL(file);
  });
  ev.target.value = "";
}

function removeRefImage(idx) {
  STATE.references.splice(idx, 1);
  renderRefImages();
}

function renderRefImages() {
  const wrap = document.getElementById("refImagesList");
  if (!STATE.references.length) { wrap.innerHTML = ""; return; }
  wrap.innerHTML = STATE.references.map((r, i) => `
    <div style="display:flex; align-items:center; gap:8px; padding:6px 10px; background:var(--bg-input); border:1px solid var(--border); border-radius:8px;">
      <img src="${r.data_url}" style="width:32px; height:32px; object-fit:cover; border-radius:5px;" />
      <div style="font-size:11.5px;">
        <div style="font-weight:700;">${escapeHtml(r.name)}</div>
        <div style="color:var(--text-muted);">${r.scope === "channel" ? "Channel Permanent" : "This Job"}</div>
      </div>
      <button class="btn sm danger" onclick="removeRefImage(${i})">✕</button>
    </div>
  `).join("");
}

// ---------------- RENDERING ----------------
function escapeHtml(s) {
  return String(s || "").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
}
function escapeAttr(s) { return escapeHtml(s).replace(/"/g, "&quot;"); }

function renderTabsOnly() {
  const chStrip = document.getElementById("channelTabsStrip");
  chStrip.innerHTML = STATE.tabs.map((t, i) => {
    const p = getPreset(t.channel_id);
    const filled = t.days.filter(isDayFilled).length;
    return `
      <div class="ch-tab ${i === STATE.activeTabIdx ? "active" : ""}" onclick="STATE.activeTabIdx=${i}; renderAll();">
        <span>${escapeHtml(p.name)}</span>
        <span class="mini-count">${filled}/${t.days.length}d</span>
      </div>
    `;
  }).join("") + `<button class="btn sm dashed" onclick="addChannelTab()">+ Add Channel</button>`;

  const t = getActiveTab();
  const dStrip = document.getElementById("dayTabsStrip");
  dStrip.innerHTML = t.days.map((d, i) => `
    <div class="day-pill ${i === t.activeDayIdx ? "active" : ""} ${isDayFilled(d) ? "filled" : ""}"
         onclick="getActiveTab().activeDayIdx=${i}; renderAll();">
      <span class="day-dot"></span>
      <span>Day ${d.dayNum}</span>
    </div>
  `).join("") + `<button class="btn sm dashed" onclick="addDayToActiveChannel()">+ Add Day</button>`;
}

function renderActiveWorkspace() {
  const t = getActiveTab();
  const d = getActiveDay();
  const p = getPreset(t.channel_id);

  document.getElementById("lblChannelIndex").textContent = `CHANNEL ${STATE.activeTabIdx + 1} OF ${STATE.tabs.length}`;
  const sel = document.getElementById("selChannelPreset");
  sel.innerHTML = STATE.presets.map(ch =>
    `<option value="${ch.id}" ${ch.id === t.channel_id ? "selected" : ""}>${escapeHtml(ch.name)} (${escapeHtml(ch.handle)}) — ${escapeHtml(ch.default_duration_label)}</option>`
  ).join("");

  document.getElementById("btnModeBreakdown").classList.toggle("active", t.mode === "Breakdown");
  document.getElementById("btnModePhase0").classList.toggle("active", t.mode === "Phase 0");

  document.getElementById("lblDayTitle").textContent = `${p.name.toUpperCase()} · DAY ${d.dayNum} OPTIONAL TITLE`;
  document.getElementById("lblDayTopic").textContent = `${p.name.toUpperCase()} · DAY ${d.dayNum} STORIES / TOPICS / OUTLINES`;
  document.getElementById("inpDayTitle").value = d.title || "";
  document.getElementById("selSceneCount").value = d.sceneMode || "auto";
  document.getElementById("inpCustomScenes").value = d.customScenes || "";
  document.getElementById("wrapCustomScenes").classList.toggle("hidden", d.sceneMode !== "custom");
  document.getElementById("selCountScope").value = d.countScope || "total_day";
  document.getElementById("txtDayRawPaste").value = d.rawPaste || "";
  document.getElementById("badgeCharCount").textContent = `${(d.rawPaste || "").length} chars`;
  document.getElementById("boxOutputsPreview").innerHTML =
    `<strong>${escapeHtml(p.name)} (${escapeHtml(p.cluster)}):</strong> ${escapeHtml(p.outputs_preview)}`;

  renderStoryCards();
  updateEstimateBox();
}

function updateQueueSummary() {
  let totalFilledDays = 0;
  const pills = STATE.tabs.map(t => {
    const p = getPreset(t.channel_id);
    const f = t.days.filter(isDayFilled).length;
    totalFilledDays += f;
    return `<span class="pill ${f > 0 ? "ready" : ""}">${escapeHtml(p.name)}: <strong>${f}</strong> Day(s)</span>`;
  });
  document.getElementById("queueSummaryPills").innerHTML = pills.join("");
  document.getElementById("badgeChannelSummary").textContent = `${STATE.tabs.length} Channel(s) · ${totalFilledDays} filled`;
  document.getElementById("lblSubmitHint").textContent = totalFilledDays > 0
    ? `Ready! ${totalFilledDays} filled Day(s) save honge aur Antigravity Chat command copy ke liye milegi.`
    : "Kam az kam 1 Channel ke Day 1 mein koi topic ya story likhein.";
}

function renderAll() {
  renderTabsOnly();
  renderActiveWorkspace();
  updateQueueSummary();
}

// ---------------- AUTOSAVE DRAFT ----------------
function scheduleAutosave() {
  if (STATE.settings.auto_save_draft === false) return;
  document.getElementById("badgeAutosave").textContent = "Saving...";
  clearTimeout(autosaveTimer);
  autosaveTimer = setTimeout(saveDraftNow, 700);
}

async function saveDraftNow() {
  const payload = {
    tabs: STATE.tabs,
    activeTabIdx: STATE.activeTabIdx,
    batch_label: document.getElementById("inpBatchLabel").value,
    extra_instructions: document.getElementById("inpExtraInstructions").value
  };
  const res = await apiPost("/api/draft/save", payload);
  if (res.ok) {
    document.getElementById("badgeAutosave").textContent = `Saved ${res.saved_at}`;
  }
}

// ---------------- FOLDER, DRIVES & SETTINGS ----------------
async function saveOutputFolderSetting() {
  const folder = document.getElementById("inpOutputFolder").value.trim();
  if (!folder) return;
  const res = await apiPost("/api/settings/save", { output_folder: folder });
  if (res.ok) { STATE.settings = res.settings; toast("Save folder permanently updated!"); }
}

async function browseOutputFolder() {
  const cur = document.getElementById("inpOutputFolder").value.trim();
  const res = await apiPost("/api/fs/browse", { path: cur });
  if (res.ok && res.path) {
    document.getElementById("inpOutputFolder").value = res.path;
    await saveOutputFolderSetting();
  } else {
    // Fallback to built-in Drives Explorer modal
    openDrivesModal();
  }
}

async function openFolderDirect() {
  const folder = document.getElementById("inpOutputFolder").value.trim();
  const res = await apiPost("/api/fs/open", { path: folder });
  if (!res.ok) toast("Could not open folder: " + (res.error || ""), "err");
}

async function openDrivesModal() {
  openModal("modalDrives");
  const dRes = await apiGet("/api/fs/drives");
  const row = document.getElementById("drivesButtonsRow");
  row.innerHTML = (dRes.drives || []).map(dr =>
    `<button class="btn sm cyan" onclick="explorerLoad('${escapeAttr(dr.path.replace(/\\/g, "\\\\"))}')">💾 ${escapeHtml(dr.label)} (${dr.free_gb} GB free)</button>`
  ).join("");
  const cur = document.getElementById("inpOutputFolder").value.trim();
  await explorerLoad(cur || (dRes.drives[0] ? dRes.drives[0].path : ""));
}

async function explorerLoad(pathStr) {
  const res = await apiGet("/api/fs/list?path=" + encodeURIComponent(pathStr || ""));
  STATE.explorerCurrent = res.current || "";
  STATE.explorerParent = res.parent || "";
  document.getElementById("inpExplorerPath").value = STATE.explorerCurrent;
  const list = document.getElementById("explorerList");
  if (!res.folders || !res.folders.length) {
    list.innerHTML = `<div class="fs-row" style="color:var(--text-dim);">No subfolders here.</div>`;
    return;
  }
  list.innerHTML = res.folders.map(f =>
    `<div class="fs-row" onclick="explorerLoad('${escapeAttr(f.path.replace(/\\/g, "\\\\"))}')"><span>📁 ${escapeHtml(f.name)}</span><span style="color:var(--text-dim);">Open →</span></div>`
  ).join("");
}

function explorerGoUp() {
  if (STATE.explorerParent) explorerLoad(STATE.explorerParent);
}

async function explorerCreateFolder() {
  const name = prompt("New folder name:");
  if (!name || !name.trim()) return;
  const res = await apiPost("/api/fs/mkdir", { parent: STATE.explorerCurrent, name: name.trim() });
  if (res.ok) { explorerLoad(res.path); toast("Folder created!"); }
  else toast(res.error || "Failed", "err");
}

async function confirmExplorerFolder() {
  document.getElementById("inpOutputFolder").value = STATE.explorerCurrent;
  await saveOutputFolderSetting();
  closeModal("modalDrives");
}

// ---------------- MODALS ----------------
async function openModal(id) {
  if (id === "modalPrompt") {
    const p = getPreset(getActiveTab().channel_id);
    document.getElementById("lblPromptModalTitle").textContent = `📜 ${p.name} — Master Scene Breakdown Prompt (.md)`;
    const res = await apiGet("/api/channel/prompt?id=" + encodeURIComponent(p.id));
    document.getElementById("txtChannelPromptEditor").value = res.prompt || "";
  }
  document.getElementById(id).classList.add("open");
}

function closeModal(id) {
  document.getElementById(id).classList.remove("open");
}

async function saveCustomChannel() {
  const name = document.getElementById("ccName").value.trim();
  if (!name) { toast("Channel name zaroori hai!", "err"); return; }
  const res = await apiPost("/api/channel/custom", {
    id: name.toLowerCase().replace(/[^a-z0-9]+/g, "_"),
    name,
    handle: document.getElementById("ccHandle").value.trim() || ("@" + name.replace(/\s+/g, "")),
    default_scenes: parseInt(document.getElementById("ccScenes").value || "120", 10),
    default_clip_sec: parseInt(document.getElementById("ccClip").value || "10", 10),
    word_cap: parseInt(document.getElementById("ccWordCap").value || "12", 10),
    system_prompt: document.getElementById("ccPrompt").value
  });
  if (res.ok) {
    STATE.presets = res.channels;
    addChannelTab(res.channel.id);
    closeModal("modalCustomChannel");
    toast(`Custom channel "${name}" saved!`);
  } else {
    toast(res.error || "Error saving channel", "err");
  }
}

async function saveChannelPromptFromModal() {
  const cid = getActiveTab().channel_id;
  const text = document.getElementById("txtChannelPromptEditor").value;
  const res = await apiPost("/api/channel/prompt/save", { channel_id: cid, prompt: text });
  if (res.ok) { closeModal("modalPrompt"); toast("Channel system prompt saved verbatim!"); }
}

async function saveSettingsFromModal() {
  const payload = {
    batch_size: parseInt(document.getElementById("setBatchSize").value, 10),
    default_mode: document.getElementById("setDefaultMode").value,
    agent_pipeline_enabled: document.getElementById("setAgent5").checked,
    filmmaker_mind_enabled: document.getElementById("setMindLayer").checked,
    auto_save_draft: document.getElementById("setAutosave").checked
  };
  const res = await apiPost("/api/settings/save", payload);
  if (res.ok) { STATE.settings = res.settings; closeModal("modalSettings"); toast("Settings saved permanently!"); }
}

// ---------------- SUBMIT JOB TO ANTIGRAVITY ----------------
async function submitJobToAntigravity() {
  const queue = [];
  for (const t of STATE.tabs) {
    const p = getPreset(t.channel_id);
    const filledDays = t.days.filter(isDayFilled).map(d => ({
      day_number: d.dayNum,
      title: d.title,
      target_scenes: getEffectiveSceneCount(p, d),
      duration_mode: (p.default_duration_mode || ((p.default_clip_sec || 10) >= 8 ? "10s" : "6s")),
      clip_duration_sec: p.default_clip_sec,
      count_scope: d.countScope,
      stories: d.stories,
      raw_paste: d.rawPaste
    }));
    if (filledDays.length > 0) {
      queue.push({
        channel_id: p.id,
        channel_name: p.name,
        handle: p.handle,
        cluster: p.cluster,
        system: t.system || "main",
        mode: t.mode,
        word_cap: p.word_cap,
        word_cap_10s: p.word_cap_10s || (p.mode_10s && p.mode_10s.word_cap) || 18,
        lighting_codes: p.lighting_codes,
        days: filledDays
      });
    }
  }
  if (!queue.length) {
    toast("Kam az kam 1 Channel ke Day 1 mein koi topic ya story likhein!", "warn");
    return;
  }

  const res = await apiPost("/api/job/submit", {
    batch_label: document.getElementById("inpBatchLabel").value.trim() || "Day_1",
    output_folder: document.getElementById("inpOutputFolder").value.trim(),
    channels_queue: queue,
    extra_instructions: document.getElementById("inpExtraInstructions").value.trim(),
    references: STATE.references
  });

  if (res.ok) {
    STATE.lastJobDir = res.job_dir;
    document.getElementById("boxTriggerCmd").textContent = res.trigger_command;
    document.getElementById("boxJobPathInfo").textContent = `Saved File: ${res.job_json}` + (res.auto_closing ? " · Server 2.5s mein cleanly close ho jayega." : "");
    openModal("modalSuccess");
    toast("job.json saved! Copy command to Antigravity Chat.");
  } else {
    toast(res.error || "Submit failed", "err");
  }
}

function openLastJobFolder() {
  if (STATE.lastJobDir) apiPost("/api/fs/open", { path: STATE.lastJobDir });
}

function copyTextEl(elId) {
  const txt = document.getElementById(elId).textContent;
  navigator.clipboard.writeText(txt).then(() => toast("Copied to clipboard!"));
}

// ---------------- GUI 2: REVIEW & QA DASHBOARD (UPGRADED) ----------------
async function refreshReviewJobs() {
  const res = await apiGet("/api/review/jobs");
  STATE.review.jobs = res.jobs || [];
  const sel = document.getElementById("selReviewJob");
  if (!STATE.review.jobs.length) {
    sel.innerHTML = `<option value="">No jobs found yet</option>`;
    return;
  }
  sel.innerHTML = STATE.review.jobs.map(j =>
    `<option value="${escapeAttr(j.path)}">${escapeHtml(j.job_id)} ${j.has_final ? "✅" : "⏳"} (${j.modified})</option>`
  ).join("");
  if (STATE.review.presetPath) {
    const match = STATE.review.jobs.find(j => j.path.toLowerCase() === STATE.review.presetPath.toLowerCase());
    if (match) sel.value = match.path;
    STATE.review.presetPath = "";
  }
  await loadSelectedReviewJob();
}

async function loadSelectedReviewJob() {
  const jpath = document.getElementById("selReviewJob").value;
  if (!jpath) return;
  const res = await apiGet("/api/review/load?path=" + encodeURIComponent(jpath));
  if (!res.ok) { toast(res.error || "Failed to load job", "err"); return; }
  STATE.review.currentJobDir = res.job_path;
  STATE.review.scenes = res.scenes || [];
  STATE.review.report = res.report || {};
  STATE.review.showAllScenes = false;
  STATE.review.flagged = {};
  document.getElementById("cntFlagged").textContent = "0";
  document.getElementById("boxOverlayText").textContent = res.overlay_sheet || "No editor_overlay_sheet.txt found yet.";
  document.getElementById("boxVOText").textContent = res.voiceover_script || "No elevenlabs_dialogue.txt found yet.";
  document.getElementById("boxReportJson").textContent = JSON.stringify(res.report || {}, null, 2);

  // Story filter dropdown
  const storyIds = [...new Set(STATE.review.scenes.map(s => s.story_id).filter(Boolean))];
  const sf = document.getElementById("selStoryFilter");
  if (sf) {
    sf.innerHTML = `<option value="">All Stories (${storyIds.length})</option>` +
      storyIds.map(sid => `<option value="${escapeAttr(sid)}">${escapeHtml(sid)}</option>`).join("");
  }

  // Metrics & Rhythm Heatmap Row (read strictly from report.json!)
  const rep = res.report || {};
  const status = rep.status || (STATE.review.scenes.length ? "READY" : "WAITING");
  const statusClass = status === "PASS" ? "ready" : (status === "FAIL" ? "danger" : "zero-api");
  const metrics = rep.metrics || {};
  document.getElementById("reviewMetricsRow").innerHTML = `
    <span class="pill ${statusClass}">Status: ${escapeHtml(status)}</span>
    <span class="pill ready">Scenes: ${escapeHtml(rep.total_scenes ?? STATE.review.scenes.length)}</span>
    <span class="pill">Errors: ${escapeHtml(rep.error_count ?? "—")}</span>
    <span class="pill">Warnings: ${escapeHtml(rep.warning_count ?? "—")}</span>
    <span class="pill agent5">ECU %: ${escapeHtml(metrics.ecu_percent ?? rep.ecu_percent ?? "—")}</span>
    <span class="pill">Silent Beats: ${escapeHtml(metrics.silent_beats ?? rep.silent_beats ?? "—")}</span>
    <span class="pill">Max Chars/Frame: ${escapeHtml(metrics.max_chars_per_frame ?? rep.max_chars_per_frame ?? "—")}</span>
    <span class="pill zero-api">Word-Cap Pass: ${escapeHtml(metrics.word_cap_pass_percent ?? "—")}</span>
    <span class="pill ready">Rule #0: ${escapeHtml(rep.master_integrity_status ?? "—")}</span>
  `;

  // Story-wise status cards
  const storiesWrap = document.getElementById("reviewStoriesRow");
  const sArr = rep.stories || [];
  if (storiesWrap) {
    storiesWrap.innerHTML = sArr.map(st => {
      const ok = st.status === "PASS";
      const badRatio = (st.bad_ratio_percent !== null && st.bad_ratio_percent !== undefined)
        ? ` · Bad Ratio: ${escapeHtml(st.bad_ratio_percent)}%` : "";
      return `
        <div class="scene-card" style="margin:0; border-color:${ok ? 'rgba(16,185,129,0.45)' : 'rgba(244,63,94,0.5)'};">
          <div style="display:flex; justify-content:space-between; align-items:center; gap:6px;">
            <strong style="font-size:12.5px;">${escapeHtml(st.story_id || "")} ${escapeHtml(st.story_title || "")}</strong>
            <span class="pill ${ok ? 'ready' : ''}" style="${ok ? '' : 'color:#fda4af; border-color:rgba(244,63,94,0.5);'}">${escapeHtml(st.status)}</span>
          </div>
          <div style="font-size:11.5px; color:var(--text-muted); margin-top:4px;">
            ${escapeHtml(st.channel_id || "")} · ${escapeHtml(st.actual_scenes)}/${escapeHtml(st.expected_scenes)} sc · Err ${escapeHtml(st.errors)} · Warn ${escapeHtml(st.warnings)}${badRatio}
          </div>
        </div>
      `;
    }).join("");
  }

  // Download links row
  const dlWrap = document.getElementById("reviewDownloadsRow");
  const files = res.available_files || [];
  if (dlWrap) {
    dlWrap.innerHTML = files.length
      ? `<span class="field-label" style="margin:0;">DOWNLOADS:</span>` + files.map(f => {
          const url = `/api/review/download?path=${encodeURIComponent(res.job_path)}&file=${encodeURIComponent(f.key)}`;
          return `<a class="btn sm cyan" style="text-decoration:none;" href="${url}">⬇️ ${escapeHtml(f.key)}</a>`;
        }).join("")
      : "";
  }
  renderReviewScenes();
}

function switchReviewTab(tab) {
  ["scenes", "overlay", "vo", "report"].forEach(t => {
    document.getElementById("revPanel" + t.charAt(0).toUpperCase() + t.slice(1)).classList.toggle("hidden", t !== tab);
    document.getElementById("tabRev" + t.charAt(0).toUpperCase() + t.slice(1)).classList.toggle("primary", t === tab);
  });
}

function renderReviewScenes() {
  const q = (document.getElementById("inpSearchScenes").value || "").toLowerCase();
  const sFilter = document.getElementById("selStoryFilter") ? document.getElementById("selStoryFilter").value : "";
  const wrap = document.getElementById("revPanelScenes");
  const list = STATE.review.scenes.filter(s => {
    if (sFilter && s.story_id !== sFilter) return false;
    if (q && !JSON.stringify(s).toLowerCase().includes(q)) return false;
    return true;
  });
  if (!list.length) {
    wrap.innerHTML = `<div class="scene-card" style="color:var(--text-muted);">No scenes found matching filter in <code>final/scenes.jsonl</code>.</div>`;
    return;
  }
  const limit = STATE.review.showAllScenes ? list.length : 120;
  const shown = list.slice(0, limit);
  let html = shown.map((s, idx) => {
    const sid = s.story_id || "s01";
    const num = s.scene_number || s.scene || (idx + 1);
    const key = `${sid}#${num}`;
    const title = s.title || s.scene_title || "Scene";
    const dlg = s.dialogue || s.spoken_dialogue || "";
    const spk = s.speaker || "";
    const cam = s.camera_flow || s.camera || "";
    const lit = s.lighting_preset || "";
    const flagged = STATE.review.flagged[key];
    return `
      <div class="scene-card">
        <div class="scene-card-head">
          <div>
            <strong>${escapeHtml(sid.toUpperCase())} · Scene ${escapeHtml(num)} — ${escapeHtml(title)}</strong>
            <span style="font-size:11px; color:var(--text-muted); margin-left:8px;">${escapeHtml(s.timecode || "")} ${lit ? "· " + escapeHtml(lit) : ""} ${s.energy_meter ? "· " + escapeHtml(s.energy_meter) : ""}</span>
          </div>
          <button class="btn sm ${flagged ? "amber" : ""}" onclick="toggleFlagScene('${escapeAttr(sid)}', '${escapeAttr(num)}')">
            ${flagged ? "🚩 Flagged" : "🏳️ Flag"}
          </button>
        </div>
        ${cam ? `<div style="font-size:12px; color:#67e8f9; margin-bottom:4px;">🎥 ${escapeHtml(cam)}</div>` : ""}
        ${s.action ? `<div style="font-size:12.5px; color:#cbd5e1; margin-bottom:4px;">${escapeHtml(s.action)}</div>` : ""}
        ${dlg ? `<div style="font-size:13px; color:#fef08a;">💬 ${spk ? `<b>${escapeHtml(spk)}:</b> ` : ""}${escapeHtml(dlg)} <span style="font-size:11px; color:var(--text-muted);">(${escapeHtml(s.word_count ?? "")}w)</span></div>` : `<div style="font-size:12px; color:#a78bfa;">🔇 [SILENT BEAT — 0 WORDS]</div>`}
        ${s.editor_overlay && s.editor_overlay !== "NONE" ? `<div style="font-size:11.5px; color:#86efac; margin-top:4px;">🏷️ Overlay: ${escapeHtml(s.editor_overlay)}</div>` : ""}
        ${flagged ? `<div style="font-size:11.5px; color:#fcd34d; margin-top:4px;">✏️ Note: ${escapeHtml(flagged.instruction)}</div>` : ""}
      </div>
    `;
  }).join("");
  if (list.length > limit) {
    html += `<div style="text-align:center; padding:10px;"><button class="btn cyan" onclick="STATE.review.showAllScenes=true; renderReviewScenes();">Show All ${list.length} Scenes (currently showing ${shown.length})</button></div>`;
  }
  wrap.innerHTML = html;
}

function toggleFlagScene(storyId, num) {
  const key = `${storyId}#${num}`;
  if (STATE.review.flagged[key]) {
    delete STATE.review.flagged[key];
  } else {
    const note = prompt(`${storyId.toUpperCase()} Scene ${num} mein kya change chahiye?`, "Make reaction funnier + add Face-Zoom");
    if (note === null) return;
    STATE.review.flagged[key] = { story_id: storyId, scene: String(num), instruction: note || "Polish scene" };
  }
  document.getElementById("cntFlagged").textContent = String(Object.keys(STATE.review.flagged).length);
  renderReviewScenes();
}

function openRevisionModal() {
  const entries = Object.values(STATE.review.flagged);
  document.getElementById("revisionListWrap").innerHTML = entries.length
    ? entries.map(e => `<div class="scene-card"><strong>${escapeHtml(e.story_id.toUpperCase())} Scene ${escapeHtml(e.scene)}:</strong> ${escapeHtml(e.instruction)}</div>`).join("")
    : `<div style="font-size:12px; color:var(--text-muted);">Koi specific scene flag nahi ki — aap neeche manual story/range bhi likh sakte hain.</div>`;
  openModal("modalRevision");
}

async function submitRevisions() {
  const list = Object.values(STATE.review.flagged);
  const mStory = document.getElementById("revManualStory") ? document.getElementById("revManualStory").value.trim() : "";
  const mRange = document.getElementById("revManualRange").value.trim();
  const mNote = document.getElementById("revManualNote").value.trim();
  if (mRange && mNote) list.push({ story_id: mStory || "s01", scene: mRange, instruction: mNote });
  if (!list.length) { toast("Kam az kam 1 revision add karein.", "warn"); return; }

  const res = await apiPost("/api/review/revision", {
    job_dir: STATE.review.currentJobDir,
    action: "revise",
    revisions: list
  });
  if (res.ok) {
    closeModal("modalRevision");
    document.getElementById("boxTriggerCmd").textContent = res.trigger_command;
    document.getElementById("boxJobPathInfo").textContent = `Saved Revision: ${res.revision_json}`;
    openModal("modalSuccess");
  }
}

async function approveCurrentJob() {
  if (!STATE.review.currentJobDir) return;
  const note = prompt("Approve note (optional):", "Approved — ready for production!");
  if (note === null) return;
  const res = await apiPost("/api/review/revision", {
    job_dir: STATE.review.currentJobDir,
    action: "approve",
    note: note,
    revisions: []
  });
  if (res.ok) toast("Job APPROVED! Saved to revision.json.");
}

function openReviewJobFolder() {
  if (STATE.review.currentJobDir) apiPost("/api/fs/open", { path: STATE.review.currentJobDir });
}

window.addEventListener("DOMContentLoaded", initApp);
"""


# -----------------------------------------------------------------------------
# FULL HTML ASSEMBLER
# -----------------------------------------------------------------------------
def build_html_app() -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Slow English Scene Breakdown System — Antigravity Studio</title>
  <style>{APP_CSS}</style>
</head>
<body>
{APP_HTML_BODY}
<script>{APP_JS}</script>
</body>
</html>"""


# -----------------------------------------------------------------------------
# LOCALHOST SERVER & CLI ENTRYPOINT
# -----------------------------------------------------------------------------
def find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main():
    mode = "collect"
    review_dir = ""
    stay_open = False
    no_browser = False
    for a in sys.argv[1:]:
        al = a.lower()
        if al == "--stay-open":
            stay_open = True
        elif al == "--no-browser":
            no_browser = True
        elif al in ("collect", "review"):
            mode = al
        else:
            review_dir = a

    SERVER_STATE["mode"] = mode
    SERVER_STATE["review_job_dir"] = review_dir
    SERVER_STATE["stay_open"] = stay_open

    port = find_free_port()
    url = f"http://127.0.0.1:{port}/"
    server = HTTPServer(("127.0.0.1", port), StudioRequestHandler)
    SERVER_STATE["server_ref"] = server

    print("===================================================================", flush=True)
    print("  ANTIGRAVITY SCENE BREAKDOWN SYSTEM — LOCALHOST GUI (v1.0)", flush=True)
    print(f"  Mode: {mode.upper()} | URL: {url}", flush=True)
    print(f"  Workspace: {BASE_DIR}", flush=True)
    print("  Zero-API · Zero-Swarm · Strict UTF-8 · 127.0.0.1 Only", flush=True)
    print("===================================================================", flush=True)

    if not no_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[GUI_CLOSED] Server stopped cleanly.", flush=True)
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
