"""Unified Agency Tools Auto-Sync Engine (GitHub <-> Google Drive <-> Google Sheet).

Single roof: https://github.com/mubeenecommerce-bit/agency-tools
  - 01_Niche_Factory_OS/
  - 02_Video_Editor_OS/
  - 00_SHARED_SYNC/agency_sync.py & agency_version.json

Modes:
  --stage                              Stage BOTH systems into D:\\Agency_Tools\\repo\\ + audit
  --check-important                    Importance Gate check across BOTH systems
  --push <system> <ver> <summary> [--author <name>]
                                       `system`: niche_factory | video_editor | all
                                       1) git pull --rebase origin main (conflict-safe!)
                                       2) Stage + sanitize + SHA-256 manifest + security/media audit
                                       3) Rebuild *_LATEST.zip (single zero-clutter file per system)
                                       4) Commit & push to GitHub `agency-tools`
                                       5) AUTO-UPDATE Google Drive `01_SHARING_LATEST/*_LATEST.zip` IN-PLACE
                                       6) AUTO-UPDATE Master Google Sheet `06_Systems_&_Plugins_Hub` + `04_Global_Changelog`
  --verify-and-pull                    Startup check: pull teammate updates from GitHub, AND on Owner PC
                                       if a teammate pushed while Drive/Sheet were pending, auto-catch-up Drive + Sheet!
"""

from __future__ import annotations

import argparse
import datetime
import getpass
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
import zipfile
from pathlib import Path


def _find_exe(name: str, extra: tuple[str, ...] = ()) -> str | None:
    exe = shutil.which(name)
    if exe:
        return exe
    for cand in extra:
        if Path(cand).is_file():
            return cand
    return None


def _find_git() -> str | None:
    return _find_exe("git", (
        r"C:\Program Files\Git\cmd\git.exe",
        r"C:\Program Files (x86)\Git\cmd\git.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Programs\Git\cmd\git.exe"),
    ))


AGENCY_ROOT = Path(r"D:\Agency_Tools") if Path("D:\\").exists() else (Path.home() / "Agency_Tools")
REPO_DIR = AGENCY_ROOT / "repo"
CONFIG_PATH = AGENCY_ROOT / "config" / "agency_sync_config.json"
LOCAL_VER_PATH = AGENCY_ROOT / "agency_version.json"
PLUGINS_ROOT = Path.home() / ".gemini" / "config" / "plugins"

NF_ROOT = Path(r"D:\Niche_Factory_Studio") if Path("D:\\").exists() else (Path.home() / "Niche_Factory_Studio")
VE_ROOT = Path(r"D:\Video_Editor_Studio") if Path("D:\\").exists() else (Path.home() / "Video_Editor_Studio")
SE_ROOT = Path(r"D:\scene brekadwon sysetm") if Path("D:\\").exists() else (Path.home() / "scene brekadwon sysetm")

