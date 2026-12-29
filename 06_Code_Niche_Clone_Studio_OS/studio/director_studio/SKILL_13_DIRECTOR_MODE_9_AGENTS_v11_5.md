# SKILL_13 — DIRECTOR MODE ON (v11.5 · 9 Dedicated Precision Agents · Heavy-Frame Studio · ZERO BLENDER)

## Core Doctrine
Never produce cheap 8-slide pure-code drafts! Every Director Mode 2-Minute Pro Proof MUST follow the **4-Stage Studio Pipeline**:

1. **STAGE 1 — Pre-Production Visual Boards (Inspectable FIRST!):**
   - `CHARACTER_SHEETS_BOARD.html` (Front / 3/4 / Side SVG rigs, 18–30 clickable expressions, 8 phoneme mouths, articulated shoulder/elbow/wrist/hip/knee pivots)
   - `WORLD_MAP_BOARD.html` + `world_coords.json` (top-down spatial map, locked FG/MG/BG parallax zones, prop anchor bounds — zero wall clipping or floating characters!)
   - `STORYBOARD_MASTER.html` (35–48 distinct shot panels for 2 minutes, 2.2s–3.5s avg pacing, blocking, camera glide arrows, light direction, spoken timestamps)
2. **STAGE 2 — 9-Agent Split-File Assembly (Zero Code Collisions):**
   - `01_director_showrunner` -> `director/SHOT_SCRIPT_MASTER.json` (Pacing, emotional arc, VETO gate)
   - `02_char_sheet_rigger` -> `assets/characters/` (30 expressions, blinks, breathing, phoneme lip-sync)
   - `03_world_mapper_art` -> `assets/worlds/` (Top-down maps, parallax layers, Three.js WebGL sets)
   - `04_storyboard_svg_architect` -> `storyboard/` (35–48 visual SVG panels + HTML flipbook)
   - `05_camera_motion_director` -> `camera/camera_rig.js` (23-frame eased glides, whip-pans, Dutch tilts)
   - `06_lighting_shader_director` -> `lighting/lookdev_rig.js` (Key/rim light, purple shadows, ink outlines, DOF)
   - `07_heavy_frame_animator` -> `animation/frame_engine.js` (3,600–7,200 active frames; zero static holds >1.0s)
   - `08_sound_sfx_foley_director` -> `audio/sfx_timeline.json` (Frame-locked whooshes, pops, footsteps, risers)
   - `09_music_mix_master_director` -> `audio/music_mix_master.py` (Dynamic score, 0.4s pre-twist silence drop, `-20 dB` ducking, `-14.0 LUFS`)
3. **STAGE 3 — 3-Pass No-Stop Heavy Frame Refinement (`heavy_frame_refiner.py`):**
   - **Pass 1 (Geometry & Blocking):** Verify coordinates, zero clipping, zero dead static frames.
   - **Pass 2 (Lookdev, Ink & Lighting):** Verify thick ink strokes, colored purple/indigo shadows (`luma >= 22`), rim light, DOF blur.
   - **Pass 3 (Camera, Timing & Audio Sync):** Verify eased camera curves, SFX sync, `-14.0 LUFS / -1.0 dBTP`.
   - Auto-loop & patch failing shots until Director Score `>= 95/100`!
4. **STAGE 4 — Final Delivery & Acceptance Gate:**
   - Output `FINAL_2MIN_PRO_PROOF.mp4` + `DIRECTOR_QA_REVIEW_BOARD.html` with Pass 1 vs Pass 3 frames and `[✅ ACCEPT — IT'S PRO]` unlock gate.
5. **STAGE 5 — Mandatory v12.5 TOI/Cartoon Anti-Jank Bridge:**
   - For ALL TOI / What-If / Superhero / 3D Cartoon builds, ALWAYS load **`SKILL_14_VIRAL_TOI_CARTOON_MASTER_OS_v12_5.md`** + **`LESSONS_LEARNED_RULES.md`** FIRST, default to our installed `what-if-kit/engine/` articulated 3D toon rigs (`people.js` + `core.js` beveled `{ hull: 1, b: 0.05 }`), enforce the **15-Second Demo Gate** before 1–2 min / 19-min renders, and log every caught mistake permanently into `LESSONS_LEARNED_RULES.md`!
