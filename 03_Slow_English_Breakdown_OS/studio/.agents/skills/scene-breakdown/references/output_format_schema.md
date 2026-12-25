# Canonical Output Format Schemas (`JSONL` Master + 4 Exports)

> Every scene line written to `batches/*.jsonl` and merged into `final/scenes.jsonl` is **one valid UTF-8 JSON object per line** containing:
> 1. Common **normalized index fields** (used by `gui.py`, `validate.py`, and `merge.py` across ALL clusters), AND
> 2. Exact **cluster-native fields** matching the user's Supreme Rule #0 master `.md` card template verbatim!

---

## 1. Common Required Envelope (Every Cluster, Every Scene)

| Key | Type | Description |
| :--- | :--- | :--- |
| `job_id` | string | Job identifier (e.g. `Day_1_2026-12-24_190000`) |
| `channel_id` | string | e.g. `tony_baby`, `robert_family`, `miller_gvb` |
| `cluster` | string | `cluster1` \| `cluster2` \| `cluster3` \| `custom` |
| `day_number` | int | Day index (`1`, `2`, ...) |
| `story_id` | string | `s01`, `s02`, ... |
| `story_title` | string | Exact story title |
| `scene_number` | int | Sequential per-story `1..target_scenes` (for per-story validation) |
| `day_scene_number` | int | Assigned by `merge.py`: **continuous per-Day `1..180`** (Ep 1: `1–60`, Ep 2: `61–120`, Ep 3: `121–180`) — ALWAYS displayed in Day `.txt` / `.md` / `Overlay` / `VO` so Prompting Maker never mismatches! |
| `day_timecode` | string | Assigned by `merge.py`: continuous Day timecode (e.g., `00:00–30:00`) |
| `global_scene_number` | int | Assigned by `merge.py` (`1..TOTAL`) |
| `timecode` | string | e.g. `00:00–00:06` or `00:00–00:10` |
| `title` | string | 3–5 word punchy scene title |
| `scene_type` | string | e.g. `Cold-Open 1/5`, `Reset`, `Danger Beat 1/2`, `Silent SFX Beat`, `YPP #1`, `S60 Recap`, `Callback` |
| `location_zone` | string | Macro location + micro-zone anchor |
| `lighting_preset` | string | Exact cluster code (`RL-01..RL-06` / `L-01..L-06` / `ML-K1..ML-K6`) |
| `camera_shot_type` | string | Canonical short tag for rhythm checker (`AERIAL`, `WIDE`, `DOLLY`, `MEDIUM`, `OTS`, `OTS_REV`, `ECU`, `FACE_ZOOM`, `LOW_ANGLE`, `SPLIT_SCREEN`, `POV`, `TWO_SHOT`, `TRACKING`) |
| `camera_flow` | string | Full shot type, angle, single smooth move, start→end framing, 180° eye-line lock |
| `characters` | list[str] | Named foreground characters in frame (**1..3 HARD MAX**) |
| `char_count` | int | Must equal `len(characters)` (`1`, `2`, or `3` max!) |
| `outfit_lock` | string | FULL 35–42w clothes-only block per visible char + `[STATE: ...]` (ZERO `"same outfit"`!) |
| `prop_lock` | string | Active hero prop + micro-prop + material + color + size + state (`ZERO AI TEXT!`) |
| `action` | string | Physical action, micro-physics, face reaction, relay from `N-1` (25–60w per cluster spec) |
| `sfx_music` | string | Ambient + named foley SFX + music phase/duck/drop |
| `speaker` | string | Character name OR `"SILENT"` |
| `dialogue` | string | Exact spoken line (clean words ONLY, no tags inside quote!) OR `""` for silent beat |
| `vocal_tag` | string | e.g. `[gasping]`, `[playful whisper]`, `[0.8s Pause]`, or `""` |
| `word_count` | int | Exact spoken word count of `dialogue` (`0` for silent, verified by `validate.py`!) |
| `is_silent_beat` | bool | `true` iff `word_count == 0` |
| `editor_overlay` | string | Editor-rendered YPP prop, pill badge, `#1A1033` caption, time banner (`"2 HOURS EARLIER..."`), or `"NONE"` |
| `energy_meter` | string | `AM1` \| `AM2` \| `AM3` |
| `gag_or_beat_tag` | string | Gag code / Callback seed / Entrance / Karma Beat 1-2 / Wonder / Hook |
| `continuity_handoff` | string | Exact ending posture, hand prop, and gaze feeding Scene `N+1` |

