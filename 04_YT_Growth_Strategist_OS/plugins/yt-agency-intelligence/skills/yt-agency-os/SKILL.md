---
name: yt-agency-os
description: YT Growth Strategist v3.0 — Zero-API, Zero-Swarm, Links-Only YouTube Channel & Competitor Intelligence OS powered by local yt-dlp + FFmpeg + Whisper/captions + Antigravity Chat tokens. Builds dual offline VidIQ/TubeBuddy-inspired HTML dashboards (01_Visual_Mistakes_Guide.html + 02_Growth_Strategy_Playbook.html), Weekly Memory Delta, Comment Forensics, Pre-Upload Gate, YPP/COPPA Shield, and Production Bridge exports.
---

# YT Growth Strategist v3.0 — 5-Stage Sequential Antigravity Chat Workflow

## Opening & Setup
- Always speak in clear, brutally honest **Roman Urdu** (standard English terms: CTR, Retention, AVD, V/S Ratio, Outlier, VPH, YPP, COPPA, Hook, WPM, A2).
- When the user asks to open the tool/GUI, call `open_yt_intelligence` (inline) or `open_yt_intelligence_pane` (side pane).
- Remember: **ZERO external API keys** and **ZERO `/swarm`**. All work runs sequentially inside Antigravity Chat using local CLI tools + your own vision (`read_file` on extracted JPEG contact sheets/thumbnails).

## 4-Layer "Never-Stuck" YouTube Transcript & Channel Discovery Routing (Zero Analytics / Zero API Key)
Whenever fetching a channel's latest 4+ videos or pulling transcripts for quick audits, comparisons, or Stage 01–02 enrichment, follow this automatic fallback chain so rate-limits or disabled captions NEVER block an audit:
1. **Layer 0 (Instant Single Video):** Native Gemini URL Context when inspecting 1 single video link quickly in chat.
2. **Layer 1 (Primary Fast Paginated MCP):** `youtube-transcript` (`jkawamoto/mcp-youtube-transcript`) — pulls clean, paginated timestamped transcripts in seconds without context overflow.
3. **Layer 2 (Channel Lister & Auto-Caption Backup MCP):** `yt-dlp-mcp` (`manshaaazar/yt-dlp-mcp`) + local `yt-dlp` — lists a channel's latest N video URLs (or YouTube RSS) and extracts manual/auto captions when Layer 1 hits a block.
4. **Layer 3 (No-Captions Whisper Failsafe MCP):** `youtube-whisper-mcp` (`Eli-xir/youtube-transcript-mcp`) + local `faster-whisper` — downloads lightweight audio and generates timestamped speech-to-text whenever a creator has turned subtitles completely OFF.

## 5-Stage Sequential Pipeline (`01 → 05`)
Always update live GUI progress via `update_intelligence_progress(job_id=..., phase=..., percent=..., status="running")` after each stage!

1. **Stage 01 — Auto-Fetcher & Outlier Radar (`agents/01_market_discovery_and_intake.md`)**
   - Verify tools (`python main.py check-tools`) and lock `workspace/jobs/<job_id>/job.json` (plus `workspace/links.json` mirror).
   - Run `python main.py sync-job --job <job_file> --discover` → pulls latest uploads, views, VPH, V/S Ratio, upload velocity, Outlier Scores (`>= 3x`), Title Packaging Scores, YPP repetition cues, and discovers new booming channels.
2. **Stage 02 — Local Video Forensics & Visual Watch (`agents/02_self_audit_and_video_watcher.md`)**
   - Run `python main.py analyze-job --job <job_file>` → uses `yt-dlp` + `ffmpeg`/`ffprobe` + YouTube captions/`whisper` + `PIL`/`cv2` to extract:
     - Labeled JPEG contact sheets (`hook_grid.jpg`, `timeline_grid.jpg`, `flagged_grid.jpg`) & competitor thumbnails
     - Exact scene-cut timestamps, `cuts_per_min`, longest static shots, dead-air silences, loudness/clipping
     - Timestamped transcript, WPM curve, 0–30s hook text, repetition ratio
     - Comment-Section Forensics (praise, topic/character requests, confusion, complaints)
   - Visually inspect the generated contact sheets & thumbnails via **`read_file`** (using Antigravity's built-in vision!) so your visual critique cites real frames, expressions, AI glitches, text clutter, and exact timestamps!
3. **Stage 03 — Weekly Memory Delta & Deep Roman Urdu Playbook (`agents/03_deep_roman_urdu_playbook.md`)**
   - Compare against `memory/<group_key>/weekly_history.json` (fixed vs repeated mistakes, WoW growth delta).
   - Write `workspace/jobs/<job_id>/chat_synthesis.json` with genuine, evidence-backed Roman Urdu strategy:
     - **Keep / Kill / Test** (exact 3 weekly decisions — never overwhelm!)
     - **Packaging & First 30s** click-vs-delivery verdict + exact hook rewrites
     - **Frame-by-Frame Visual Audit** (real timestamps from contact sheets & FFmpeg!)
     - **Audio, Voice & Pacing Critique** (WPM, pauses, silence gaps)
     - **Storytelling & Scene-Break Rewrites** (Before vs After!)
     - **Anti-Cannibalization Plan** (how each channel stays distinct)
     - **Exact Video Length & Structure** backed by booming competitor medians
     - **Honest YPP & COPPA Risk Verdict** + **Pre-Upload Gate**
     - **Next 3 Video Briefs** ready for Production Bridge
4. **Stage 04 — Dual Long-Coded HTML Dashboards (`agents/04_visual_dashboard_builder.md`)**
   - Run `python main.py build-dual-html --job <job_file> --synthesis workspace/jobs/<job_id>/chat_synthesis.json`
   - Generates BOTH offline VidIQ/TubeBuddy-inspired HTML files + Production Bridge (`exports/*`):
     - `01_Visual_Mistakes_Guide.html`
     - `02_Growth_Strategy_Playbook.html`
5. **Stage 05 — QA, Live Delivery & Cross-Questioning (`agents/05_qa_and_delivery.md`)**
   - Verify both HTML files + `exports/` exist and are copied to `local_output_dir`.
   - Call `update_intelligence_progress(..., status="completed", percent=100, visual_guide_html=..., strategy_playbook_html=...)`.
   - Present a crisp, brutally honest Roman Urdu Executive Debrief in chat (Keep/Kill/Test, top timestamp mistakes, WoW delta, clickable file links), and stay ready for **live cross-questioning** (`"2:10 wala scene rewrite kar ke do"`).
