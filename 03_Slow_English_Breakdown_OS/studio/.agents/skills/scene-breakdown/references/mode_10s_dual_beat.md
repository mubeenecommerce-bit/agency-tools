# Mode 6S vs Mode 10S Dual-Beat Anti-Starvation, Anti-Repeat & `VG-01..VG-06` Production Bible

> **Unified Duration-Aware Production Bible (`MODE 10S DUAL-BEAT` Primary + `MODE 6S` Flow Scaling)**
> Applies automatically to **ALL existing channels** (`cluster1`, `cluster2`, `cluster3`) AND **all future `custom` channels** whenever `duration_mode == "10s"` (or `clip_duration_sec >= 8`) vs `duration_mode == "6s"` (`clip_duration_sec <= 6`).
> Exact cluster-specific `10s` production modules live in `references/mode_10s_modules/`:
> - **No-Baby (`cluster1`):** `references/mode_10s_modules/cluster1_section15_10s.md` (`15–18w`, Max `19w`, `92–102 WPM`)
> - **Baby (`cluster2`):** `references/mode_10s_modules/cluster2_part30_10s.md` (`14–17w`, Max `18w`, `88–98 WPM`)
> - **Good vs Bad (`cluster3`):** `references/mode_10s_modules/cluster3_section14_10s.md` & `cluster3_v12_elastic_parallel_mirror.md` (`16–21w`, Max `22w`, `98–112 WPM`)

---

## 1. Master Forensic Diagnosis: The 5 Bugs That Killed `10s` Retention (Now Permanently Fixed!)

Auditing `96` live YouTube transcripts and `460` rendered Omni 1.2 frames exposed five mathematical and visual bugs in legacy `10s` production:
1. **The `10s` WPM Starvation Bug (`49.8–64.2 WPM` Dead Air!):** Capping an entire `10s` clip at `10–14w` left `4.5–5.5 seconds` of awkward mute puppet-staring inside every clip (`@English_learning_Robert` `64.2 WPM`, `@passionanna-y5y` `49.8 WPM`, `@PassionLearningLive` `57.8 WPM` vs Grace's `94.0 WPM` and K4U's `93.3 WPM`). **Fix:** Upgrade speaking `10s` Dual-Beat cards to **`14–17w` (Baby, Max `18w`)**, **`15–18w` (No-Baby, Max `19w`)**, and **`16–21w` (GvB, Max `22w`)** across `Beat A (0–5s)` + `Beat B (5–10s)`!
2. **Hook Cut Starvation & Ghost Cross-Dissolves (`VG-01` & `VG-02`):** Holding static medium shots for `9–11s` with `0` hard cuts or smearing shots together with ghost cross-dissolves killed scroll-stopping power. **Fix:** Mandatory Frame-1 (`0:00.0`) Title-Prop Visual Proof + `6` `0-frame` hard-cut sub-beats across `SC_001–SC_003` (`55–65%` Tight `60%` Face/Prop Close-Ups, `0%` cross-dissolves!).
3. **Mid-Story Classroom Stops & Simlish 3D Whiteboards (`VG-03` & `VG-04`):** Stopping stories mid-crisis for classroom whiteboards/easels caused viewer drop-offs and spawned alien OCR gibberish (`"toombaty"`, `"Scodian"`, `"[word]"`), while prompt tokens (`"4400K"`, `"09 Sunny Driveway / Porch"`, `"END-ONLY MORAL ZONE"`, `"halo"`) burned straight onto 3D walls, roofs, and floating neon angel rings! **Fix:** **`0%` mid-story teaching stops, `0` 3D whiteboards/easels/flashcards anywhere, and Expanded Zero-Leak Visual Sanitizer!**
4. **Zero-Gravity Mid-Air Ragdoll Fall Glitches (`VG-05`):** Real hip-to-floor gravity takes `0.35s`; prompting `"mid-air"` falls stretched characters into `3.6s–4.8s` floating astronauts. **Fix:** Mandatory **3-Phase Grounded-to-Cut Cartoon Fall Law**!
5. **Dead `60s` Driveway Easel Lineups (`VG-06`):** Flanking a glaring blank white rectangle in a stiff police lineup killed ending warmth. **Fix:** **End-Only `MAX 1` Lively `55%/45%` Golden-Hour Bokeh YPP Finale** (`Left 55%` active Stage-3 Hero Prop celebration + `Right 45%` clean creamy golden bokeh negative space for Editor UI)!

