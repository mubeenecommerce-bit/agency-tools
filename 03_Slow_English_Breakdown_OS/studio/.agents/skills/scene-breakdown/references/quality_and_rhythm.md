# Quality Standards, Anti-Leak Scrub Table & Filmmaker Rhythm Rules

> Enforced jointly by **Agent 4 (Netflix Director)**, **Agent 5 (Forensic QA)**, and **0-Token `validate.py`**.

---

## 1. Hard Quantitative Limits (Per Cluster — `MODE 6S` vs `MODE 10S DUAL-BEAT`)

| Rule | Cluster 1 (Non-Baby v11) | Cluster 2 (Baby Multi v8) | Cluster 3 (GvB Adult v11) | Custom (Future) |
| :--- | :---: | :---: | :---: | :---: |
| **6s** Dialogue Target (Hard Max) | `6–10w` (**`12w`**) | `5–9w` (**`11w`**) | `7–11w` (**`13w`**) | `6–10w` (**`12w`**) |
| **10s** Dialogue Target (Hard Max) | **`12–16w` (`18w`)** | **`10–14w` (`16w`)** | **`14–20w` (`22w`)** | **`12–16w` (`18w`*)** |
| **6s / 10s** Action:Talk Ratio | `50:50` / **`55:45`** | `60:40` / **`70:30`** | `45:55` / **`50:50`** | `55:45` / **`55:45`** |
| Speech Speed (WPM) | `95–105` | `80–90` | `110–115` | `95–105` |
| Silent Visual/SFX Beats | `4–5/60` (`6s`) · **`2–3/36` (`10s`)** | `4–5/60` (`6s`) · **`2–3/36` (`10s`)** | `2–3/60` (`6s`) · **`2–3/36` (`10s`)** | `2–3/36` (`10s`) |
| Foreground Chars / Frame | `2 ideal · 3 HARD MAX` | `2 ideal · 3 HARD MAX` | `2 ideal · 3 HARD MAX` | `2 ideal · 3 HARD MAX` |
| Outfit Lock per Card | Full `~38w` solid clothes-only + `[STATE]` | Full `35–40w` solid clothes-only + `[STATE]` | Full `35–42w` solid clothes-only + `[STATE]` | Full solid + `[STATE]` |
| Danger / Karma Cap | `2 sc` (`6s`) · **`1 sc` (`10s`)** | `2 sc` (`6s`) · **`1 sc` (`10s`)** | `2 sc` (`6s`) · **`1 sc` (`10s`)** | `2 sc` (`6s`) · **`1 sc` (`10s`)** |
| Bad-Lead Ratio | N/A | N/A | **`45–46%`** of total scenes | N/A |
| Lighting Preset Codes (header only!) | `RL-01..RL-06` | `L-01..L-06` | `ML-K1..ML-K6` | Custom |
| Card Structure | `12-Field` (+ Dual-Beat in 10s) | `16-Field` (+ Dual-Beat in 10s) | `14-Line` (+ Dual-Beat in 10s) | Template A/B |

*\*Custom channels can override `word_cap_10s` in `channel.json`. See `references/mode_10s_dual_beat.md` for full Dual-Beat rules.*

---

## 2. Zero-Tolerance Banned Leaks & Placeholders (`validate.py` Error List)

Any match inside scene visual/dialogue fields (`outfit_lock`, `prop_lock`, `action`, `dialogue`, `camera_flow`, `location_zone`, `continuity_handoff`, `visual_line_1`, `visual_line_2`) triggers an immediate **ERROR** and blocks `PASS`:

### A) Lazy Shortcut / Placeholder Bans
- `same outfit`, `same clothes`, `same as above`, `same as before`, `same as scene`, `as above`, `see previous`
- `continue similarly`, `similarly for`, `rest of scenes`, `remaining scenes`
- `TBD`, `TODO`, `PLACEHOLDER`, `FIXME`, `lorem ipsum`, `...` (standalone ellipsis placeholder inside non-dialogue fields!)
- Grouped cards: `SC_024–028`, `Scenes 10-15`, `Scene 12–16`

