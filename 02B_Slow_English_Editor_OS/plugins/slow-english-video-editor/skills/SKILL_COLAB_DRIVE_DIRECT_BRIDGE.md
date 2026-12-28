# SKILL_COLAB_DRIVE_DIRECT_BRIDGE — Tier 1 Cloud NVIDIA GPU Workflow

## Purpose
Offload heavy FFmpeg 1080p encoding (`h264_nvenc`), multi-scene stitching, ASS karaoke subtitle burn-in, and GPU `faster-whisper` word-level transcription to **Google Colab NVIDIA GPU (T4 / L4 / A100)** so the local 16 GB laptop stays cool, quiet, and fast.

## Zero-Waste Direct Drive Pipeline
1. **Verify Live Connection:** Run `check_preflight_mcp_gpu_gate()`. If `colab_gpu_live == false`, call `trigger_colab_connect()` / `open_colab_browser_connection` and wait for the user to confirm Colab GPU runtime is connected.
2. **Stage Inputs in Drive Bridge Folder:**
   - Upload or reference episode clips + recipe manifest (`se_cloud_job_manifest.json`) under Google Drive root `<PRIVATE_DRIVE_ID>` -> `Slow_English_Cloud_Jobs/<job_id>/`.
3. **Execute on Colab NVIDIA GPU:**
   - Mount Drive inside Colab, run GPU `faster-whisper` (`compute_type="float16"`) + FFmpeg `h264_nvenc -preset p4 -cq 19` with bright family color grade, `0.2s` audio crossfades, `-19 dB` BGM ducking, `-14.0 LUFS` master, and karaoke burn-in.
4. **Ephemeral Disk Safety & Auto-Disconnect Unit Guard:**
   - **ALWAYS** verify the rendered `.mp4`, `.ass`, `.srt`, and `_se_qc_report.html` exist safely on Google Drive AND/OR downloaded back to local PC (`D:\Slow_English_Editor_Studio\jobs\<job_id>\outputs\`).
   - **IMMEDIATELY** disconnect the Colab runtime (and alert the user loudly in Roman Urdu) the moment output verification passes — **NEVER leave a Colab GPU burning idle!**