---

## 2. Cluster-Specific Extra Fields (100% Verbatim Master Card Fidelity)

### Cluster 1 — Non-Baby Family v11.0 (`12-Field Pro Cards`)
Required mapping rendered in `final/scenes.md`:
1. `Scene Type & Beat Role` ← `scene_type`
2. `Location & 6-Scene Act Micro-Zone Lock` ← `location_zone`
3. `Lighting Preset` ← `lighting_preset` (`RL-01..RL-06`)
4. `Camera Flow & 180° Eye-Line Lock` ← `camera_flow`
5. `Characters, Positions & Height Lock` ← `positions_lock` (extra field: L/C/R positions; remember zero numeric heights leak into final visual text if flagged — keep relational descriptors like `"shoulder-height"` or `"tall father standing left"`)
6. `Char Count` ← `char_count` (`1` / `2 (IDEAL)` / `3 (HARD MAX)`)
7. `Per-Scene 38w Solid Outfit Lock + [STATE UPDATE]` ← `outfit_lock`
8. `Dedicated Active Prop Lock` ← `prop_lock`
9. `Connectivity & Relay Baton Link` ← `continuity_handoff` (plus `relay_from_prev` extra field!)
10. `Physical Action, Micro-Physics, Face Reaction & SFX (40–55w)` ← `action` + `sfx_music`
11. `Editor Overlay (YPP / Captions / Time Banner)` ← `editor_overlay`
12. `Spoken Dialogue (5–10w target, 12w HARD MAX, [Vocal Tag] + [0.8s Pause], or 0w Silent)` ← `speaker` + `dialogue` + `vocal_tag` + `word_count`

### Cluster 2 — Baby Multi-Family v8.0 (`16-Field Production Cards`)
Required extra fields so ALL 16 fields render 100% cleanly in `final/scenes.md`:
- `family_tag` (`TONY` \| `MILLER` \| `WATSON` \| `ANNA`)
- `visual_line_1` (Story Purpose — 1 crisp emotional/comedy goal sentence)
- `visual_line_2` (Art & Continuity Lock — `Pixar-Disney 3D animated, clay-like rendering, hyper-cute proportions · [R-0X] · [positions + gaze] · zero AI-rendered text, zero clones, zero style drift.`)
- Renders ALL 16 numbered fields exactly as `PART 20` of `baby.txt`:
  `1. TYPE`, `2. FAMILY TAG`, `3. CHAR COUNT`, `4. OUTFIT LOCK`, `5. PROP LOCK`, `6. ROOM + LIGHTING`, `7. LOCATION`, `8. CAMERA FLOW`, `9. VISUAL LINE 1`, `10. VISUAL LINE 2`, `11. SFX / MUSIC`, `12. DIALOGUE`, `13. ACTION`, `14. EDITOR OVERLAY`, `15. FUN TAG + METER`, `16. SCENE HOOK`.

### Cluster 3 — Miller Good vs Bad Adult v11.0 (`14-Line Non-Bulleted Pro Cards`)
Required extra fields so ALL 14 lines render identically to `SECTION 12.1` of `good vs bad.txt`:
- `act` (e.g. `ACT 1`)
- `side` (`BAD` \| `GOOD` \| `BOTH` \| `SETUP`)
- `key_mood` (1–3 words, e.g. `Crisp Arrogant Glow`)
- `staging` (`FG LEFT: ... | FG RIGHT: ... | EYE-LINE: ...`)
- `background_crowd_verb` (1 short blurred crowd reaction verb for public venues!)
- `anti_leak_note` (`Text-Free AI · No Height/Kelvin · No HAHAHA · Spelling OK · <=3 Chars`)
- Renders ALL 14 labeled lines exactly:
  `SCENE:`, `ZONE & LIGHTING:`, `CAST & STAGING:`, `OUTFIT LOCK (ACTIVE):`, `SIGNATURE PROP & STATE:`, `CAMERA (OMNI 1.2):`, `PHYSICAL ACTION & RELAY:`, `AUDIO / SFX / BGM:`, `SPEAKER & LINE:`, `WORD COUNT MATH:`, `CALLBACK / BEAT TAG:`, `EDITOR OVERLAY (TEXT-FREE AI):`, `ANTI-LEAK CHECK:`, `CONTINUITY HANDOFF -> NEXT:`.

