# Mode 6S vs Mode 10S Dual-Beat Anti-Repeat & Zero-Leak Production Bible

> **Additive Duration-Aware Layer — Preserves Supreme Rule #0 100%**
> Applies automatically to **ALL existing channels** (`cluster1`, `cluster2`, `cluster3`) AND **all future `custom` channels** whenever `duration_mode == "10s"` (or `clip_duration_sec >= 8`) vs `duration_mode == "6s"` (`clip_duration_sec <= 6`).
> Exact cluster-specific verbatim modules live in `references/mode_10s_modules/`:
> - **No-Baby (`cluster1` — v11.5 `SECTION 15`):** `references/mode_10s_modules/cluster1_section15_10s.md`
> - **Baby (`cluster2` — v8.5 `PART 30`):** `references/mode_10s_modules/cluster2_part30_10s.md`
> - **Good vs Bad (`cluster3` — v11.5 `SECTION 14`):** `references/mode_10s_modules/cluster3_section14_10s.md`
> **NEVER** edit, trim, or overwrite the user's immutable master `.md` files (`channels/_master_systems/*.md` or `channels/*/systems/main.md`). This document translates every channel's rules cleanly into **Single-Beat 6s** and **Dual-Beat 10s** production math so AI video models (Omni 1.2 / Veo / Flow) deliver **zero audio repetition, zero frozen statues, zero text burn-in leaks, and ~50% credit savings in 10s mode**.

---

## 1. Master Diagnosis: Why 6s Worked & 10s Broke

The original master systems were engineered around **5–6s single-beat math** (`1 scene = 1 action + 1 short line`). Feeding a 6s single-beat scene straight into a **10s clip** triggers 5 chain-reaction failures:
1. **Dialogue Stretch & Repeat Bug:** 8–10 words end around `4s`. The empty remaining audio buffer causes the model to repeat Line 1 or insert robotic silence.
2. **Action Deficit (Frozen Statues):** 1 micro-action cannot sustain 10s; characters freeze/stare after `5s`.
3. **Prompt-Text Burn-In Leaks:** Technical tokens (`50mm f/2.8`, `4800K`, `5'9"`, `180 cm`, `Age 19`, `Micro-Zone 2C`, `BG-09A`, `#FFEB3B`, `Yellow Flashcard #2`) placed inside positive visual prose get literally rendered on walls/cards/screens.
4. **Over-Prompting Bloat:** Giant `90–100w` per-field descriptions (`1,500w+` total JSON) distract the model from acting and spawn background clones.
5. **Dual-Schema / Cross-Family Leaks:** Mixing 6s/10s timing or leftover sibling/family cast names causes drift.

**IRONCLAD FIX:** Lock **`DURATION_MODE` (`6S` vs `10S DUAL-BEAT`)** at STEP 0 (`bible.md` + `job.json`).

---

## 2. Master Decision Matrix — `MODE 6S` vs `MODE 10S DUAL-BEAT`

| Parameter | `MODE 6S` (Veo / Flow 6-Sec Single-Beat) | `MODE 10S DUAL-BEAT` (Omni 1.2 / 10-Sec Cinema) |
| :--- | :--- | :--- |
| **Core Unit Logic** | **1 Scene = 1 Micro-Beat** (1 Action + 1 Short Line) | **1 Scene = 1 Dual-Beat Mini-Sequence** (Beat A `0–5s` + Cut/Shift + Beat B `5–10s`) |
| **5.5–6 Min Video** | **60 Scenes** | **35–36 Dual-Beat Scenes** |
| **10–11 Min Video** | **110–120 Scenes** | **60–65 Dual-Beat Scenes** |
| **15–16 Min Video** | **160–170 Scenes** | **90–95 Dual-Beat Scenes** |
| **18–20 Min K4U Mega-Arc** | **200–216 Scenes** | **110–120 Dual-Beat Scenes** |
| **Dialogue Timing Window** | `0.8s–5.2s` (0.8s clean end buffer) | `1.2s–4.5s` (**Line 1**) + `4.5s–6.0s` (**LOUD SFX Bridge**) + `6.0s–9.3s` (**Line 2**) — last word ends by **`9.3s`**! |
| **Camera Strategy** | **1 Single Smooth Move** (no cut inside clip) | **Option A (80%):** 1 clean angle cut at **`5.0s`** (`Medium/Track` → `Tight Face CU / Reverse OTS`) · **Option B (20%):** 1 continuous `3/4 side`/behind tracking move (never front-facing walking!) |
| **Danger / Fall / Karma Cap** | **Max 2 consecutive scenes** | **1 single complete 10-second scene!** (`0–4s` trigger → `4–5s` cut → `5–10s` safe splat/karma + `[STATE UPDATE]`) |
| **Silent Visual Beats** | **4–5** per 60 scenes (`0w`, loud SFX) | **2–3** per 36 scenes (`0w`, loud SFX + music, NEVER dead silence!) |
| **Downstream JSON Budget** | **250–350w TOTAL** | **320–450w TOTAL** (outfit listed ONCE, never repeated in continuity!) |

