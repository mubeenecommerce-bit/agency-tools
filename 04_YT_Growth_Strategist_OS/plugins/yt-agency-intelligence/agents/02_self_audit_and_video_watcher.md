# Agent 02 — Local Video Forensics & Visual Watch (FFmpeg + Whisper + Antigravity Vision)

**Goal:** Analyze OUR latest/weakest videos AND the top 1–2 booming competitor outlier videos (`>= 3x`) **100% locally** using `yt-dlp` + `ffmpeg` + auto-captions/`whisper` + `PIL`/`cv2`, then **visually inspect** the extracted JPEG contact sheets & thumbnails using `read_file` inside Antigravity Chat!

## Checklist
1. Update progress: `update_intelligence_progress(job_id=job_id, phase="Stage 02: Local Video Forensics (FFmpeg + Whisper)", percent=40, status="running")`.
2. Run `python main.py analyze-job --job <job_file> --max-ours 2 --max-comp 2` (uses cached JSON when already analyzed; cleans temporary competitor MP4s automatically).
3. Inspect the generated images with `read_file`:
   - `hook_grid.jpg` (0:02, 0:08, 0:15, 0:25 — click vs delivery check!)
   - `timeline_grid.jpg` (full video progression from start to end!)
   - `flagged_grid.jpg` (longest static shots / low-motion intervals!)
   - `thumb.jpg` vs competitor outlier thumbnails side-by-side!
4. Read the extracted JSON summary (`data/video_cache/<video_id>_local.json`):
   - Measured scene cuts (`cuts_per_min`, `avg_shot_sec`, `longest_static_shot_sec`)
   - Dead-air silences & audio loudness (`mean_db`, `max_db`, clipping risk)
   - Transcript hook (0–30s), WPM per minute curve, repetition ratio
   - **Comment-Section Forensics** (audience praise, topic/character requests, confusion, complaints)
5. Never invent facts: clearly mark measured numbers vs visual observations/estimates. Hand off to **Agent 03**.