---

## 2. Master Decision Matrix — `MODE 6S` vs `MODE 10S DUAL-BEAT`

| Parameter | `MODE 6S` (Veo / Flow 6-Sec Single-Beat) | `MODE 10S DUAL-BEAT` (Omni 1.2 / 10-Sec Cinema) |
| :--- | :--- | :--- |
| **Core Unit Logic** | **1 Scene = 1 Micro-Beat** (1 Action + 1 Short Line) | **1 Scene = 1 Dual-Beat Mini-Sequence** (`Beat A 0–5s` + `5.0s` Hard Cut + `Beat B 5–10s`) |
| **5.5–6 Min Video** | **60 Scenes** | **36 Dual-Beat Scenes** |
| **10–11 Min Video** | **110–120 Scenes** | **60–65 Dual-Beat Scenes** |
| **15–16 Min Video** | **160–170 Scenes** | **90–95 Dual-Beat Scenes** |
| **16–18 Min GvB Parallel Mirror** | **180–210 Scenes** | **96–108 Dual-Beat Scenes** |
| **Dialogue Timing Window** | `0.8s–5.2s` (`0.8s` clean end buffer) | `1.0s–4.5s` (**Line 1**) + `4.5s–5.8s` (**LOUD SFX Bridge**) + `5.8s–9.2s` (**Line 2**) — last word ends by **`9.2s–9.3s`**! |
| **Camera Strategy** | **1 Single Smooth Move** (`0-frame` hard cuts between clips, `0%` cross-dissolves!) | **Option A (80–85%, `100%` of Hooks & Falls):** `0-frame` hard angle cut at **`5.0s`** (`Medium/Track` → `Tight 60% Face-CU / Macro Prop ECU / Reverse OTS`) · **Option B (15–20%):** 1 continuous `3/4 side`/behind glide (never front-facing moonwalk!) |
| **Fall / Slip / Consequence Law (`VG-05`)** | **2 consecutive scenes** (`Sc A` grounded wobble -> hard cut -> `Sc B` already-seated aftermath) | **1 single `10s` scene (`VG-05` 3-Phase Grounded-to-Cut):** `0–4.5s` grounded foot-on-floor wobble -> `5.0s` hard cut away to Bystander Gasp CU / Flying Prop Insert + crash foley -> `5.5–10s` already-seated aftermath + `[STATE UPDATE]`! |
| **Teaching / YPP Finale (`VG-03` / `VG-06`)** | **`0%` mid-story stops!** `MAX 1` End-Only `55%/45%` Bokeh Finale (`0` 3D easels!) | **`0%` mid-story stops!** `MAX 1` End-Only single `10s` `55%/45%` Bokeh Finale (`Left 55%` Stage-3 celebration + `Right 45%` clean golden bokeh for NLE UI, `0` 3D easels!) |
| **Silent Visual Beats** | **3–4** per 60 scenes (`0w`, loud physical slapstick SFX) | **`1–2` MAX** per 36 scenes (`0w`, packed with visual gag + loud SFX, never back-to-back, keeps episode WPM high!) |

---

## 3. Channel-Wise Anti-Starvation Exact Numbers Lock

| Codebase Cluster ID | Active Channels (Verified Live Handles) | 6s Words/Scene | 10s Anti-Starvation Target (Hard Max) | 10s Action:Talk | Rendered WPM Target |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **`cluster2` (Baby)** | `tony_baby` (`@TonyDailyEnglishTV`), `miller_baby` (`@MillerSlowEnglish`), `anna_daisy` (`@passionanna-y5y`), `watson_passion` (`@PassionLearningLive`) | `5–9w` (Max **`11w`**) | **`14–17w`** (Hard Max **`18w`**) | `65:35` | **`88–98 WPM`** |
| **`cluster1` (No-Baby Family)** | `robert_family` (`@English_learning_Robert`), `jack_family`, `carter_family`, `andrew_family` | `6–10w` (Max **`12w`**) | **`15–18w`** (Hard Max **`19w`**) | `55:45` | **`92–102 WPM`** |
| **`cluster3` (Good vs Bad)** | `miller_gvb` (`@MillerFamilyEnglishTV` — Adults `18–36`) | `7–11w` (Max **`13w`**) | **`16–21w`** (Hard Max **`22w`**) | `50:50` | **`98–112 WPM`** |
| **`custom` (Future Channels)** | Any future custom channel | `6–10w` (Max **`12w`**) | **`15–18w`** (Hard Max **`19w`** or `word_cap_10s` override) | `55:45` | **`92–102 WPM`** |

