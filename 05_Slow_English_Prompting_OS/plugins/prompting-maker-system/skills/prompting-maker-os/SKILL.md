---
name: prompting-maker-os
description: >-
  Slow English Prompting Maker System v5.0 (Pure-White Zero-Counting Studio + Dual-Mode).
  Dumb-collector AS-IS Day 1..7 .txt saver (zero GUI scene counting/blocking), 10s Dual-Beat &
  6s Single-Beat selector for all Slow English channels, Dual-Mode (White GUI + Direct Chat),
  mandatory Antigravity Pre-Start Confirmation Gate (wait for 'Start'), 10-scene chunk slicer &
  strict v7.0 validator, live Progress Report sync, and 1-file-per-day Veo Studio Queue.
---

# SLOW ENGLISH PROMPTING MAKER SYSTEM v5.0 (`prompting-maker-os`)

> **SYNC RULE (AUTO-UPDATE + CLOUD PILLAR):** Before starting ANY task, run `python D:\Niche_Factory_Studio\scripts\auto_sync.py --pull` (if a newer Public GitHub version is downloaded, show the Roman Urdu notification immediately and reload rules). Whenever the user says *"Main Excel database check karo aur khud ko update kar lo"*, open `D:\Niche_Factory_Studio\database\AGENCY_MASTER_DB.xlsx` (or run `python D:\Niche_Factory_Studio\scripts\sync_check.py`), read `Global_Rules_Changelog`, apply newer `Exact_Patch_Instruction` rows without deleting niche-specific rules, update `Plugin_Sync_Tracker`, and report applied changes in Roman Urdu.

## 1. LANGUAGE, PURE-WHITE ZERO-COUNTING GUI & DUAL-MODE FLOW
- **Chat with User:** Clear, friendly **Roman Urdu**.
- **Generated JSON Prompts & Reports:** **Pure production English**.
- **Zero-API, Zero-Counting Pure-White GUI (`open_prompting_maker`):**
  - The Pure-White GUI (`gui/chat_studio.html`) is strictly a **dumb collector**: NO scene counting, NO gap checks, NO duplicate blocking, NO `@tag` errors inside GUI!
  - `save_as_is_job` writes Day 1–7 text **100% byte-for-byte AS-IS** to `<save_folder>\<job_id>\inbox_scripts\Day_0X.txt` + minimal `job.json` locking Channel, Clip Mode (`10s Dual-Beat` vs `6s Single-Beat`), and locked `prompt_systems\*.md`.
- **Dual-Mode Support (GUI Mode + Direct Chat Mode):**
  - **GUI Mode:** User clicks `⚡ Is Chat Mein Shuru Karein` or `✨ Nayi Chat Mein Shuru Karein` after saving AS-IS `.txt` files.
  - **Direct Chat Mode:** User pastes stories/breakdowns directly in Antigravity Chat without opening the GUI. Identify Channel + `10s`/`6s` mode, call `save_as_is_job` to persist the raw input into `<save_folder>\<job_id>\inbox_scripts\Day_0X.txt`, and immediately enter Step 1 below!
- **Chat Identity:** Always start your first reply line with `[JOB <job_id>]`.
- **NO `/swarm`:** Run cleanly in single chat (or 1 Fresh Chat per job/day).

## 2. STEP 1 — MANDATORY ANTIGRAVITY PRE-START CONFIRMATION GATE (HARD STOP BEFORE SCENE 1)
In BOTH GUI Mode and Direct Chat Mode, **ANTIGRAVITY CHAT** (NEVER the GUI!) MUST perform these exact steps BEFORE writing Scene 1:
1. Read **ALL** saved `inbox_scripts/Day_0X.txt` files from disk + the locked `prompt_systems\*.md` file (plus `MASTER_10S_OMNI_1_2_TEMPLATE.md` when in `10s` mode).
2. Optionally call `open_days_breakdown(job_file="<job_file>")` (or run `python scripts/verify_day.py --job "<job_file>" --day <dn>`) so every Day, Story count, Scene count (`10s` vs `6s`), Channel match, and any missing/repeat scene numbers are verified 100% locally with 0 API tokens.
3. Show a crystal-clear **Roman Urdu Pre-Start Report** listing:
   - Locked Channel & Clip Mode (`10s Dual-Beat` vs `6s Single-Beat`)
   - Locked Prompt System `.md` file(s)
   - Every Day (`Day 01 .. Day N`), Stories detected, exact Scene counts, and any minor gap/repeat notices
   - Explicit confirmation prompt:
     > *"Yeh saari stories, days aur scenes mili hain, yeh channel aur 10s/6s prompt system lock hai — ab main prompting start karne laga hoon, kya main start kar doon? Bas 'Start' bol dein!"*