---

## 3. Channel-Wise Exact Numbers Lock (Codebase Cluster IDs Preserved!)

| Codebase Cluster ID | Active Channels | 6s Words/Scene | 10s Words/Scene | 6s Action:Talk | 10s Action:Talk | WPM |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **`cluster2` (Baby)** | `tony_baby` (Leo), `miller_baby` (Henry), `anna_daisy` (Naughty Daisy), `watson_passion` (Charlie) | `5–9w` (Hard Max **`11w`**) | **`10–14w`** (Hard Max **`16w`**) | `60:40` | **`70:30`** (Action & SFX : Talk) | `80–90` |
| **`cluster1` (No-Baby Family)** | `robert_family`, `jack_family`, `carter_family`, `andrew_family` | `6–10w` (Hard Max **`12w`**) | **`12–16w`** (Hard Max **`18w`**) | `50:50` | **`55:45`** | `95–105` |
| **`cluster3` (Good vs Bad)** | `miller_gvb` (Modes 1–4 Adults 19–36) | `7–11w` (Hard Max **`13w`**) | **`14–20w`** (Hard Max **`22w`**) | `45:55` | **`50:50`** (Active Movement : Talk) | `110–115` |
| **`custom` (Future Channels)** | Any future custom channel | `6–10w` (Hard Max **`12w`**) | **`12–16w`** (Hard Max **`18w`** or `word_cap_10s` override) | `55:45` | **`55:45`** | `95–105` |

---

## 4. Universal 10-Second Anti-Repeat & Anti-Freeze Laws (ALL Channels)

### Law 1 — 2 Complete Independent Micro-Lines (ZERO Split Sentences!)
Never slice one sentence in half across a 2.5s pause. Always write **2 complete short thoughts**:
- **Line 1 (`1.2s–4.5s`):** Complete first thought (discovery, mischief, demand, warning).
- **Mid-Clip SFX Bridge (`4.5s–6.0s`):** **MANDATORY** non-speech audio fill — crisp cartoon foley, prop physics, music sting, puppy bark, sneaker squeak, playful giggle, sharp gasp (**NEVER dead silence!**).
- **Line 2 (`6.0s–9.3s`):** Complete second thought — **Speaker B ping-pong** (preferred **75–85%** of scenes: Baby 80%, No-Baby 75%, GvB 85%) OR **Speaker A twist reaction** (15–25% solo scenes).
- **End Guard:** Final word finishes by **`9.3s`** so the video model has zero buffer time to repeat Line 1!

### Law 2 — 3-Action Physical Chain (ZERO Static Standing / Table-Sitting!)
Every 10s scene must chain **3 visible physical movements**:
1. **`0.0s–3.0s` (Locomotion Entry):** Approach/move toward target (`waddles`, `tiptoes high-knee`, `climbs onto stool`, `skids to a stop`, `bounces`, `striding down aisle`, `pushing cart`).
2. **`3.0s–7.0s` (Prop Physics / Trouble / Twist):** Interact with a real object that moves, spills, wobbles, snaps, opens, or falls + `5.0s` angle cut.
3. **`7.0s–10.0s` (Visual Payoff / Reaction):** Comic freeze, wide-eyed gasp, splash, doorway entry, pet tilt, or sharp comeback hold.
- **Banned Static Verbs in `10s` Mode:** `stands`, `waits`, `sits quietly`, `looks at`, `talks to`.

