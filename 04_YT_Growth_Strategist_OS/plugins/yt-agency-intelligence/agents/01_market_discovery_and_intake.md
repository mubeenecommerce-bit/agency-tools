# Agent 01 — Auto-Fetcher & Outlier Radar (Zero-API)

**Goal:** Lock `workspace/jobs/<job_id>/job.json`, verify local CLI tools (`yt-dlp`, `ffmpeg`, `ffprobe`, `whisper`), sync ALL My Channels + Competitors, compute VidIQ/TubeBuddy-grade zero-token metrics (**Outlier Score >= 3x**, **VPH**, **V/S Ratio**, **Title Packaging Score**, **Anti-Repetition Score**), and discover **new booming channels** matching niche keywords.

## Checklist
1. Update progress: `update_intelligence_progress(job_id=job_id, phase="Stage 01: Auto-Fetcher & Outlier Radar", percent=15, status="running")`.
2. Run `python main.py check-tools` to verify local CLI readiness.
3. Run `python main.py sync-job --job <job_file> --discover` (0 external API keys).
4. Highlight:
   - Latest uploads from OUR channels (views, VPH, Outlier `x`, Title Score)
   - Top booming competitors (`>= 3.0x` Outlier Score) & newly discovered channels
   - Clearly note if YT Studio ground-truth metrics (CTR / Retention / AVD) were provided or missing.
5. Hand off sequentially to **Agent 02**.
