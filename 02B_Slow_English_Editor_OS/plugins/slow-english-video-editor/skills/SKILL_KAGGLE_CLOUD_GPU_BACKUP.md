# SKILL_KAGGLE_CLOUD_GPU_BACKUP — Tier 2 Cloud GPU Fallback (30 hr/wk Free)

## When to Activate Tier 2
Activate **Tier 2 Kaggle Cloud GPU** (`P100` or `T4 x2` — 30 free GPU hours/week) automatically via `cloud_first_render_router.py` whenever:
- Tier 1 Google Colab NVIDIA GPU quota is exhausted, disconnected, or cooling down; AND
- `kaggle.json` credentials or a configured Kaggle runner endpoint are available.

## Execution Contract
1. **Package Job Bundle:** `cloud_first_render_router.py` generates `kaggle_job_bundle.json` containing the verified FFmpeg filtergraph, `code_rescue_enabled: false`, `dialogue_buffer_sec: 0.15`, subtitle `.ass` recipe, and bright warm family color parameters.
2. **GPU Acceleration:** Uses `h264_nvenc` + GPU `faster-whisper` inside a private Kaggle Kernel (`enable_gpu: true`, `enable_internet: true`).
3. **Output Pull-Back:** Downloads final `.mp4` + QC report back to local PC (`D:\Slow_English_Editor_Studio\jobs\<job_id>\outputs\`) and syncs status via `slow_english_db_adapter.py`.
4. **Session Hygiene:** Kaggle kernels terminate automatically upon script exit, guaranteeing zero wasted weekly GPU quota.
5. **If Both Tier 1 & Tier 2 Are Offline:** HARD STOP and ask the user whether to connect Colab/Kaggle OR explicitly enable `emergency_local_override=True` (Intel QuickSync `h264_qsv` ONLY).
