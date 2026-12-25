# 🛠️ Agency Tools — Unified Automation Hub

> **Bookmark THIS 1 repo!** Saare agency systems ab ek hi clean folder structure ke andar rakhe gaye hain — 1 URL, 1 collaborator list, zero scatter.

## 📂 Folder Structure (Kis Cheez Ka Folder Hai?)

| Folder | System Name | Current Version | Purpose |
|---|---|---|---|
| `01_Niche_Factory_OS/` | **Niche Factory OS** (`new-niche-system-maker`) | `v3.2.1` | New YouTube niche blueprint maker (3 Specialist Agents, Flow 3.1 Shield, 2-min test gate) |
| `02_Video_Editor_OS/` | **Video Editor OS** (`video-editor-studio`) | `v2.2.0` | Visual-First Zero-Drift Video Editor (5 Agents, ID-Lock Sync, Anti-Freeze, `-14 LUFS`, Motion Graphics, Proof Log) |
| `03_Slow_English_Breakdown_OS/` | **Slow English Scene Breakdown OS** (`scene-breakdown-studio`) | `v1.2.0` | 9 Slow English Channels + 5 Agents + `10s Dual-Beat` + `6s` Modes + MCP GUI (`D:\scene brekadwon sysetm\`) |
| `00_SHARED_SYNC/` | **🛡️ Agency 3-Layer Sync Shield** (`agency-3layer-sync`) | `v1.0.0` | Layer 1 (Clean & Verify Gate) → Layer 2 (`agency-tools` GitHub) → Layer 3 (Zero-Clutter Drive + Master Sheet) |

## 🔒 Strictly Local-Only (Kabhi Yahan Upload Nahi Hota)
- Exported videos (`.mp4`, `.mov`, `.webm`, `.mkv`), clips, reference videos, images (`.png`, `.jpg`, `.webp`)
- Audio/music/SFX libraries (`Music_*`, `SFX/`, `.wav`, `.mp3`)
- Private state (`workspace/`, `active_job.json`, `completed_history.json`, `editor_config.json`, `.env`, tokens, cookies, emails, Drive IDs)

## ⚡ Commands (Owner + Team)

```bat
REM 1) Startup Auto-Update (Checks GitHub, pulls changes, & auto-syncs Drive/Sheet on Owner PC!)
python D:\Agency_Tools\scripts\agency_sync.py --verify-and-pull

REM 2) Push Verified Fix (Collaborators: auto git pull --rebase + GitHub + Drive + Sheet!)
python D:\Agency_Tools\scripts\agency_sync.py --push video_editor "v2.2.1" "Short fix note" --author "YourName"
python D:\Agency_Tools\scripts\agency_sync.py --push niche_factory "v3.2.2" "Short fix note" --author "YourName"

REM 3) Check If Important System Files Changed (Importance Gate)
python D:\Agency_Tools\scripts\agency_sync.py --check-important
```

## 🤝 Teammate Sync Kaise Kaam Karta Hai? (Sachhi Working)
1. **GitHub Push:** Teammate ko is **1 repo** (`agency-tools`) mein **Settings → Collaborators** mein add karein. Unke laptop se fix seedha `main` branch par push ho jayega (`git pull --rebase` se koi conflict overwrite nahi hota!).
2. **Drive + Sheet Auto-Sync:**
   - **Owner PC** (`gdrive`/`gsheets` signed in): `--push` chalte hi GitHub + Google Drive (`01_SHARING_LATEST/*_LATEST.zip` in-place) + `02_SYSTEM_MIRRORS/` + Master Google Sheet (`06_Systems_&_Plugins_Hub` + `04_Global_Changelog`) **ek hi command mein auto-update** ho jate hain!
   - **Teammate PC** (bina Google login ke): GitHub push foran ho jata hai; aur jaise hi Owner PC par `--verify-and-pull` chalta hai, woh teammate ki nayi commit detect karke **Drive + Sheet khud auto-update kar deta hai**!
