# SKILL_14 — Viral TOI / What-If Pure-Code 3D Cartoon Master OS (`v12.5` · ZERO BLENDER)

> **UNIFIED CORE SKILL:** Combines **Stickman Pat's 99.8M-View Viral Breakdown** (`youtu.be/8MJL9LbI_cM`), our local **180 KB Articulated 3D Toon Engine** (`D:\Code_Video_Studio_OS\skills_vault\drive_kits\what-if-kit\what-if-kit\engine\` + `toon-town-3d`), **Director Mode 9-Agents (`SKILL_13`)**, and the **Anti-Jank Visual Firewall** forged from our real TOI 2-Min & Superman 1-Min post-mortems. **STRICTLY ZERO BLENDER · ZERO AI VIDEO CREDITS · 100% ORIGINAL IP.**

---

## 1. THE 99.8M-VIEW VIRAL GROWTH & STORY ARCHITECTURE (Non-Negotiable!)
Every TOI / What-If / Superhero cartoon episode MUST obey this proven retention & growth blueprint:

1. **YouTube Automatic Dubbing Multiplier (`13× Views Lever`):**
   - Visual storytelling MUST read in **0.5 seconds with ZERO text dependency** so enabling YouTube Automatic Dubbing (English, French, Spanish, Hindi, Portuguese + 8 more languages) multiplies views from ~460K -> 6M+ per upload with the same production effort!
   - Use **universal human premises** any kid/teen globally understands from the thumbnail alone (`"What if lightning gave YOU Superman powers?"`, `"What if you got $1 every time someone said your name?"`), NEVER narrow local/cultural slang!