> **Anti-Starvation Enforcement:** `validate.py` flags `WPM_STARVATION_10S` if **`>35%` of non-silent `10s` scenes have `< 11` words**. Always populate both `Beat A` (`7–10w`) and `Beat B` (`7–10w`) on speaking `10s` cards!

---

## 4. Universal `10S Dual-Beat` Visual-Arrest & Physics Laws (`VG-01..VG-06`)

### Law 1 — 2 Complete Independent Micro-Lines (`14–21w` Sweet Spot, ZERO Split Sentences!)
- **Line 1 (`1.0s–4.5s`):** Complete first thought (`7–10w` — crisis discovery, cheeky plan, taboo demand, urgent warning).
- **Mid-Clip SFX Bridge (`4.5s–5.8s`):** **MANDATORY** loud non-speech audio fill — tactile prop physics, cartoon foley, sneaker squeak, sharp gasp, puppy bark, music sting (**NEVER dead silence!**).
- **Line 2 (`5.8s–9.2s`):** Complete second thought (`7–10w`) — **Speaker B ping-pong** (`75–85%` of scenes) OR **Speaker A twist reaction** (`15–25%` solo scenes), finishing by **`9.2s–9.3s`**!

### Law 2 — Grace `0:00–0:30` 6-Sub-Beat Hard-Cut Hook (`VG-01` & `VG-02`)
- **`SC_001` (`00:00–00:10`):** `0.0s` opens **100% on the literal Title/Thumbnail crisis prop already in motion** (`VG-01`) -> `5.0s` `0-frame` hard cut to **Tight `60%` Facial Close-Up** (wide sclera eye-whites, arched brows, open mouth) + urgent deadline/warning!
- **`SC_002` (`00:10–00:20`):** Dynamic domino escalation -> `5.0s` hard cut to **Tight Macro Prop-Rupture ECU**!
- **`SC_003` (`00:20–00:30`):** Two-plane foreground/doorway culprit reveal -> `5.0s` hard cut to **Tight `60%` Hands-on-Cheeks Cliffhanger Face-CU** (`55–65%` Tight Close-Up ratio across `SC_001–SC_003`, `0%` ghost cross-dissolves, `0%` parent soothing at `0:30`!).

### Law 3 — 3-Action Physical Locomotion Chain & `VG-05` 3-Phase Grounded-to-Cut Fall Law
- Every `10s` scene chains **3 active physical movements** (`0–3s` locomotion entry -> `3–7s` tactile prop physics + `5.0s` hard cut -> `7–10s` expressive payoff). Scrub static verbs (`stands`, `waits`, `sits quietly`, `looks at`, `talks to`).
- **`VG-05` Grounded-to-Cut Fall Law (`0` Mid-Air Ragdolls!):** Whenever a character slips, trips, or crashes:
  1. `0.0–4.5s` (`action_half_1`): **Grounded foot-on-floor slip/wobble ONLY** (at least one or both feet/skates remain planted on the floor!) + big wide-eyed `"O"`-mouth shock face.
  2. `5.0s` (`cut_at_5s` + loud `sfx_mid_bridge`): **Hard cut away from the falling body** to a **Bystander `60%` Whip-Reaction Gasp Face-CU** OR **Flying/Bouncing Prop Macro Insert** + slide-whistle-to-cushioned-thud foley!
  3. `5.5–10.0s` (`action_half_2`): Low floor-level shot where the character is **already sitting/sprawled safely on the floor from Frame 1 of the cut** with funny prop aftermath + `[STATE UPDATE]`!
  - **Hard-Blocked Fall Glitch Tokens:** `mid-air`, `airborne`, `ragdoll`, `feet pop upward`, `legs fly up`, `floats in the air`, `falls through the air`, `suspended above`, `levitating`.

