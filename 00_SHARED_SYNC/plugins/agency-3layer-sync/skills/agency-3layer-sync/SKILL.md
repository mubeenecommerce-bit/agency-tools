---
name: agency-3layer-sync
description: >-
  🛡️ Agency 3-Layer Sync Shield — Mandatory pre-sync gate and unified 3-layer publishing
  protocol for ALL Agency Systems (`01_Niche_Factory_OS`, `02_Video_Editor_OS`,
  `03_Slow_English_Breakdown_OS`). Runs Layer 1 (Importance Gate + Local-Only Sanitizer +
  SHA-256 + git pull --rebase) -> Layer 2 (Unified GitHub `agency-tools`) -> Layer 3
  (Zero-Clutter Google Drive `01_SHARING_LATEST` in-place + `02_SYSTEM_MIRRORS` + Master
  Google Sheet Tabs `06` & `04`).
---

# 🛡️ Agency 3-Layer Sync Shield (`agency-3layer-sync`)

> **Asan Idea (1 Line):** Kisi bhi system (`Niche Factory`, `Video Editor`, ya `Slow English Breakdown`) mein koi important fix ho, to woh **3 suraksha layers** se guzre baghair kabhi publish nahi hoti — zero clutter, zero leaked videos/secrets, zero overwritten teammate edits!

## The 3 Mandatory Layers

### Layer 1 — Pre-Sync Gate & Sanitizer ("Clean & Verify")
1. **Importance Gate:** Trivial/local files (`jobs/`, `final/`, `active_job.json`, logs, drafts, `wardrobe_history.json`) ko **ignore** karta hai. Sirf **System Brain** edits (`.py`, `SKILL.md`, `AGENTS.md`, master channel `.md`, `gui/`, `motion_templates/`, `plugin.json`) par **1 quick Roman Urdu confirmation** mangta hai.
2. **Local-Only Media & Secret Shield:** Automatically blocks `.mp4`, `.mov`, `.webm`, `.wav`, `.mp3`, `.png`, `.jpg`, `.zip`, `.xlsx`, `.env`, API keys, emails, and private Drive/Sheet IDs from ever reaching GitHub or Drive.
3. **SHA-256 Integrity + Conflict Guard:** Runs `git pull --rebase origin main` FIRST so teammate edits never overwrite each other, and writes a normalized SHA-256 manifest in `00_SHARED_SYNC/agency_version.json`.

### Layer 2 — Unified GitHub Hub ("Team Repo")
- **Single Repo:** `https://github.com/mubeenecommerce-bit/agency-tools`
  - `01_Niche_Factory_OS/`
  - `02_Video_Editor_OS/`
  - `03_Slow_English_Breakdown_OS/`
  - `00_SHARED_SYNC/` (`agency_sync.py` + `agency_version.json`)
- Owner + GitHub Collaborators dono `push` aur `pull` kar sakte hain.

### Layer 3 — Zero-Clutter Google Drive + Master Sheet ("Cloud Mirror")
- **Google Drive `01_SHARING_LATEST/`:** Har system ki **SIRF 1 latest ZIP** — **in-place replace** (`gdrive mutate update <FILE_ID>`), zero old clutter!
  - `Niche_Factory_OS_LATEST.zip`
  - `Video_Editor_OS_LATEST.zip`
  - `Slow_English_Breakdown_OS_LATEST.zip`
- **Google Drive `02_SYSTEM_MIRRORS/`:** Live System Brain `.md`/config mirror folders.
- **Master Google Sheet (`AGENCY_MASTER_PILLAR_SHEET`):** Auto-updates `06_Systems_&_Plugins_Hub` (version, date, author, status, live links) + appends `04_Global_Changelog`!
- **Teammate Auto-Catch-Up:** Agar teammate ke PC par Google login na ho to `drive_sheet_pending: true` set hota hai; Owner PC par next `--verify-and-pull` khud Drive & Sheet sync kar deta hai!

## Exact Commands

```bat
REM Importance Gate check (across all 3 systems)
python D:\Agency_Tools\scripts\agency_sync.py --check-important

REM Push through ALL 3 Layers (system = niche_factory | video_editor | slow_english | all)
python D:\Agency_Tools\scripts\agency_sync.py --push slow_english "v1.2.1" "Short fix note" --author "Mubeen"
python D:\Agency_Tools\scripts\agency_sync.py --push video_editor "v2.2.1" "Short fix note" --author "Mubeen"
python D:\Agency_Tools\scripts\agency_sync.py --push niche_factory "v3.2.2" "Short fix note" --author "Mubeen"

REM Startup Check & Teammate Auto-Catch-Up
python D:\Agency_Tools\scripts\agency_sync.py --verify-and-pull
```