2. **Nameless `"YOU"` Present-Tense Hero Law:**
   - Write 100% of narration in **2nd-person present tense (`"YOU step onto the roof... YOU freeze..."`)**.
   - **NEVER name the hero** (if a joke mentions the hero's name, mask it with a SFX ding/beep!). Every viewer becomes the hero!
   - **Signature Original Mascot:** Round clean head (~1/3 of total height), big expressive eyes & thick brows (readable on a phone), **1 memorable signature color/trait** (e.g., emerald-teal hoodie, tangerine hoodie, lightning diamond crest — NEVER clone TOI's exact blue hoodie or Miko!).
3. **The 7-Beat Viral Retention Puzzle:**
   - **0:00–0:03 (Power Works Instantly!):** Show the crazy superpower/hook working in the VERY FIRST SHOT (`<3 seconds`!).
   - **Underdog + Magic Object/Power with RULES + ONE TRAP Rule:** Establish 2 clear fun rules + 1 ticking-clock trap rule.
   - **~1:40 Comment-Bait Inside the Story:** Natural story dilemma asking `"What would YOU pick? Tell me in the comments!"`
   - **Gag Every 10–20 Seconds (Setup -> Climax Payoff):** Every early visual gag MUST return at the climax to save the day when the power fails!
   - **Family Heart Under the Comedy:** A grandma, little sister, or mom sits at the emotional core; hero picks family over winning (keeps parents happy leaving 15–20 min episodes playing!).
   - **Mirror Ending:** Final line mirrors the opening hook!
4. **Cutting Pacing (`~1.5s–2.0s` / Cut — `~490` Cuts per 15 Min):**
   - Cut every **`1.5s–2.2s`** (impact hits `0.33–0.5s`, aftermath holds `1.2–2.0s`, NEVER >4.0s static!).
   - **Size Alternation Rule:** Every cut MUST change shot scale (`Wide -> Medium -> Close` or reverse). Two identical shot sizes in a row feel broken.
   - Cut **`~0.1s` before** the spoken line begins; align lip-sync `D.tk()` to speaker ID!

---

## 2. MANDATORY CORE ENGINE ROUTER (STOP BUILDING RAW JANKY BOXES!)
**HARD RULE:** Whenever building ANY 3D Cartoon / TOI / What-If / Superhero / Story episode, **NEVER hand-code raw unbeveled Three.js `BoxGeometry` worlds + stiff front-only 2D sprites from scratch!**

### ALWAYS Route Directly Through Our Installed Core Engines FIRST:
1. **Primary Articulated 3D Toon Engine (`what-if-kit`):**
   - Path: `D:\Code_Video_Studio_OS\skills_vault\drive_kits\what-if-kit\what-if-kit\`
   - Core Modules:
     - `engine/people.js` (**50 KB**) — Full 3D-articulated cartoon rigs (`new Person(scene, HERO)`), 15 morphable faces (`['calm','shock', k]`), eye gaze `look`, head yaw/nod/tilt, IK elbows & 6 hand poses (`rest/open/fist/point/grip/stop/pinch`), real walk cycles `walk(phase, step, lift)`, lip-sync `D.tk()`, blinking!
     - `engine/core.js` (**30 KB**) — Beveled rounded hull-outlined 3D geometry (`box(..., { hull: 1, b: 0.05 })`, `ball`, `cyl`), lighting presets (`LIGHT.room/day/window/sunset/night/alarm`), optical DOF shader (`ap`, `foc`), B&W impact frame (`D.impact`), camera shake (`D.shake`), speed lines (`D.speed`), sweat/star/title overlays!
     - `engine/sets.js` & `engine/sets2.js` (**76 KB**) — Ready-built 3-layer detailed sets (kitchen, street, bedroom, park, school, bus, car, houses, bots, `S2.FX` debris chunks/dust puffs/sparks/shockwave rings/confetti)!
     - `engine/film.js` + `tools/render.py`, `voice.py`, `sounds.py`, `mix.py` — Deterministic frame pipeline + `--stills` visual audit!
2. **Secondary Stylized 3D Town Engine (`toon-town-3d`):**
   - Path: `D:\Code_Video_Studio_OS\skills_vault\drive_kits\toon-town-3d\toon-town-3d\`
   - Use for stylized town-law stories, old-town parallax sets, and secondary cast packs.
3. **Custom Hybrid Three.js + 2D Cel-Sprite Mode (`D:\Code_Video_Studio_OS\projects\toi_code_match\03_full_2min\`):**
   - Use ONLY when a bespoke custom world/silhouette isn't in `what-if-kit`, AND **ONLY IF it passes all 10 Anti-Jank Firewall gates below!**

---

## 3. THE ANTI-JANK 10-POINT VISUAL QUALITY FIREWALL (Fixes Every Superman 1-Min Flaw!)
No pure-code cartoon shot passes QA unless ALL 10 laws are satisfied:

1. **ZERO Bare Sharp Primitives:** NEVER render raw flat `BoxGeometry` furniture/vehicles. Every major 3D prop MUST have **beveled/rounded edges (`b: 0.05`) + toon hull outline (`{ hull: 1 }`) + 3 levels of detail** (big silhouette, medium parts, small accents like handles/stripes/buttons/seams) + procedural canvas textures!
2. **Thick Dark-Indigo Outlines (`#2B1B54` — NEVER Pure `#000000`):** Keeps characters warm, crisp, and Pixar/TOI cohesive on mobile screens.
3. **3-Layer Depth Rule (Zero Empty Walls!):** Every single frame MUST contain:
   - **Front (FG):** Soft foreground framing element (table edge, shoulder OTS, parapet ledge, cloud edge).
   - **Middle (MG):** Acting hero/characters with bright warm key light on the face (`light dir.z > 0.4`).
   - **Back (BG):** Textured architectural wall + window/outside vista/skyline — NEVER a flat solid color!
4. **True 3/4 Acting & Grounded Contact Shadows:** Characters MUST use 3D head turns/tilts, bent elbows/knees, lip-sync mouths, and **directional grounded shadows** (feet cleanly ON the floor — never floating, never sunken!).
5. **Optical Depth-of-Field (`ap: 0.03–0.05` or Dual-Layer Blur):** Gently soften the background on close-ups and medium shots so the hero pops razor-sharp (turn `ap: 0` ONLY on manga impact frames).
6. **Continuous Camera Drift (`0.10m–0.35m` per shot):** NEVER hold a frozen static camera! Always glide/push/arc smoothly; use **low camera (`y 0.4–0.8` looking up)** for power/heroism, **high camera** for vulnerability, and **OTS** for conversations.
7. **THE HIT IN 4 SHOTS (Mandatory for Lightning Strikes, Punches, Catches, Crashes!):**
   - **Shot A (Threat):** Low angle, fast push, speed lines `D.speed()`, camera rumble.
   - **Shot B (The Breath):** `0.6s–0.9s` ultra-tight close-up (eyes/hand) + **TOTAL AUDIO SILENCE (`"silence"`)**!
   - **Shot C (The Hit):** **NEW camera angle**, `0.35s–0.45s` duration, `0.1s` color-invert + `0.25s` B&W manga impact (`D.impact`), hard camera knock `D.shake()`, flying `fx.chunk` + `fx.streak` sparks!
   - **Shot D (Aftermath):** Wide slow recovery (`1.5s–2.0s`), settling dust `fx.puff`, ground crack decal, shockwave ring `fx.ring`, residual camera shake!
8. **Zero Clipping & Zero Z-Fighting Check:** Before rendering full video, inspect `--stills` for: heads unclipped with breathing room over hair, hands in front of body (never behind or inside tables/props), lifted objects clear of hero's face, and `polygonOffset` / `>= 0.015m` separation on all wall posters/decals/doors so zero pixels ever flicker!
9. **Night/Storm Luminance Floor (`luma >= 24`, ZERO Muddy Darkness!):** Even midnight thunderstorms MUST keep strong moonlight cyan/violet rim light, glowing window patterns, and bright readable hero faces (`luma >= 24`, zero crushed `#000` shadows).
10. **Literal Foley Sound + Broadcast Mix (`-14.0 LUFS / -1.0 dBTP`):** One literal sound per real physical action (footstep, door click, thud, thunder crack, whoosh — ZERO random pop spam on quiet camera cuts!), `0.4s–0.6s` silence drop right before big hits, `-20 dB` ducked dual-mood CC0 music, `0.0s` VO drift!

---

## 4. MANDATORY 3-STAGE ESCALATION GATE & DUAL-REVIEWER SELF-LEARNING MEMORY
Never waste time rendering a full 15–20 minute film (or even 1–2 minutes) blindly!
1. **Stage A — 15-Second Demo Gate:** Render `--stills` first -> inspect EVERY frame with **2 Independent Visual Reviewer passes** (Reviewer 1: Geometry/Clipping/Anatomy/Z-fighting; Reviewer 2: Lighting/Color/DOF/Framing/Acting) -> render 15s animated demo -> get user OK!
2. **Stage B — 1-to-2 Minute Pro Proof:** Scale verified engine to 1–2 min -> inspect milestone `--stills` -> fix every glitch -> deliver final MP4 (plus stacked compare if cloning a reference).
3. **Stage C — Chaptered 4K Production (12–20 Min):** Split into 1–2 min chapters, render cleanly chapter-by-chapter while writing **EVERY mistake caught into `D:\Code_Video_Studio_OS\director_studio\LESSONS_LEARNED_RULES.md`** so future agents/runs NEVER repeat a bug!

---

## 5. VIRAL PACKAGING & THUMBNAIL FORMULA (Zero AI Text Errors!)
- **Thumbnail Recipe:** Glossy cartoon hero LARGE on left (calm/smug or glowing-eyed), reacting bystander/threat on right, contrasting bright sky or red-vs-green visual hook, **1–3 bold words** added programmatically in Python/HTML (`top-right` yellow/white with thick `#2B1B54` stroke — NEVER let an AI image model misspell text!).
- **Title Anti-Clone Check:** Search YouTube titles first to guarantee zero near-duplicate copycat titles; keep titles punchy, universal, and auto-dub friendly!