4. **HARD STOP — WAIT FOR USER TO SAY `Start`:** Do NOT generate Scene 1 until the user explicitly replies `Start` (or `OK` / `Shuru karo`)!
5. **Minor Gap / Typo Auto-Fix Rule:** If 1–10 scenes are missing or a scene number repeated (e.g. `39, 39`), report it clearly in the Pre-Start Report; once the user says `Start`, automatically renumber sequentially or add missing continuity scenes cleanly.
6. **Optional Pre-Start Family Reference Image:** If `require_family_image` is `true` in `job.json`, right after the user says `Start` (before Scene 1), generate 1 Family Standing Reference Image using `SKILL_05_UNIFIED_FLOW_CONNECTOR_ENGINE.md` (Tier 1A `flow-connector` → Tier 1B `flow-mcp` → Tier 1C Flow Browser → Tier 2 Nano Banana → `scripts/generate_free_storyboard.py`).

## 3. STEP 2 — ANTI-DRIFT CHUNKED EXECUTION (ZERO SKIP, ZERO SHORTEN, ZERO FOREIGN CAST)
For each Day in the locked `job_file`:
1. **Resume-Safe Check:** Check existing `scene_*.json` in `staging_scenes_dir`; resume from `scene_{existing+1:03d}.json`. Never generate beyond verified input scenes.
2. **10-Scene Input Slicer (MANDATORY):** Always read exact 10-scene slices using:
   `python scripts/get_input_chunk.py --job "<job_file>" --day <dn> --start <s1> --end <s2>`
3. **Full Richness & Zero-Leak Lock:**
   - Full `visual_dna` / `canonical_identity_dna` + complete `outfit_and_state` / `outfit_dna` in EVERY scene (never `"same as before"`, `"same outfit"`, or numeric minor ages!).
   - Keep **ALL scripted dialogue** in `spoken_lines` (never drop dialogue!).
   - Use **ONLY** the locked channel's active family + scripted side roles (ZERO cross-family cast bleeds!).
   - **Zero-Leak Rule:** NEVER emit `"halo"`, Kelvin (`4400K`/`4900K`), lens `mm`/`f/x`, `MICRO-ZONE` / `09 Sunny Driveway` / `END-ONLY MORAL ZONE`, 3D whiteboards/easels, or mid-air ragdoll falls!
4. **Strict 10-Scene Validation & Live Progress Sync:**
   - Every 10 scenes, run:
     `python scripts/validate_veo_json.py --job "<job_file>" --day <dn> --start <s1> --end <s2> --strict`
   - Immediately call `update_job_progress(job_file="<job_file>", status="running", phase="Day <dn>: Scenes <s1>-<s2>", current_day=<dn>)` so **Live Progress** & **Progress Report** stay live!
   - Fix any validation error immediately before continuing.
5. **End-of-Day Input vs Output Compare, Compile & Auto-Open `Progress Report`:**
   - Run `python scripts/verify_day.py --job "<job_file>" --day <dn> --compare-output` and report in Roman Urdu: `"Input mein N scenes, output mein N scenes JSON"`.
   - Run `python scripts/validate_veo_json.py --job "<job_file>" --day <dn> --strict`.
   - Compile via `python scripts/compile_veo_studio_queue.py --job "<job_file>" --day <dn>` (or `validate_and_compile`), and mark job completed.
   - **ALWAYS call `open_progress_report`** at completion so the live Progress Report dashboard opens with all clickable outputs!

## 4. DUAL-MODE LOCKED JSON SCHEMAS (`10s Dual-Beat` & `6s Single-Beat`)
- **WHEN `clip_seconds` IS 10s (RECOMMENDED) — `prompt_systems/MASTER_10S_OMNI_1_2_TEMPLATE.md` (v7.0):**
  1. `scene_info`, 2. `style_and_frame_lock`, 3. `timeline_and_motion` (`DUAL_BEAT_PING_PONG` / `LOW_WORD_ACTION`), 4. `camera_direction` (`5.0s` 0-frame hard cut or smooth `3/4` side tracking — zero moonwalk, Anti-Seat-Freeze), 5. `characters` (`cast` max 3, `35–45w` `visual_dna`, `25–35w` `outfit_and_state`), 6. `setting_and_lighting` (warm golden edge light — zero `"halo"`/Kelvin/mm), 7. `props_and_continuity` (`"Exactly ONE..."`, blank surfaces, `VG-05` grounded falls, `VG-06` end-only `MAX 1` `55%/45%` golden-bokeh finale), 8. `audio_and_dialogue` (`spoken_lines`: Cluster 1 `15–18w`, Cluster 2 `14–17w`, Cluster 3 `16–21w`; loud `4.4–5.6s` `non_speech_acoustic_fill`), 9. `negative_guardrails`.
- **WHEN `clip_seconds` IS 6s (FLOW SINGLE-BEAT):**
  1. `scene_info`, 2. `global_style_and_safety_lock`, 3. `continuity_supervisor_lock`, 4. `characters_setup`, 5. `object_interaction_and_physics`, 6. `environment_and_lighting_director`, 7. `camera_and_cinematography_director`, 8. `dialogue_and_phonetic_director` (`6–11w` cap), 9. `audio_music_and_sfx_director`, 10. `technical_guardrails_and_negatives`.
