# SKILL_FE_06 — Independent QC Auditor & Day-by-Day Self-Evolution Loop (`v12.0`)

## 1. Independent Zero-Trust QC Gate (`scripts/faceless_qc_auditor.py`)
Every rendered Faceless MP4 MUST pass automated FFprobe + FFmpeg forensic inspection:
- **Stream & Resolution Check:** Valid H.264/AAC, 1920×1080 (or target), expected fps & duration.
- **`blackdetect`:** Flags any unintentional black flash `>= 0.30s`.
- **`freezedetect`:** Flags any frozen frame `>= 2.0s`.
- **`silencedetect`:** Flags dead-air audio gaps `> 1.5s`.
- **`ebur128` Loudness Audit:** Verifies Integrated LUFS within `-14.0 ± 1.5 LUFS` and True Peak `<= -0.5 dBTP`.
- **Visual Sync Report:** Generates a clean, self-contained HTML report (`_sync_report.html`) with pass/fail gates and exact timestamps so only failing scenes are patched via `patch_faceless_scene`.

## 2. Self-Evolution Loop (`scripts/faceless_self_learner.py`)
After every verified Faceless edit:
1. Updates rolling stats (`hook_asl`, `body_asl`, `mg_pct`, `lufs`, `flaw_counts_by_gate`, `template_win_rates`) in `memory/CHANNEL_EDIT_MEMORY.json` and `D:\Faceless_Editor_Studio\memory\FACELESS_EDIT_MEMORY.json`.
2. Appends timestamped lesson entry to `memory/daily_editor_evolution_log.md` and `## LEARNED EPISODE REFINEMENTS` in the channel's `channel_edit_skills/*_EDIT_SKILL.md`.
3. Logs structured job & lesson rows in `D:\Faceless_Editor_Studio\database\faceless_local_cache.db` (strictly namespaced `faceless-editor-studio`).