### B) Expanded Zero-Leak Visual Sanitizer (Technical / Prompt / Meta Leaks)
- Kelvin / lens / camera specs: `4500K`, `4800K`, `5200K`, `5600K`, `2800K`, `1400K`, `Kelvin`, `50mm`, `35mm`, `85mm`, `450mm`, `f/1.8`, `f/2.2`, `f/2.8`, `1.2m`, `ISO 400`, `shutter speed`
- Render engines / buzzwords: `Unreal Engine`, `Octane`, `Redshift`, `V-Ray`, `Blender`, `8k`, `4k`, `photorealistic`, `hyperrealistic`, `ray tracing`
- Numeric heights & ages in visual prose: `4'0"`, `5'2"`, `5'5"`, `5'9"`, `6'0"`, `180 cm`, `Age 19`, `age 21`
- Zone / preset / hex / card codes leaking into visual prose (`action`, `camera_flow`, `prop_lock`, `visual_line_2`, `plain_setting_light`, `action_half_1/2`): `Micro-Zone 2C`, `Zone A3`, `BG-09A`, `T-01`, `R-03`, `RL-01`, `ML-K1`, `#FFEB3B`, `#1A1033`, `Yellow Flashcard #2`, `Clean Recap` *(keep `RL-01`/`L-01`/`ML-K1` in the internal `lighting_preset` header field only!)*
- Script-bleed & spoken SFX leaks: `HAHAHA`, `HEHEHE`, `CLOHÉ`, `HER ARE`, `Clara-B`, `TODAY!`, `EVERY SINGLE DAY`, and spoken **`SPLAT!`**, **`KABOOM!`**, **`HMM`**, **`UGH`** inside `dialogue`/`line_1_text`/`line_2_text` (move foley/giggles to SFX/Action!)
- Meta labels leaking inside `dialogue` or `action`: `Outfit Lock`, `Prompt:`, `DNA:`, `Scene 105`, `SC_079`, `L1`, `H1`
- **10s Static-Verb Warning:** avoid `stands`, `waits`, `sits quietly`, `looks at`, `talks to` in `action` / `action_half_1` / `action_half_2` — replace with active locomotion & prop verbs!

### C) AI-Rendered Text / YPP / COPPA Bans
- Inside AI clip visual fields (`action`, `prop_lock`, `visual_line_2`): never instruct the video model to render readable words, letters, flashcards, whiteboard text, captions, phone text, or brand logos (`text reading "..."`, `sign says "..."`, `written "..."`, `labeled "..."`). Always specify **blank** / **text-free**, and move ALL readable words into `editor_overlay`!
- **0 Scenes** of `"Dear Parents"` PSAs.
- **0** fake mid-video outros (`"Thanks for watching"`, `"See you next time"` before final 3 scenes).
- **Bright Story 70/30 Bans** (Cluster 1 & 2): flag suspicious dark/unsafe terms (`hospital bed`, `police arrest`, `handcuffs`, `jail`, `blood`, `knife`, `gun`, `dead body`, `toxic basement`, `pitch-black`, `pitch black`).

---

## 3. Filmmaker Mind Quality & Rhythm Rules

### A) Pattern-Interrupt Camera Rhythm Tracker (`validate.py`)
1. **No 3 identical `camera_shot_type` values in a row** (e.g., `MEDIUM -> MEDIUM -> MEDIUM` = **WARNING/FLAG** — change middle scene to `ECU`, `FACE_ZOOM`, `OTS`, or `LOW_ANGLE`!).
2. **No 3 identical `AM1` (low-energy) scenes in a row** (prevents mid-video boring sag!).
3. **ECU / Insert Target:** `20–32%` of scenes (sweet spot `25–30%`).
4. **Silent Visual Beats:** Never place 2 silent (`0w`) beats back-to-back!
5. **Max-2-Scene Danger/Karma Cap:** Flag if `Danger Beat` or `Karma Beat` tag runs `3+` consecutive scenes!

### B) The Mute Test (Show, Don't Tell)
Ask of every scene: *"If audio is 100% muted, can a viewer still read the joke, emotion, and next question purely from eyes, posture, props, and movement?"*
- Design **physical action FIRST**, spoken line **SECOND**.
- Target **`~40%` reaction shots** — often cut to the *listener's* raising eyebrow, jaw drop, or guilty side-eye instead of always framing the speaker!

### C) Natural A1–A2 / A2–B1 Dialogue Law (Zero Self-Action Narration)
- **BAD (robotic AI):** `"I am opening the blue kitchen door right now."`
- **GOOD (human emotion/intent):** `"Wait! Who left the door open?"`
- Every line conveys **emotion, conflict, surprise, intention, or playful comedy** — never narrating what the camera already clearly shows!

### D) 4-Stage Movie Camera Flow
Vary sequences smoothly across high-energy beats:
1. **Stage 1 — High Wide / Aerial Establisher** (where are we + what is the threat/prize?)
2. **Stage 2 — Smooth Dolly / Tracking Run** (movement energy + foreground depth)
3. **Stage 3 — Tight `35mm → 85mm` Face-Zoom / ECU Reaction** (comedy/shock micro-expression)
4. **Stage 4 — Low-Angle Front-Stop / Snap-Freeze** (punctuation + relay baton to next scene)

### E) The 3 Money Moments (Extra Director Critique)
Because 70% of retention hinges on 3 moments, Agent 4 runs a deep second-look critique ONLY on:
1. **Cold-Open Hook (`S01–S05` or GvB `SC_001–009`)**
2. **Mid-Story Twist / Karma Peak** (exact scene pair from `beat_map.json`)
3. **Final Comedy / Emotional Payoff & Callback** (last 4–5 scenes)

This delivers Hollywood/Netflix retention inside a disciplined Medium-Token budget!
