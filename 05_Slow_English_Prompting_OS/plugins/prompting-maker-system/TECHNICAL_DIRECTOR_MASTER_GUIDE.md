# TECHNICAL DIRECTOR MASTER GUIDE — PROMPTING MAKER SYSTEM

**Architecture:** 3-Layer Production System + 8 Cinematic & Continuity Director Modules + Low-Token Progressive Loader + Automated Python Validator & Veo Studio Queue Compiler.

---

## 1. COMPLETE CHANNEL INTELLIGENCE MATRIX

| Channel Key | Display Label | Scenes / Day | Stories / Day | Clip Duration | Prompt System File |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `miller_baby` | Miller Baby | 240 | 4 × 60 | `6.0s` (Flow Credits) | `prompt_systems/miller_baby_6s_240.md` |
| `tony_baby` | Tony Baby | 240 | 4 × 60 | `6.0s` (Flow Credits) | `prompt_systems/tony_baby_6s_240.md` |
| `robert` | Robert Family | 120 | 2 × 60 | `10.0s` (Veo / Gemini) | `prompt_systems/robert_family_10s_120.md` |
| `passion_watson` | Passion / Watson Family | 120 | 2 × 60 | `10.0s` (Veo / Gemini) | `prompt_systems/watson_passion_10s_120.md` |
| `anna_chen` | Anna / Chen Family (with Baby Daisy) | 120 | 2 × 60 | `10.0s` (Veo / Gemini) | `prompt_systems/anna_chen_10s_120.md` |
| `jack` | Jack Family — Manhattan Penthouse | 120 | 2 × 60 | `10.0s` (Veo / Gemini) | `prompt_systems/jack_family_10s_120.md` |
| `carter` | Carter Family — Miami Mansion | 120 | 2 × 60 | `10.0s` (Veo / Gemini) | `prompt_systems/carter_family_10s_120.md` |
| `miller_good_vs_bad` | Miller Good vs Bad (Classic) | 120 | 2 × 60 | `10.0s` (Veo / Gemini) | `prompt_systems/miller_good_vs_bad_10s_120.md` |
| `miller_vs_vance` | Miller vs. Vance Rivalry (8-Char + School) | 120 | 2 × 60 | `10.0s` (Veo / Gemini) | `prompt_systems/miller_vs_vance_10s_120.md` |
| `husky_police` | Husky Police | 120 | 2 × 60 | `10.0s` (Veo / Gemini) | `prompt_systems/husky_police_10s_120.md` |
| `custom` | Brand-New Custom Channel | User-defined | User-defined | `6s` / `8s` / `10s` / custom | `prompt_systems/custom_<name>.md` or `CUSTOM_CHANNEL_TEMPLATE.md` |

---

## 2. PRIORITY HIERARCHY (CONFLICT RESOLUTION LOCK)

1. **TIER 1 — ABSOLUTE LOCKS:**
   - **100% Stylized 3D Pixar-Disney CGI:** Clay-like smooth matte skin with warm subsurface scattering, physically simulated hair/cloth, 8K rendering. Zero photorealistic humans, zero live-action footage.
   - **Single Full-Bleed 16:9 Frame:** Zero 2x2 grids, zero split-screens, zero UI icons, zero burned-in subtitles, zero watermarks.
   - **100% Child-Safe No-Danger Family Comedy:** Zero harm, blood, or unsafe stunts.
   - **Strict Script & Story Fidelity:** Follow exact scene order, actions, characters, and dialogue. Never invent, merge, split, or reorder scripted scenes.
2. **TIER 2 — IDENTITY, HEIGHT & CONTINUITY LOCKS:**
   - **60+ Word Canonical DNA:** Copy verbatim from the active `prompt_system_file` into `canonical_identity_dna` in every scene.
   - **Minor Safety Filter Rule:** Never write numeric minor ages (`age 2`, `age 5`, `age 7`) in rendered JSON fields. Always pair life-stage (`toddler boy`, `early-elementary boy`, `elementary-age girl`) + exact height (`ft/in` & `cm`).
   - **Equal Height Locks:** Keep sibling/rival equal heights exact (e.g., Robert: Scarlett & Steve `3'9" / 115 cm`; Watson: Tom & Lilly `4'0" / 122 cm`; Jack: Lily & Noah `4'6" / 137 cm`; Carter: Grace & Noah `4'3" / 130 cm`; Miller vs. Vance: Maya & Zoe `4'6" / 137 cm`, Leo & Max `4'1" / 124 cm`).
   - **Zero Lazy Placeholders:** Never write `"same as before"`, `"same outfit"`, `"as above"`, or `"active"`. Repeat full `outfit_dna` in every scene.
