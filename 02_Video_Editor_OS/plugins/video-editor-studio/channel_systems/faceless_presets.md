# FACELESS CHANNELS EDITING PRESETS (`faceless_presets.md` — v4.0 Visual Forensic Audit Lock)

## 1. Core Workflow (Visual Clips + Separate Voiceover Audio)
- Measure exact Voiceover (VO) duration via `ffprobe` (+ Whisper segment timestamps when available).
- Distribute visual clips across the entire VO duration so total video matches VO end cleanly (zero frozen black tail, zero abrupt cut mid-sentence).
- Apply per-channel motion (`kenburns_in`, `kenburns_out`, `pan_left`, `pan_right`) so even static/slow Flow renders feel dynamic.
- Duck `FACELESS_MUSIC_DIR` music dynamically beneath the narration (`sidechaincompress` / `-20 dB` under voice).
- **Pre-Edit Clip Integrity Gate (v4.0):** Always verify `SC_001..SC_030` hook clips and full expected clip count on disk before launching render. Never silently shift or repeat slots!

## 2. Channel Editing Profiles (Calibrated From 26-Video / 4,680-Frame Audit)
- **`born_in_lore` (`@Borninlore`) — #1 FAST-CUT PRIORITY:**
  - **Pacing:** Hook `2.2s` ASL (`25–27 cuts/min`), Body `2.8s` ASL (matches REF `3.00s` / `60 cuts in 180s`), `max_unbroken_shot_sec: 3.5`, `auto_punch_in_zoom: 1.28`. Split each 8s raw clip into 2–3 punchy angles!
  - **W3 Rescue:** Auto-detect & trim last `~1.8s` dark-silhouette tail glitch (when central dark-mask ratio jumps `> 25%`).
  - **Transitions & Overlays:** Replace black chapter cards with `0.6s VHS_REWIND` (`<< REW`), `WHIP_PAN`, or `COMIC_HALFTONE`. Render `COMIC_BUBBLE` (SVG pop `0.6→1.05→1.0` in `0.18s`), `SVG_ARROW`, `YEAR_BADGE`, `STAT_POP` — 0% baked AI text!
  - **Color Grade:** If `mean_luma > 130` (over-bright pastel like W3 Kratos `145.0`), apply subtle vignette + `contrast=1.08, gamma=0.90`.
  - **SFX Density:** `pop_bubble`, `vhs_rewind`, `comic_whoosh`, `skull_zap`, `impact_thud` + beat-driven BGM.
  - **Pre-Edit Gate:** Require `260–280` verified clips (`13–14 min` episode) / `~20×M` clips.

- **`forgotten_fleet` (`@ForgottenFleet1`) — ANTI-REPETITION + FAST DOC:**
  - **Pacing:** Hook `0–30s` `3.0s` ASL (`18–20 cuts/min`), Body `4.2s` ASL (`13–15 cuts/min`, matches REF `4.39s`), `max_unbroken_shot_sec: 4.5`.
  - **Overlays:** `TIME_STAMP_BADGE` (top-left pill + typewriter tick), `SPEC_CALLOUT`, `SHOCK_STAMP` (red-tinted portrait + bold word + bass hit), `ARCHIVAL_POLAROID` (`20–25%` framed cards + vintage grain), `MAP_ROUTE` (dark nautical chart + dashed pin).
  - **Color & Rotation:** Flip cold slate → warm amber sparks → archive sepia B&W → cyan HUD every 3 scenes (fix W3_V2 grey `sat 33.4`).
  - **Pre-Edit Gate:** Block edit if ANY `SC_001..SC_030` hook clip is missing!

- **`beyond_the_blue` (`@OfficialBeyondTheBlue`) — SAFE-ZONE & FILMIC GRADE:**
  - **Pacing:** Hook `0–30s` `3.8s` ASL, Body `5.5s` ASL (fixes W2_V3 `20.0s` & W3 `13.8s`!).
  - **Depth Badge CSS Safe Zone:** `position: fixed; top: 44px; right: 56px; max-width: 360px; white-space: nowrap; padding: 8px 16px;` (fixes `"274M DEPT"`, `"500M LIMI"` clipping!).
  - **Color Grade:** Lift crushed black frames (`mean_luma < 18` or `dark_pct > 90%`; min shadow luma `22`). Desaturate neon cyan via `eq=saturation=0.78` (`target_sat: 110–140`).
  - **Overlays:** Persistent vertical depth ruler (`8%` opacity rail), `SCALE_RULER`, `SONAR_BRAIN_XRAY`, `SEISMIC_WAVE`, `WORLD_TRENCH_MAP`. Replace slow black chapter cards with translucent `1.2s` titles over moving footage.

- **`the_opening` (`@theopeningproject`) — REALITY + MOVING-BG TEXT:**
  - **Pacing:** Hook `0–30s` `3.4s` ASL, Body `4.2s` ASL (matches REF `4.39s`; replaces old `6.0s`!).
  - **No Dead `#000` Cards:** Float `VE-02` text over softly moving atmospheric B-roll (`35%` dark scrim). Chapter titles max `1.2s` kinetic fade + soft piano swell.
  - **Mandatory Spell-Check Gate:** Check 100% of overlay text strings before render (blocks `"Never cauth in be act."` typo!).
  - **Color & Rescue Crop:** Master grade `eq=saturation=0.68:gamma=1.18:contrast=0.98` (target `luma 65–95`, `sat 80–105`). Apply `1.06x` rescue crop on `W3_V1` clips to remove left-edge `"1000-34/38"` film counter leaks!
  - **Pre-Edit Gate:** Verify all expected scene IDs (e.g., `350` for full run) exist on disk before edit.

- **`fatally_curious` (`@FatallyCurious`):** `3.0s` hazard docu rhythm, high contrast clarity, sharp cuts + tension riser/tick SFX, spell-checked HTML telemetry/ranking overlays (0% baked AI text).
- **`depth_theory` (`@depththeoryofficial`):** `3.0s` 2nd-person immersion, deliberate tension zooms, subtle low rumble bed, zero meta-tokens or film borders.
- **`deep_dive_2d` (`@DeepDive2D`):** `3.0s` word-synced vector cuts, crisp sharpness + whoosh/pop transitions.
