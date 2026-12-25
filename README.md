# 🛠️ Agency Tools — Unified 4-System Hub (`agency-tools`)

> **Bookmark THIS 1 repo!** All 4 Agency OS systems live under one roof, protected by **🛡️ Agency 3-Layer Sync Shield v2.0** (Mandatory Sign-In Gate + Auto-Save + Email-Attributed Sheet Backend Log).

## 📂 Included Systems (System Brain ONLY)

| Folder | System Name | Sheet ID | Purpose |
|---|---|---|---|
| `01_Niche_Factory_OS/` | **Niche Factory OS** (`new-niche-system-maker`) | `SYS_001` | Niche blueprint maker (3 Agents, Flow 3.1 Shield) |
| `02_Video_Editor_OS/` | **Video Editor OS** (`video-editor-studio`) | `SYS_002` | Visual-First Zero-Drift Video Editor (5 Agents, ID-Lock, `-14 LUFS`, Motion Graphics) |
| `03_Slow_English_Breakdown_OS/` | **Slow English Scene Breakdown OS** (`scene-breakdown-studio`) | `SYS_006` | 9 Slow English Channels + 5 Agents + `10s Dual-Beat` + MCP GUI |
| `04_YT_Growth_Strategist_OS/` | **YT Growth Strategist OS** (`yt-agency-intelligence`) | `SYS_007` | Zero-API YouTube Growth & Dual HTML Audit Dashboards |
| `00_SHARED_SYNC/` | **🛡️ Agency 3-Layer Sync Shield v2.0** | Core | `agency_sync.py` + `agency-3layer-sync` plugin (Mandatory Sign-In + Auto-Bootstrap + Auto-Pull + Audit Log) |

## 🔒 Strictly Local-Only (Never Uploaded Here)
Videos (`.mp4/.mov/.webm/.mkv`), Audio (`Music_*`, `SFX/`, `.wav/.mp3`), Images (`.png/.jpg/.webp`), Runtime/Jobs (`jobs/`, `final/`, `workspace/`, `data/`, `exports/`, `reports/`, `vault/`, `memory/`, `gui_data/`), Secrets (`.env`, tokens, cookies, emails, private Drive/Sheet IDs).

## 🚀 Mandatory First-Run Setup (Every New Laptop)
1. Run `TEAM_SETUP.bat` — installs all 4 systems + runs `--onboarding`.
2. **Sign in to Google Drive & Google Sheets** inside Antigravity Plugins Manager (mandatory!).
3. Once signed in, `agency_sync.py --onboarding` **automatically downloads `agency_sync_config.json` from Google Drive** (`00_BOOTSTRAP_CONFIG/` — zero manual ID pasting!).
4. *(Optional)* Sign in to GitHub CLI (`gh auth login`) if added as Collaborator. If NOT on GitHub, **Drive-First Inbox Fallback (`05_TEAM_INBOX_UPDATES/`)** still auto-saves your changes & logs your exact email in **`07_Team_Change_Audit_Log`**!

## ⚡ Commands
```bat
python D:\Agency_Tools\scripts\agency_sync.py --onboarding
python D:\Agency_Tools\scripts\agency_sync.py --whoami
python D:\Agency_Tools\scripts\agency_sync.py --verify-and-pull
python D:\Agency_Tools\scripts\agency_sync.py --push <niche_factory|video_editor|slow_english|yt_growth|all> "vX.Y.Z" "Fix note" --author "YourName"
```
