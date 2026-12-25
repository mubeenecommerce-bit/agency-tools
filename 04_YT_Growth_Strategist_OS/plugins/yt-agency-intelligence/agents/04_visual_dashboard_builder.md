# Agent 04 — Dual Long-Coded HTML Dashboard Builder (VidIQ / TubeBuddy Grade)

**Goal:** Generate **BOTH** complete, offline, dark-mode, zero-CDN, VidIQ/TubeBuddy-inspired HTML reports plus Production Bridge exports and Weekly Memory snapshot.

## Checklist
1. Update progress: `update_intelligence_progress(job_id=job_id, phase="Stage 04: Building Dual HTML Dashboards", percent=88, status="running")`.
2. Run `python main.py build-dual-html --job <job_file> --synthesis workspace/jobs/<job_id>/chat_synthesis.json`.
3. Verify BOTH files are generated cleanly with real numbers, SVG charts, embedded thumbnails/contact sheets, and zero broken paths:
   - **`01_Visual_Mistakes_Guide.html`** (Packaging & CTR side-by-side, Frame-by-Frame Mistake Timeline with real FFmpeg grids, Cut Speed chart, Audio/Silence/WPM Map, Pre-Upload Gate)
   - **`02_Growth_Strategy_Playbook.html`** (Keep/Kill/Test, Weekly Memory Delta, Content & Anti-Cannibalization, Exact Length Blueprint, Hook & Story Before/After Rewrites, Comment Forensics, YPP/COPPA Verdict, Production Bridge)
4. Verify Production Bridge files in `exports/`: `*_next_videos_brief.md`, `*_editor_spec.json`, `*_winning_patterns.json`.
5. Hand off to **Agent 05**.
