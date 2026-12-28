# SKILL_FE_05 — Auto-Plug Faceless Channel & Market-Proof Updater (`v12.0`)

## 1. Auto-Plug New Faceless Channel (`scripts/auto_plug_faceless_channel.py`)
When onboarding a new Faceless channel (never Slow English!):
1. Enforce `workflow_type == "faceless"` firewall (rejects any Slow English slug/workflow).
2. Extract brand DNA (2+1 Hex Palette, Typography pair, Hook/Body ASL, Flow tail-trim, AST Visual DNA link, MG templates).
3. Generate `channel_edit_skills/<ID>_<slug>_EDIT_SKILL.md`.
4. Register channel in `workspace/custom_channels.json` AND `D:\Faceless_Editor_Studio\database\faceless_local_cache.db` via `FacelessDBAdapter` (`Editor_Plugin == "faceless-editor-studio"`).
5. Prepare namespaced row for `VIDEO_EDITOR_MASTER_DB` (`02_Channels_Edit_Specs`) and `VIDEO_EDITOR_MASTER_BIBLE`.

## 2. Market-Proof Auto-Updater (`scripts/faceless_market_updater.py`)
- Modes: `check_only` (default safe audit) and `apply_safe` (creates full backup snapshot in `D:\Faceless_Editor_Studio\backups\pre_update_<timestamp>\` BEFORE touching any file, with instant byte-for-byte rollback on any verification failure).
- Verifies integrity of `channel_edit_skills/`, `motion_templates_v10/CATALOG_40_TEMPLATES.json`, `motion_templates/PURE_CODE_100_MANIFEST.json`, `D:\Faceless_Editor_Studio\skills_vault\VAULT_INDEX.json` (read-only), and `memory/daily_editor_evolution_log.md`.
- Strictly isolated from Slow English and legacy `video-editor-studio`.
