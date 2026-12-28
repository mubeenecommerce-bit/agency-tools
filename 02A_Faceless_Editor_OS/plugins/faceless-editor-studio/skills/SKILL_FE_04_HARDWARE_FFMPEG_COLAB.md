# SKILL_FE_04 — Cloud-First Render Router, Hardware FFmpeg & 16 GB Laptop Shield (`v12.0`)

## 3-Tier Cloud-First Render Policy (`scripts/cloud_first_render_router.py`)
1. **Tier 1 — Google Colab NVIDIA GPU (`colab-mcp`, DEFAULT):**
   - All heavy FFmpeg mastering, Whisper `large-v3`, Three.js/Playwright frame capture, and multi-video batch renders execute on Colab T4/L4/A100 using direct Google Drive mounting.
2. **Tier 2 — Official Kaggle Cloud GPU (`SKILL_KAGGLE_CLOUD_GPU_BACKUP.md`, BACKUP):**
   - Automatic fallback when Colab compute units/quota are unavailable (30 hrs/week Dual-T4 GPU via official `kaggle` CLI).
3. **Tier 3 — Emergency Local Intel QuickSync (`h264_qsv`, EXPLICIT OVERRIDE ONLY):**
   - Blocked by default (`RuntimeError: HARD_BLOCKED`) whenever Colab GPU is disconnected!
   - Runs ONLY when the user explicitly sets `emergency_local_override=True` (or checks the GUI override checkbox).
   - Uses `scripts/hardware_gpu_detector.py`: prefers `h264_nvenc` -> `h264_qsv` -> `h264_amf` -> `h264_mf` -> `libx264`, sets Windows `BELOW_NORMAL_PRIORITY_CLASS` (`0x00004000`), and caps threads to `4` on Intel i7-1185G7 so the 16 GB laptop never freezes or overheats.

## Broadcast Audio & Timeline Standard
- Tighten Faceless VO dead-air silences **`> 0.45s`**.
- Sidechain duck BGM **`-20.0 dB`** under VO; paired micro-SFX (`-18.0 dB`, 80 Hz HPF).
- Master final video to **`-14.0 LUFS` integrated / `-1.0 dBTP` true peak** (`loudnorm=I=-14:TP=-1.0:LRA=11`).
- Export Premiere Pro / DaVinci Resolve XMEML **`timeline.xml`** alongside every master MP4.

## 16 GB Laptop RAM & Zombie Shield (`scripts/laptop_light_shield.py`)
- Run before/after heavy sessions (`run_laptop_light_cleanup`).
- Kills ONLY orphaned studio-spawned headless Chromium/Playwright & hung FFmpeg workers — **NEVER touches user's real Chrome browser!**
- Cleans stale temp PNG frames >24h or post-export and reports exact RAM/disk reclaimed.
