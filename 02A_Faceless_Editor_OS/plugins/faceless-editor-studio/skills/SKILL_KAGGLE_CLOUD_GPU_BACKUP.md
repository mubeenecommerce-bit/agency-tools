# SKILL_KAGGLE_CLOUD_GPU_BACKUP — Official Kaggle CLI 30 Hr/Wk Dual-T4 Backup (`v12.0`)

## When to Activate (Tier 2 Fallback)
Use **Tier 2 Kaggle Cloud GPU** ONLY when:
- Tier 1 Google Colab NVIDIA GPU hits quota / cooldown / disconnect, AND
- The user prefers cloud GPU over local Intel QuickSync (`h264_qsv`).

## Setup & Official CLI Rules (Zero Workarounds / Zero TOS Violations)
1. Requires user's own authenticated Kaggle API token (`~/.kaggle/kaggle.json`) and official `kaggle` Python CLI (`pip install kaggle`).
2. **Free Allocation:** Up to **30 hours/week** of **NVIDIA Dual-T4 (2× 16 GB VRAM)** or **P100** cloud GPU via official Kaggle Kernels (`kaggle kernels push`).
3. **Workflow:**
   - Package lightweight job script (`kernel-metadata.json` with `"enable_gpu": true`, `"enable_internet": true`) + Google Drive download/upload link (or Kaggle Dataset upload).
   - Push kernel: `kaggle kernels push -p D:\Faceless_Editor_Studio\jobs\<job_id>\kaggle_bundle\`
   - Monitor status: `kaggle kernels status <username>/<kernel-slug>`
   - Download outputs when `complete`: `kaggle kernels output <username>/<kernel-slug> -p D:\Faceless_Editor_Studio\jobs\<job_id>\output\`
4. Kaggle kernels automatically terminate GPU allocation the second the script finishes — zero idle unit burn!