### Law 3 — Clean 10s Camera Rule (4-Stage Confusion BANNED Inside Single 10s Clip!)
Do **NOT** stuff 4–5 camera transitions (`35mm -> lateral track -> stabilize -> pan -> 50mm tighten`) inside ONE 10s clip. Choose ONLY:
- **Option A — 1 Clean Mid-Clip Cut at `5.0s` (~80% of clips):**
  - `Half 1 (0.0s–5.0s):` Medium / Tracking Shot (full-body movement + prop action clear).
  - `Half 2 (5.0s–10.0s):` Cut to Tight Face Close-Up OR Reverse Over-the-Shoulder (reaction + Line 2).
- **Option B — 1 Single Continuous Tracking Move (~20% of clips):**
  - Smooth parallel glide (`3/4 side` or behind) for `0.0s–10.0s` — **never front-facing walking** (prevents moonwalk!).
- **180° Eye-Line Rule:** Left looks screen-right; Right looks screen-left. Parent kneels to toddler eye-level or clearly looks down while toddler looks up.

### Law 4 — No AI Split-Screen Freeze
Never ask AI to render split-screens (`⚡` / `📐`) inside a 10s clip (causes half-frame freeze). Generate **2 separate normal shots** and composite the split-screen inside the **Video Editor**!

### Law 5 — Cluster-Specific 10s Structural Locks
- **`cluster2` (Baby Channels — `tony_baby`, `miller_baby`, `anna_daisy`, `watson_passion`):**
  - **ALL 4 babies are Talking Stars** (single-word baby rule permanently banned!): Leo `3–6w`, Henry `4–7w`, Naughty Daisy `4–7w`, Charlie `3–6w`.
  - **Danger/Slip:** Complete inside **1 single 10s scene**.
  - **Zero Spoken SFX Words:** Never put `"Splat!"`, `"Kaboom!"`, `"Hahaha"`, `"Hmm"`, `"Ugh"` inside dialogue — put foley/giggles in **SFX / Action ONLY**.
  - **YPP Blank Props:** `S12/S24/S36` (10s) or `S20/S40/S60` (6s) keep easels/cards 100% blank; all text goes into `editor_overlay`.
- **`cluster1` (No-Baby Family — `robert_family`, `jack_family`, `carter_family`, `andrew_family`):**
  - **Grace 3-Part Loop (10s):** `S01–S03` (30s) Flash-Forward Peak Conflict (**NO happy-ending spoiler at `0:00`!**) → `S04` Rewind (`"2 HOURS EARLIER..."`) → `S13–S14` Fresh-Angle Callback.
  - **Zero Self-Action Narration:** Never say `"I am putting tape on the scarf right now."` Speak goal/tension/emotion!
  - **Tangible Clues Only:** Physical prop close-ups (glue on thumb, yarn on sleeve) — zero white-cloud thought bubbles.
- **`cluster3` (Good vs Bad — `miller_gvb`, Adults 19–36):**
  - **1 Unbroken Story Law:** 1 single high-status adult venue (`60–65` 10s scenes = 10–11 min). **ZERO glued 5+5 mini-stories, ZERO mid-video fake outro/quiz!**
  - **Strict 1-vs-1 Cast:** `Zoe vs Maya` · `Ruby vs Clara` · `Victor vs David` · `Max vs Leo` (`2 ideal, 3 HARD MAX` per frame).
  - **No Static Table-Sitting:** Standing up, tossing napkin, sliding chair, pouring, walking past tables, pushing carts.
  - **Signature Micro-Prop Every 2–3 Scenes:** Pink bubblegum pop, blank gold compact mirror, sunglasses slide, selfie block, black VIP card tap vs door-holding, headphones off, picking up spills, polite calm check-in.
  - **Active Blurred Background Crowd Verb** in every public shot.
  - **Karma/Crash:** Complete inside **1 single 10s scene**.
  - **Ratio Lock:** `45% Bad / 40% Good / 15% Setup-Ending` (narrator only in cold open + optional 1-line rewind).
  - **v12.0 Additive Elastic Parallel Mirror Option (`cluster3_v12_elastic_parallel_mirror.md`):** Unlocks `Zoe` vs `Maya` Elastic 2-Lead Duo (`18–26`, parents only in World A Home/Holiday), **new villains & fresh situational cast**, **35s Taboo-Contrast Cold Open**, **16–18 min (`96–108` 10s Dual-Beat scenes) 4-Act Parallel Mirror** (Pure Zoe 7–8 Micro-Sins → Pure Maya 1-to-1 Healing → Itemized Apology + 1 Realistic Boundary → End-Only 5-Word ESL Recap + Heart Vote), and **YPP Fortress** rules — keeping Legacy v11.0 `A-B-A-B` 100% intact!