### Law 4 — `0%` Mid-Story Teaching & `VG-06` End-Only `MAX 1` `55%/45%` Bokeh YPP Finale
- **ZERO Mid-Story Teaching Breaks:** `S12`, `S24`, `S20`, and `S40` classroom pauses are **100% DELETED**!
- **ZERO 3D Whiteboards, Easels, Flashcards, or Chalkboards:** Never put `whiteboard`, `flashcard`, `chalkboard`, or `blank wooden easel` in `prop_lock` or `action`!
- **End-Only `MAX 1` Finale Card (`Final Scene N ONLY`, `10.0s`):**
  - **Left `55%`:** 2–3 leads actively celebrating with the **Stage-3 Repaired/Trophy Hero Prop** in warm golden-hour lighting (`RL-06` / `L-06` / `ML-K5/K6` written in plain prose), sharing a warm laugh and **1 crisp wave/goodbye MAX**.
  - **Right `45%`:** Clean, deeply blurred warm golden sunset foliage / string-light bokeh negative space (`0` physical boards, `0` `"editor word pills"` prompt leaks!) reserved for NLE post-production `editor_overlay` (`5-Word Vocabulary Card + 1 Comment Question`).

### Law 5 — No AI Split-Screen Freeze & No Python Template-Slop
- Composite split-screens strictly in post-production (`editor_overlay`) from 2 normal full-frame shots.
- Hand-author every card — Python template-interpolation filler (`"steadying the bright ... prop"`, `"Keep steady energy right through this beat"`) is blocked by `validate.py`!

---

## 5. Expanded Zero-Leak Visual Sanitizer (`VG-04` — Enforced by `validate.py`!)

| ❌ STRICTLY BANNED Inside Visual/Action/Camera/Setting/Prop/Dialogue Prose | ✅ SAFE PLAIN-ENGLISH REPLACEMENT |
| :--- | :--- |
| `"halo"`, `"halo rim light"`, `"golden halo"` | `"warm golden edge light"`, `"soft warm sunlight edge-lighting on hair"` |
| `"09 Sunny Driveway"`, `"01 Cozy Kitchen"`, `"END-ONLY"`, `"MORAL ZONE"`, `"Micro-Zone 5B"`, `"Zone A3"`, `"BG-09A"` | `"warm sunlit oak kitchen"`, `"sunny paved driveway beside green hedges"` *(plain lowercase prose — zero numbered/meta labels that burn onto 3D walls/roofs!)* |
| `whiteboard`, `flashcard`, `chalkboard`, `blank white easel`, `blank wooden easel` | Stage-3 Hero Prop on **Left `55%`** + `"softly blurred warm golden garden and string-light bokeh with open uncluttered space on the right"` (**Right `45%`**) |
| `50mm`, `35mm`, `85mm`, `450mm`, `f/2.8`, `f/1.8`, `1.2m` | `"medium two-shot"`, `"tight expressive face close-up filling 60% of frame"`, `"creamy blurred background"` |
| `4400K`, `4500K`, `4800K`, `4900K`, `5200K`, `Kelvin`, `RL-03`, `ML-K1` | `"warm golden morning sunlight"`, `"amber golden-hour sunset glow"` *(keep `RL-01..06`/`L-01..06`/`ML-K1..K6` in `lighting_preset` header field ONLY!)* |
| `6'0"`, `5'11"`, `3'9"`, `2'7"`, `180 cm`, `Age 19`, `age 21` | `"tall bearded dad kneeling eye-level with chubby toddler"`, `"school-age brother and sister of equal shoulder height"` |
| `mid-air`, `airborne`, `ragdoll`, `feet pop upward`, `floats in the air` | `VG-05` grounded foot-slip (`0–4.5s`) -> `5.0s` hard cut to bystander gasp CU / prop insert -> already-seated floor aftermath (`5.5–10s`) |
| `"HAHAHA"`, `"HEHEHE"`, `"HMM"`, `"UGH"`, `"SPLAT!"`, `"KABOOM!"` in dialogue | Move `"playful giggle"`, `"surprised gasp"`, `"cushioned splash"` to **SFX/Action ONLY** |

---

## 6. Official Dual-Mode Scene Breakdown Card Templates

