# SKILL_COLAB_DRIVE_DIRECT_BRIDGE — Zero-Upload Colab GPU + Auto-Disconnect Unit Guard (`v12.0`)

## Why Zero-Upload Direct Drive Mount?
Uploading 500 MB – 3 GB of raw clips directly over an MCP tunnel wastes bandwidth and crashes local RAM. Instead:
1. **Sync light metadata & source folder pointers** to Google Drive (`<PRIVATE_DRIVE_ID>`) via `google-workspace-persistent` MCP.
2. **Connect Colab GPU (`open_colab_browser_connection`):** Verify live GPU (`nvidia-smi` -> T4 / L4 / A100).
3. **Mount Google Drive directly inside Colab:**
   ```python
   from google.colab import drive
   drive.mount('/content/drive', force_remount=False)
   ```
4. **Execute Heavy Workload on Colab NVIDIA GPU:**
   - `faster-whisper` (`device="cuda"`, `compute_type="float16"`)
   - Headless Playwright/Three.js/Remotion/HyperFrames rendering
   - Hardware `ffmpeg -c:v h264_nvenc -preset p5 -cq 19` + `-14.0 LUFS` audio master
5. **Write Master MP4 + `timeline.xml` + `_sync_report.html` straight to Google Drive** (and optionally download final verified MP4 to `D:\Faceless_Editor_Studio\jobs\<job_id>\`).

## MANDATORY AUTO-DISCONNECT COLAB UNIT GUARD
- Colab Pro/Free compute units keep burning even when a notebook sits idle!
- **THE INSTANT** the final MP4 and `_sync_report.html` are verified on Google Drive / local disk:
  1. Execute `from google.colab import runtime; runtime.unassign()` inside the final notebook cell (or close the connected runtime).
  2. Display a loud Roman Urdu confirmation banner:
     > `"🛑 COLAB GPU AUTO-DISCONNECTED: Render verified & saved! Compute units safe hain."`
  3. If programmatic `unassign()` cannot run, **LOUDLY ALERT THE USER** to click **Runtime -> Disconnect and delete runtime** immediately!
