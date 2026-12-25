---
name: scene-breakdown
description: >-
  Antigravity Scene Breakdown OS v1.0 (Zero-API, Zero-Swarm, Dual-Mode GUI + Chat).
  Trigger with /scene-breakdown or whenever the user asks to create, resume, audit,
  or revise 60/120/180/240/480+ scene breakdowns for Tony Baby, Anna (Naughty Daisy),
  Robert, Miller Baby, Watson, Jack, Carter, Andrew, Miller Good vs Bad, or custom channels.
---

# Scene Breakdown OS — Master 5-Agent Orchestrator (`SKILL.md`)

> **MANDATORY:** Always obey `AGENTS.md` (especially **Supreme Rule #0: User's Master Scene Breakdown `.md` System IS LAW**). Zero `/swarm`. Zero external API calls. Zero prompt tampering.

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
└── "APPLY REVISION: <path/to/revision.json>"
      └── Read revision.json. If action == "approve", mark APPROVED & report.
          If action == "revise", surgically edit ONLY the listed scene numbers/ranges,
          re-run validate.py -> merge.py -> gui.py review.
```

---

## Step-by-Step 5-Agent Pipeline

### Step 1 — Intake, Story Split & Active Channel Lock
1. Read `jobs/<job-id>/job.json` completely.
2. For each channel entry in `channels_queue`:
   - Read `channels/<channel_id>/channel.json`.
   - Read ONLY the selected system prompt `channels/<channel_id>/systems/<system>.md` (NEVER load other clusters!).
   - **AUTO DURATION MODE LOCK:** Inspect `duration_mode` / `clip_duration_sec` on every Day (defaulting to `channel.json`'s `default_duration_mode`). Whenever `duration_mode == "10s"` OR `clip_duration_sec >= 8` (including ANY future `custom` channel!), automatically read & enforce **`references/mode_10s_dual_beat.md`** (`MODE 10S DUAL-BEAT` + expanded Zero-Leak Visual Sanitizer + 2 complete thoughts + `4.5–6.0s` SFX bridge + 5.0s cut + Danger=1 scene!).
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
  - Exact cluster Lighting Preset (`RL-01..06` / `L-01..06` / `ML-K1..K6`)
  - 2-Tier Location + Micro-Zones
  - Hero Prop 3-Stage Tracker (`Intact -> Damaged/Messy -> Repaired`) + Signature Micro-Props
  - Exact Cast Height/Age/Voice lock from the master `.md` file (verbatim rule compliance!).

### Step 3 — Agent 2: Hook & Storytelling Technique Master (MANDATORY GATE)
- Read `.agents/skills/scene-breakdown/agents/agent2_hook_storyteller.md`.
- Run the **3-Pass Hook Perfection Loop** (`Pass 1 Draft -> Pass 2 Brutal Retention Critique -> Pass 3 10/10 Final Lock`) on EVERY story's `0:00–0:30` hook using the channel's exact hook architecture (Grace 3-Part / 5-Scene Cold Open / GvB Stunt A-B-C).
- Lock `jobs/<job-id>/plan.md` (perfected hooks + exact Act/Beat scene ranges summing EXACTLY to target `N`) and `jobs/<job-id>/beat_map.json` (Filmmaker Mind tension/comedy wave, Ticking Clock, 90s Tension Resets, Max-2-Scene Danger/Karma spot, Seeded Callbacks, 3 Money Moments).

### Step 4 — Pre-Flight Confirmation Gate (Once Per Job)
Show a compact summary table in **Roman Urdu** inside chat:
- Channels, Days, Stories (exact scene ranges summing to `N`)
- Locked brand-new Outfit palette highlights (zero repeats verified)
- Perfected 3-Pass Hook snapshot per story
- Active Master `.md` file + Lighting preset + Card format (`12-Field` / `16-Field` / `14-Line`)
Ask ONCE: `"Pre-flight lock ready hai. Kya main Agent 3 + 4 se full autonomous batching start kar doon?"` (Skip pausing ONLY if the user explicitly wrote "auto start" / "no confirmation" / "khud complete karo".)

### Step 5 — Agent 3 + Agent 4: Chunked Execution + Filmmaker Mind Layer
- Read `.agents/skills/scene-breakdown/agents/agent3_scene_architect.md`, `agents/agent4_netflix_director.md`, `references/output_format_schema.md`, `references/quality_and_rhythm.md`, AND (whenever `duration_mode == "10s"` or `clip_duration_sec >= 8`) **`references/mode_10s_dual_beat.md`**.
- Process stories sequentially (`Story 1 -> Story 2 -> ...`). Within each story, process chunks of **30–40 scenes** sequentially (`b01 -> b02 -> ...`) so continuity never breaks.
- Before writing batch `k`: read `bible.md`, current Act/beat section of `plan.md`, `beat_map.json`, `world_state.json`, and the **last 3–5 scenes** of batch `k-1`.
- Apply **Agent 4 Netflix Director checklist DURING writing** (combined smart pass for Medium-Token efficiency):
  - 4-Stage Movie Camera Flow · Mute Test · 40% Reaction Shots · Bright Story 70/30 · Natural A1–A2/A2–B1 dialogue · 4–5 Silent Visual/SFX beats (`0w`).
  - Run an extra **Director Critique Pass** on the **3 Money Moments** (Cold-Open Hook, Mid-Story Twist/Karma, Final Payoff).
- Write strict UTF-8 JSONL directly to `jobs/<job-id>/batches/<story_slug>_bXX.jsonl`.
- **DO NOT dump full scenes into chat!** Print only 1–2 concise lines per batch.
- Immediately update `world_state.json` (5-point Continuity Ledger) after each batch.

### Step 6 — Batch Validation (Agent 5 + `validate.py`)
After EVERY batch, run:
```powershell
python .agents/skills/scene-breakdown/scripts/validate.py --batch "jobs\<job-id>\batches\<story_slug>_bXX.jsonl" --channel <channel_id> --expected-start <start> --expected-end <end>
```
- If `FAIL`: read `.agents/skills/scene-breakdown/agents/agent5_forensic_qa.md`, surgically fix **ONLY** the flagged scene lines in that JSONL file, and re-run `validate.py` until `PASS`.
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
   Writes `jobs/<job-id>/report.json` (exact pass/fail, `days[]` summary, Supreme Rule #0 checks, rhythm heatmap, ECU %, silent beats, max chars/frame, word-count compliance).
3. If ANY error appears in `report.json`, Agent 5 surgically patches ONLY the offending scenes, re-runs `merge.py` and `validate.py` until `status == "PASS"`.
4. **MANDATORY AUTO-OPEN Clean Progress Report GUI:**
   - Inside MCP-enabled chat: call `open_breakdown_review(job_dir="jobs\<job-id>")`!
   - And/or launch clean standalone Progress Report GUI as daemon:
```powershell
python .agents/skills/scene-breakdown/scripts/progress_report.py "jobs\<job-id>"
```
5. Present a crisp Roman Urdu **Day-by-Day clickable links table** (`Day_01_Scene_Breakdown.txt` .. `Day_0N_Scene_Breakdown.txt`, `Overlay`, `VO`, `Folder`) + key QA metrics.

---

## Reference Files Index
- `references/batching_and_resume.md` — Chunking math, `job.json`, `progress.json`, `world_state.json`, `beat_map.json`, resume & revision loop
- `references/mode_10s_dual_beat.md` — **Mandatory `MODE 6S` vs `MODE 10S DUAL-BEAT` Production Bible** + exact cluster modules in `references/mode_10s_modules/`:
  - `cluster1_section15_10s.md` (**No-Baby v11.5 `SECTION 15`**: Robert, Jack, Carter, Andrew)
  - `cluster2_part30_10s.md` (**Baby v8.5 `PART 30`**: Tony, Miller Baby, Watson, Anna/Daisy)
  - `cluster3_section14_10s.md` (**Good vs Bad v11.5 `SECTION 14`**: Miller vs Vance Adults 19–36)
  - `cluster3_v12_elastic_parallel_mirror.md` (**Good vs Bad v12.0 ADDITIVE**: Elastic 2-Lead `Zoe` vs `Maya`, New Villains Allowed, 35s Taboo-Contrast Hook, 16–20m 4-Act Parallel Mirror `96–108` 10s scenes, YPP 5-Word Finale — ZERO deletions from v11.0!)
- `references/output_format_schema.md` — Exact JSONL fields for Cluster 1 (12-Field), Cluster 2 (16-Field), Cluster 3 (14-Line), Custom + Optional 10s Dual-Beat Fields
- `references/quality_and_rhythm.md` — Complete anti-leak table, word caps, camera rhythm rules, Mute Test, 3 Money Moments
- `agents/agent1_world_wardrobe.md` through `agents/agent5_forensic_qa.md` — Full production instructions for each specialized agent