### Template A — Clean 6-Second Card (`MODE: 6S SINGLE-BEAT`)
```text
SCENE [XX] | 00:00–00:06 | [3–4 WORD ACTION TITLE] | MODE: 6S
1. CAST & COUNT: [1–2 ideal, 3 HARD MAX] | Left: [Name] | Right: [Name]
2. OUTFIT & STATE: [Full 35–42w solid-color outfit per visible char + active STATE: Clean/Wet/Foamy/Painted]
3. ACTIVE PROP: [Exact prop color/material/condition — ZERO 3D whiteboards/easels, ZERO AI text]
4. SETTING & LIGHT (PLAIN LOWERCASE): [plain room/spot + warm daylight/sunset mood — NO numbered zones/codes/Kelvin/halo]
5. CAMERA (1 SMOOTH MOVE, 0-FRAME HARD CUT): [Shot size + angle + 1 fluid move + eye-line — NO mm/f-stop]
6. PHYSICAL ACTION (0s–6s, 30–40w): [Relay pose -> 1 clear grounded active movement -> big facial reaction]
7. AUDIO & SFX: [Foley sounds + music mood — NO spoken SFX words]
8. DIALOGUE (0.8s–5.0s): [Speaker]: "[Natural line]" ([X]w — Baby <=11w | No-Baby <=12w | GvB <=13w) | OR [SILENT BEAT — 0w]
9. EDITOR OVERLAY (POST ONLY): [Subtitle pill / Time banner / Right-45% Bokeh YPP Card on Final Scene ONLY / NONE]
10. NEXT HOOK: [Exact ending pose handing off to Scene XX+1]
```

### Template B — Clean 10-Second Card (`MODE: 10S DUAL-BEAT`)
```text
SCENE [XX] | 00:00–00:10 | [3–4 WORD ACTION TITLE] | MODE: 10S DUAL-BEAT
1. CAST & COUNT: [1–2 ideal, 3 HARD MAX] | Left: [Name] | Right: [Name]
2. OUTFIT & STATE: [Full 35–42w solid-color outfit per visible char + active STATE: Clean/Wet/Foamy/Painted]
3. ACTIVE PROP: [Exact prop color/material/condition — ZERO 3D whiteboards/easels, ZERO AI text]
4. SETTING & LIGHT (PLAIN LOWERCASE): [plain room/spot + warm daylight/sunset mood — NO numbered zones/codes/Kelvin/halo]
5. CAMERA (0-FRAME HARD CUT AT 5.0s OR 1 3/4 GLIDE):
   - Half 1 (0–5s): [Medium / Tracking / Low-Angle shot showing active prop & movement]
   - Half 2 (5–10s): [Hard cut to Tight 60% Face Close-Up, Macro Prop ECU, OR Reverse OTS]
6. DUAL-BEAT PHYSICAL ACTION (ZERO STATIC STANDING, ZERO MID-AIR FALLS):
   - Half 1 (0.0s–5.0s): [Locomotion entry + grounded prop physics trigger + Line 1 acting]
   - Mid-Clip SFX Bridge (4.5s–5.8s): [LOUD foley / giggle / gasp / crash / bark — NO dead silence!]
   - Half 2 (5.0s–10.0s): [Twist / already-seated aftermath / 60% Face-CU reaction + Line 2 acting]
7. AUDIO & SFX: [Opening foley -> Loud 4.5–5.8s bridge SFX -> Closing sting — NO spoken SFX words]
8. DIALOGUE (2 COMPLETE THOUGHTS — ANTI-STARVATION TARGET, LAST WORD BY 9.2s):
   - Line 1 (1.0s–4.5s): [Speaker A]: "[Complete short thought]" ([X]w)
   - Line 2 (5.8s–9.2s): [Speaker B/A]: "[Complete short thought]" ([Y]w)
   - Total = [X+Y]w (Baby 14–17w [<=18w] | No-Baby 15–18w [<=19w] | GvB 16–21w [<=22w]) — PASS | OR [SILENT BEAT — 0w]
9. EDITOR OVERLAY (POST ONLY): [Subtitle pill / Time banner / Final Scene Right-45% Bokeh 5-Word YPP Card / NONE]
10. NEXT HOOK: [Exact ending pose handing off to Scene XX+1]
```

---

## 7. Worked Reference Examples (`MODE 10S DUAL-BEAT` — Anti-Starvation + `VG-01..VG-06` PASS)

