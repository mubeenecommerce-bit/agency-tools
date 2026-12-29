# Scene Breakdown OS v2.0 — Ironclad Workspace Rules (`AGENTS.md`)

> **READ FIRST — ALWAYS ACTIVE.** These rules govern every conversation, skill run, script call, and output inside `D:\scene brekadwon sysetm\`. They override shortcuts, laziness, and assumptions.

---

## 🔒 SUPREME RULE #0 — USER'S MASTER SCENE BREAKDOWN SYSTEM IS LAW

The user's channel Scene Breakdown `.md` files (`channels/_master_systems/*.md` and `channels/<channel>/systems/*.md`) were engineered with deep research, 96-video YouTube transcript post-mortems, and 460-frame visual forensics audits. They are the **Supreme Source of Truth**.

1. **100% Proper Execution (Zero Skipping):** Every field, camera law, lighting preset code, anti-starvation dialogue word target, character count cap, `VG-01..VG-06` visual gate, cold-open/hook structure, and audit point inside the active channel's master `.md` file MUST be obeyed 100%.
2. **Agents Upgrade — NEVER Override:** The 5 specialized agents (`agent1_world_wardrobe.md` through `agent5_forensic_qa.md`) exist ONLY to elevate sharpness, cinematic quality, wardrobe originality, 100x Niche-Bent + Skyscraper hook retention, grounded cartoon physics, and QA accuracy. NO agent may ignore, dilute, shorten, replace, or contradict ANY rule from the user's master `.md` file.
3. **Byte-for-Byte Integrity Lock:** Never modify, summarize, trim, or "improve" the user's master `.md` files (`cluster1_non_baby_v11.md`, `cluster2_baby_multi_v8.md`, `cluster3_gvb_adult_v11.md`, or any channel's `systems/main.md`) ad-hoc during a job run. Verify integrity against `channels/_master_systems/integrity_manifest.json` whenever needed.
4. **Direct Cross-Check Gate:** At the end of every batch and before final delivery, both `validate.py` and `agent5_forensic_qa.md` MUST verify compliance with the active cluster's exact structure:
   - **Cluster 1 (`cluster1_non_baby_v11.md` — Robert, Jack, Carter, Andrew):** 12-Field Pro Cards · `RL-01..RL-06` · Grace `0:00–0:30` 6-Sub-Beat Hard-Cut Hook (`SC_001–SC_003` in `10s`) -> `"2 HOURS EARLIER..."` (`SC_004`) -> Fresh-Angle Callback · `VG-05` 1-Scene 3-Phase Grounded-to-Cut Fall · **`10s` `15–18w` (`19w` max, `92–102 WPM`)** / `6s` `≤12w` (`6–10w` target) · `0%` mid-story teaching + `VG-06` End-Only `MAX 1` `55%/45%` Bokeh YPP Finale · `2 ideal / 3 hard max` chars/frame · Zero babies.
   - **Cluster 2 (`cluster2_baby_multi_v8.md` — Tony Baby `@TonyDailyEnglishTV`, Miller Baby `@MillerSlowEnglish`, Anna/Naughty Daisy `@passionanna-y5y`, Watson `@PassionLearningLive`):** 16-Field Production Cards · `L-01..L-06` · Frame-1 Title-Prop Cold-Open Hook (`SC_001–SC_003` in `10s` / `S01–S05` in `6s`, **ZERO `S06` tension-killing parent reassurance!**) · Talking Toddler Star · `VG-05` 1-Scene 3-Phase Grounded-to-Cut Fall · **`10s` `14–17w` (`18w` max, `88–98 WPM`)** / `6s` `≤11w` (`5–9w` target) · `0%` mid-story teaching + `VG-06` End-Only `MAX 1` `55%/45%` Bokeh YPP Finale · `2 ideal / 3 hard max` chars/frame · 35–40w Clothes-Only Outfit Lock in EVERY card.
   - **Cluster 3 (`cluster3_gvb_adult_v11.md` — Miller Good vs Bad `@MillerFamilyEnglishTV`):** 14-Line Non-Bulleted Pro Cards · `ML-K1..ML-K6` · Unbroken Single-Venue Standalone Adults (`18–36`, Classic 1-vs-1 `60–65` `10s` sc OR Elastic 2-Lead `Zoe vs Maya` + Unlimited New Villains `96–108` `10s` sc, `0%` kids/COPPA mix!) · 35s Taboo-Contrast / Stunt Cold Open · `45–46%` Bad Ratio · `VG-05` 1-Scene Realistic Social Consequence / Grounded Fall · **`10s` `16–21w` (`22w` max, `98–112 WPM`)** / `6s` `≤13w` · `0%` mid-story teaching + `VG-06` End-Only `MAX 1` `55%/45%` Bokeh YPP Finale · `2 ideal / 3 hard max` chars/frame · Active background crowd reaction verbs.

---

## 1. Thirteen Ironclad Operating Rules

1. **Dumb GUI, Smart Antigravity Brain:**
   `gui.py` ONLY collects, saves, and displays data. It performs **ZERO** scene counting, story splitting, AI generation, heuristic decisions, or external API calls. All thinking, story splitting (`raw_paste`), writing, critique, and fixing happen exclusively inside Antigravity Chat.
2. **Zero `/swarm` & Zero External APIs:**
   - **NEVER** invoke `/swarm` or spawn swarm workers inside this system — it wastes credits unnecessarily.
   - **NEVER** call external Gemini, OpenAI, Anthropic, or YouTube API keys or require `.env` files. Everything runs 100% locally with Antigravity Chat + Python 3 standard library scripts.
3. **Scene Breakdown Only Scope:**
   `channels/` contains **Scene Breakdown Master Systems ONLY**. Never mix Act Makers, Veo/Flow JSON Prompt generators, or YT Analyzer systems into this workspace. Output is pure Scene Breakdown + Editor Overlay Sheet + ElevenLabs Clean Dialogue Script.
4. **Script Counts, Not AI Guesses:**
   Exact scene counts, sequential `1..N` numbering, missing/duplicate detection, dialogue word counts, WPM anti-starvation checks, character counts, banned-leak scrubbing, mid-air fall blocking, template-slop blocking, duplicate detection, and flat camera-rhythm checks MUST be executed by `.agents/skills/scene-breakdown/scripts/validate.py` — never guessed by the model.
5. **No Validator Pass = Not Complete:**
   NEVER tell the user a story, batch, or job is "complete" or "done" until `validate.py` exits with `PASS` (`0` critical errors) and `report.json` reflects `PASS`.
6. **Zero Lazy Shortcuts & Zero Placeholders:**
   Phrases such as `"same outfit"`, `"same as before"`, `"same as above"`, `"same as Scene 1"`, `"etc."`, `"Scenes 40–120 continue similarly"`, `"[continue...]"`, `"TBD"`, `"TODO"`, `"..."`, or grouped scene cards (`SC_024–028`) are **100% BANNED**. Every single scene from `1` to `N` must be written in full, unabridged, production-ready detail.
7. **Autonomous Batching (No "Continue" Spam):**
   Once the Pre-Flight Lock (`bible.md` + `plan.md` + `beat_map.json`) is approved by the user, do NOT pause after every 30–40 scene batch asking `"continue?"`. Execute all remaining batches sequentially and autonomously until `N/N` scenes pass validation, printing only concise 1–3 line progress updates in chat (never dumping 480 full scenes into the chat window!).
8. **Ask Once If Missing:**
   If essential information is missing, ambiguous, or contradictory before starting a job, ask ONCE clearly before writing Scene 1. Do not keep interrupting mid-run.
9. **Per-Day Clean `.txt` Deliverables + Continuous Per-Day Scene Numbering (`1..180`):**
   - `merge.py` MUST ALWAYS export **separate, clean, user-ready folders per Day**:
     `final/Day_01/Day_01_Scene_Breakdown.txt`, `Day_01_Scene_Breakdown.md`, `Day_01_Editor_Overlay.txt`, `Day_01_ElevenLabs_VO.txt` (and `Day_02/`, `Day_03/`, ... `Day_0N/`).
   - **CONTINUOUS PER-DAY NUMBERING (CRITICAL FOR PROMPTING!):** Inside every Day's files, scenes MUST run **continuously from `1` to `TOTAL_DAY_SCENES`** (e.g., Ep 1 = **`1–60`**, Ep 2 = **`61–120`**, Ep 3 = **`121–180`** — with continuous `00:00–30:00` day timecode!). NEVER reset Ep 2 or Ep 3 back to Scene `1` inside the Day deliverable `.txt`!
   - **MANDATORY FLAT SHARING `.ZIP` PACK:** In addition to `final/Day_01/`..`Day_0N/`, `merge.py` MUST ALWAYS create **`final/<Channel>_Days_01-0N_Sharing_Pack.zip`** containing **STRICTLY FLAT `Day_01.txt`, `Day_02.txt`, ..., `Day_0N.txt`** (NO subfolders, NO JSONL/CSV clutter — ready to share directly!).
   - Combined technical backups (`scenes.jsonl`, `scenes.csv`, `scenes_all_days.md`) live neatly inside `final/_master_data/`.
10. **Mandatory Auto-Open Clean Progress Report GUI at Completion:**
   Immediately after `merge.py` + `validate.py --write-report` pass, ALWAYS **auto-open the clean Month / Today / History Progress Report GUI** (`open_breakdown_review` inline in chat when available, AND/OR launch `python .agents/skills/scene-breakdown/scripts/progress_report.py "jobs\<job-id>"` as daemon) AND display a crisp Day-by-Day clickable `file:///` links table in chat!
11. **Auto Duration Mode Lock (`MODE 6S` vs `MODE 10S DUAL-BEAT`), Anti-Starvation WPM Targets & Expanded Zero-Leak Visual Sanitizer (ALL Existing & Future Channels):**
   - **Auto-Switch Rule:** Whenever `duration_mode == "10s"` (or `clip_duration_sec >= 8`, including ANY future `custom` channel!), automatically load & execute `.agents/skills/scene-breakdown/references/mode_10s_dual_beat.md`!
   - **10s Anti-Starvation Exact Word Targets & Caps (`88–112 WPM` Sweet Spot — Zero `49–64 WPM` Dead-Air Drag!):**
     * `cluster2` (Baby): **`14–17w` (Hard Max `18w`, `88–98 WPM`)**
     * `cluster1` (No-Baby): **`15–18w` (Hard Max `19w`, `92–102 WPM`)**
     * `cluster3` (GvB): **`16–21w` (Hard Max `22w`, `98–112 WPM`)**
     * `custom`: **`15–18w` (Hard Max `19w` or `word_cap_10s` override)**
     * **Anti-Starvation Floor:** Non-silent `10s` scenes must weave crisp 2-beat exchanges (`7–10w` Beat A + `7–10w` Beat B); `validate.py` triggers `WPM_STARVATION_10S` warning if `>35%` of non-silent `10s` scenes fall below `11` words!
     * **6s Word Caps:** Baby `<=11w`, No-Baby `<=12w`, GvB `<=13w`, Custom `<=12w`.
   - **10s Anti-Repeat & Visual-Arrest Structure:** 2 complete independent micro-lines (`Line 1: 1.0–4.5s` + **LOUD Mid-Clip SFX Bridge `4.5–5.8s`** + `Line 2: 5.8–9.2s`, zero split sentences, last word finishes by `9.2s–9.3s`!), 3-action physical chain (zero static `stands`/`waits`/`sits quietly`!), clean 10s camera (`5.0s` `0-frame` hard cut OR 1 continuous `3/4` side/behind track — zero 4-stage confusion, zero ghost cross-dissolves!), Danger/Fall/Karma fits **1 single 10s scene**, no AI split-screen freeze, and ~50% fewer clips (`6m=36 sc`, `10m=60–65 sc`, `16–18m GvB Mirror=96–108 sc`).
   - **Expanded Zero-Leak Visual Sanitizer (`VG-04`):** Never put `"halo"` (spawns glowing neon angel rings above heads — always write `"warm golden edge light"`!), `"END-ONLY"`, `"MORAL ZONE"`, `"MICRO-ZONE"`, numbered zone titles like `"09 Sunny Driveway"` or `"04 Cozy Kitchen"` (which burn as wooden signs onto 3D roofs/walls!), 3D `whiteboard`, `flashcard`, `chalkboard`, or `blank easel` / `wooden easel` props, `50mm`, `35mm`, `85mm`, `f/2.8`, `4400K/4500K/4800K/4900K/5200K/2800K/1400K`, `Kelvin`, `5'9"`, `180 cm`, `Age 19`, `BG-09A`, `#FFEB3B`, `#1A1033`, `Yellow Flashcard`, `RL-01`/`ML-K1`/`R-01`, `SC_079`, `"editor word pills"`, `"closing quiz"`, or spoken `HAHAHA`/`SPLAT!`/`KABOOM!`/`HMM`/`UGH` inside positive visual/action/camera/prop/dialogue prose! *(Internal `lighting_preset` header field keeps its tracking code only; `plain_setting_light` uses plain lowercase setting prose!)*
12. **🛡️ Agency 3-Layer Sync Shield (`D:\Agency_Tools\scripts\agency_sync.py`):** Ignore local runtime folders (`jobs/`, `gui_data/`, `memory/`, `*.zip`). Whenever an **important System Brain fix** is made (`.py`, `.md` systems, `AGENTS.md`, `SKILL.md`, `references/`), ask ONE quick confirmation in Roman Urdu and on approval run `python D:\Agency_Tools\scripts\agency_sync.py --push slow_english "<ver>" "<summary>" --author "<name>"` (Layer 1 Clean & Verify → Layer 2 `agency-tools` GitHub → Layer 3 Drive `01_SHARING_LATEST` + Master Sheet!).
13. **🔥 100x Niche-Bending + Skyscraper Pre-Flight Gate, Zero Mid-Story Teaching (`VG-06`), Grounded-to-Cut Fall Law (`VG-05`) & Hard Ban on Python Template-Slop Scene Generators:**
   - **100x Niche-Bending + Skyscraper Gate (`agent2` -> `plan.md`):** Every episode MUST reject `1x` commodity noun-swap cloning (`[NAIVE 1X REJECTED] -> [CORE DOMAIN A] × [BENT LENS B] = [100X OUTLIER THESIS]`), document a **Skyscraper Competitor-Flaws-Fixed Box** (3–5 concrete competitor flaws beaten 100x), detonate **Frame-1 (`0:00.0`) Title/Thumbnail Prop Visual Proof (`VG-01`)** (banning canned `"Never open the front door"` hooks, lawn/train bait-and-switches, and `"Meet Max / Meet Leo"` freeze bios forever!), and execute **Grace's Hard-Cut Hook Cadence (`VG-02`: `6` sub-beats in `0:00–0:30` via mandatory `5.0s` cuts + `55–65%` Tight `60%` Face/Prop Close-Ups + `0%` cross-dissolves + `0%` `S06` parent tension-soothing)**.
   - **Zero Mid-Story Teaching (`VG-03` + `VG-06` End-Only `MAX 1` Lively `55%/45%` Bokeh YPP Finale):** **`0%` mid-story teaching stops!** `S20/S40` (`6s`) and `S12/S24` (`10s`) classroom pauses, mid-story dictionary definitions, `2.5s` `"Your turn!"` echo freezes, mid-video 5-word recaps, mid-compilation fake outros, and **ALL 3D whiteboards, flashcards, chalkboards, and blank wooden easels are 100% BANNED**! Educational recap happens **STRICTLY ONCE (`MAX 1` single `10s` finale card at true video end)**: characters actively celebrating with the Stage-3 Hero Prop in warm golden-hour light on the **Left `55%`** while the **Right `45%`** holds clean, uncluttered creamy golden bokeh negative space for the Video Editor's post-production 5-Word Vocabulary Card + 1 Comment Question (`<= 1` crisp goodbye!).
   - **`VG-05` 3-Phase Grounded-to-Cut Cartoon Fall Law (`0` Mid-Air Ragdolls):** NEVER prompt AI video models to animate airborne bodies (`mid-air`, `airborne`, `ragdoll`, `feet pop upward`, `floats in the air` = hard `validate.py` ERROR!). Every slip, trip, or slapstick crash MUST execute inside 1 `10s` Dual-Beat card as: **Phase 1 (`0.0–4.5s`)** grounded foot-on-floor slip/wobble + big shocked face -> **Phase 2 (`5.0s` hard cut + loud `sfx_mid_bridge` crash foley)** cut away to Bystander `60%` Gasp Face-CU OR Flying-Prop Macro Insert -> **Phase 3 (`5.5–10.0s`)** cut back to character **already safely seated/sprawled** on floor in funny aftermath pose + `[STATE UPDATE]`.
   - **Hard Ban on Python Template-Slop Scene Generators (`100%` Hand-Crafted LLM Authorship):** Agents are **100% FORBIDDEN** from writing Python string-interpolation loops or batch filler generators that stamp generic meta-prose (`"steadying the bright {X} prop"`, `"Keep steady energy right through this beat"`, `"Ready for the very next fun step!"`, `"ready beats sloppy rushing"`) into `.jsonl` files. Every scene card from `1` to `N` must be individually authored with story-specific physical acting and natural human dialogue!

---

## 2. Dual Input Mode (Single Source of Truth)

Both input channels converge on the exact same `jobs/<job-id>/job.json` schema and 5-Agent pipeline:

- **GUI Mode (`/scene-breakdown`):**
  1. Agent runs `python .agents/skills/scene-breakdown/scripts/gui.py collect`
  2. Browser opens **GUI 1** on `http://127.0.0.1:<free_port>/`
  3. User fills channels, days, stories (or `raw_paste`), scene count, references, and clicks **Submit**
  4. `gui.py` saves `job.json`, prints `[JOB_SAVED] <path>`, and exits cleanly
  5. If `gui.py collect` is running in the background, NEVER launch a second GUI instance — wait for it or, when the user writes `"done"` in chat, read `jobs/latest_job.json`.
- **Chat Mode:**
  If the user pastes stories and instructions directly in chat, do NOT open GUI 1. Create `jobs/<job-id>/job.json` in the exact same schema yourself, show a crisp pre-flight summary, and proceed straight into the 5-Agent pipeline.

---

## 3. Language, Encoding & Environment Rules (Windows 11)

- **User Communication:** Friendly, direct **Roman Urdu** (clear technical terms kept in English: Hook, CTR, QA, JSONL, Lighting Code, etc.).
- **Production Artifacts:** Scene breakdown cards, dialogue (`A1–A2` / `A2–B1`), outfit locks, prop locks, camera lines, SFX, editor overlay instructions, and ElevenLabs voiceover script in **pure production English**.
- **Strict UTF-8 Everywhere:** Every file read/write (`.json`, `.jsonl`, `.md`, `.csv`, `.txt`, `.py`) MUST use explicit `encoding="utf-8"` so Urdu/Hindi/Roman Urdu notes and emojis (`⚡`, `📐`, `✅`) never corrupt.
- **OS & Python Command Convention:** Windows 11 Pro · PowerShell 5.1 · Python 3.14.7. Always invoke **`python`** (never `python3`, which hits the Microsoft Store stub). Never use bash chaining (`&&`, `||`) in PowerShell 5.1 — use `;` and check `$LASTEXITCODE`.
- **Sandbox Discipline:** If the terminal sandbox blocks `gui.py` from binding localhost or launching the browser, request permission ONLY for running `gui.py` — never ask to disable full sandbox protection.
- **Workspace Isolation:** Never read or modify files in other studios/plugins outside `D:\scene brekadwon sysetm\`. Keep this system 100% standalone.

---

## 4. Medium-Token Progressive Disclosure Law

To stay fast, sharp, and token-efficient even on 480-scene daily batches:
- Load **ONLY** the active channel's `channels/<channel>/systems/<system>.md` (never load all 3 cluster master files at once — saves ~66% tokens!).
- Load agent files **sequentially** as each step runs (`agent1` → `agent2` → `agent3`+`agent4` → `agent5`).
- Run `agent1` once per batch (locked in `bible.md` + `memory/wardrobe_history.json`).
- Run `agent2` once per batch (100x Niche-Bending + Skyscraper check + 3-Pass Grace Hook perfection + `plan.md` + `beat_map.json`).
- Hand-author `30–40` scenes per batch straight to `jobs/<job-id>/batches/<story_slug>_bXX.jsonl` (silent disk writes — keep chat clean, **ZERO Python template-filler loops!**).
- Let `validate.py` (0 tokens!) perform 90% of mechanical QA; let `agent5` perform surgical single-scene fixes only on flagged scenes.

---

## 5. Folder Contract

```text
D:\scene brekadwon sysetm\
├── AGENTS.md
├── .agents/skills/scene-breakdown/
│   ├── SKILL.md
│   ├── references/
│   │   ├── batching_and_resume.md
│   │   ├── mode_10s_dual_beat.md
│   │   ├── output_format_schema.md
│   │   ├── quality_and_rhythm.md
│   │   └── mode_10s_modules/
│   ├── agents/
│   │   ├── agent1_world_wardrobe.md
│   │   ├── agent2_hook_storyteller.md
│   │   ├── agent3_scene_architect.md
│   │   ├── agent4_netflix_director.md
│   │   └── agent5_forensic_qa.md
│   └── scripts/
│       ├── gui.py
│       ├── validate.py
│       └── merge.py
├── channels/
│   ├── _master_systems/      # Master files + integrity_manifest.json
│   └── <channel-id>/         # channel.json, systems/*.md, references/
├── memory/
│   └── wardrobe_history.json # Zero outfit repeats across days & stories
├── gui_data/
│   ├── settings.json
│   └── autosave_draft.json
└── jobs/
    ├── latest_job.json
    └── <job-id>/
        ├── job.json
        ├── bible.md
        ├── plan.md
        ├── beat_map.json
        ├── world_state.json
        ├── progress.json
        ├── batches/
        ├── final/
        ├── report.json
        └── revision.json
```

---

## 6. Anti-Leak, Visual Gate (`VG-01..VG-06`) & COPPA/YPP Safety Summary

Always scrub from AI-generated video scene content (details in `references/quality_and_rhythm.md` and enforced deterministically by `validate.py`):
- **Zero 3D Whiteboards, Easels, Flashcards, Chalkboards, or AI-Rendered Text (`VG-03` / `VG-04` / `VG-06`):** Never place physical whiteboards, flashcards, chalkboards, or blank wooden easels inside 3D video prompts! All vocabulary pills, captions, countdown timers, and comment questions belong **STRICTLY in `editor_overlay`**, composited over clean Right-`45%` golden bokeh negative space in the single final celebration scene (`MAX 1`)!
- **Zero Prompt/Meta/Wall-Burn Leaks:** `"halo"` (neon angel-ring bug -> use `"warm golden edge light"`), `"END-ONLY"`, `"MORAL ZONE"`, `"MICRO-ZONE"`, numbered zone labels (`"09 Sunny Driveway"`), `4400K`, `4500K`, `4900K`, `5600K`, `Kelvin`, `35mm`, `50mm`, `85mm`, `f/1.8`, `4'`, `5'`, `6'`, `cm`, `Age 19`, `Scene 105`, `SC_`, `Unreal Engine`, `Octane`, `8k`, `HAHAHA`, `HEHEHE`, `DNA:`, `Outfit Lock:`, `Prompt:`, `CLOHÉ`, `HER ARE`, `Clara-B`, `"Dear Parents"` PSAs, fake mid-video outros (`"Thanks for watching!"` mid-story), and Python template-slop phrases.
- **Zero Mid-Air Ragdoll Fall Glitches (`VG-05`):** Never write `mid-air`, `airborne`, `ragdoll`, `feet pop upward`, or `floats in the air` — always use the 3-Phase Grounded-to-Cut Fall Law!
- **Bright Story 70/30 DNA:** Zero hospital beds, police arrests, toxic dark basements, crying-in-fear loops, or muddy black shadows.
- **No Unbridged Clones:** Maximum `2 ideal · 3 hard max` named foreground characters per frame.
