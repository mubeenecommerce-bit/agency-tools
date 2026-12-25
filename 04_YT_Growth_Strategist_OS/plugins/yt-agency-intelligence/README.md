# YT Growth Strategist v3.0

**Zero-API · Zero-`/swarm` · Links-Only YouTube Growth & Visual Audit Studio** running sequentially inside Antigravity Chat.

## Features
- **Intake & Live Status Bar GUI (`gui/studio.html`):** Collects channel links, competitor links, discovery keywords, and optional YouTube Studio ground-truth metrics (CTR %, AVD, drop second). Displays live 5-stage progress and 1-click report buttons. Heavy work never runs inside the GUI.
- **Local Zero-API Forensics Engine (`scripts/local_video_analyzer.py`):** Uses locally installed `yt-dlp`, `ffmpeg`, `ffprobe`, `whisper` / auto-captions, `PIL`, and `cv2` to extract scene cuts, static-shot flags, dead-air silences, loudness/clipping, WPM curves, comment-section forensics, thumbnail contrast/saturation scores, and labeled JPEG contact sheets (`hook_grid.jpg`, `timeline_grid.jpg`, `flagged_grid.jpg`).
- **VidIQ/TubeBuddy-Inspired Metrics (`scripts/metrics_engine.py`):** Outlier Score (`>= 3x` viral badge), VPH, V/S Ratio, Title Packaging Score, YPP Anti-Repetition %, COPPA cue scanner, Keep/Kill/Test decisions, and Pre-Upload Gate Checklist.
- **Weekly Memory Delta (`scripts/memory_store.py`):** Compares each run against `memory/<group_key>/weekly_history.json` to track Fixed vs Repeated mistakes and WoW growth.
- **Dual Long-Coded Offline HTML Dashboards (`scripts/dual_report_builder.py`):**
  1. `01_Visual_Mistakes_Guide.html`
  2. `02_Growth_Strategy_Playbook.html`
- **Production Bridge (`exports/`):** Ready-to-use `*_next_videos_brief.md`, `*_editor_spec.json`, and `*_winning_patterns.json`.

## Quick CLI Commands
```powershell
python main.py check-tools
python main.py sync-job --job "workspace/jobs/<job_id>/job.json" --discover
python main.py analyze-job --job "workspace/jobs/<job_id>/job.json" --max-ours 2 --max-comp 2
python main.py build-dual-html --job "workspace/jobs/<job_id>/job.json" --synthesis "workspace/jobs/<job_id>/chat_synthesis.json"
```
