# Canonical Output Format Schemas (`JSONL` Master + Per-Day Exports)

> Every scene line written to `batches/*.jsonl` and merged into `final/scenes.jsonl` (and `final/_master_data/scenes.jsonl`) is **one valid UTF-8 JSON object per line** containing:
> 1. Common **normalized index fields** (used by `gui.py`, `validate.py`, and `merge.py` across ALL clusters),
> 2. Exact **cluster-native fields** matching the user's Supreme Rule #0 master `.md` card template verbatim, AND
> 3. **`MODE 10S DUAL-BEAT` extension fields** whenever `duration_mode == "10s"` (`clip_duration_sec >= 8`).

---

## 1. Common Required Envelope (Every Cluster, Every Scene)

| Key | Type | Description |
| :--- | :--- | :--- |
| `job_id` | string | Job identifier (e.g. `Day_1_2026-12-29_190000`) |
| `channel_id` | string | e.g. `tony_baby`, `robert_family`, `miller_gvb` |
| `cluster` | string | `cluster1` \| `cluster2` \| `cluster3` \| `custom` |
| `day_number` | int | Day index (`1`, `2`, ...) |
| `story_id` | string | `s01`, `s02`, ... |
| `story_title` | string | Exact story title (whose core noun/crisis MUST appear in `SC_001` at `0:00.0` — `VG-01`!) |
| `scene_number` | int | Sequential per-story `1..target_scenes` (for per-story validation) |
| `day_scene_number` | int | Assigned by `merge.py`: **continuous per-Day `1..180`** (Ep 1: `1–60`, Ep 2: `61–120`, Ep 3: `121–180`) — ALWAYS displayed in Day `.txt` / `.md` / `Overlay` / `VO`! |
| `day_timecode` | string | Assigned by `merge.py`: continuous Day timecode (e.g., `00:00–30:00`) |
| `global_scene_number` | int | Assigned by `merge.py` (`1..TOTAL`) |
| `timecode` | string | e.g. `00:00–00:06` (`6s`) or `00:00–00:10` (`10s`) |
| `title` | string | 3–5 word punchy scene title |
| `scene_type` | string | e.g. `Cold-Open 1/3`, `Rewind Origin`, `Grounded Fall Beat`, `Silent SFX Beat`, `Callback`, `YPP Bokeh Finale (End-Only)` (**ZERO `YPP #1` / `YPP #2` / `S20/S40` mid-story stops!**) |
| `location_zone` | string | Clean natural room/spot anchor (e.g. `Sunny Kitchen Island`, `Backyard Patio` — **ZERO** `"09 Sunny Driveway"`, **ZERO** `"END-ONLY MORAL ZONE"`, **ZERO** `"MICRO-ZONE 5B"`!) |
| `lighting_preset` | string | Exact cluster code (`RL-01..RL-06` / `L-01..L-06` / `ML-K1..ML-K6` — **header field ONLY!**) |
| `camera_shot_type` | string | Canonical short tag for rhythm checker (`AERIAL`, `WIDE`, `DOLLY`, `MEDIUM`, `OTS`, `OTS_REV`, `ECU`, `FACE_ZOOM`, `LOW_ANGLE`, `POV`, `TWO_SHOT`, `TRACKING`) |
| `camera_flow` | string | Full shot type, angle, `5.0s` `0-frame` hard cut or `3/4` continuous glide, 180° eye-line lock (**ZERO** `35mm`/`85mm`/`f/2.8`, **ZERO** ghost cross-dissolves!) |
| `characters` | list[str] | Named foreground characters in frame (**1..3 HARD MAX**) |
| `char_count` | int | Must equal `len(characters)` (`1`, `2`, or `3` max!) |
| `outfit_lock` | string | FULL `35–42w` clothes-only block per visible char + `[STATE: ...]` (ZERO `"same outfit"`, ZERO `"halo"`!) |
| `prop_lock` | string | Active 3-stage hero prop + micro-prop + material + color + relational size + state (**ZERO 3D whiteboards, flashcards, chalkboards, or blank wooden easels; ZERO AI text!**) |
| `action` | string | Hand-crafted physical action, grounded micro-physics (`0` mid-air ragdoll verbs!), face reaction, relay from `N-1` (**ZERO** Python `"steadying the bright ... prop"` slop!) |
| `sfx_music` | string | Ambient + named foley SFX + loud mid-clip bridge + music mood |
| `speaker` | string | Character name(s) OR `"SILENT"` |
| `dialogue` | string | Exact spoken line(s) (clean words ONLY, zero tags/SFX inside quotes!) OR `""` for silent beat |
| `vocal_tag` | string | e.g. `[gasping]`, `[playful whisper]`, `[0.8s Pause]`, or `""` |
| `word_count` | int | Exact spoken word count of `dialogue` (`0` for silent, verified by `validate.py`!) |
| `is_silent_beat` | bool | `true` iff `word_count == 0` |
| `editor_overlay` | string | Post-production NLE overlay: `#1A1033` caption highlight, `"2 HOURS EARLIER..."` banner, NLE `2.5s` punch-in marker, or Final Scene `"YPP FINALE RIGHT-45% BOKEH CARD: 5 Vocab Words + Comment Question"`, or `"NONE"` |
| `energy_meter` | string | `AM1` \| `AM2` \| `AM3` |
| `gag_or_beat_tag` | string | Gag code / Callback seed / Mirror tag / `VG-05 Grounded Fall` / `VG-06 Bokeh Finale` |
| `continuity_handoff` | string | Exact ending posture, hand prop, and gaze feeding Scene `N+1` |

---

## 2. Cluster-Specific Extra Fields (100% Verbatim Master Card Fidelity)

