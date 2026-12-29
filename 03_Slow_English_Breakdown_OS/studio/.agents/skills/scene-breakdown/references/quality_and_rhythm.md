# Quality Standards, Expanded Anti-Leak Sanitizer & Filmmaker Visual-Arrest Rules (`VG-01..VG-06`)

> Enforced jointly by **Agent 4 (Netflix Director)**, **Agent 5 (Forensic QA)**, and **0-Token `validate.py`**.

---

## 1. Hard Quantitative Limits (Per Cluster — `MODE 6S` vs `MODE 10S DUAL-BEAT`)

| Rule | Cluster 1 (Non-Baby) | Cluster 2 (Baby Multi) | Cluster 3 (GvB Adult) | Custom (Future) |
| :--- | :---: | :---: | :---: | :---: |
| **6s** Dialogue Target (**Hard Max**) | `6–10w` (**`12w`**) | `5–9w` (**`11w`**) | `7–11w` (**`13w`**) | `6–10w` (**`12w`**) |
| **10s** Anti-Starvation Target (**Hard Max**) | **`15–18w` (`19w`)** | **`14–17w` (`18w`)** | **`16–21w` (`22w`)** | **`15–18w` (`19w`*)** |
| **10s** Starvation Warning Threshold | Warn if `>35%` speaking scenes `<11w` | Warn if `>35%` speaking scenes `<11w` | Warn if `>35%` speaking scenes `<11w` | Warn if `>35%` speaking scenes `<11w` |
| **6s / 10s** Action:Talk Ratio | `50:50` / **`55:45`** | `60:40` / **`65:35`** | `45:55` / **`50:50`** | `55:45` / **`55:45`** |
| Rendered Episode Speed (WPM) | **`92–102 WPM`** | **`88–98 WPM`** | **`98–112 WPM`** | **`92–102 WPM`** |
| Silent Visual/SFX Beats (`0w`) | `3–4/60` (`6s`) · **`1–2/36` (`10s`)** | `3–4/60` (`6s`) · **`1–2/36` (`10s`)** | `2/60` (`6s`) · **`1–2/36` (`10s`)** | **`1–2/36` (`10s`)** |
| Hook Tight `60%` Face/Prop CU % (`SC_001–003`) | **`55–65%`** (`>=3–4` of `6` halves) | **`55–65%`** (`>=3–4` of `6` halves) | **`55–65%`** (`>=3–4` of `6` halves) | **`55–65%`** |
| Foreground Chars / Frame | `2 ideal · 3 HARD MAX` | `2 ideal · 3 HARD MAX` | `2 ideal · 3 HARD MAX` | `2 ideal · 3 HARD MAX` |
| Outfit Lock per Card | Full `~38w` solid clothes-only + `[STATE]` | Full `35–40w` solid clothes-only + `[STATE]` | Full `35–42w` solid clothes-only + `[STATE]` | Full solid + `[STATE]` |
| Fall / Danger / Consequence (`VG-05`) | `2 sc` (`6s`) · **`1 sc` 3-Phase Grounded (`10s`)** | `2 sc` (`6s`) · **`1 sc` 3-Phase Grounded (`10s`)** | `2 sc` (`6s`) · **`1 sc` Receipt/Grounded (`10s`)** | **`1 sc` 3-Phase Grounded (`10s`)** |
| Mid-Story Teaching / YPP Finale (`VG-06`) | **`0` Mid-Story · `MAX 1` End Bokeh Card** | **`0` Mid-Story · `MAX 1` End Bokeh Card** | **`0` Mid-Story · `MAX 1` End Bokeh Card** | **`0` Mid-Story · `MAX 1` End Bokeh Card** |
| Bad-Lead Ratio | N/A | N/A | **`45–46%`** of total scenes | N/A |
| Lighting Preset Codes (header only!) | `RL-01..RL-06` | `L-01..L-06` | `ML-K1..ML-K6` | Custom |

*\*Custom channels can override `word_cap_10s` in `channel.json`. See `references/mode_10s_dual_beat.md` for complete Dual-Beat laws.*

---

## 2. Zero-Tolerance Banned Leaks, Glitches & Template-Slop (`validate.py` Hard Error List)

Any match inside scene prose/dialogue fields triggers an immediate **ERROR** and blocks `PASS`:

### A) Lazy Shortcut / Placeholder Bans
- `same outfit`, `same clothes`, `same as above`, `same as before`, `same as scene`, `as above`, `see previous`
- `continue similarly`, `similarly for`, `rest of scenes`, `remaining scenes`
- `TBD`, `TODO`, `PLACEHOLDER`, `FIXME`, `lorem ipsum`, standalone `...` inside non-dialogue fields
- Grouped cards: `SC_024–028`, `Scenes 10-15`, `Scene 12–16`