1. **Baby (`tony_baby` `@TonyDailyEnglishTV` — `16w` in `14–17w` target [<=18w], Frame-1 Sticker-Pox Hook, `5.0s` `60%` Face-CU Cut):**
   - `Half 1 (0–5s):` Baby Leo kneels beside Dad sleeping on the sunlit teal sofa, pressing a bright red star sticker right onto the tip of Dad's nose while warm golden edge light wraps Leo's curls. **Line 1 (1.1s–4.3s) Baby Leo (7w):** `"One more red star on Daddy's nose!"`
   - `Mid-Bridge (4.3–5.7s):` Crisp sticker peel snap, cheeky toddler giggle, Dad's sudden snort-gasp, playful pizzicato sting.
   - `Half 2 (5–10s):` Hard cut to tight `60%` facial close-up of Dad bolting awake cross-eyed staring at twenty red star stickers covering his cheeks and beard while Leo holds up the sticker sheet grinning. **Line 2 (5.8s–9.1s) Tony (9w):** `"Wait, what are all these spots on my face?!"`
2. **No-Baby (`robert_family` `@English_learning_Robert` — `17w` in `15–18w` target [<=19w], `VG-05` 3-Phase Grounded-to-Cut Fall):**
   - `Half 1 (0–5s):` Steve steps backward across the sunny kitchen tile clutching the frosty glass snow globe as his right sneaker heel skids two inches on a melted ice cube, both feet staying on the floor while his arms pinwheel wide in comic shock. **Line 1 (1.0s–4.3s) Steve (8w):** `"Whoa, this wet kitchen tile is super slippery!"`
   - `Mid-Bridge (4.3–5.7s):` Hard cut at `5.0s` to tight `60%` facial close-up of Scarlett gasping with both hands flying to her cheeks + comical slide whistle into cushioned thud and soft towel catch foley!
   - `Half 2 (5–10s):` Low floor-level shot revealing Steve already sitting safely upright on a thick folded blue bath mat cradling the unharmed snow globe in his lap with a dizzy relieved grin (`[STATE: Damp shorts]`). **Line 2 (5.8s–9.1s) Scarlett (9w):** `"Thank goodness that soft bath mat saved my globe!"`
3. **Good vs Bad (`miller_gvb` `@MillerFamilyEnglishTV` — `19w` in `16–21w` target [<=22w], `VG-06` End-Only `55%/45%` Bokeh Finale):**
   - `Half 1 (0–5s):` Framed on the left fifty-five percent of the screen in warm golden-hour terrace light, Maya and the smiling bride clink sparkling berry mocktail glasses beside the repaired four-tier white floral cake while the right forty-five percent opens onto creamy blurred sunset garden and string-light bokeh. **Line 1 (1.0s–4.6s) Maya (12w):** `"Kindness saved Emma's wedding cake! Are you Team Maya or Team Zoe?"`
   - `Mid-Bridge (4.6–5.8s):` Crystal glass clink, warm acoustic guitar flourish, soft celebratory laughter.
   - `Half 2 (5–10s):` Gentle push-in keeping Maya and the bride warmly framed on the left fifty-five percent as Maya gestures openly with a warm smile and waves once toward the viewer against the clean golden bokeh on the right. **Line 2 (5.9s–8.9s) Maya (7w):** `"Tell us below, and see you soon!"` (`editor_overlay`: `"YPP FINALE RIGHT-45% BOKEH CARD: 5 Vocab Words [ceremony, fragile, apologize, patient, celebrate] + Team Maya 💙 vs Team Zoe 🩷 Comment Pill"`).

---

## 8. 22-Point `6S / 10S` Pre-Production Forensic QC Checklist (`agent5_forensic_qa.md`)