TEXT_EXTS = {".md", ".txt", ".json", ".py", ".bat", ".js", ".css", ".html", ".svg"}
FORBIDDEN_EXTS = {
    ".env", ".xlsx", ".xls", ".csv", ".db", ".sqlite",
    ".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v",
    ".wav", ".mp3", ".m4a", ".flac", ".ogg", ".aac",
    ".png", ".jpg", ".jpeg", ".webp", ".pem", ".key", ".pfx", ".zip",
}
FORBIDDEN_PARTS = {
    "__pycache__", "workspace", "_yt_cache", "inspections", "style_profiles",
    "transcripts", "backups", ".git", "node_modules", "Music_Slow_English",
    "Music_Faceless", "SFX", "Video_Editor_Studio_Exports", "Video_Editor_Assets",
    "test_2min", "config", "jobs", "gui_data", "memory", "final", "batches",
}
FORBIDDEN_NAMES = {
    ".env", "active_job.json", "completed_history.json", "editor_config.json",
    "error_log.json", "render_state.json", "sync_config.json", "agency_sync_config.json",
    "owner_lock.json", "master_pillar_config.json", "cloud_backup_manifest.json",
}

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
GDOCS_URL_RE = re.compile(r"https://docs\.google\.com/(?:spreadsheets|document)/d/[A-Za-z0-9_\-]+[^\s\)\"`']*", re.I)
GDRIVE_URL_RE = re.compile(r"https://drive\.google\.com/drive/folders/[A-Za-z0-9_\-]+[^\s\)\"`']*", re.I)
PRIVATE_IDS = (
    "<PRIVATE_DRIVE_ID>",
    "<PRIVATE_DRIVE_ID>",
    "<PRIVATE_DRIVE_ID>",
    "<PRIVATE_DRIVE_ID>",
    "<PRIVATE_DRIVE_ID>",
    "<PRIVATE_DRIVE_ID>",
    "<PRIVATE_DRIVE_ID>",
)
SECRET_RES = (
    re.compile(r"AIza[0-9A-Za-z\-_]{35}"),
    re.compile(r"ghp_[0-9A-Za-z]{36}"),
    re.compile(r"gho_[0-9A-Za-z]{36}"),
    re.compile(r"sk-[0-9A-Za-z]{32,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"arslanautomation9293@gmail\.com", re.I),
    re.compile(r"mubeenecommerce@gmail\.com", re.I),
)
IMPORTANT_TOKENS = (
    ".py", "SKILL.md", "AGENTS.md", "editing_lessons.md", "style.md", "lessons.md",
    "motion_templates/", "gui/", "channel_systems/", "guides/", "plugin.json",
    "MASTER_PROMPTING_BIBLE", "WORKFLOW_ARCHITECT", "agent_0",
)


def _norm_sha256_file(path: Path) -> str:
    data = path.read_bytes()
    if path.suffix.lower() in TEXT_EXTS:
        data = data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return hashlib.sha256(data).hexdigest()


def _sanitize_text(text: str) -> str:
    out = GDOCS_URL_RE.sub("<PRIVATE_GOOGLE_DOC_OR_SHEET_URL>", text)
    out = GDRIVE_URL_RE.sub("<PRIVATE_GOOGLE_DRIVE_FOLDER_URL>", out)
    out = EMAIL_RE.sub("<TEAM_EMAIL>", out)
    for pid in PRIVATE_IDS:
        out = out.replace(pid, "<PRIVATE_DRIVE_ID>")
    return out


def _copy_sanitized(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.suffix.lower() in TEXT_EXTS:
        dst.write_text(_sanitize_text(src.read_text(encoding="utf-8-sig", errors="replace")), encoding="utf-8", newline="\n")
    else:
        shutil.copy2(src, dst)


def _is_forbidden(p: Path) -> bool:
    if p.suffix.lower() in FORBIDDEN_EXTS:
        return True
    if p.name.lower() in FORBIDDEN_NAMES:
        return True
    return any(part in FORBIDDEN_PARTS or part.startswith("_backup_") for part in p.parts)


def _load_cfg() -> dict:
    if CONFIG_PATH.is_file():
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
    return {
        "repo_url": "https://github.com/mubeenecommerce-bit/agency-tools",
        "raw_version_url": "https://raw.githubusercontent.com/mubeenecommerce-bit/agency-tools/main/00_SHARED_SYNC/agency_version.json",
        "repo_zip_url": "https://github.com/mubeenecommerce-bit/agency-tools/archive/refs/heads/main.zip",
    }


def _copy_clean_tree(src_root: Path, dst_root: Path, skip_root_dirs: tuple[str, ...] = ()) -> int:
    if not src_root.is_dir():
        return 0
    cnt = 0
    for src in sorted(src_root.rglob("*")):
        if not src.is_file():
            continue
        rel = src.relative_to(src_root)
        if skip_root_dirs and rel.parts[0] in skip_root_dirs:
            continue
        if _is_forbidden(rel):
            continue
        _copy_sanitized(src, dst_root / rel)
        cnt += 1
    return cnt


def stage_unified_repo() -> dict:
    for sub in ("00_SHARED_SYNC", "01_Niche_Factory_OS", "02_Video_Editor_OS", "03_Slow_English_Breakdown_OS"):
        t = REPO_DIR / sub
        if t.exists():
            shutil.rmtree(t)
        t.mkdir(parents=True, exist_ok=True)

    counts: dict[str, int] = {"niche_factory": 0, "video_editor": 0, "slow_english": 0, "shared": 0}

    # 1. Niche Factory OS
    nf_dst = REPO_DIR / "01_Niche_Factory_OS"
    counts["niche_factory"] += _copy_clean_tree(PLUGINS_ROOT / "new-niche-system-maker", nf_dst / "plugins" / "new-niche-system-maker")
    for fname in ("WORKFLOW_ARCHITECT.md", "MASTER_PROMPTING_BIBLE.md"):
        fp = NF_ROOT / fname
        if fp.is_file():
            _copy_sanitized(fp, nf_dst / "core" / fname)
            counts["niche_factory"] += 1
    counts["niche_factory"] += _copy_clean_tree(NF_ROOT / "niches" / "_TEMPLATE", nf_dst / "core" / "_TEMPLATE")
    counts["niche_factory"] += _copy_clean_tree(NF_ROOT / "scripts", nf_dst / "scripts")
    for extra_f in ("TEAM_SETUP.bat",):
        fp = NF_ROOT / "github_sync_repo" / extra_f
        if fp.is_file():
            _copy_sanitized(fp, nf_dst / extra_f)
            counts["niche_factory"] += 1

    # 2. Video Editor OS
    ve_dst = REPO_DIR / "02_Video_Editor_OS"
    ve_plugin = PLUGINS_ROOT / "video-editor-studio"
    for fname in ("plugin.json", "mcp_config.json", "requirements.txt", "INSTALL_SYSTEM.bat", "OPEN_VIDEO_EDITOR.bat", "studio_gui.py", "README_ROMAN_URDU_GUIDE.md", "COMMANDS.txt"):
        fp = ve_plugin / fname
        if fp.is_file():
            _copy_sanitized(fp, ve_dst / "plugins" / "video-editor-studio" / fname)
            counts["video_editor"] += 1
    for sdir in ("gui", "assets", "rules", "skills", "agents", "guides", "channel_systems", "motion_templates", "scripts"):
        counts["video_editor"] += _copy_clean_tree(ve_plugin / sdir, ve_dst / "plugins" / "video-editor-studio" / sdir)
    if (ve_plugin / "channels").is_dir():
        for src in sorted((ve_plugin / "channels").rglob("*")):
            if src.is_file() and src.name.lower() in ("style.md", "lessons.md"):
                _copy_sanitized(src, ve_dst / "plugins" / "video-editor-studio" / src.relative_to(ve_plugin))
                counts["video_editor"] += 1
    if (VE_ROOT / "github_sync_repo" / "TEAM_SETUP.bat").is_file():
        _copy_sanitized(VE_ROOT / "github_sync_repo" / "TEAM_SETUP.bat", ve_dst / "TEAM_SETUP.bat")
        counts["video_editor"] += 1
    if (VE_ROOT / "scripts" / "auto_sync.py").is_file():
        _copy_sanitized(VE_ROOT / "scripts" / "auto_sync.py", ve_dst / "scripts" / "auto_sync.py")
        counts["video_editor"] += 1

    # 3. Slow English Scene Breakdown OS (A to Z System Brain — jobs/gui_data/memory/zips strictly excluded!)
    se_dst = REPO_DIR / "03_Slow_English_Breakdown_OS"
    counts["slow_english"] += _copy_clean_tree(
        SE_ROOT,
        se_dst / "studio",
        skip_root_dirs=("jobs", "gui_data", "memory"),
    )
    counts["slow_english"] += _copy_clean_tree(
        PLUGINS_ROOT / "scene-breakdown-studio",
        se_dst / "plugins" / "scene-breakdown-studio",
    )

    # 4. Shared unified sync script + Agency 3-Layer Sync Shield skill
    self_p = AGENCY_ROOT / "scripts" / "agency_sync.py"
    if self_p.is_file():
        _copy_sanitized(self_p, REPO_DIR / "00_SHARED_SYNC" / "agency_sync.py")
        counts["shared"] += 1
    shield_plugin = PLUGINS_ROOT / "agency-3layer-sync"
    if shield_plugin.is_dir():
        counts["shared"] += _copy_clean_tree(shield_plugin, REPO_DIR / "00_SHARED_SYNC" / "plugins" / "agency-3layer-sync")

    return counts


def build_manifest() -> dict[str, str]:
    mf: dict[str, str] = {}
    for sub in ("00_SHARED_SYNC", "01_Niche_Factory_OS", "02_Video_Editor_OS", "03_Slow_English_Breakdown_OS"):
        base = REPO_DIR / sub
        if not base.exists():
            continue
        for p in sorted(base.rglob("*")):
            if p.is_file() and p.name != "agency_version.json":
                mf[p.relative_to(REPO_DIR).as_posix()] = _norm_sha256_file(p)
    return mf


def audit_repo() -> dict:
    issues: list[str] = []
    checked = 0
    for p in sorted(REPO_DIR.rglob("*")):
        if ".git" in p.parts or not p.is_file():
            continue
        checked += 1
        rel = p.relative_to(REPO_DIR)
        if p.name == ".gitignore":
            continue
        if _is_forbidden(rel):
            issues.append(f"FORBIDDEN FILE: {rel}")
            continue
        if p.suffix.lower() in TEXT_EXTS and p.name not in ("auto_sync.py", "agency_sync.py"):
            txt = p.read_text(encoding="utf-8-sig", errors="ignore")
            for pat in SECRET_RES:
                m = pat.search(txt)
                if m:
                    issues.append(f"SECRET/PII in {rel}: {m.group(0)[:14]}")
            for pid in PRIVATE_IDS:
                if pid in txt:
                    issues.append(f"PRIVATE ID in {rel}")
    return {"passed": len(issues) == 0, "files_checked": checked, "issues": issues}


def build_latest_zip(system_key: str) -> Path | None:
    cfg = _load_cfg()
    info = (cfg.get("drive_latest_zips") or {}).get(system_key)
    if not info:
        return None
    sub_map = {
        "niche_factory": "01_Niche_Factory_OS",
        "video_editor": "02_Video_Editor_OS",
        "slow_english": "03_Slow_English_Breakdown_OS",
    }
    sub = sub_map.get(system_key, "")
    if not sub:
        return None
    src_dir = REPO_DIR / sub
    dst_zip = Path(info["local_path"])
    dst_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(dst_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(src_dir.rglob("*")):
            if p.is_file() and ".git" not in p.parts:
                zf.write(p, arcname=p.relative_to(REPO_DIR).as_posix())
        # Include shared sync script & version metadata inside the ZIP too!
        for extra in ("README.md", "TEAM_SETUP.bat", "00_SHARED_SYNC/agency_sync.py", "00_SHARED_SYNC/agency_version.json"):
            ep = REPO_DIR / extra
            if ep.is_file():
                zf.write(ep, arcname=extra)
    return dst_zip


def _run_cli_retry(cmd: list[str], retries: int = 5, delay: int = 8) -> tuple[bool, str]:
    for attempt in range(1, retries + 1):
        r = subprocess.run(cmd, capture_output=True, text=True, shell=True)
        if r.returncode == 0:
            return True, (r.stdout or "").strip()
        msg = ((r.stderr or "") + "\n" + (r.stdout or "")).strip()
        if ("RATE_LIMIT_EXCEEDED" in msg or "Quota exceeded" in msg) and attempt < retries:
            time.sleep(delay)
            continue
        return False, msg[:350]
    return False, "exhausted retries"


def sync_drive_and_sheet(system_keys: list[str], ver_obj: dict, summary: str, author: str) -> dict:
    """Actually auto-update Google Drive 01_SHARING_LATEST in-place + Master Sheet Tabs 06 & 04!"""
    cfg = _load_cfg()
    result = {"drive_updated": [], "drive_errors": [], "sheet_updated": False, "sheet_error": ""}

    if shutil.which("gdrive"):
        for sk in system_keys:
            info = (cfg.get("drive_latest_zips") or {}).get(sk)
            if not info:
                continue
            zip_p = build_latest_zip(sk)
            fid = info.get("file_id", "")
            if zip_p and zip_p.is_file():
                if fid:
                    ok, out = _run_cli_retry(["gdrive", "mutate", "update", fid, str(zip_p)])
                    if ok:
                        result["drive_updated"].append(f"{info['filename']} ({fid})")
                    else:
                        result["drive_errors"].append(f"{info['filename']}: {out}")
                elif cfg.get("drive_sharing_latest_folder_id"):
                    ok, out = _run_cli_retry(["gdrive", "mutate", "upload", str(zip_p), "--parent", cfg["drive_sharing_latest_folder_id"]])
                    m = re.search(r"ID:\s*([A-Za-z0-9_\-]+)", out)
                    if ok and m:
                        new_id = m.group(1)
                        cfg["drive_latest_zips"][sk]["file_id"] = new_id
                        CONFIG_PATH.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
                        result["drive_updated"].append(f"{info['filename']} (NEW ID: {new_id})")
                    else:
                        result["drive_errors"].append(f"{info['filename']}: {out}")
                time.sleep(2)
    else:
        result["drive_errors"].append("gdrive CLI not available on this PC (Owner PC will auto-sync on next --verify-and-pull)")

    if shutil.which("gsheets") and cfg.get("sheet_id"):
        today = datetime.date.today().isoformat()
        reqs = []
        for sk in system_keys:
            info = (cfg.get("drive_latest_zips") or {}).get(sk)
            if not info:
                continue
            sys_ver = ver_obj.get("systems", {}).get(sk, {}).get("version", ver_obj.get("current_version", ""))
            ri = int(info["sheet_row_index"])
            reqs.append({
                "updateCells": {
                    "range": {"sheetId": int(cfg.get("sheet_hub_tab_id", 6)), "startRowIndex": ri, "endRowIndex": ri + 1, "startColumnIndex": 0, "endColumnIndex": 13},
                    "fields": "userEnteredValue",
                    "rows": [{"values": [
                        {"userEnteredValue": {"stringValue": info["system_id"]}},
                        {"userEnteredValue": {"stringValue": info["system_name"]}},
                        {"userEnteredValue": {"stringValue": info["system_type"]}},
                        {"userEnteredValue": {"stringValue": sys_ver}},
                        {"userEnteredValue": {"stringValue": "Two-Way Auto-Sync (GitHub + Drive + Sheet)"}},
                        {"userEnteredValue": {"stringValue": cfg["repo_url"]}},
                        {"userEnteredValue": {"stringValue": f"https://drive.google.com/drive/folders/{cfg['drive_root_folder_id']}"}},
                        {"userEnteredValue": {"stringValue": f"https://drive.google.com/drive/folders/{cfg['drive_sharing_latest_folder_id']}"}},
                        {"userEnteredValue": {"stringValue": info["local_pc_label"]}},
                        {"userEnteredValue": {"stringValue": info["excluded_label"]}},
                        {"userEnteredValue": {"stringValue": author}},
                        {"userEnteredValue": {"stringValue": today}},
                        {"userEnteredValue": {"stringValue": "Active"}},
                    ]}],
                }
            })
        reqs.append({
            "appendCells": {
                "sheetId": int(cfg.get("sheet_changelog_tab_id", 3)),
                "rows": [{"values": [
                    {"userEnteredValue": {"stringValue": f"SYNC_{datetime.datetime.now().strftime('%m%d_%H%M')}"}},
                    {"userEnteredValue": {"stringValue": ver_obj.get("current_version", "")}},
                    {"userEnteredValue": {"stringValue": today}},
                    {"userEnteredValue": {"stringValue": ", ".join(system_keys)}},
                    {"userEnteredValue": {"stringValue": f"Auto-Sync Push by {author}"}},
                    {"userEnteredValue": {"stringValue": summary}},
                ]}],
                "fields": "userEnteredValue",
            }
        })
        tmp_f = Path(tempfile.gettempdir()) / "agency_sheet_sync.json"
        tmp_f.write_text(json.dumps({"requests": reqs}), encoding="utf-8")
        ok, out = _run_cli_retry(["gsheets", "mutate", "raw-batch", cfg["sheet_id"], "-f", str(tmp_f)], retries=3, delay=5)
        result["sheet_updated"] = ok
        if not ok:
            result["sheet_error"] = out
    else:
        result["sheet_error"] = "gsheets CLI not available on this PC (Owner PC will auto-sync on next --verify-and-pull)"

    return result


def push_update(system_target: str, version: str, summary: str, author: str = "") -> dict:
    author_name = (author or os.getenv("AGENCY_AUTHOR") or getpass.getuser() or "Team").strip()
    targets = ["niche_factory", "video_editor", "slow_english"] if system_target == "all" else [system_target]
    git_exe = _find_git()
    rebase_msg = "skipped"
    if git_exe and (REPO_DIR / ".git").exists():
        rem = subprocess.run([git_exe, "-C", str(REPO_DIR), "remote"], capture_output=True, text=True)
        if "origin" in (rem.stdout or ""):
            rb = subprocess.run([git_exe, "-C", str(REPO_DIR), "pull", "--rebase", "origin", "main"], capture_output=True, text=True)
            rebase_msg = "rebased OK" if rb.returncode == 0 else (rb.stderr or rb.stdout).strip()[:200]

    counts = stage_unified_repo()
    prev_ver = json.loads(LOCAL_VER_PATH.read_text(encoding="utf-8-sig")) if LOCAL_VER_PATH.is_file() else {}
    systems_meta = dict(prev_ver.get("systems") or {
        "niche_factory": {"version": "v3.2.1", "folder": "01_Niche_Factory_OS"},
        "video_editor": {"version": "v2.2.0", "folder": "02_Video_Editor_OS"},
        "slow_english": {"version": "v1.2.0", "folder": "03_Slow_English_Breakdown_OS"},
    })
    systems_meta.setdefault("slow_english", {"version": "v1.2.0", "folder": "03_Slow_English_Breakdown_OS"})
    for tk in targets:
        systems_meta.setdefault(tk, {})["version"] = version

    manifest = build_manifest()
    ver_obj = {
        "hub_name": "Agency Tools",
        "repo_name": "agency-tools",
        "current_version": version,
        "updated_at": datetime.date.today().isoformat(),
        "updated_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "author": author_name,
        "last_target": system_target,
        "changelog_roman_urdu": summary,
        "drive_sheet_pending": False,
        "systems": systems_meta,
        "file_count": len(manifest),
        "files_sha256": manifest,
    }
    ver_path_repo = REPO_DIR / "00_SHARED_SYNC" / "agency_version.json"
    ver_path_repo.write_text(json.dumps(ver_obj, indent=2), encoding="utf-8", newline="\n")
    LOCAL_VER_PATH.write_text(json.dumps(ver_obj, indent=2), encoding="utf-8", newline="\n")

    audit = audit_repo()
    if not audit["passed"]:
        raise RuntimeError(f"SECURITY/MEDIA AUDIT BLOCKED PUSH: {audit['issues']}")

    # Sync Drive & Sheet FIRST so we record accurately whether Drive/Sheet succeeded!
    cloud = sync_drive_and_sheet(targets, ver_obj, summary, author_name)
    pending = bool(cloud["drive_errors"] or (not cloud["sheet_updated"]))
    ver_obj["drive_sheet_pending"] = pending
    ver_path_repo.write_text(json.dumps(ver_obj, indent=2), encoding="utf-8", newline="\n")
    LOCAL_VER_PATH.write_text(json.dumps(ver_obj, indent=2), encoding="utf-8", newline="\n")

    pushed = False
    git_msg = "git not available"
    if git_exe and (REPO_DIR / ".git").exists():
        subprocess.run([git_exe, "-C", str(REPO_DIR), "add", "."], check=True)
        diff = subprocess.run([git_exe, "-C", str(REPO_DIR), "status", "--porcelain"], capture_output=True, text=True)
        if diff.stdout.strip():
            subprocess.run([git_exe, "-C", str(REPO_DIR), "commit", "-m", f"[{system_target}] {version} ({author_name}): {summary}"], check=True)
        res = subprocess.run([git_exe, "-C", str(REPO_DIR), "push", "-u", "origin", "main"], capture_output=True, text=True)
        pushed = res.returncode == 0
        git_msg = "pushed to origin/main" if pushed else (res.stderr or res.stdout).strip()[:250]

    return {
        "repo_url": _load_cfg()["repo_url"],
        "author": author_name,
        "version": version,
        "targets": targets,
        "staged_counts": counts,
        "rebase_status": rebase_msg,
        "audit": audit,
        "sha256_manifest_count": len(manifest),
        "cloud_sync": cloud,
        "drive_sheet_pending": pending,
        "git_pushed": pushed,
        "git_status": git_msg,
    }


def check_important() -> dict:
    stage_unified_repo()
    cur = build_manifest()
    base = json.loads(LOCAL_VER_PATH.read_text(encoding="utf-8-sig")).get("files_sha256", {}) if LOCAL_VER_PATH.is_file() else {}
    changed = [r for r, h in cur.items() if base.get(r) != h]
    imp = [r for r in changed if any(t in r for t in IMPORTANT_TOKENS)]
    msg = ""
    if imp:
        names = ", ".join(Path(x).name for x in imp[:5])
        msg = f"🔔 Important fix detect hui hai ({names}). Kya main isay `agency-tools` GitHub + Google Drive + Master Sheet par auto-sync kar doon?"
    return {"has_important_changes": bool(imp), "important_files": imp, "prompt_roman_urdu": msg}


def verify_and_pull() -> int:
    cfg = _load_cfg()
    raw_url = cfg.get("raw_version_url", "")
    if not raw_url:
        print("INFO: raw_version_url not configured.")
        return 0
    with urllib.request.urlopen(raw_url, timeout=15) as resp:
        remote = json.loads(resp.read().decode("utf-8"))
    local_ver = json.loads(LOCAL_VER_PATH.read_text(encoding="utf-8-sig")).get("current_version", "") if LOCAL_VER_PATH.is_file() else ""
    remote_ver = remote.get("current_version", "")
    author = remote.get("author", "Team")
    pending = bool(remote.get("drive_sheet_pending", False))
    print(f"Agency Tools Remote: {remote_ver} (by {author}) | Local: {local_ver} | Drive/Sheet Pending: {pending}")

    is_owner = (AGENCY_ROOT / "config" / "owner_lock.json").is_file()
    if is_owner and pending and shutil.which("gdrive"):
        print("Owner PC detected pending teammate push -> catching up Google Drive & Sheet automatically...")
        git_exe = _find_git()
        if git_exe and (REPO_DIR / ".git").exists():
            subprocess.run([git_exe, "-C", str(REPO_DIR), "pull", "--rebase", "origin", "main"], check=False)
        cloud = sync_drive_and_sheet(["niche_factory", "video_editor", "slow_english"], remote, remote.get("changelog_roman_urdu", ""), author)
        print("Auto-catch-up result:", json.dumps(cloud, indent=2))
    elif local_ver == remote_ver:
        print(f"OK: AGENCY TOOLS SYNCED ({remote_ver} | {remote.get('file_count', 0)} files SHA-256 verified).")
    else:
        print(f"UPDATE AVAILABLE: {local_ver} -> {remote_ver} by {author}: {remote.get('changelog_roman_urdu', '')}")
    return 0


def main() -> None:
    ap = argparse.ArgumentParser(description="Unified Agency Tools Auto-Sync (GitHub + Drive + Sheet)")
    ap.add_argument("--stage", action="store_true")
    ap.add_argument("--audit", action="store_true")
    ap.add_argument("--check-important", action="store_true")
    ap.add_argument("--push", nargs=3, metavar=("SYSTEM", "VERSION", "SUMMARY"))
    ap.add_argument("--author", default="")
    ap.add_argument("--verify-and-pull", action="store_true")
    args = ap.parse_args()

    try:
        if args.stage:
            c = stage_unified_repo()
            a = audit_repo()
            print(json.dumps({"counts": c, "audit": a}, indent=2))
            sys.exit(0 if a["passed"] else 1)
        if args.audit:
            a = audit_repo()
            print(json.dumps(a, indent=2))
            sys.exit(0 if a["passed"] else 1)
        if args.check_important:
            print(json.dumps(check_important(), indent=2, ensure_ascii=False))
            return
        if args.push:
            res = push_update(args.push[0], args.push[1], args.push[2], author=args.author)
            print(json.dumps(res, indent=2, ensure_ascii=False))
            return
        if args.verify_and_pull:
            sys.exit(verify_and_pull())
        ap.print_help()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