### Cluster 1 — Non-Baby Family (`12-Field Pro Cards`)
Required extra fields:
- `positions_lock`: L/C/R positions & plain-English relational scale (`"tall dad kneeling left; school-age brother and sister of equal shoulder height right"` — **ZERO** numeric heights like `5'11"` or `3'9"`!).
- `relay_from_prev`: Crisp physical relay catch from `N-1`.

### Cluster 2 — Baby Multi-Family (`16-Field Production Cards`)
Required extra fields:
- `family_tag`: `TONY` \| `MILLER` \| `WATSON` \| `ANNA` (**1 family per story!**)
- `visual_line_1`: Story Purpose — 1 crisp emotional/comedy goal sentence (`0` leaks!).
- `visual_line_2`: Art & Continuity Lock — `"Pixar-Disney 3D animated, clay-like rendering, hyper-cute proportions, warm golden edge light, clear left-to-right eye-line, zero AI-rendered text, zero clones, zero style drift."` (**ZERO** `R-0X` room codes or `"halo"` inside `visual_line_2`!).

### Cluster 3 — Miller Good vs Bad Adult (`14-Line Non-Bulleted Pro Cards`)
Required extra fields:
- `act`: e.g. `ACT 0`, `ACT 1`, `ACT 2`, `ACT 3`, `ACT 4`
- `side`: `BAD` \| `GOOD` \| `BOTH` \| `SETUP`
- `key_mood`: 1–3 words (e.g. `Crisp Bridal Outrage`, `Warm Sunset Remorse`)
- `staging`: `FG LEFT: ... | FG RIGHT: ... | EYE-LINE: ...`
- `background_crowd_verb`: 1 short softly blurred active crowd reaction verb for public venues!
- `anti_leak_note`: `Text-Free AI · Zero 3D Easels · No Halo/Height/Kelvin · No Mid-Air Fall · <=3 Chars`

---

## 2B. Mandatory `MODE 10S DUAL-BEAT` JSONL Extension Fields (Auto-Enabled When `duration_mode == "10s"`)

| Key | Type | Description |
| :--- | :--- | :--- |
| `duration_mode` | string | `"10s"` (or `"6s"` in Single-Beat Flow mode) |
| `plain_setting_light` | string | **Plain lowercase** room + lighting mood (e.g. `"warm sunlit oak kitchen with crisp morning window daylight"` — **ZERO** numbered zones, **ZERO** codes/Kelvin, **ZERO** `"halo"`!) |
| `camera_half_1` | string | `0.0s–5.0s` Medium/Wide/Low-Angle/Tracking shot (**NO** `mm`/`f-stop`, **NO** cross-dissolves!) |
| `camera_half_2` | string | `5.0s–10.0s` **`0-frame` hard cut** to Tight `60%` Face Close-Up, Macro Prop ECU, OR Reverse OTS (or continuous `3/4` glide) |
| `action_half_1` | string | `0.0s–5.0s` Locomotion entry + grounded prop physics trigger (**NO** static verbs, **NO** `mid-air` falls!) |
| `action_half_2` | string | `5.0s–10.0s` Payoff / already-seated fall aftermath / `60%` Face-CU reaction + secondary motion |
| `sfx_opening` | string | `0.0s–4.5s` crisp foley/music bed |
| `sfx_mid_bridge` | string | **REQUIRED in `10s` Dual-Beat:** `4.5s–5.8s` LOUD foley / prop physics / giggle / gasp / crash / bark (**NO dead silence!**) |
| `sfx_closing` | string | `5.8s–10.0s` reaction foley & button sting |
| `line_1_speaker` | string | Speaker A name (or `"SILENT"`) |
| `line_1_text` | string | Complete short thought #1 (`1.0s–4.5s`, `7–11w`, zero split sentences, zero spoken SFX!) |
| `line_1_timing` | string | e.g. `"1.1s–4.4s"` |
| `line_2_speaker` | string | Speaker B (`75–85%` ping-pong) or Speaker A twist reaction |
| `line_2_text` | string | Complete short thought #2 (`5.8s–9.2s`, `7–10w`, last word finishes by **`9.2s–9.3s`**!) |
| `line_2_timing` | string | e.g. `"5.8s–9.1s"` |

*Anti-Starvation Word Totals (`dialogue = f"{line_1_text} {line_2_text}".strip()`):* **`14–17w` (`<=18w`)** Cluster 2 Baby · **`15–18w` (`<=19w`)** Cluster 1 No-Baby · **`16–21w` (`<=22w`)** Cluster 3 GvB · **`15–18w` (`<=19w`)** Custom.

---

## 3. Final Output Artifacts Built by `merge.py`
1. `final/Day_XX/Day_XX_Scene_Breakdown.txt` & `.md` — Clean continuous `1..180` user-ready Day Scene Breakdowns
2. `final/Day_XX/Day_XX_Editor_Overlay.txt` — Video Editor checklist of scenes with active `editor_overlay` (`#1A1033` captions, `"2 HOURS EARLIER..."` banners, NLE hook punch-ins, and the single End-Only `VG-06` Right-`45%` Bokeh 5-Word YPP Card — **zero `S20/S40` mid-story interruptions!**)
3. `final/Day_XX/Day_XX_ElevenLabs_VO.txt` — Clean ElevenLabs voiceover script with `[vocal_tag]`, `[0.8s Pause]`, and `[SILENT BEAT — 0 WORDS]` markers
4. `final/<Channel>_Days_01-0N_Sharing_Pack.zip` — Flat `Day_01.txt .. Day_0N.txt` sharing archive
5. `final/_master_data/` — Combined `scenes.jsonl`, `scenes.csv`, and `scenes_all_days.md` technical backups
