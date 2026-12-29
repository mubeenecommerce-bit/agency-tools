---
name: scene-breakdown
description: >-
  Antigravity Scene Breakdown OS v2.0 (Zero-API, Zero-Swarm, Dual-Mode GUI + Chat, 100x Niche-Bent + Grace Visual-Arrest Edition).
  Trigger with /scene-breakdown or whenever the user asks to create, resume, audit,
  or revise 36/60/96/108/120/180/240/480+ scene breakdowns for Tony Baby (@TonyDailyEnglishTV),
  Anna/Naughty Daisy (@passionanna-y5y), Robert (@English_learning_Robert), Miller Baby (@MillerSlowEnglish),
  Watson (@PassionLearningLive), Jack, Carter, Andrew, Miller Good vs Bad (@MillerFamilyEnglishTV), or custom channels.
---

# Scene Breakdown OS v2.0 — Master 5-Agent Orchestrator (`SKILL.md`)

> **MANDATORY:** Always obey `AGENTS.md` (especially **Supreme Rule #0: User's Master Scene Breakdown `.md` System IS LAW** and **Rule #13: 100x Niche-Bending + Skyscraper Gate, `0%` Mid-Story Teaching / `VG-06` `MAX 1` Bokeh Finale, `VG-05` 3-Phase Grounded-to-Cut Fall Law, & Zero Python Template-Slop Generators**). Zero `/swarm`. Zero external API calls.

## Decision Map (Start Here)

```text
User Request
├── "/scene-breakdown" or "GUI kholo"
│     └── Run: python .agents/skills/scene-breakdown/scripts/gui.py collect
│         Wait for [JOB_SAVED] <path> (or user saying "done" -> read jobs/latest_job.json).
│         NEVER launch a second GUI if one is already running.
│
├── User pasted stories/topics directly in Chat (Chat Mode)
│     └── Do NOT open GUI 1. Create jobs/<job-id>/job.json in exact schema.
│         Proceed straight to Step 1 (Intake & Split).
│
├── "RUN JOB: <path/to/job.json>"
│     └── Read that exact job.json and proceed straight to Step 1.
│
├── "RESUME <job-id>" or interrupted job exists
│     └── Read jobs/<job-id>/progress.json + world_state.json.
│         Skip all PASSED batches; resume at the exact next unfinished batch.
│
├── "APPLY REVISION: <path/to/revision.json>"
│     └── Read revision.json. If action == "approve", mark APPROVED & report.
│         If action == "revise", surgically edit ONLY the listed scene numbers/ranges,
│         re-run validate.py -> merge.py -> gui.py review.
│
└── "4-LAYER YOUTUBE ADAPTATION LAB" or YouTube Channel / Video URLs pasted for 100x Niche-Bent Adaptation
      └── Follow the 4-Layer "Never-Stuck" YouTube Latest-Videos Fallback Chain:
          • Layer 0 (1 single link quick check): Native URL Context
          • Layer 1 (Primary Fast Transcripts): `youtube-transcript` MCP (`jkawamoto`) -> or `python .agents/skills/scene-breakdown/scripts/yt_4layer_fetch.py --input "<URLs>" --max-videos 4`
          • Layer 2 (Channel Latest 4 Videos + Auto-Subs Backup): `yt-dlp-mcp` (`manshaaazar`) -> or `yt_4layer_fetch.py` Layer 2
          • Layer 3 (Captions OFF Audio Failsafe): `youtube-whisper-mcp` (`Eli-xir`) -> or `yt_4layer_fetch.py` Layer 3 (`faster-whisper`)
          Then apply `SKILL_07` 100x Niche-Bending + Skyscraper Competitor-Flaws-Fixed engineering into 100% original YPP-safe Slow English stories (NEVER 1x noun-swap clone, NEVER use dead/404 handles or post-suspension @CADailyEnglish dry slideshows!).
```

---

## Step-by-Step 5-Agent Pipeline

### Step 1 — Intake, Story Split & Active Channel Lock
1. Read `jobs/<job-id>/job.json` completely.
2. For each channel entry in `channels_queue`:
   - Read `channels/<channel_id>/channel.json`.
   - Read ONLY the selected system prompt `channels/<channel_id>/systems/<system>.md` (NEVER load other clusters!).
   - **AUTO DURATION MODE & ANTI-STARVATION WPM LOCK:** Inspect `duration_mode` / `clip_duration_sec` on every Day (defaulting to `channel.json`'s `default_duration_mode`). Whenever `duration_mode == "10s"` OR `clip_duration_sec >= 8` (including ANY future `custom` channel!), automatically read & enforce **`references/mode_10s_dual_beat.md`**:
     * **Anti-Starvation WPM Targets:** `Cluster 2 Baby`: **`14–17w` (`18w` max, `88–98 WPM`)** · `Cluster 1 No-Baby`: **`15–18w` (`19w` max, `92–102 WPM`)** · `Cluster 3 GvB`: **`16–21w` (`22w` max, `98–112 WPM`)** · `Custom`: **`15–18w` (`19w` max)** — finishing speech by `9.2s–9.3s`.
     * **Visual Gates `VG-01..VG-06`:** Frame-1 Title-Prop Visual Proof · Grace 6-Sub-Beat Hard-Cut Hook (`55–65%` Tight 60% Face/Prop CUs, `0%` cross-dissolves) · `0%` Mid-Story Teaching · Expanded Zero-Leak Sanitizer (`0` `"halo"`, `0` numbered zones, `0` `"END-ONLY MORAL ZONE"`, `0` 3D whiteboards/easels) · `VG-05` 3-Phase Grounded-to-Cut Fall · `VG-06` End-Only `MAX 1` `55%/45%` Bokeh YPP Finale!
   - Inspect any reference images/files listed in `job.json` or `channels/<channel_id>/references/`.
3. If `raw_paste` is non-empty and `stories` is incomplete, **Antigravity (NOT the GUI)** splits `raw_paste` cleanly into discrete story objects (`story_id`, `title`, `idea`, `notes`, `target_scenes`).
   - Respect `count_scope`:
     - `per_story` (default): every story gets the full `target_scenes` count.
     - `combined`: divide `target_scenes` evenly/logically across stories so total sums EXACTLY to `target_scenes`.
4. **Ask ONCE if blocked:** If a story is ambiguous, channel system is missing, or total scene count conflicts, ask the user once before writing `bible.md`.
5. Initialize `jobs/<job-id>/progress.json` and `world_state.json` (see `references/batching_and_resume.md`).

### Step 2 — Agent 1: World, Wardrobe, Lighting & Prop Architect
- Read `.agents/skills/scene-breakdown/agents/agent1_world_wardrobe.md` + `memory/wardrobe_history.json`.
- Produce `jobs/<job-id>/bible.md` locking for EVERY story in the batch:
  - 100% brand-new, non-repeating solid color-blocked outfits (`35–42w` clothes-only per character)
  - Exact cluster Lighting Preset (`RL-01..06` / `L-01..06` / `ML-K1..K6`) + plain lowercase `plain_setting_light` descriptions (**ZERO** `"halo"` -> always `"warm golden edge light"`, **ZERO** numbered zone titles like `"09 Sunny Driveway"`, **ZERO** `"END-ONLY MORAL ZONE"` / `"MICRO-ZONE"` wall-burn tokens!)
  - 2-Tier Location + clean room/spot anchors + doorway transition bridges
  - Hero Prop 3-Stage Tracker (`Intact -> Damaged/Messy -> Repaired`) + Signature Micro-Props (**ZERO 3D whiteboards, easels, flashcards, or chalkboards anywhere in prop lists!**)
  - Exact Cast Relational Scale & Voice lock from the master `.md` file (`0` numeric heights/ages in visual prose!).

### Step 3 — Agent 2: 100x Niche-Bending, Skyscraper & Grace Hook Master (MANDATORY GATE)
- Read `.agents/skills/scene-breakdown/agents/agent2_hook_storyteller.md`.
- Lock the **100x Niche-Bending 4-Pillar Check** (`[NAIVE 1X REJECTED] -> [CORE DOMAIN A] × [BENT LENS B] = [100X OUTLIER THESIS]`) + **Skyscraper Competitor-Flaws-Fixed Box** (3–5 competitor flaws beaten 100x) for EVERY story.
- Run the **3-Pass Hook Perfection Loop** (`Pass 1 Draft -> Pass 2 Brutal 8-Test Retention Critique -> Pass 3 10/10 Final Lock`) enforcing:
  - **`VG-01` Frame-1 (`0:00.0`) Title-Prop Visual Proof** (exact Title/Thumbnail crisis prop ALREADY in motion at `0:00.0` — zero bait-and-switch, zero 12s mute gap, zero `"Meet Max / Meet Leo"` freeze bios, zero `S06` parent tension-soothing!)
  - **`VG-02` Grace `10–14` Cut Hook Architecture** (`SC_001–SC_003` in `10s Dual-Beat` = 6 hard-cut sub-beats via mandatory `5.0s` internal cuts + `55–65%` Tight `60%` Face/Prop Close-Ups + `0%` cross-dissolves!).
- Lock `jobs/<job-id>/plan.md` and `jobs/<job-id>/beat_map.json` with:
  - Ticking Clock, **90-Second Overlapping Open-Loop Ladder** (Open Loop B planted 15s BEFORE Loop A closes), Try-Fail Boomerang, **`VG-05` 1-Scene 3-Phase Grounded-to-Cut Fall Slot**, Seeded Callbacks, **`0%` Mid-Story Teaching Breaks (`DELETE S20/S40 & S12/S24`)**, and **`VG-06` End-Only `MAX 1` Lively `55%/45%` Bokeh YPP Finale Scene** (Final Scene `N` ONLY!).

### Step 4 — Pre-Flight Confirmation Gate (Once Per Job)
Show a compact summary table in **Roman Urdu** inside chat:
- Channels, Days, Stories (exact scene ranges summing to `N`) + 100x Bent Thesis & Frame-1 Title-Prop Match
- Locked brand-new Outfit palette highlights (zero repeats verified)
- Perfected 3-Pass Grace Hook snapshot per story (`0:00–0:30`, 6 sub-beats, `55–65%` Tight Face/Prop CUs)
- Active Master `.md` file + WPM Anti-Starvation word target + `VG-05` Fall scene + `VG-06` End-Only `MAX 1` Bokeh Finale scene
Ask ONCE: `"Pre-flight lock ready hai. Kya main Agent 3 + 4 se full autonomous batching start kar doon?"` (Skip pausing ONLY if the user explicitly wrote "auto start" / "no confirmation" / "khud complete karo".)

### Step 5 — Agent 3 + Agent 4: Hand-Crafted Chunked Execution + Filmmaker Mind Layer
- Read `.agents/skills/scene-breakdown/agents/agent3_scene_architect.md`, `agents/agent4_netflix_director.md`, `references/output_format_schema.md`, `references/quality_and_rhythm.md`, AND (whenever `duration_mode == "10s"` or `clip_duration_sec >= 8`) **`references/mode_10s_dual_beat.md`**.
- **HARD BAN ON PYTHON TEMPLATE-SLOP LOOPS:** Hand-author every single scene (`30–40` scenes per batch) with story-specific physical acting and natural A1–A2 / A2–B1 dialogue (`14–17w` Baby / `15–18w` No-Baby / `16–21w` GvB in `10s` Dual-Beat). NEVER run Python string-interpolation scripts to generate scene prose!
- Before writing batch `k`: read `bible.md`, current Act/beat section of `plan.md`, `beat_map.json`, `world_state.json`, and the **last 3–5 scenes** of batch `k-1`.
- Apply **Agent 4 Netflix Director checklist DURING writing**:
  - `0-Frame` Hard Cuts (`0%` ghost cross-dissolves) · `55–65%` Tight `60%` Face/Prop CUs in Hooks · Mute Test · `40%` Listener-Reaction Shots · `VG-05` 3-Phase Grounded-to-Cut Fall (`0` mid-air ragdolls!) · `VG-06` End-Only `MAX 1` `55%/45%` Golden-Hour Bokeh Finale (`0` 3D easels/whiteboards!) · `2–3` Silent Visual/SFX beats (`0w`) per `36` `10s` cards.
  - Run an extra **Director Critique Pass** on the **3 Money Moments** (Cold-Open Grace Hook, Mid-Story Twist / 3-Phase Grounded Fall, End-Only `55%/45%` Bokeh Celebration Finale).
- Write strict UTF-8 JSONL directly to `jobs/<job-id>/batches/<story_slug>_bXX.jsonl`.
- **DO NOT dump full scenes into chat!** Print only 1–2 concise lines per batch.
- Immediately update `world_state.json` (5-point Continuity Ledger) after each batch.

### Step 6 — Batch Validation (Agent 5 + `validate.py`)
After EVERY batch, run:
```powershell
python .agents/skills/scene-breakdown/scripts/validate.py --batch "jobs\<job-id>\batches\<story_slug>_bXX.jsonl" --channel <channel_id> --expected-start <start> --expected-end <end>
```
- If `FAIL` (or if `WPM_STARVATION_10S` warning triggers): read `.agents/skills/scene-breakdown/agents/agent5_forensic_qa.md`, surgically fix **ONLY** the flagged scene lines in that JSONL file, and re-run `validate.py` until `PASS` (`0` errors).
- Update `jobs/<job-id>/progress.json` to mark that batch `PASS` and advance autonomously to the next batch — **NEVER ask "continue?"**!

### Step 7 — Final Merge, Full Forensic Audit & GUI 2 Launch
1. Run `merge.py`:
```powershell
python .agents/skills/scene-breakdown/scripts/merge.py --job "jobs\<job-id>"
```
   Generates:
   - **Per-Day clean folders (`final/Day_01/` .. `final/Day_0N/`):**
     - `Day_XX_Scene_Breakdown.txt` (PRIMARY clean user-ready file!)
     - `Day_XX_Scene_Breakdown.md`
     - `Day_XX_Editor_Overlay.txt`
     - `Day_XX_ElevenLabs_VO.txt`
   - **Flat Sharing `.zip` Pack (`final/<Channel>_Days_01-0N_Sharing_Pack.zip`):** contains **ONLY** flat `Day_01.txt`, `Day_02.txt`, ..., `Day_0N.txt` (NO subfolders, continuous `1..180`, ready to share!)
   - `final/days_manifest.json` (used by Progress Report GUI)
   - `final/_master_data/` (combined `scenes.jsonl`, `scenes.csv`, `scenes_all_days.md`, overlay & VO backups)
   - Updates `memory/wardrobe_history.json` with newly locked outfits (anti-repeat for future days!)
2. Run FULL-JOB validation:
```powershell
python .agents/skills/scene-breakdown/scripts/validate.py --job "jobs\<job-id>" --write-report
```
   Writes `jobs/<job-id>/report.json` (exact pass/fail, `days[]` summary, Supreme Rule #0 checks, rhythm heatmap, ECU %, WPM anti-starvation metrics, silent beats, max chars/frame, word-count compliance).
3. If ANY error appears in `report.json`, Agent 5 surgically patches ONLY the offending scenes, re-runs `merge.py` and `validate.py` until `status == "PASS"`.
4. **MANDATORY AUTO-OPEN Clean Progress Report GUI:**
   - Inside MCP-enabled chat: call `open_breakdown_review(job_dir="jobs\<job-id>")`!
   - And/or launch clean standalone Progress Report GUI as daemon:
```powershell
python .agents/skills/scene-breakdown/scripts/progress_report.py "jobs\<job-id>"
```
5. Present a crisp Roman Urdu **Day-by-Day clickable links table** (`Day_01_Scene_Breakdown.txt` .. `Day_0N_Scene_Breakdown.txt`, `Overlay`, `VO`, `Folder`) + key QA & WPM metrics.

---

## Reference Files Index
- `references/batching_and_resume.md` — Chunking math, `job.json`, `progress.json`, `world_state.json`, `beat_map.json` (`ypp_finale_scene`), resume & revision loop
- `references/mode_10s_dual_beat.md` — **Mandatory `MODE 6S` vs `MODE 10S DUAL-BEAT` Anti-Starvation & `VG-01..VG-06` Visual-Arrest Production Bible** + exact cluster modules in `references/mode_10s_modules/`:
  - `cluster1_section15_10s.md` (**No-Baby `10S` Dual-Beat Module**: Robert, Jack, Carter, Andrew — `15–18w`, `19w` max, `92–102 WPM`)
  - `cluster2_part30_10s.md` (**Baby `10S` Dual-Beat Module**: Tony `@TonyDailyEnglishTV`, Miller Baby `@MillerSlowEnglish`, Watson `@PassionLearningLive`, Anna/Daisy `@passionanna-y5y` — `14–17w`, `18w` max, `88–98 WPM`)
  - `cluster3_section14_10s.md` (**Good vs Bad `10S` Dual-Beat Module**: `@MillerFamilyEnglishTV` Adults `18–36` — `16–21w`, `22w` max, `98–112 WPM`)
  - `cluster3_v12_elastic_parallel_mirror.md` (**Good vs Bad Unified Elastic 2-Lead `Zoe vs Maya` + Unlimited New Villains + `96–108` `10s` Parallel Mirror + End-Only `MAX 1` Bokeh Finale**)
- `references/output_format_schema.md` — Exact JSONL fields for Cluster 1 (12-Field), Cluster 2 (16-Field), Cluster 3 (14-Line), Custom + `10s` Dual-Beat Extension Fields
- `references/quality_and_rhythm.md` — Complete anti-leak sanitizer table, anti-starvation word caps, `VG-05` grounded fall rules, `VG-06` bokeh finale rules, Mute Test, 3 Money Moments
- `agents/agent1_world_wardrobe.md` through `agents/agent5_forensic_qa.md` — Full production instructions for each specialized agent
