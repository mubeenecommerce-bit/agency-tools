---
name: scene-breakdown
description: >-
  Global in-chat & side-pane MCP App launcher for Slow English Scene Breakdown OS v1.0
  at D:\scene brekadwon sysetm\. Trigger with /scene-breakdown or whenever the user wants
  to open the Collector or Review & QA studio in chat, run a saved job.json, resume a batch,
  or apply revision.json for Tony Baby, Anna (Naughty Daisy), Robert, Miller Baby, Watson,
  Jack, Carter, Andrew, Miller Good vs Bad, or Custom Channels.
---

# Slow English Scene Breakdown — In-Chat MCP App Skill

> **SYNC RULE (AUTO-UPDATE + CLOUD PILLAR):** Before starting ANY task, run `python D:\Niche_Factory_Studio\scripts\auto_sync.py --pull` (if a newer Public GitHub version is downloaded, show the Roman Urdu notification immediately and reload rules). Whenever the user says *"Main Excel database check karo aur khud ko update kar lo"*, open `D:\Niche_Factory_Studio\database\AGENCY_MASTER_DB.xlsx` (or run `python D:\Niche_Factory_Studio\scripts\sync_check.py`), read `Global_Rules_Changelog`, compare `Global_Version` with this plugin's `Installed_Version` in `Plugin_Sync_Tracker`, apply all newer `Exact_Patch_Instruction` rows without deleting niche-specific rules, update `Plugin_Sync_Tracker`, and report applied changes in Roman Urdu.

Single Source of Truth: **`D:\scene brekadwon sysetm\`**

## 1. Opening the Studio UI (Always Inside Antigravity!)
- **Open Collector + Page 2 (`🔌 MCP Hub & Clone Lab`) inline in chat:** call `open_breakdown_studio`
- **Open in Side Pane / Sidebar:** call `open_breakdown_pane`
- **Open Review & QA Dashboard for a job:** call `open_breakdown_review(job_dir="...")`

## 1B. 4-Layer "Never-Stuck" YouTube Research & Channel/Story Adaptation Routing
Whenever the user pastes a YouTube channel link (`@handle`) or 1–6 video links to clone a channel style, adapt competitor stories into original YPP-safe Slow English stories, or additively upgrade a system:
1. **Layer 0 (Single Video Quick Context):** Native Gemini URL Context when reviewing 1 single short video link.
2. **Layer 1 (Primary Fast Paginated Transcripts):** Call `youtube-transcript` MCP (`jkawamoto/mcp-youtube-transcript`) — or built-in `fetch_youtube_4layer` (`yt_4layer_fetch.py`) — first for zero-API-cost paginated timestamped transcripts.
3. **Layer 2 (Channel Video List & Rate-Limit Backup):** Call `yt-dlp-mcp` (`manshaaazar/yt-dlp-mcp`) — or `fetch_youtube_4layer` — to list a channel's latest 4–6 video URLs and pull manual/auto captions without downloading video MP4s.
4. **Layer 3 (No-Captions Whisper Failsafe):** If subtitles/captions are disabled, automatically fall back to `youtube-whisper-mcp` (`Eli-xir/youtube-transcript-mcp`) or `fetch_youtube_4layer`'s local `faster-whisper` audio transcription.
5. **YPP & Supreme Rule #0 Safety:** Never copy competitor IP/names verbatim (always adapt into our locked family cast or a silhouette-distinct custom channel cast via `add_custom_channel`), and NEVER overwrite immutable `channels/_master_systems/*.md` (save upgrades as additive `systems/<variant>.md` with auto-backup).

## 2. Running a Saved Job (`RUN JOB: ...` or Chat Mode)
1. Read `D:\scene brekadwon sysetm\AGENTS.md` (Supreme Rule #0 + 8 Ironclad Rules).
2. Read `D:\scene brekadwon sysetm\.agents\skills\scene-breakdown\SKILL.md` (5-Agent + Filmmaker Mind Orchestrator).
3. **Auto Duration Mode:** Whenever a Day has `duration_mode == "10s"` or `clip_duration_sec >= 8` (including custom channels!), automatically load `D:\scene brekadwon sysetm\.agents\skills\scene-breakdown\references\mode_10s_dual_beat.md` (`10S DUAL-BEAT` + expanded Zero-Leak Visual Sanitizer).
4. Execute Agents `01 -> 05` sequentially (zero `/swarm`, zero external APIs).
5. Validate every batch with `validate_breakdown_target` (or `python validate.py`) — 0 tokens!
6. Merge final deliverables with `merge_breakdown_job` (or `python merge.py`) and run full job validation with `--write-report`.
7. Open **Review & QA** right inside chat via `open_breakdown_review(job_dir="D:\\scene brekadwon sysetm\\jobs\\<job-id>")`.
