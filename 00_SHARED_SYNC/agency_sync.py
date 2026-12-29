"""Agency 3-Layer Sync Shield Engine v2.0 (Mandatory Sign-In + Auto-Save + Audit Log + All 4 Systems).

Unified Systems inside https://github.com/mubeenecommerce-bit/agency-tools :
  - 01_Niche_Factory_OS/           (new-niche-system-maker)
  - 02_Video_Editor_OS/            (video-editor-studio)
  - 03_Slow_English_Breakdown_OS/  (scene-breakdown-studio)
  - 04_YT_Growth_Strategist_OS/    (yt-agency-intelligence)
  - 00_SHARED_SYNC/                (agency_sync.py + agency_version.json + agency-3layer-sync plugin)

Modes:
  --onboarding         MANDATORY First-Run Check on ANY PC:
                       1) Forces Google Drive & Google Sheets sign-in check (shows exact steps if missing!)
                       2) Auto-downloads `agency_sync_config.json` from Drive `00_BOOTSTRAP_CONFIG`
                          (ZERO manual ID pasting by Owner!)
                       3) Checks optional GitHub Collaborator sign-in (`gh auth status`)
                       4) Saves detected user email + PC hostname to local `user_profile.json`
  --whoami             Prints signed-in Google email, GitHub login, PC hostname & sync health.
  --stage              Stage & sanitize all 4 systems into repo/ + run strict media/secret audit.
  --check-important    Importance Gate across all 4 systems (ignores local/runtime/media files).
  --push <sys> <ver> <summary> [--author <name>] [--email <email>]
                       `sys`: niche_factory | video_editor | slow_english | yt_growth | all
                       Layer 1 (Clean/Audit/Rebase/SHA-256)
                       Layer 2 (GitHub `agency-tools` push — OR Drive Inbox fallback if no GitHub push!)
                       Layer 3 (Drive `01_SHARING_LATEST` in-place ZIP + Sheet `06` + `04` + `07_Team_Change_Audit_Log` with email!)
  --verify-and-pull    Startup sync:
                       - Non-Owner PC: ACTUALLY downloads & applies updated files from GitHub ZIP!
                       - Owner PC: Checks pending teammate pushes AND Drive `05_TEAM_INBOX_UPDATES/`!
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
import socket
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


def _find_gh() -> str | None:
    return _find_exe("gh", (
        r"C:\Program Files\GitHub CLI\gh.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Programs\GitHub CLI\gh.exe"),
    ))


AGENCY_ROOT = Path(r"D:\Agency_Tools") if Path("D:\\").exists() else (Path.home() / "Agency_Tools")
REPO_DIR = AGENCY_ROOT / "repo"
CONFIG_DIR = AGENCY_ROOT / "config"
CONFIG_PATH = CONFIG_DIR / "agency_sync_config.json"
USER_PROFILE_PATH = CONFIG_DIR / "user_profile.json"
APPLIED_INBOX_PATH = CONFIG_DIR / "applied_inbox.json"
LOCAL_VER_PATH = AGENCY_ROOT / "agency_version.json"
PLUGINS_ROOT = Path.home() / ".gemini" / "config" / "plugins"

NF_ROOT = Path(r"D:\Niche_Factory_Studio") if Path("D:\\").exists() else (Path.home() / "Niche_Factory_Studio")
VE_ROOT = Path(r"D:\Video_Editor_Studio") if Path("D:\\").exists() else (Path.home() / "Video_Editor_Studio")
SE_ROOT = Path(r"D:\scene brekadwon sysetm") if Path("D:\\").exists() else (Path.home() / "scene brekadwon sysetm")
CODE_STUDIO_ROOT = Path(r"D:\Code_Video_Studio_OS") if Path("D:\\").exists() else (Path.home() / "Code_Video_Studio_OS")
GWS_TOKEN_PATH = Path.home() / ".gemini" / "google_workspace_persistent" / "token.json"
GWS_SCOPES = [
    "https://www.googleapis.com/auth/drive",
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/documents",
]

SYSTEM_SUBDIRS = {
    "niche_factory": "01_Niche_Factory_OS",
    "faceless_editor": "02A_Faceless_Editor_OS",
    "slow_english_editor": "02B_Slow_English_Editor_OS",
    "slow_english": "03_Slow_English_Breakdown_OS",
    "yt_growth": "04_YT_Growth_Strategist_OS",
    "slow_english_prompting": "05_Slow_English_Prompting_OS",
    "code_niche_studio": "06_Code_Niche_Clone_Studio_OS",
}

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
    "data", "exports", "imports", "reports", "vault", "video_cache", "snapshots",
    "system_upgrade_v2", "chromium_runtime", "ffmpeg_bin", "projects", "assets_bank",
    "github_repos", "drive_kits", "prompting_backups", "visual_audits_html",
    "smoke_test", "motion_cache_prerendered",
}
FORBIDDEN_NAMES = {
    ".env", "active_job.json", "completed_history.json", "editor_config.json",
    "error_log.json", "render_state.json", "sync_config.json", "agency_sync_config.json",
    "owner_lock.json", "user_profile.json", "master_pillar_config.json", "cloud_backup_manifest.json",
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
    # HARD OWNER-ONLY JARVIS LEAK BLOCKER
    re.compile(r"owner_secret_vault\.json", re.I),
)
IMPORTANT_TOKENS = (
    ".py", "SKILL.md", "AGENTS.md", "editing_lessons.md", "style.md", "lessons.md",
    "motion_templates/", "gui/", "channel_systems/", "guides/", "plugin.json",
    "MASTER_PROMPTING_BIBLE", "WORKFLOW_ARCHITECT", "agent_0", "01_", "02_", "03_", "04_", "05_",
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


def _load_cfg() -> dict:
    if CONFIG_PATH.is_file():
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
    return {
        "repo_url": "https://github.com/mubeenecommerce-bit/agency-tools",
        "raw_version_url": "https://raw.githubusercontent.com/mubeenecommerce-bit/agency-tools/main/00_SHARED_SYNC/agency_version.json",
        "repo_zip_url": "https://github.com/mubeenecommerce-bit/agency-tools/archive/refs/heads/main.zip",
    }


def _load_user_profile() -> dict:
    if USER_PROFILE_PATH.is_file():
        try:
            return json.loads(USER_PROFILE_PATH.read_text(encoding="utf-8-sig"))
        except Exception:
            pass
    return {}


def _get_persistent_google_creds():
    """Load & auto-refresh global persistent Google Workspace OAuth credentials (token.json)."""
    if not GWS_TOKEN_PATH.is_file():
        return None
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials

        creds = Credentials.from_authorized_user_file(str(GWS_TOKEN_PATH), GWS_SCOPES)
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
            tmp = GWS_TOKEN_PATH.with_suffix(".json.tmp")
            tmp.write_text(creds.to_json(), encoding="utf-8")
            tmp.replace(GWS_TOKEN_PATH)
        if creds and creds.valid:
            return creds
    except Exception:
        return None
    return None


def _drive_upload_or_update(local_path: Path, parent_id: str = "", file_id: str = "", remote_name: str = "") -> tuple[bool, str, str]:
    """Upload or update in-place via Persistent Drive API v3 (CLI fallback if token.json missing).
    Returns: (ok, file_id, message)
    """
    creds = _get_persistent_google_creds()
    if creds is not None:
        try:
            from googleapiclient.discovery import build
            from googleapiclient.http import MediaFileUpload

            svc = build("drive", "v3", credentials=creds, cache_discovery=False)
            mime = "application/zip" if local_path.suffix.lower() == ".zip" else "application/json"
            media = MediaFileUpload(str(local_path), mimetype=mime, resumable=True)
            if file_id:
                res = svc.files().update(fileId=file_id, media_body=media, fields="id,name,size").execute()
                return True, str(res.get("id", file_id)), f"updated {res.get('name', local_path.name)}"
            body: dict = {"name": remote_name or local_path.name}
            if parent_id:
                body["parents"] = [parent_id]
            res = svc.files().create(body=body, media_body=media, fields="id,name,size").execute()
            new_id = str(res.get("id", ""))
            return True, new_id, f"uploaded {res.get('name', local_path.name)} (ID: {new_id})"
        except Exception as exc:
            return False, file_id, str(exc)[:300]

    # CLI fallback
    if not shutil.which("gdrive"):
        return False, file_id, "Neither persistent token.json nor gdrive CLI available"
    if file_id:
        ok, out = _run_cli_retry(["gdrive", "mutate", "update", file_id, str(local_path)])
        return ok, file_id, out
    ok, out = _run_cli_retry(["gdrive", "mutate", "upload", str(local_path), "--parent", parent_id])
    m = re.search(r"ID:\s*([A-Za-z0-9_\-]+)", out)
    return ok, (m.group(1) if m else ""), out


def _sheets_batch_update(spreadsheet_id: str, requests: list[dict]) -> tuple[bool, str]:
    """Execute Sheets batchUpdate via Persistent Sheets API v4 (CLI fallback if token.json missing)."""
    creds = _get_persistent_google_creds()
    if creds is not None:
        try:
            from googleapiclient.discovery import build

            svc = build("sheets", "v4", credentials=creds, cache_discovery=False)
            svc.spreadsheets().batchUpdate(spreadsheetId=spreadsheet_id, body={"requests": requests}).execute()
            return True, "sheets_api_v4_ok"
        except Exception as exc:
            return False, str(exc)[:300]
    if not shutil.which("gsheets"):
        return False, "Neither persistent token.json nor gsheets CLI available"
    tmp_f = Path(tempfile.gettempdir()) / "agency_sheet_sync.json"
    tmp_f.write_text(json.dumps({"requests": requests}), encoding="utf-8")
    return _run_cli_retry(["gsheets", "mutate", "raw-batch", spreadsheet_id, "-f", str(tmp_f)], retries=3, delay=5)


def detect_identities() -> dict:
    """Detect Google Drive/Sheets status via persistent OAuth first (CLI fallback), GitHub login, and PC hostname."""
    prof = _load_user_profile()
    drive_ok = False
    sheets_ok = False
    gh_user = ""
    detected_email = os.getenv("AGY_ACCOUNT") or prof.get("email") or ""

    creds = _get_persistent_google_creds()
    if creds is not None:
        try:
            from googleapiclient.discovery import build

            drv = build("drive", "v3", credentials=creds, cache_discovery=False)
            about = drv.about().get(fields="user(emailAddress)").execute()
            drive_ok = True
            sheets_ok = True
            oauth_email = ((about.get("user") or {}).get("emailAddress") or "").strip()
            if oauth_email:
                detected_email = oauth_email
        except Exception:
            pass

    if not drive_ok and shutil.which("gdrive"):
        ok, out = _run_cli_retry(["gdrive", "readonly", "quota"], retries=2, delay=4)
        drive_ok = ok
        if ok and not detected_email:
            em_m = EMAIL_RE.search(out)
            if em_m:
                detected_email = em_m.group(0)
    if not sheets_ok and shutil.which("gsheets"):
        cfg = _load_cfg()
        if cfg.get("sheet_id"):
            ok, _ = _run_cli_retry(["gsheets", "readonly", "list-sheets", cfg["sheet_id"]], retries=2, delay=4)
            sheets_ok = ok
        else:
            ok, _ = _run_cli_retry(["gsheets", "--version"], retries=1, delay=1)
            sheets_ok = ok

    gh_exe = _find_gh()
    if gh_exe:
        r = subprocess.run([gh_exe, "auth", "status"], capture_output=True, text=True)
        txt = (r.stdout or "") + "\n" + (r.stderr or "")
        if r.returncode == 0:
            m = re.search(r"account\s+([A-Za-z0-9_\-]+)", txt)
            gh_user = m.group(1) if m else "signed_in"

    return {
        "drive_signed_in": drive_ok,
        "sheets_signed_in": sheets_ok,
        "auth_mode": "persistent_oauth" if creds is not None and drive_ok else "cli",
        "github_user": gh_user,
        "user_email": detected_email or "unknown@needs-profile",
        "pc_hostname": socket.gethostname(),
        "os_user": getpass.getuser(),
        "config_present": CONFIG_PATH.is_file(),
    }


def run_onboarding(email_override: str = "", name_override: str = "") -> int:
    """Mandatory First-Run Sign-In Gate + Auto-Fetch Bootstrap Config from Google Drive!"""
    ident = detect_identities()
    if email_override:
        ident["user_email"] = email_override.strip()

    print("=" * 72)
    print("  AGENCY 3-LAYER SYNC SHIELD — MANDATORY ONBOARDING & SIGN-IN CHECK")
    print("=" * 72)
    print(f"PC: {ident['pc_hostname']} | User: {name_override or ident['os_user']} | Email: {ident['user_email']}")
    print(f"Google Drive  : {'OK (Signed In)' if ident['drive_signed_in'] else 'NOT SIGNED IN (REQUIRED!)'}")
    print(f"Google Sheets : {'OK (Signed In)' if ident['sheets_signed_in'] else 'NOT SIGNED IN (REQUIRED!)'}")
    print(f"GitHub (gh)   : {('OK (' + ident['github_user'] + ')') if ident['github_user'] else 'Not signed in (Optional — Drive Inbox fallback active!)'}")

    if not ident["drive_signed_in"] or not ident["sheets_signed_in"]:
        print("\n[STOP — ACTION REQUIRED]")
        print("Bina Google Drive & Google Sheets sign-in ke Auto-Save / Backend Log kaam nahi karega!")
        print("1. Antigravity Plugins Manager kholein -> Google Drive (gdrive) aur Google Sheets (gsheets) par Sign In karein.")
        print("2. Mubeen bhai se apni Google email ko `00_FACELESS_AGENCY_MASTER` + `AGENCY_MASTER_PILLAR_SHEET` par Editor share karwayein.")
        print("3. Sign-in ke baad dobara chalayein: python D:\\Agency_Tools\\scripts\\agency_sync.py --onboarding")
        return 2

    # Auto-fetch agency_sync_config.json from Google Drive if missing locally!
    if not CONFIG_PATH.is_file():
        print("\nLocal agency_sync_config.json missing — Google Drive `00_BOOTSTRAP_CONFIG` se auto-fetch kar raha hoon...")
        ok, out = _run_cli_retry(["gdrive", "readonly", "search", "--name-exact", "agency_sync_config.json", "--json"], retries=3, delay=5)
        if ok and out:
            try:
                hits = json.loads(out)
                if hits:
                    fid = hits[0]["id"]
                    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
                    dok, _ = _run_cli_retry(["gdrive", "readonly", "download", fid, "--out", str(CONFIG_PATH)], retries=3, delay=5)
                    if dok and CONFIG_PATH.is_file():
                        print("OK: agency_sync_config.json Google Drive se AUTO-DOWNLOAD ho gayi! (Zero manual ID pasting!)")
                    else:
                        print("WARN: Found config on Drive but download failed — check Editor/Reader permission.")
                else:
                    print("WARN: `agency_sync_config.json` not visible in your Drive. Share `00_FACELESS_AGENCY_MASTER` with your email.")
            except Exception as exc:
                print("WARN: Bootstrap search parse error:", exc)

    # Save local user profile (never uploaded!)
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    USER_PROFILE_PATH.write_text(json.dumps({
        "email": ident["user_email"],
        "author_name": (name_override or _load_user_profile().get("author_name") or ident["os_user"]),
        "pc_hostname": ident["pc_hostname"],
        "github_user": ident["github_user"],
        "onboarded_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }, indent=2), encoding="utf-8")

    print("\nOK: ONBOARDING COMPLETE! Auto-Save + Audit Log backend ready hai.")
    return 0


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
    for sub in ("00_SHARED_SYNC", *SYSTEM_SUBDIRS.values()):
        t = REPO_DIR / sub
        if t.exists():
            shutil.rmtree(t)
        t.mkdir(parents=True, exist_ok=True)

    counts = {k: 0 for k in (*SYSTEM_SUBDIRS.keys(), "shared")}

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
    if (NF_ROOT / "github_sync_repo" / "TEAM_SETUP.bat").is_file():
        _copy_sanitized(NF_ROOT / "github_sync_repo" / "TEAM_SETUP.bat", nf_dst / "TEAM_SETUP.bat")
        counts["niche_factory"] += 1

    # 2A. Faceless Editor Studio v12.0 (Track A — Pure Code, Zero Blender, 100% Isolated)
    fe_dst = REPO_DIR / "02A_Faceless_Editor_OS"
    fe_plugin = PLUGINS_ROOT / "faceless-editor-studio"
    if fe_plugin.is_dir():
        for fname in ("plugin.json", "mcp_config.json", "mcp_server.py"):
            fp = fe_plugin / fname
            if fp.is_file():
                _copy_sanitized(fp, fe_dst / "plugins" / "faceless-editor-studio" / fname)
                counts["faceless_editor"] += 1
        for sdir in ("gui", "assets", "rules", "skills", "agents", "guides", "channel_systems", "channel_edit_skills", "motion_templates", "motion_templates_v10", "database", "scripts"):
            counts["faceless_editor"] += _copy_clean_tree(fe_plugin / sdir, fe_dst / "plugins" / "faceless-editor-studio" / sdir)

    # 2B. Slow English Video Editor v12.0 (Track B — Isolated Family & Kids Lip-Sync Studio)
    see_dst = REPO_DIR / "02B_Slow_English_Editor_OS"
    see_plugin = PLUGINS_ROOT / "slow-english-video-editor"
    if see_plugin.is_dir():
        for fname in ("plugin.json", "mcp_config.json", "mcp_server.py"):
            fp = see_plugin / fname
            if fp.is_file():
                _copy_sanitized(fp, see_dst / "plugins" / "slow-english-video-editor" / fname)
                counts["slow_english_editor"] += 1
        for sdir in ("gui", "assets", "rules", "skills", "channel_systems", "overlays_slow_english", "database", "scripts"):
            counts["slow_english_editor"] += _copy_clean_tree(see_plugin / sdir, see_dst / "plugins" / "slow-english-video-editor" / sdir)

    # 3. Slow English Scene Breakdown OS (exclude runtime + forensic audit folders)
    se_dst = REPO_DIR / "03_Slow_English_Breakdown_OS"
    counts["slow_english"] += _copy_clean_tree(SE_ROOT, se_dst / "studio", skip_root_dirs=("jobs", "gui_data", "memory", "system_upgrade_v2"))
    counts["slow_english"] += _copy_clean_tree(PLUGINS_ROOT / "scene-breakdown-studio", se_dst / "plugins" / "scene-breakdown-studio")

    # 4. YT Growth Strategist OS (System Brain ONLY — zero .env/data/exports/memory/reports/vault!)
    yt_dst = REPO_DIR / "04_YT_Growth_Strategist_OS"
    yt_plugin = PLUGINS_ROOT / "yt-agency-intelligence"
    for fname in ("plugin.json", "mcp_config.json", "main.py", "PROJECT_STATE.md", "README.md", ".env.example"):
        fp = yt_plugin / fname
        if fp.is_file():
            _copy_sanitized(fp, yt_dst / "plugins" / "yt-agency-intelligence" / fname)
            counts["yt_growth"] += 1
    for sdir in ("agents", "assets", "gui", "rules", "scripts", "skills"):
        counts["yt_growth"] += _copy_clean_tree(yt_plugin / sdir, yt_dst / "plugins" / "yt-agency-intelligence" / sdir)

    # 5. Slow English Prompting Maker OS v5.0 (Pure-White Zero-Counting + Progress Report)
    sep_dst = REPO_DIR / "05_Slow_English_Prompting_OS"
    counts["slow_english_prompting"] += _copy_clean_tree(
        PLUGINS_ROOT / "prompting-maker-system",
        sep_dst / "plugins" / "prompting-maker-system",
        skip_root_dirs=("workspace", "prompting_backups", "backups"),
    )
    counts["slow_english_prompting"] += _copy_clean_tree(
        PLUGINS_ROOT / "progress-report",
        sep_dst / "plugins" / "progress-report",
    )

    # 6. Coding Niches Clone & Pure-Code Video Studio OS v14.0 (System Brain ONLY — zero binaries/media!)
    cn_dst = REPO_DIR / "06_Code_Niche_Clone_Studio_OS"
    counts["code_niche_studio"] += _copy_clean_tree(
        PLUGINS_ROOT / "code-niche-clone-studio",
        cn_dst / "plugins" / "code-niche-clone-studio",
    )
    if CODE_STUDIO_ROOT.is_dir():
        top_skill = CODE_STUDIO_ROOT / "SKILL_12_PURE_CODE_VIDEO_MAKER_OS_v11.md"
        if top_skill.is_file():
            _copy_sanitized(top_skill, cn_dst / "studio" / top_skill.name)
            counts["code_niche_studio"] += 1
        for sdir in ("director_studio", "gui", "knowledge_base", "scripts", "style_packs"):
            counts["code_niche_studio"] += _copy_clean_tree(CODE_STUDIO_ROOT / sdir, cn_dst / "studio" / sdir)
        for vfile in ("VAULT_INDEX.json", "SKILL_AUDIT_REPORT.md", "code_mcps_status.json"):
            vf = CODE_STUDIO_ROOT / "skills_vault" / vfile
            if vf.is_file():
                dst_vf = cn_dst / "studio" / "skills_vault" / vfile
                _copy_sanitized(vf, dst_vf)
                if vfile == "code_mcps_status.json":
                    try:
                        mc_obj = json.loads(dst_vf.read_text(encoding="utf-8"))
                        if isinstance(mc_obj.get("active_mcps"), list):
                            mc_obj["active_mcps"] = [m for m in mc_obj["active_mcps"] if "jarvis" not in str(m).lower()]
                        dst_vf.write_text(json.dumps(mc_obj, indent=2), encoding="utf-8", newline="\n")
                    except Exception:
                        pass
                counts["code_niche_studio"] += 1
        fv_dst = cn_dst / "studio" / "scripts" / "finalize_vault.py"
        if fv_dst.is_file():
            fv_lines = [ln for ln in fv_dst.read_text(encoding="utf-8").splitlines() if "jarvis" not in ln.lower()]
            fv_dst.write_text("\n".join(fv_lines) + "\n", encoding="utf-8", newline="\n")
        counts["code_niche_studio"] += _copy_clean_tree(
            CODE_STUDIO_ROOT / "skills_vault" / "curated_skills",
            cn_dst / "studio" / "skills_vault" / "curated_skills",
        )
        cat_f = CODE_STUDIO_ROOT / "templates_100" / "CATALOG_100_TEMPLATES.json"
        if cat_f.is_file():
            _copy_sanitized(cat_f, cn_dst / "studio" / "templates_100" / cat_f.name)
            counts["code_niche_studio"] += 1

    # 5. Shared unified sync script + Cloud-GPU Pre-Flight Shield + Agency 3-Layer Sync Shield plugin
    for shared_py in ("agency_sync.py", "preflight_cloud_gpu_gate.py", "cloud_first_render_router.py", "laptop_light_shield.py"):
        self_p = AGENCY_ROOT / "scripts" / shared_py
        if self_p.is_file():
            dst_p = REPO_DIR / "00_SHARED_SYNC" / shared_py
            _copy_sanitized(self_p, dst_p)
            if shared_py == "agency_sync.py":
                _owner_priv = (
                )
                lines = [ln for ln in dst_p.read_text(encoding="utf-8").splitlines() if not any(t in ln for t in _owner_priv)]
                dst_p.write_text("\n".join(lines) + "\n", encoding="utf-8")
            counts["shared"] += 1
    shield_plugin = PLUGINS_ROOT / "agency-3layer-sync"
    if shield_plugin.is_dir():
        counts["shared"] += _copy_clean_tree(shield_plugin, REPO_DIR / "00_SHARED_SYNC" / "plugins" / "agency-3layer-sync")

    return counts


def build_manifest() -> dict[str, str]:
    mf: dict[str, str] = {}
    for sub in ("00_SHARED_SYNC", *SYSTEM_SUBDIRS.values()):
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
    dynamic_secret_ids: list[str] = list(PRIVATE_IDS)
    if jarvis_vault.exists():
        try:
            jv = json.loads(jarvis_vault.read_text(encoding="utf-8-sig"))
            for jk in ("jarvis_vault_folder", "jarvis_sheet", "jarvis_bible_doc"):
                jid = (jv.get(jk) or {}).get("id")
                if jid and jid not in dynamic_secret_ids:
                    dynamic_secret_ids.append(jid)
        except Exception:
            pass
    for p in sorted(REPO_DIR.rglob("*")):
        if ".git" in p.parts or not p.is_file():
            continue
        checked += 1
        rel = p.relative_to(REPO_DIR)
        if p.name in (".gitignore", ".env.example"):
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
            for pid in dynamic_secret_ids:
                if pid in txt:
                    issues.append(f"PRIVATE ID in {rel}")
    return {"passed": len(issues) == 0, "files_checked": checked, "issues": issues}


def build_latest_zip(system_key: str) -> Path | None:
    cfg = _load_cfg()
    info = (cfg.get("drive_latest_zips") or {}).get(system_key)
    sub = SYSTEM_SUBDIRS.get(system_key)
    if not info or not sub:
        return None
    src_dir = REPO_DIR / sub
    dst_zip = Path(info["local_path"])
    dst_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(dst_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(src_dir.rglob("*")):
            if p.is_file() and ".git" not in p.parts:
                zf.write(p, arcname=p.relative_to(REPO_DIR).as_posix())
        for extra in ("README.md", "TEAM_SETUP.bat", "00_SHARED_SYNC/agency_sync.py", "00_SHARED_SYNC/agency_version.json"):
            ep = REPO_DIR / extra
            if ep.is_file():
                zf.write(ep, arcname=extra)
    return dst_zip


def _upload_bootstrap_config(cfg: dict) -> dict:
    """Keep private ID-only bootstrap config (NO passwords/tokens!) synced to Drive `00_BOOTSTRAP_CONFIG`."""
    bfolder = cfg.get("drive_bootstrap_config_folder_id", "")
    if not bfolder:
        return {"ok": False, "reason": "bootstrap folder missing"}
    fid = cfg.get("drive_bootstrap_config_file_id", "")
    ok, res_id, msg = _drive_upload_or_update(CONFIG_PATH, parent_id=bfolder, file_id=fid)
    if ok and not fid and res_id:
        cfg["drive_bootstrap_config_file_id"] = res_id
        CONFIG_PATH.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
        _drive_upload_or_update(CONFIG_PATH, parent_id=bfolder, file_id=res_id)
        return {"ok": True, "file_id": res_id, "new": True}
    return {"ok": ok, "file_id": res_id, "out": msg}


def append_audit_log_sheet(
    cfg: dict,
    system_key: str,
    version: str,
    user_email: str,
    author: str,
    action: str,
    changed_files: str,
    summary: str,
    gh_status: str,
    drive_status: str,
) -> tuple[bool, str]:
    if not cfg.get("sheet_id"):
        return False, "sheet_id not configured"
    now_utc = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    today = datetime.date.today().isoformat()
    log_id = f"LOG_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"
    tab_id = int(cfg.get("sheet_audit_tab_id", 1712101739))
    row_vals = [
        log_id, now_utc, today, system_key, version, user_email, author,
        socket.gethostname(), action, changed_files[:400], summary[:400],
        gh_status[:120], drive_status[:120], "LOGGED_OK",
    ]
    reqs = [{
        "appendCells": {
            "sheetId": tab_id,
            "rows": [{"values": [{"userEnteredValue": {"stringValue": str(v)}} for v in row_vals]}],
            "fields": "userEnteredValue",
        }
    }]
    return _sheets_batch_update(cfg["sheet_id"], reqs)


def sync_drive_and_sheet(
    system_keys: list[str],
    ver_obj: dict,
    summary: str,
    author: str,
    user_email: str,
    changed_files: list[str],
    gh_status: str,
    inbox_fallback: bool = False,
) -> dict:
    cfg = _load_cfg()
    result = {"drive_updated": [], "drive_errors": [], "sheet_updated": False, "audit_logged": False, "sheet_error": ""}

    for sk in system_keys:
        info = (cfg.get("drive_latest_zips") or {}).get(sk)
        if not info:
            continue
        zip_p = build_latest_zip(sk)
        if not (zip_p and zip_p.is_file()):
            continue
        if inbox_fallback and cfg.get("drive_team_inbox_folder_id"):
            slug = re.sub(r"[^A-Za-z0-9]+", "_", user_email.split("@")[0])[:16] or "team"
            ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            inbox_name = Path(tempfile.gettempdir()) / f"{sk}_UPDATE_{slug}_{ts}.zip"
            shutil.copy2(zip_p, inbox_name)
            ok, _, out = _drive_upload_or_update(inbox_name, parent_id=cfg["drive_team_inbox_folder_id"])
            if ok:
                result["drive_updated"].append(f"INBOX:{inbox_name.name}")
            else:
                result["drive_errors"].append(f"INBOX:{sk}: {out}")
            inbox_name.unlink(missing_ok=True)
        else:
            fid = info.get("file_id", "")
            if fid:
                ok, _, out = _drive_upload_or_update(zip_p, parent_id=cfg.get("drive_sharing_latest_folder_id", ""), file_id=fid)
                if ok:
                    result["drive_updated"].append(f"{info['filename']} ({fid})")
                else:
                    result["drive_errors"].append(f"{info['filename']}: {out}")
            elif cfg.get("drive_sharing_latest_folder_id"):
                ok, new_id, out = _drive_upload_or_update(zip_p, parent_id=cfg["drive_sharing_latest_folder_id"], remote_name=info["filename"])
                if ok and new_id:
                    cfg["drive_latest_zips"][sk]["file_id"] = new_id
                    CONFIG_PATH.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
                    _upload_bootstrap_config(cfg)
                    result["drive_updated"].append(f"{info['filename']} (NEW ID: {new_id})")
                else:
                    result["drive_errors"].append(f"{info['filename']}: {out}")
        time.sleep(1)

    if cfg.get("sheet_id"):
        today = datetime.date.today().isoformat()
        reqs = []
        if not inbox_fallback:
            for sk in system_keys:
                info = (cfg.get("drive_latest_zips") or {}).get(sk)
                if not info:
                    continue
                sys_ver = info.get("active_version") or ver_obj.get("systems", {}).get(sk, {}).get("version", ver_obj.get("current_version", ""))
                ri = int(info["sheet_row_index"])
                status_lbl = info.get("status_label") or "Active"
                reqs.append({
                    "updateCells": {
                        "range": {"sheetId": int(cfg.get("sheet_hub_tab_id", 6)), "startRowIndex": ri, "endRowIndex": ri + 1, "startColumnIndex": 0, "endColumnIndex": 13},
                        "fields": "userEnteredValue",
                        "rows": [{"values": [
                            {"userEnteredValue": {"stringValue": info["system_id"]}},
                            {"userEnteredValue": {"stringValue": info["system_name"]}},
                            {"userEnteredValue": {"stringValue": info["system_type"]}},
                            {"userEnteredValue": {"stringValue": sys_ver}},
                            {"userEnteredValue": {"stringValue": "3-Layer Auto-Sync (Persistent OAuth + GitHub + Drive + Audit Log)"}},
                            {"userEnteredValue": {"stringValue": f"{cfg['repo_url']}/tree/main/{SYSTEM_SUBDIRS.get(sk, '')}"}},
                            {"userEnteredValue": {"stringValue": f"https://drive.google.com/drive/folders/{cfg['drive_root_folder_id']}"}},
                            {"userEnteredValue": {"stringValue": f"https://drive.google.com/drive/folders/{cfg['drive_sharing_latest_folder_id']}"}},
                            {"userEnteredValue": {"stringValue": info["local_pc_label"]}},
                            {"userEnteredValue": {"stringValue": info["excluded_label"]}},
                            {"userEnteredValue": {"stringValue": f"{author} ({user_email})"}},
                            {"userEnteredValue": {"stringValue": today}},
                            {"userEnteredValue": {"stringValue": status_lbl}},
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
                    {"userEnteredValue": {"stringValue": f"Push by {author} ({user_email})"}},
                    {"userEnteredValue": {"stringValue": summary}},
                ]}],
                "fields": "userEnteredValue",
            }
        })
        ok, out = _sheets_batch_update(cfg["sheet_id"], reqs)
        result["sheet_updated"] = ok
        if not ok:
            result["sheet_error"] = out

        d_stat = "OK: " + ", ".join(result["drive_updated"]) if result["drive_updated"] else ("ERR: " + "; ".join(result["drive_errors"]))
        a_ok, a_out = append_audit_log_sheet(
            cfg, ", ".join(system_keys), ver_obj.get("current_version", ""),
            user_email, author, ("INBOX_SAVE" if inbox_fallback else "3LAYER_PUSH"),
            ", ".join(Path(x).name for x in changed_files[:12]),
            summary, gh_status, d_stat,
        )
        result["audit_logged"] = a_ok
        if not a_ok:
            result["sheet_error"] += f" | audit: {a_out}"
    else:
        result["sheet_error"] = "sheet_id not configured"

    return result


def push_update(system_target: str, version: str, summary: str, author: str = "", email: str = "") -> dict:
    ident = detect_identities()
    prof = _load_user_profile()
    user_email = (email or prof.get("email") or ident["user_email"]).strip()
    author_name = (author or prof.get("author_name") or os.getenv("AGENCY_AUTHOR") or getpass.getuser() or "Team").strip()
    targets = list(SYSTEM_SUBDIRS.keys()) if system_target == "all" else [system_target]

    git_exe = _find_git()
    rebase_msg = "skipped"
    if git_exe and (REPO_DIR / ".git").exists():
        rem = subprocess.run([git_exe, "-C", str(REPO_DIR), "remote"], capture_output=True, text=True)
        if "origin" in (rem.stdout or ""):
            st_p = subprocess.run([git_exe, "-C", str(REPO_DIR), "status", "--porcelain"], capture_output=True, text=True)
            if st_p.stdout.strip():
                subprocess.run([git_exe, "-C", str(REPO_DIR), "reset", "--hard", "HEAD"], capture_output=True, text=True)
                subprocess.run([git_exe, "-C", str(REPO_DIR), "clean", "-fd"], capture_output=True, text=True)
            rb = subprocess.run([git_exe, "-C", str(REPO_DIR), "pull", "--rebase", "origin", "main"], capture_output=True, text=True)
            rebase_msg = "rebased OK" if rb.returncode == 0 else (rb.stderr or rb.stdout).strip()[:200]

    # Detect exact changed files BEFORE updating local version.json
    prev_ver = json.loads(LOCAL_VER_PATH.read_text(encoding="utf-8-sig")) if LOCAL_VER_PATH.is_file() else {}
    prev_mf = prev_ver.get("files_sha256") or {}

    counts = stage_unified_repo()
    manifest = build_manifest()
    changed_files = [r for r, h in manifest.items() if prev_mf.get(r) != h]

    systems_meta = dict(prev_ver.get("systems") or {})
    for sk, sub in SYSTEM_SUBDIRS.items():
        systems_meta.setdefault(sk, {"version": "v1.0.0", "folder": sub})
    for tk in targets:
        systems_meta[tk]["version"] = version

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

    # Try Layer 2 (GitHub push) FIRST so we know whether to use Drive Inbox fallback!
    pushed = False
    git_msg = "git not available"
    if git_exe and (REPO_DIR / ".git").exists():
        subprocess.run([git_exe, "-C", str(REPO_DIR), "add", "."], check=True)
        diff = subprocess.run([git_exe, "-C", str(REPO_DIR), "status", "--porcelain"], capture_output=True, text=True)
        if diff.stdout.strip():
            subprocess.run([git_exe, "-C", str(REPO_DIR), "commit", "-m", f"[{system_target}] {version} ({author_name}): {summary}"], check=True)
        res = subprocess.run([git_exe, "-C", str(REPO_DIR), "push", "-u", "origin", "main"], capture_output=True, text=True)
        pushed = res.returncode == 0
        git_msg = "pushed to origin/main" if pushed else (res.stderr or res.stdout).strip()[:200]

    # Layer 3 (Drive + Sheet + 07_Team_Change_Audit_Log with email!)
    inbox_mode = (not pushed)
    cloud = sync_drive_and_sheet(
        targets, ver_obj, summary, author_name, user_email, changed_files,
        git_msg if pushed else f"FALLBACK_INBOX ({git_msg[:80]})",
        inbox_fallback=inbox_mode,
    )

    return {
        "repo_url": _load_cfg()["repo_url"],
        "author": author_name,
        "user_email": user_email,
        "version": version,
        "targets": targets,
        "changed_files_count": len(changed_files),
        "staged_counts": counts,
        "rebase_status": rebase_msg,
        "audit": audit,
        "sha256_manifest_count": len(manifest),
        "git_pushed": pushed,
        "git_status": git_msg,
        "inbox_fallback_used": inbox_mode,
        "cloud_sync": cloud,
    }


def _apply_zip_bytes(data: bytes, target_filter: str = "") -> int:
    """Extract System Brain files from a GitHub OR Team-Inbox ZIP safely (never touches local media/jobs/secrets!)."""
    updated = 0
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        names = zf.namelist()
        first = names[0] if names else ""
        root_prefix = (first.split("/")[0] + "/") if (first and not first.startswith(("00_", "01_", "02_", "03_", "04_", "README", "TEAM_SETUP"))) else ""
        for m in zf.infolist():
            if m.is_dir():
                continue
            rel = m.filename[len(root_prefix):] if (root_prefix and m.filename.startswith(root_prefix)) else m.filename
            if rel in ("README.md", "TEAM_SETUP.bat", ".gitignore", "00_SHARED_SYNC/agency_version.json"):
                continue
            if target_filter and SYSTEM_SUBDIRS.get(target_filter) and not rel.startswith((SYSTEM_SUBDIRS[target_filter] + "/", "00_SHARED_SYNC/")):
                continue
            dest: Path | None = None
            if rel.startswith("01_Niche_Factory_OS/plugins/"):
                dest = PLUGINS_ROOT / rel[len("01_Niche_Factory_OS/plugins/"):]
            elif rel.startswith("01_Niche_Factory_OS/core/"):
                sub = rel[len("01_Niche_Factory_OS/core/"):]
                dest = (NF_ROOT / "niches" / sub) if sub.startswith("_TEMPLATE/") else (NF_ROOT / sub)
            elif rel.startswith("01_Niche_Factory_OS/scripts/"):
                dest = NF_ROOT / "scripts" / rel[len("01_Niche_Factory_OS/scripts/"):]
            elif rel.startswith("02A_Faceless_Editor_OS/plugins/"):
                dest = PLUGINS_ROOT / rel[len("02A_Faceless_Editor_OS/plugins/"):]
            elif rel.startswith("02B_Slow_English_Editor_OS/plugins/"):
                dest = PLUGINS_ROOT / rel[len("02B_Slow_English_Editor_OS/plugins/"):]
            elif rel.startswith("02_Video_Editor_OS/plugins/"):
                dest = PLUGINS_ROOT / rel[len("02_Video_Editor_OS/plugins/"):]
            elif rel.startswith("02_Video_Editor_OS/scripts/"):
                dest = VE_ROOT / "scripts" / rel[len("02_Video_Editor_OS/scripts/"):]
            elif rel.startswith("03_Slow_English_Breakdown_OS/plugins/"):
                dest = PLUGINS_ROOT / rel[len("03_Slow_English_Breakdown_OS/plugins/"):]
            elif rel.startswith("03_Slow_English_Breakdown_OS/studio/"):
                dest = SE_ROOT / rel[len("03_Slow_English_Breakdown_OS/studio/"):]
            elif rel.startswith("04_YT_Growth_Strategist_OS/plugins/"):
                dest = PLUGINS_ROOT / rel[len("04_YT_Growth_Strategist_OS/plugins/"):]
            elif rel.startswith("05_Slow_English_Prompting_OS/plugins/"):
                dest = PLUGINS_ROOT / rel[len("05_Slow_English_Prompting_OS/plugins/"):]
            elif rel.startswith("06_Code_Niche_Clone_Studio_OS/plugins/"):
                dest = PLUGINS_ROOT / rel[len("06_Code_Niche_Clone_Studio_OS/plugins/"):]
            elif rel.startswith("06_Code_Niche_Clone_Studio_OS/studio/"):
                dest = CODE_STUDIO_ROOT / rel[len("06_Code_Niche_Clone_Studio_OS/studio/"):]
            elif rel.startswith("00_SHARED_SYNC/plugins/"):
                dest = PLUGINS_ROOT / rel[len("00_SHARED_SYNC/plugins/"):]
            elif rel == "00_SHARED_SYNC/agency_sync.py":
                dest = AGENCY_ROOT / "scripts" / "agency_sync.py"
            if dest and not _is_forbidden(dest):
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(zf.read(m))
                updated += 1
    return updated


def _apply_remote_zip(zip_url: str, remote_mf: dict[str, str], local_mf: dict[str, str]) -> int:
    """REAL Auto-Pull: downloads agency-tools main.zip and updates changed System Brain files locally."""
    with urllib.request.urlopen(zip_url, timeout=60) as resp:
        data = resp.read()
    updated = 0
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        root_prefix = zf.namelist()[0].split("/")[0] + "/"
        for m in zf.infolist():
            if m.is_dir():
                continue
            rel = m.filename[len(root_prefix):] if m.filename.startswith(root_prefix) else m.filename
            if rel in ("README.md", "TEAM_SETUP.bat", ".gitignore", "00_SHARED_SYNC/agency_version.json"):
                continue
            if local_mf.get(rel) == remote_mf.get(rel) and rel in local_mf:
                continue
            dest: Path | None = None
            if rel.startswith("01_Niche_Factory_OS/plugins/"):
                dest = PLUGINS_ROOT / rel[len("01_Niche_Factory_OS/plugins/"):]
            elif rel.startswith("01_Niche_Factory_OS/core/"):
                sub = rel[len("01_Niche_Factory_OS/core/"):]
                dest = (NF_ROOT / "niches" / sub) if sub.startswith("_TEMPLATE/") else (NF_ROOT / sub)
            elif rel.startswith("01_Niche_Factory_OS/scripts/"):
                dest = NF_ROOT / "scripts" / rel[len("01_Niche_Factory_OS/scripts/"):]
            elif rel.startswith("02A_Faceless_Editor_OS/plugins/"):
                dest = PLUGINS_ROOT / rel[len("02A_Faceless_Editor_OS/plugins/"):]
            elif rel.startswith("02B_Slow_English_Editor_OS/plugins/"):
                dest = PLUGINS_ROOT / rel[len("02B_Slow_English_Editor_OS/plugins/"):]
            elif rel.startswith("02_Video_Editor_OS/plugins/"):
                dest = PLUGINS_ROOT / rel[len("02_Video_Editor_OS/plugins/"):]
            elif rel.startswith("02_Video_Editor_OS/scripts/"):
                dest = VE_ROOT / "scripts" / rel[len("02_Video_Editor_OS/scripts/"):]
            elif rel.startswith("03_Slow_English_Breakdown_OS/plugins/"):
                dest = PLUGINS_ROOT / rel[len("03_Slow_English_Breakdown_OS/plugins/"):]
            elif rel.startswith("03_Slow_English_Breakdown_OS/studio/"):
                dest = SE_ROOT / rel[len("03_Slow_English_Breakdown_OS/studio/"):]
            elif rel.startswith("04_YT_Growth_Strategist_OS/plugins/"):
                dest = PLUGINS_ROOT / rel[len("04_YT_Growth_Strategist_OS/plugins/"):]
            elif rel.startswith("05_Slow_English_Prompting_OS/plugins/"):
                dest = PLUGINS_ROOT / rel[len("05_Slow_English_Prompting_OS/plugins/"):]
            elif rel.startswith("06_Code_Niche_Clone_Studio_OS/plugins/"):
                dest = PLUGINS_ROOT / rel[len("06_Code_Niche_Clone_Studio_OS/plugins/"):]
            elif rel.startswith("06_Code_Niche_Clone_Studio_OS/studio/"):
                dest = CODE_STUDIO_ROOT / rel[len("06_Code_Niche_Clone_Studio_OS/studio/"):]
            elif rel.startswith("00_SHARED_SYNC/plugins/"):
                dest = PLUGINS_ROOT / rel[len("00_SHARED_SYNC/plugins/"):]
            elif rel == "00_SHARED_SYNC/agency_sync.py":
                dest = AGENCY_ROOT / "scripts" / "agency_sync.py"
            if dest and not _is_forbidden(dest):
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(zf.read(m))
                updated += 1
    return updated


def sync_team_inbox_updates(cfg: dict, system_filter: str = "") -> list[dict]:
    """ALL team PCs (Mubeen, Arsalan, Adeel) auto-pull unapplied teammate ZIPs from Drive `05_TEAM_INBOX_UPDATES/`!"""
    inbox_id = cfg.get("drive_team_inbox_folder_id", "")
    if not inbox_id or not shutil.which("gdrive"):
        return []
    ok, out = _run_cli_retry(["gdrive", "readonly", "ls", inbox_id, "--json"], retries=2, delay=4)
    if not ok or not out.strip():
        return []
    try:
        items = json.loads(out)
    except Exception:
        return []
    applied_list: list[str] = []
    if APPLIED_INBOX_PATH.is_file():
        try:
            applied_list = json.loads(APPLIED_INBOX_PATH.read_text(encoding="utf-8-sig"))
        except Exception:
            applied_list = []
    applied_set = set(applied_list)
    pulled: list[dict] = []
    items_sorted = sorted(items, key=lambda x: str(x.get("modifiedTime", "")))
    for it in items_sorted:
        fid = str(it.get("id") or "")
        name = str(it.get("name") or "")
        if not fid or not name.lower().endswith(".zip") or fid in applied_set:
            continue
        if system_filter and not name.lower().startswith(system_filter.lower()):
            continue
        tf = Path(tempfile.gettempdir()) / f"ve_inbox_{fid}.zip"
        dok, _ = _run_cli_retry(["gdrive", "readonly", "download", fid, "--out", str(tf)], retries=2, delay=4)
        if dok and tf.is_file():
            cnt = _apply_zip_bytes(tf.read_bytes(), target_filter=system_filter)
            applied_set.add(fid)
            applied_list.append(fid)
            pulled.append({"file": name, "id": fid, "files_updated": cnt, "modified": it.get("modifiedTime", "")})
            tf.unlink(missing_ok=True)
    if pulled:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        APPLIED_INBOX_PATH.write_text(json.dumps(applied_list, indent=2), encoding="utf-8")
    return pulled


def read_sheet_recent_changes(cfg: dict, system_key: str = "video_editor", limit: int = 5) -> list[dict]:
    """Read latest team changes for `system_key` from `AGENCY_MASTER_PILLAR_SHEET` -> `07_Team_Change_Audit_Log`!"""
    sid = cfg.get("sheet_id", "")
    if not sid:
        return []
    rows = None
    creds = _get_persistent_google_creds()
    if creds is not None:
        try:
            from googleapiclient.discovery import build

            svc = build("sheets", "v4", credentials=creds, cache_discovery=False)
            resp = svc.spreadsheets().values().get(spreadsheetId=sid, range="07_Team_Change_Audit_Log!A1:N200").execute()
            rows = resp.get("values", [])
        except Exception:
            rows = None
    if rows is None and shutil.which("gsheets"):
        ok, out = _run_cli_retry(["gsheets", "readonly", "read", sid, "07_Team_Change_Audit_Log!A1:N200", "--json"], retries=2, delay=4)
        if ok and out.strip():
            try:
                rows = json.loads(out)
            except Exception:
                rows = None
    if not isinstance(rows, list) or len(rows) < 2:
        return []
    hdr = rows[0]
    matched: list[dict] = []
    for r in rows[1:]:
        rec = {hdr[i]: (r[i] if i < len(r) else "") for i in range(len(hdr))}
        sk_val = str(rec.get("System_Key", "")).lower()
        if not system_key or system_key == "all" or system_key.lower() in sk_val or "all" in sk_val:
            matched.append(rec)
    return matched[-limit:]


def check_system_status(system_key: str = "video_editor") -> int:
    """Startup hook for ANY system (especially Video Editor Studio):
    1) Pull GitHub `agency-tools` updates (non-owner PCs auto-overwrite changed files)
    2) Auto-apply ANY teammate update ZIPs from Drive `05_TEAM_INBOX_UPDATES/`
    3) Read `AGENCY_MASTER_PILLAR_SHEET` (`07_Team_Change_Audit_Log`) & print WHO changed WHAT recently!
    """
    cfg = _load_cfg()
    print("=" * 72)
    print(f"  AGENCY MASTER PILLAR CHECK — `{system_key}`")
    print("=" * 72)
    verify_and_pull()
    inbox_pulled = sync_team_inbox_updates(cfg, system_filter=system_key)
    if inbox_pulled:
        print(f"AUTO-APPLIED {len(inbox_pulled)} teammate Drive Inbox update(s):")
        for p in inbox_pulled:
            print(f"  + {p['file']} ({p['files_updated']} files updated!)")
    recent = read_sheet_recent_changes(cfg, system_key=system_key, limit=5)
    if recent:
        print(f"\nRecent `{system_key}` Changes (from Master Sheet `07_Team_Change_Audit_Log`):")
        for r in recent:
            print(f"  - [{r.get('Local_Date')}] {r.get('Version')} | {r.get('Author_Name')} ({r.get('User_Email')}) | {r.get('Change_Summary', '')[:120]}")
    else:
        print("\n(No recent audit log rows found — verify gsheets sign-in if needed.)")
    print("=" * 72)
    return 0


def verify_and_pull() -> int:
    cfg = _load_cfg()
    raw_url = cfg.get("raw_version_url", "")
    zip_url = cfg.get("repo_zip_url", "")
    if not raw_url:
        print("INFO: raw_version_url not configured.")
        return 0
    with urllib.request.urlopen(raw_url, timeout=15) as resp:
        remote = json.loads(resp.read().decode("utf-8"))
    local = json.loads(LOCAL_VER_PATH.read_text(encoding="utf-8-sig")) if LOCAL_VER_PATH.is_file() else {}
    remote_ver = remote.get("current_version", "")
    local_ver = local.get("current_version", "")
    author = remote.get("author", "Team")
    is_owner = (CONFIG_DIR / "owner_lock.json").is_file()

    print(f"Agency Tools Remote: {remote_ver} (by {author}) | Local: {local_ver} | Owner PC: {is_owner}")

    if is_owner:
        # Check Drive `05_TEAM_INBOX_UPDATES/` for teammate Drive-First pushes!
        if shutil.which("gdrive") and cfg.get("drive_team_inbox_folder_id"):
            ok, out = _run_cli_retry(["gdrive", "readonly", "ls", cfg["drive_team_inbox_folder_id"], "--json"], retries=2, delay=4)
            if ok and out.strip():
                try:
                    items = json.loads(out)
                    if items:
                        print(f"TEAM INBOX ALERT: {len(items)} pending teammate update ZIP(s) in Google Drive `05_TEAM_INBOX_UPDATES/`!")
                        for it in items:
                            print(f"  - {it.get('name')} ({it.get('modifiedTime')})")
                except Exception:
                    pass
        if local_ver == remote_ver:
            print(f"OK: OWNER PC SYNCED ({remote_ver} | {remote.get('file_count', 0)} files SHA-256 verified).")
        return 0

    # Non-Owner Teammate PC: ACTUALLY download & overwrite outdated files!
    if local_ver != remote_ver or local.get("files_sha256") != remote.get("files_sha256"):
        print(f"AUTO-PULLING {local_ver} -> {remote_ver} by {author}...")
        cnt = _apply_remote_zip(zip_url, remote.get("files_sha256", {}), local.get("files_sha256", {}))
        LOCAL_VER_PATH.parent.mkdir(parents=True, exist_ok=True)
        LOCAL_VER_PATH.write_text(json.dumps(remote, indent=2), encoding="utf-8")
        print(f"AUTO-UPDATED: {cnt} System Brain file(s) updated from `agency-tools` ({remote.get('changelog_roman_urdu', '')})!")
    else:
        print(f"OK: TEAMMATE PC UP-TO-DATE ({remote_ver} | 0 files changed).")
    return 0


def check_important() -> dict:
    stage_unified_repo()
    cur = build_manifest()
    base = json.loads(LOCAL_VER_PATH.read_text(encoding="utf-8-sig")).get("files_sha256", {}) if LOCAL_VER_PATH.is_file() else {}
    changed = [r for r, h in cur.items() if base.get(r) != h]
    imp = [r for r in changed if any(t in r for t in IMPORTANT_TOKENS)]
    msg = ""
    if imp:
        names = ", ".join(Path(x).name for x in imp[:5])
        msg = f"🛡️ 3-Layer Sync Shield: Important fix detect hui hai ({names}). Kya main isay GitHub + Google Drive + Master Sheet (`07_Team_Change_Audit_Log`) par auto-save kar doon?"
    return {"has_important_changes": bool(imp), "important_files": imp, "prompt_roman_urdu": msg}


def main() -> None:
    ap = argparse.ArgumentParser(description="Agency 3-Layer Sync Shield v2.0 (All 4 Systems + Onboarding + Audit Log)")
    ap.add_argument("--onboarding", action="store_true")
    ap.add_argument("--email", default="")
    ap.add_argument("--author", default="")
    ap.add_argument("--whoami", action="store_true")
    ap.add_argument("--upload-bootstrap", action="store_true")
    ap.add_argument("--stage", action="store_true")
    ap.add_argument("--audit", action="store_true")
    ap.add_argument("--check-important", action="store_true")
    ap.add_argument("--push", nargs=3, metavar=("SYSTEM", "VERSION", "SUMMARY"))
    ap.add_argument("--check-system", default="", metavar="SYSTEM", help="Pull GitHub + Drive Inbox + print recent Master Sheet changes for this system")
    ap.add_argument("--verify-and-pull", action="store_true")
    args = ap.parse_args()

    try:
        if args.check_system:
            sys.exit(check_system_status(args.check_system))
        if args.onboarding:
            sys.exit(run_onboarding(email_override=args.email, name_override=args.author))
        if args.whoami:
            print(json.dumps(detect_identities(), indent=2))
            return
        if args.upload_bootstrap:
            print(json.dumps(_upload_bootstrap_config(_load_cfg()), indent=2))
            return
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
            res = push_update(args.push[0], args.push[1], args.push[2], author=args.author, email=args.email)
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