---

## 2B. Optional `MODE 10S DUAL-BEAT` JSONL Extension Fields (Auto-Enabled When `duration_mode == "10s"`)

Keep all common envelope & cluster-native fields populated, AND add these exact Dual-Beat keys whenever generating **10-second clips** (`clip_duration_sec >= 8`, ALL clusters + `custom`):

| Key | Type | Description |
| :--- | :--- | :--- |
| `duration_mode` | string | `"6s"` or `"10s"` (explicit lock per scene; `validate.py` uses `"10s"` rules when `"10s"`!) |
| `plain_setting_light` | string | Zero-code plain-English room + lighting mood (e.g. `"sunny wooden craft room with warm morning sunlight"`) |
| `camera_half_1` | string | `0.0s–5.0s` Medium/Tracking shot (or full continuous `3/4` side/behind track — NO `mm`/`f-stop`!) |
| `camera_half_2` | string | `5.0s–10.0s` Cut to Tight Face Close-Up OR Reverse OTS (or `"Continuous glide continues"`) |
| `action_half_1` | string | `0.0s–5.0s` Locomotion entry + prop physics trigger (NO static verbs!) |
| `action_half_2` | string | `5.0s–10.0s` Payoff / twist reaction + secondary motion |
| `sfx_opening` | string | `0.0s–4.5s` crisp foley/music bed |
| `sfx_mid_bridge` | string | **REQUIRED in 10s Dual-Beat:** `4.5s–6.0s` LOUD foley / prop physics / giggle / gasp / bark / music sting (**NO dead silence!**) |
| `sfx_closing` | string | `6.0s–10.0s` reaction foley & button sting |
| `line_1_speaker` | string | Speaker A name (or `"SILENT"`) |
| `line_1_text` | string | Complete short thought #1 (`1.2s–4.5s`, zero split sentences, zero spoken SFX words!) |
| `line_1_timing` | string | e.g. `"1.4s–4.2s"` |
| `line_2_speaker` | string | Speaker B (preferred 75–85% ping-pong) or Speaker A twist reaction |
| `line_2_text` | string | Complete short thought #2 (`6.0s–9.3s`, last word finishes by **`9.3s`**!) |
| `line_2_timing` | string | e.g. `"6.2s–9.1s"` |

*Compatibility:* `dialogue` holds the combined spoken text (`f"{line_1_text} {line_2_text}".strip()`) and `word_count` holds total recounted words (`<=16w` Baby, `<=18w` No-Baby, `<=22w` GvB, `<=18w` Custom or override). `merge.py` automatically renders **Template B Dual-Beat sub-blocks** and **2-line ElevenLabs VO entries** whenever these fields exist, while keeping legacy 6s/single-beat files 100% untouched!

---

## 3. Five Final Output Artifacts Built by `merge.py`
1. `final/scenes.jsonl` — Master machine-readable source of truth (ALL scenes across the job)
2. `final/scenes.md` — Human-readable unabridged Pro Scene Cards grouped by Channel → Day → Story
3. `final/scenes.csv` — UTF-8 BOM-safe Excel/Sheets CSV export (every key column cleanly escaped)
4. `final/editor_overlay_sheet.txt` — Ready-to-use Video Editor checklist of ONLY scenes with active `editor_overlay` (timestamps, text-free warnings, S20/S40/S60, `#1A1033` caption cues, time banners)
5. `final/elevenlabs_dialogue.txt` — Ready-to-paste ElevenLabs script grouped by Story & Character with `[vocal_tag]`, `[0.8s Pause]`, and `[SILENT BEAT — 0 WORDS]` markers cleanly formatted!