1. [ ] `DURATION_MODE` (`6S` or `10S DUAL-BEAT`) locked explicitly in `job.json` & `bible.md`.
2. [ ] **100x Niche-Bending 4-Pillar Equation + Skyscraper Competitor-Flaws-Fixed Box** verified in `plan.md`.
3. [ ] **`VG-01` Frame-1 (`0:00.0`) Title-Prop Visual Proof:** `SC_001` literally shows the Title/Thumbnail crisis prop in motion (`0` bait-and-switch, `0` front-door PSA reuse, `0` `"Meet Max"` freeze bios, `0` `12s` mute gap!).
4. [ ] **`VG-02` Grace Hook Cadence:** `SC_001–SC_003` use mandatory `5.0s` `0-frame` hard cuts (`6` sub-beats in `30s`), `55–65%` Tight `60%` Face/Prop Close-Ups, `0%` ghost cross-dissolves, and `0%` `S06` parent tension-soothing!
5. [ ] Scene count matches duration math (`6m`: 60 [`6s`] / 36 [`10s`]; `10m`: 110–120 [`6s`] / 60–65 [`10s`]; `16–18m GvB`: 96–108 [`10s`]).
6. [ ] Active cluster matches channel (`cluster1`/`cluster2`/`cluster3`/`custom`) and verified live handle (`@TonyDailyEnglishTV`, etc.).
7. [ ] **Anti-Starvation Word Count PASS:** `6s` (`<=11w` Baby, `<=12w` No-Baby, `<=13w` GvB) | `10s` (**`14–17w` [`<=18w`] Baby**, **`15–18w` [`<=19w`] No-Baby**, **`16–21w` [`<=22w`] GvB**, **`15–18w` [`<=19w`] Custom**; `<=35%` speaking `10s` scenes `<11w`!).
8. [ ] `10s` dialogue uses **2 complete independent thoughts** (`Line 1` `1.0–4.5s` + `Line 2` `5.8–9.2s`) — zero split sentences!
9. [ ] `10s` mid-clip SFX bridge (`4.5s–5.8s`) is populated and loud — zero dead silence!
10. [ ] Last spoken word finishes by `9.2s–9.3s` (`10s`) or `4.8–5.2s` (`6s`).
11. [ ] Zero spoken SFX words (`Splat!`, `Kaboom!`, `Hahaha`, `Hmm`, `Ugh`) in dialogue.
12. [ ] **Zero Python Template-Slop:** `0` matches for `"steadying the bright ... prop"`, `"Keep steady energy right through this beat"`, `"ready beats sloppy rushing"`.
13. [ ] `10s` scenes have **3 active physical movements** — zero static verbs (`stands`, `waits`, `sits quietly`, `looks at`, `talks to`).
14. [ ] **`VG-05` 3-Phase Grounded-to-Cut Fall PASS:** Feet stay on floor (`0–4.5s`) -> `5.0s` hard cut away to Bystander Gasp CU / Prop Insert + crash foley -> already-seated aftermath (`5.5–10s`); `0` `mid-air` / `airborne` / `ragdoll` / `feet pop upward` tokens!
15. [ ] `10s` camera uses **Option A (`5.0s` hard cut)** OR **Option B (`3/4` side/behind glide)** — zero 4-stage soup, zero front-facing moonwalk!
16. [ ] `180°` eye-line lock respected (`L->R`, `R->L`) and no AI split-screens inside single `10s` clips.
17. [ ] Character count `1–2 ideal, 3 HARD MAX` per frame; full `35–42w` solid clothes-only outfit block in every card (`[STATE]` tracked).
18. [ ] **`VG-03` Zero Mid-Story Teaching:** `0` `S12`, `S24`, `S20`, or `S40` teaching cards anywhere in Acts 1–4!
19. [ ] **`VG-04` Expanded Zero-Leak Visual Sanitizer PASS:** `0` `"halo"` (use `"warm golden edge light"`), `0` `"END-ONLY"` / `"MORAL ZONE"` / `"MICRO-ZONE"`, `0` numbered zones (`"09 Sunny Driveway"`), `0` 3D `whiteboard`/`easel`/`flashcard`/`chalkboard`, `0` `mm`/`f-stop`/`Kelvin`/`heights`/`Age XX`/`#hex`/`SC_XXX`!
20. [ ] **`VG-06` End-Only `MAX 1` `55%/45%` Bokeh Finale PASS:** Single final `10s` card with Left-`55%` active golden-hour Stage-3 celebration + Right-`45%` clean golden bokeh negative space (`<=1` goodbye!).
21. [ ] Silent visual comedy beats spaced properly (`<= 2` per `36` `10s` scenes, never back-to-back).
22. [ ] Supreme Rule #0 master file SHA-256 integrity `VERIFIED` and `validate.py` exits `0` (`PASS`, `0` errors).