---

## 5. Expanded Zero-Leak Visual Sanitizer (ALL Channels, Positive Prose Fields!)

| ❌ STRICTLY BANNED Inside Visual/Action/Camera/Location/Prop/Dialogue Prose | ✅ SAFE PLAIN-ENGLISH REPLACEMENT |
| :--- | :--- |
| `50mm`, `35mm`, `85mm`, `450mm`, `f/2.8`, `f/2.2`, `1.2m` | `"medium two-shot"`, `"tight close-up on face"`, `"softly blurred background"` |
| `4500K`, `4800K`, `5200K`, `2800K`, `Kelvin`, `1400K` | `"warm golden morning sunlight"`, `"bright soft daylight"`, `"amber sunset glow"` |
| `6'0"`, `5'9"`, `5'5"`, `4'6"`, `2'9"`, `180 cm`, `Age 19`, `age 21` | `"tall athletic man"`, `"young woman"`, `"tiny chubby toddler reaching dad's knee"` |
| `Micro-Zone 2C`, `Zone A3`, `BG-09A`, `T-01`, `R-03`, `ML-K1`, `RL-03` | `"bright marble hotel lobby beside front desk"`, `"sunny wooden craft room"` *(codes allowed ONLY inside internal `lighting_preset` / `location_zone` header field, NEVER inside visual action/camera prose!)* |
| `#FFEB3B`, `#1A1033`, `Yellow Flashcard #2`, `Clean Recap` | `"blank plain white wooden easel with zero writing"`, `"clean empty right-side background space"` |
| `Scene 105`, `SC_079`, `L1`, `H1`, `Same as Scene 1` | Strip all scene IDs and shorthand out of visual/action/environment prose |
| `"HAHAHA"`, `"HEHEHE"`, `"HMM"`, `"UGH"`, `"SPLAT!"`, `"KABOOM!"` in spoken text | Move `"playful giggle"`, `"light chuckle"`, `"surprised gasp"`, `"loud splash"` to **SFX/Action ONLY** |

---

## 6. Official Dual-Mode Scene Breakdown Card Templates

### Template A — Clean 6-Second Card (`MODE: 6S SINGLE-BEAT`)
```text
SCENE [XX] | 00:00–00:06 | [3–4 WORD ACTION TITLE] | MODE: 6S
1. CAST & COUNT: [1–2 ideal, 3 HARD MAX] | Left: [Name] | Right: [Name]
2. OUTFIT & STATE: [Full solid-color outfit per visible char + active STATE: clean/wet/mud/cream]
3. ACTIVE PROP: [Exact prop color/material/condition — ZERO AI TEXT]
4. SETTING & LIGHT (PLAIN ENGLISH): [Exact room/spot + bright/sunset lighting mood — NO codes/Kelvin]
5. CAMERA (1 SMOOTH MOVE): [Shot size + angle + 1 fluid move + eye-line — NO mm/f-stop]
6. PHYSICAL ACTION (0s–6s, 30–40w): [Relay pose -> 1 clear active movement -> big reaction]
7. AUDIO & SFX: [Foley sounds + music mood — NO spoken SFX words]
8. DIALOGUE (1.0s–4.8s): [Speaker]: "[Natural line]" ([X]w — PASS limit) | OR [SILENT BEAT — 0w]
9. EDITOR OVERLAY (POST ONLY): [Subtitle pill / Vocab pill / Blank Easel overlay / NONE]
10. NEXT HOOK: [Exact ending pose handing off to Scene XX+1]
```