3. **TIER 3 — CINEMATIC & PHYSICS EXECUTION:**
   - **Visual Storytelling:** Every clip has Visual Hook (`0–1.5s`), Peak Action (`1.5–4.5s`/`7.5s`), and Visual Payoff (`end-frame hold`).
   - **FACS Facial Acting:** Separate permanent personality from current scene emotion (eye aperture, brow angle, mouth shape, cheek tension, head tilt).
   - **7-Step Object Physics Chain:** `1. SEE -> 2. REACH -> 3. CONTACT -> 4. GRIP -> 5. MOVE -> 6. RELEASE/HOLD -> 7. REACTION` with timestamps.
   - **Camera Grammar:** One continuous breathing camera move; zero jump cuts during active dialogue; never place camera in front of a walking character causing moonwalking.
4. **TIER 4 — AUDIO & DIALOGUE CLARITY:**
   - **Lip-Sync Isolation Lock:** Explicitly list `ACTIVE SPEAKER: [name ONLY]` vs `SILENT LISTENERS: [all others, zero mouth sync]`.
   - **Slow English A2 Cap:** Max `11` words per scene (`10–13` allowed in Miller vs. Vance; `4–6` for Baby Henry/Charlie micro-bursts; if script line is longer, keep verbatim and log in summary). Kids say `"Mom"` and `"Dad"`.
   - **Broadcast Mix:** `-18dB` music score with vocal ducking, `10%` warm room/outdoor ambience, frame-locked foley, `-3dB` normalized vocal ceiling.

---

## 3. STORY CLOSET, OUTFIT CHANGE & NEW CHARACTER PROTOCOLS

### A. Story Closet & Clothing Change Protocol
1. If the script defines a **Story Closet / Wardrobe Master Lock** (like Set 2 Outing/Backyard), use it verbatim across every scene of that story.
2. Otherwise, use the family `.md` file's **Outfit 1 (Default)**.
3. Whenever a scripted clothing change or state update occurs (bedtime pajamas, getting wet, grass stain, chalk dust, paint flake, bike helmet, gold star sticker), document in `prop_and_outfit_state` and `outfit_dna`:
   `"[Name] now wearing [new outfit]. Previous outfit was [old outfit] but changed because [reason]."`
   Keep the updated outfit in all subsequent scenes until the next scripted change.

### B. Dynamic New Character DNA Generator (90w / 40w / 20w)
When any non-family character appears (police officer, teacher, neighbor, vendor, lifeguard, grandma, doctor):
1. Register them **before** their first scene in `<day_staging>/new_characters_registry.md`:
   - **Name, Role & Exact Height (`ft/in` & `cm`):** e.g., Adult Man `5'8"–6'1" (173–185 cm)`, Adult Woman `5'2"–5'7" (157–170 cm)`, Child `3'8"–4'2" (112–127 cm)`.
   - **Canonical Identity DNA (60–90 words):** Pixar-Disney 3D animated, clay-like rendering, life-stage + height, build, hair, eyes, face, skin, personality energy.
   - **Outfit DNA (40 words):** Complete clothing + shoes + accessories.
   - **Voice Profile (20 words):** Pitch, texture, cadence.
2. Copy their DNA and Outfit **verbatim** into every scene where they appear.

---

## 4. LOCKED JSON SCHEMAS (v6.0 10s UNIVERSAL + 6s FLOW) & VEO STUDIO QUEUE FORMAT

