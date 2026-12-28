# SKILL_SE_06 — Slow English Self-Evolution & Episode Memory

## Continuous Quality Learning (`scripts/se_self_learner.py`)
After every completed episode and Kids/Lip-Sync QC pass, Slow English Video Editor v12.0 automatically records lessons without ever touching any other plugin's memory:
1. **Local Memory Ledger:**
   - `D:\Slow_English_Editor_Studio\memory\SLOW_ENGLISH_EDIT_MEMORY.json`: stores episode metrics (`lip_sync_drift_ms`, `avg_luma`, `lufs_measured`, `subtitles_enabled`, `ypp_props_used`, `render_tier`, `qc_passed`).
   - `D:\Slow_English_Editor_Studio\memory\daily_se_evolution_log.md`: chronological Roman Urdu + English learning journal.
2. **Per-Channel Skill Refinement:**
   - Appends verified channel-specific pacing, subtitle line-break, BGM ducking, or lip-sync trim refinements under `## LEARNED EPISODE REFINEMENTS` in `channel_systems/channel_edit_skills/<channel>_EDIT_SKILL.md`.
3. **Namespaced Shared DB Sync:**
   - Writes strictly through `database/slow_english_db_adapter.py` using `Editor_Plugin = "slow-english-video-editor"` and `track = "Slow English"`, caching locally in `D:\Slow_English_Editor_Studio\database\slow_english_local_cache.db` (SQLite WAL) and queueing cloud mirror updates for `VIDEO_EDITOR_MASTER_DB` (`1IHxjdex4POFsbPDDnEEXLmyQdcJ9k_8zd0PmAUnEgVk`).