### Template B — Clean 10-Second Card (`MODE: 10S DUAL-BEAT`)
```text
SCENE [XX] | 00:00–00:10 | [3–4 WORD ACTION TITLE] | MODE: 10S DUAL-BEAT
1. CAST & COUNT: [1–2 ideal, 3 HARD MAX] | Left: [Name] | Right: [Name]
2. OUTFIT & STATE: [Full solid-color outfit per visible char + active STATE: clean/wet/mud/cream]
3. ACTIVE PROP: [Exact prop color/material/condition — ZERO AI TEXT]
4. SETTING & LIGHT (PLAIN ENGLISH): [Exact room/spot + bright/sunset lighting mood — NO codes/Kelvin]
5. CAMERA (1 CLEAN CUT AT 5.0s OR 1 TRACK):
   - Half 1 (0–5s): [Medium / Tracking shot showing full-body movement & prop]
   - Half 2 (5–10s): [Cut to Tight Face Close-Up OR Reverse OTS showing reaction & payoff]
6. DUAL-BEAT PHYSICAL ACTION (ZERO STATIC STANDING):
   - Half 1 (0.0s–5.0s): [Locomotion entry + prop physics trigger + Line 1 acting]
   - Mid-Clip SFX Bridge (4.5s–6.0s): [LOUD foley / giggle / gasp / crash / bark — NO dead silence!]
   - Half 2 (5.0s–10.0s): [Twist / payoff reaction + secondary motion + Line 2 acting]
7. AUDIO & SFX: [Opening foley -> Mid-clip bridge SFX -> Closing sting — NO spoken SFX words]
8. DIALOGUE (2 COMPLETE THOUGHTS — LAST WORD BY 9.3s):
   - Line 1 (1.2s–4.5s): [Speaker A]: "[Complete short thought]" ([X]w)
   - Line 2 (6.0s–9.3s): [Speaker B/A]: "[Complete short thought]" ([Y]w)
   - Total = [X+Y]w (Baby <=16w | No-Baby <=18w | GvB <=22w) — PASS | OR [SILENT BEAT — 0w]
9. EDITOR OVERLAY (POST ONLY): [Subtitle pill / Vocab pill / Blank Easel overlay / NONE]
10. NEXT HOOK: [Exact ending pose handing off to Scene XX+1]
```

*(Note: When exporting existing cluster-native 12-Field / 16-Field / 14-Line cards in `MODE 10S`, `merge.py` preserves the exact cluster card identity AND appends/renders the Half 1 / Mid-Bridge / Half 2 camera, action, and dual-line dialogue blocks cleanly!)*

---

## 7. Worked Reference Examples (10S DUAL-BEAT PASS)

1. **Baby (`tony_baby` — 12w <= 16w, 3 physical moves, 5s cut):**
   - `Half 1 (0–5s):` Baby Leo tiptoes to the wooden kitchen stool, climbs up eagerly, and tugs the shiny red cookie jar lid while it tilts. (`SFX: fast tiptoe steps, wooden stool creak, jar lid pop`). **Line 1 (1.8s–4.2s) Leo (5w):** `"Ooh! Big shiny red cookie!"`
   - `Mid-Bridge (4.2–6.5s):` Jar wobbles wildly, Whiskers the puppy peeks out and barks playfully, upbeat pizzicato sting.
   - `Half 2 (5–10s):` Cut to tight close-up as Maya runs into the doorway clapping her hands wide-eyed while Leo hugs the tilting jar with a cheeky grin. **Line 2 (6.6s–9.1s) Maya (7w):** `"Leo, stop! That cookie jar is falling!"`
2. **No-Baby (`robert_family` — 13w <= 18w, Grace sitcom exchange, 5s cut):**
   - `Half 1 (0–5s):` Scarlett marches into the bright sunny craft room pointing at shiny wet glue glistening across Steve's sneaker toe while Steve freezes beside the wooden table. **Line 1 (1.4s–4.2s) Scarlett (8w):** `"Wait, Steve! Why is glue on your shoe?"`
   - `Mid-Bridge (4.2–5.8s):` Sneaker rubber squeaks loudly as Steve slides his foot behind the chair, Bruno tilts his head curiously.
   - `Half 2 (5–10s):` Cut to reverse over-the-shoulder close-up as Steve gives a crooked guilty shrug and glances toward the craft box. **Line 2 (6.0s–8.9s) Steve (5w):** `"Maybe Bruno touched the glue?"`