### A. 10-Second Omni 1.2 v6.0 Universal Body (`prompt_systems/MASTER_10S_OMNI_1_2_TEMPLATE.md`)
Used across all 3 separate clusters (**Baby** `0–16w`, **No-Baby** `12–18w`, **Good vs. Bad** `14–22w`):
1. `scene_info` (`scene_number`, `scene_title`)
2. `style_and_frame_lock`
3. `timeline_and_motion` (`duration`, `pacing_mode`, `half_1_action`, `mid_clip_shift`, `half_2_payoff`)
4. `camera_direction` (`shot_plan`, `eye_line_and_grounding`)
5. `characters` (`count_and_relative_scale`, `cast`: `name`, `role`, `visual_dna` `35–45w`, `outfit_and_state` `25–35w`, `acting_and_blocking`)
6. `setting_and_lighting` (`environment`, `lighting_and_mood` — Zero-Leak plain English)
7. `props_and_continuity` (`entry_continuity`, `hero_prop_physics` starting with `"Exactly ONE..."`, 100% blank cards/signs/badges)
8. `audio_and_dialogue` (`speaker_control`, `spoken_lines`, `non_speech_acoustic_fill` — NEVER `"Zero dialogue"`/`"silence"`, `music_and_ambience`)
9. `negative_guardrails`

### B. 6-Second Veo 3 / Flow 10-Key JSON Schema (`miller_baby_6s_240.md` / `tony_baby_6s_240.md`)
1. `scene_info` (`scene_number`, `scene_title`, `duration_and_fps`, `dramatic_purpose_and_hook`)
2. `global_style_and_safety_lock`
3. `continuity_supervisor_lock` (`scene_to_scene_link`, `room_geography_and_axis`, `prop_and_outfit_state`)
4. `characters_setup` (`active_character_count`, `scale_and_height_hierarchy`, `character_list`)
5. `object_interaction_and_physics` (`active_prop_description`, `seven_step_interaction_chain`, `three_beat_action_timeline`, `gravity_and_collision_lock`)
6. `environment_and_lighting_director` (`set_design_and_material_textures`, `three_point_lighting_and_star_glow`)
7. `camera_and_cinematography_director` (`shot_grammar_and_lens`, `motivated_camera_choreography`)
8. `dialogue_and_phonetic_director` (`lip_sync_isolation_lock`, `spoken_lines`)
9. `audio_music_and_sfx_director` (`tv_show_musical_leitmotif`, `warm_room_ambience_layer`, `frame_locked_foley_and_kid_accents`)
10. `technical_guardrails_and_negatives` (`render_output_lock`, `negative_constraints`)

### Veo Studio Single-File Queue Lock (`Day_XX_Veo_Studio_Queue.txt`)
- Generated automatically by `scripts/compile_veo_studio_queue.py`:
  - **Line 1:** ONE top heading line ONLY (e.g. `Day 1 — Passion — Total 2 Stories (120 Scenes)`)
  - **Blocks:** Raw `{ ... }` JSON objects ONLY
  - **Spacing:** **EXACTLY 2 blank lines (`\n\n\n`)** between every closing `}` and next opening `{`
  - **Prohibited inside `.txt`:** NO ` ```json `, NO `SCENE 01 —` labels, NO `Technical Director Mode Activated` filler!
  - **Paired Outputs in `Day_XX/`:** `Day_XX_Veo_Studio_Queue.txt` + `Day_XX_Master.docx` + `Day_XX_Summary_Report.md` + `scenes_json/`.

---

## 5. CLI & AUTOMATION COMMAND REFERENCE

```powershell
# 1. System Readiness Check
python scripts/check_setup.py

# 2. Analyze 1 to 7 Day Breakdowns
python scripts/analyze_breakdowns.py day1.txt day2.txt

# 3. Lock a Job (Preset or Custom Channel + Custom Prompt + D:\ Output)
python scripts/setup_job.py --channel custom --channel-name "My New Channel" --custom-prompt-file "my_prompt.md" --clip-seconds 10 --output-dir "D:\Veo_Outputs" day1.txt

# 4. Validate Every Batch of 10 Scenes
python scripts/validate_veo_json.py --dir "workspace/staging_scenes/day_01/scenes_json" --expected 10

# 5. Compile Single-File Veo Queue + Word (.docx) + Weekly Dashboard
python scripts/compile_veo_studio_queue.py --job workspace/active_job.json --all
```