### B) Expanded Zero-Leak Visual Sanitizer (`VG-04` — Wall-Burn, Neon-Halo & Easel Blocker)
- **Neon Angel-Ring Leak:** `\bhalo\b` (`"halo rim light"`, `"golden halo"`, `"angelic halo"` -> always write `"warm golden edge light"`!).
- **Architectural Wall/Roof Sign Leaks:** `\bend[- ]only\b`, `\bmoral\s+zone\b`, `\bmicro[- ]zone\b`, numbered zone titles `\b0[1-9]\s+[A-Z][a-z]+\s+(?:Living|Kitchen|Driveway|Porch|Bedroom|Bathroom|Yard|Park)` (e.g., `"09 Sunny Driveway"`), `Zone A3`, `BG-09A`, `T-01`, `R-03`, `RL-01`, `ML-K1`.
- **3D Classroom Board / Easel Leaks (`VG-03` & `VG-06`):** `whiteboard`, `flashcard`, `chalkboard`, `blank easel`, `blank white easel`, `blank wooden easel`, `unpainted wooden easel`, `#FFEB3B`, `#1A1033`, `Yellow Flashcard #2`, `Clean Recap` inside `prop_lock` or `action`! (All vocabulary UI overlays belong **100% in `editor_overlay` over clean Right-`45%` golden bokeh**!)
- **Kelvin / Lens / Camera Specs:** `4400K`, `4500K`, `4800K`, `4900K`, `5200K`, `5600K`, `2800K`, `1400K`, `Kelvin`, `24mm`, `28mm`, `35mm`, `50mm`, `70mm`, `85mm`, `450mm`, `f/1.8`, `f/2.2`, `f/2.8`, `1.2m`
- **Render Buzzwords:** `Unreal Engine`, `Octane`, `Redshift`, `V-Ray`, `8k`, `4k`, `photorealistic`, `hyperrealistic`, `ray tracing`
- **Numeric Heights & Ages:** `5'11"`, `5'4"`, `3'9"`, `2'7"`, `471"`, `180 cm`, `Age 19`, `age 21`
- **Script-Bleed & Spoken SFX:** `HAHAHA`, `HEHEHE`, `CLOHÉ`, `HER ARE`, `Clara-B`, and spoken `SPLAT!`, `KABOOM!`, `HMM`, `UGH` in `dialogue`/`line_1_text`/`line_2_text`
- **Meta Labels:** `Outfit Lock:`, `Prompt:`, `DNA:`, `Scene 105`, `SC_079`

### C) `VG-05` Mid-Air Fall Physics Glitch Blocker (`MIDAIR_FALL_PATTERNS`)
- Hard ERROR on `\bmid[- ]air\b`, `\bairborne\b`, `\bragdoll\b`, `\bfeet\s+pop\s+upward\b`, `\blegs\s+fly\s+up`, `\bfloats?\s+in\s+the\s+air\b`, `\bfalls?\s+through\s+the\s+air\b`, `\bsuspended\s+above\b`, `\blevitat`!

### D) Python Template-Slop & Mid-Story Teaching Blocker (`TEMPLATE_SLOP_PATTERNS` + `MID_STORY_YPP_BAN`)
- Hard ERROR on Python batch-generator filler (`"keep steady energy right through this beat"`, `"ready for the very next fun step"`, `"steadying the bright ... prop"`, `"active with the bright ... prop"`, `"ready beats sloppy rushing"`, `"ready for editor vocabulary"`, `"leaving wide empty room for editor"`, `"ready for the closing quiz"`).
- Hard ERROR on `YPP #1`, `YPP #2`, `YPP Beat #1`, `YPP Beat #2`, or any YPP recap card scheduled before the final scene (`VG-03`), `"Dear Parents"` PSAs, and fake mid-video outros (`"Thanks for watching"` before final 3 scenes).

---

## 3. Filmmaker Mind Visual-Arrest & Rhythm Rules

### A) High-Contrast Hard-Cut Camera Rhythm (`validate.py`)
1. **`0-Frame` Hard Cuts Only (`0%` Ghost Cross-Dissolves):** Every shot transition—both between clips and at the `5.0s` Dual-Beat boundary—must be a crisp hard cut!
2. **No 3 identical `camera_shot_type` values in a row** and **No 3 `AM1` low-energy scenes in a row**.
3. **Tight Close-Up / Insert Target:** **`55–65%`** inside `SC_001–SC_003` Hooks (`60%` Face-CUs + Macro Prop ECUs) and **`25–35%`** across the full episode!
4. **Silent Visual Beats:** Max `1–2` per `36` `10s` scenes, never back-to-back, packed with loud physical slapstick foley!

### B) Leak-Free 4-Stage Macro Camera Rotation (Across Consecutive Scenes!)
Rotate shot scales cleanly across scenes without ever stuffing 4 transitions into 1 clip or leaking `mm` numbers:
1. **Stage 1 — High Wide / Overhead Room Reveal (`AERIAL` / `WIDE`)**
2. **Stage 2 — Dynamic 3/4 Side Tracking / Low-Angle Prop Chase (`DOLLY` / `TRACKING` / `LOW_ANGLE`)**
3. **Stage 3 — Tight `60%`-Frame Facial Close-Up / Macro Prop Insert (`FACE_ZOOM` / `ECU`)**
4. **Stage 4 — Two-Plane Doorway Depth / Reverse OTS Punctuation (`OTS` / `OTS_REV` / `TWO_SHOT`)**

### C) The 3 Money Moments (70% Director Critique Power)
1. **Money Moment #1 — Grace Hard-Cut Cold-Open Hook (`SC_001–SC_003`):** `VG-01` Frame-1 Title-Prop Visual Proof + `VG-02` `6` hard-cut sub-beats (`55–65%` Tight `60%` Face/Prop CUs) + `0%` tension deflation at `0:30`!
2. **Money Moment #2 — Mid-Story Twist & `VG-05` 3-Phase Grounded-to-Cut Fall / Receipt Peak:** `1` single `10s` scene (`0–4.5s` feet-on-floor wobble -> `5.0s` hard cut to Bystander Gasp CU / Prop Insert + crash foley -> `5.5–10s` already-seated aftermath + `[STATE UPDATE]`).
3. **Money Moment #3 — `VG-06` End-Only `MAX 1` Lively `55%/45%` Golden-Hour Bokeh YPP Finale:** Left-`55%` active Stage-3 Hero Prop celebration + Right-`45%` clean creamy golden bokeh negative space for Editor's 5-Word Card + Comment Question (`0` 3D whiteboards/easels, `<= 1` crisp goodbye!).