3. **Good vs Bad (`miller_gvb` — 17w <= 22w, 2-speaker clash + micro-prop + crowd verb):**
   - `Half 1 (0–5s):` Zoe strides past the marble reception desk blocking two softly blurred hotel guests, flips open a blank gold compact mirror, and pops pink bubblegum impatiently toward Maya. **Line 1 (1.0s–4.4s) Zoe (9w):** `"Stop talking and carry all my heavy bags now!"`
   - `Mid-Bridge (4.4–5.8s):` Sharp bubblegum pop, luggage wheels rattle, nearby blurred guests turn their heads in surprise.
   - `Half 2 (5–10s):` Cut to reverse over-the-shoulder close-up as Maya sets the brass bell upright with steady eyes and a calm polite smile. **Line 2 (6.0s–9.1s) Maya (8w):** `"I'm a trainee here, not your personal servant."`

---

## 8. 20-Point 6S / 10S Pre-Production QC Checklist (`agent5_forensic_qa.md`)

1. [ ] `DURATION_MODE` (`6S` or `10S DUAL-BEAT`) locked explicitly in `job.json` & `bible.md`.
2. [ ] Scene count matches duration math (`6m`: 60 [6s] / 36 [10s]; `10m`: 110–120 [6s] / 60–65 [10s]).
3. [ ] Active cluster matches channel (`cluster1`/`cluster2`/`cluster3`/`custom`) — zero mixing!
4. [ ] Dialogue word count PASS (`6s`: Baby `<=11w`, No-Baby `<=12w`, GvB `<=13w` | `10s`: Baby `<=16w`, No-Baby `<=18w`, GvB `<=22w`, Custom override respected).
5. [ ] `10s` dialogue uses **2 complete independent thoughts** (`Line 1` `1.2–4.5s` + `Line 2` `6.0–9.3s`) — zero split sentences!
6. [ ] `10s` mid-clip SFX bridge (`4.5s–6.0s`) is populated and loud — zero dead silence!
7. [ ] Last spoken word finishes by `9.3s` (`10s`) or `4.8–5.2s` (`6s`).
8. [ ] Zero spoken SFX words (`Splat!`, `Kaboom!`, `Hahaha`, `Hmm`, `Ugh`) in dialogue.
9. [ ] `10s` scenes have **3 physical movements** (`Half 1` + `Mid-Bridge` + `Half 2`) — zero static verbs (`stands`, `waits`, `sits quietly`, `looks at`, `talks to`).
10. [ ] `10s` camera uses **Option A (`5.0s` cut)** OR **Option B (continuous `3/4` side/behind track)** — zero 4-stage transition soup, zero front-facing moonwalk!
11. [ ] `180°` eye-line lock respected (`L->R`, `R->L`, kneel/look-up for toddler).
12. [ ] Danger / Fall / Karma fits **Max 2 scenes (`6s`)** OR **1 single complete scene (`10s`)**!
13. [ ] No AI split-screen inside single `10s` clip (post-edit only!).
14. [ ] Character count `1–2 ideal, 3 HARD MAX` per frame.
15. [ ] Full solid clothes-only outfit block repeated in every scene (`[STATE: ...]` tracked).
16. [ ] **Zero-Leak Visual Sanitizer PASS:** zero `mm`/`f/x`/`Kelvin`/`cm`/`heights`/`Age XX`/`Micro-Zone`/`BG-XX`/`#hex`/`Flashcard #`/`SC_XXX` inside visual/action/camera/prop/dialogue prose!
17. [ ] Zero AI-rendered readable text (easels/cards/signs/screens 100% blank; text in `editor_overlay` only).
18. [ ] Grace `S01–S03` anti-spoiler (`cluster1`), Talking Toddler (`cluster2`), Unbroken 1-Venue + crowd verb + 45% Bad ratio (`cluster3`) verified.
19. [ ] Silent visual comedy beats spaced properly (`4–5/60` in `6s`, `2–3/36` in `10s`, never back-to-back).
20. [ ] Supreme Rule #0 master file SHA-256 integrity `VERIFIED` and `validate.py` exits `0` (`PASS`, `0` errors).
