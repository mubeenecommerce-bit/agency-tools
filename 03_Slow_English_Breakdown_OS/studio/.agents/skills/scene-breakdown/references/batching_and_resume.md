# Batching, State Schemas & Crash-Resume Protocol

## 1. Golden Batch Size
- **Default batch size:** `30` scenes per file (ideal for 60 / 120 / 180 / 240 / 480 scene jobs — clean divides!).
- **Acceptable range:** `20–40` scenes per batch (`20` for Cluster 3 dense 14-line Hollywood action beats if needed, `30` default, `40` max).
- **Never** write more than `40` scenes in a single step or dump a full batch into chat.
- **Sequential Rule Within a Story:** Batches inside one story MUST execute strictly in order (`b01 -> b02 -> b03 ...`). Parallel/subagent writing inside the same story is FORBIDDEN because it breaks physical relay continuity (`N-1 -> N`), outfit mess state, and camera rhythm!

### Clean Batch File Naming
```text
jobs/<job-id>/batches/
├── s01_<slug>_b01.jsonl   # Scenes 1–30
├── s01_<slug>_b02.jsonl   # Scenes 31–60
├── s02_<slug>_b01.jsonl   # Story 2, Scenes 1–30
└── ...
```
> Note: Within every story, `scene_number` counts cleanly from `1` to `story.target_scenes`. In the merged `final/scenes.jsonl`, each record carries BOTH `story_id` + `scene_number` (per-story `1..N`) AND `global_scene_number` (`1..TOTAL`) so neither per-story numbering nor whole-job numbering ever collides!

---

## 2. Canonical `job.json` Schema (Single Source of Truth)
```json
{
  "job_id": "Day_1_2026-12-24_190000",
  "created_at": "2026-12-24T19:00:00",
  "system_name": "Slow English Scene Breakdown System",
  "execution_mode": "Zero-API Pure Antigravity Chat (5-Agent + Filmmaker Mind)",
  "output_folder": "D:\\scene brekadwon sysetm\\jobs\\Day_1_2026-12-24_190000",
  "settings_snapshot": {
    "batch_size": 30,
    "strict_utf8": true
  },
  "channels_queue": [
    {
      "channel_id": "tony_baby",
      "channel_name": "Tony Baby",
      "handle": "@TonySlowEnglish",
      "cluster": "cluster2",
      "system": "main",
      "mode": "Breakdown",
      "word_cap": 12,
      "lighting_codes": "L-01..L-06",
      "days": [
        {
          "day_number": 1,
          "title": "Day 1",
          "target_scenes": 240,
          "clip_duration_sec": 6,
          "count_scope": "per_story",
          "stories": [
            { "title": "Story Title", "idea": "...", "notes": "...", "scene_override": null }
          ],
          "raw_paste": ""
        }
      ]
    }
  ],
  "extra_instructions": "",
  "references": [
    { "name": "ref.png", "scope": "job", "channel_id": "tony_baby", "path": "..." }
  ]
}
```
> When operating in **Chat Mode** (no GUI 1), Antigravity creates this exact structure before Step 2.

---

## 3. `progress.json` Schema (Crash-Safe Resume Tracker)
Updated immediately after every batch passes `validate.py`:
```json
{
  "job_id": "Day_1_2026-12-24_190000",
  "status": "in_progress",
  "updated_at": "2026-12-24T19:20:00",
  "preflight": {
    "agent1_bible_locked": true,
    "agent2_hooks_locked": true,
    "user_approved": true
  },
  "stories": [
    {
      "story_id": "s01",
      "channel_id": "tony_baby",
      "day_number": 1,
      "title": "The Bubble Bath Car Wash",
      "target_scenes": 60,
      "completed_scenes": 30,
      "status": "in_progress",
      "batches": [
        {
          "batch_id": "s01_b01",
          "file": "batches/s01_bubble_bath_b01.jsonl",
          "start_scene": 1,
          "end_scene": 30,
          "status": "PASS",
          "validator_errors": 0,
          "validator_warnings": 0,
          "completed_at": "2026-12-24T19:18:10"
        },
        {
          "batch_id": "s01_b02",
          "file": "batches/s01_bubble_bath_b02.jsonl",
          "start_scene": 31,
          "end_scene": 60,
          "status": "PENDING",
          "validator_errors": 0,
          "validator_warnings": 0,
          "completed_at": null
        }
      ]
    }
  ]
}
```

### Resume Algorithm (If Quota Runs Out / App Closes / Error Occurs)
1. Read `jobs/<job-id>/progress.json`, `bible.md`, `plan.md`, `beat_map.json`, and `world_state.json`.
2. **Verify** every batch marked `PASS` actually exists on disk (never trust stale flags blindly).
3. **NEVER** regenerate a `PASS` batch!
4. Find the first batch whose status is `PENDING` or `FAIL`.
5. Load the **last 3–5 scenes** of the previous `PASS` batch (`s01_b01.jsonl`) + `world_state.json` to restore exact pose, props, mess state, mood, and last camera shot.
6. Resume writing from that exact batch forward until all stories reach `100% PASS`.

---

## 4. `world_state.json` Schema (Filmmaker Mind — 5-Point Continuity Ledger)
Updated at the end of EVERY batch so zero physical amnesia ever happens across 120–480 scenes:
```json
{
  "job_id": "...",
  "stories": {
    "s01": {
      "as_of_scene": 30,
      "last_camera_shot": "Tight 35mm->85mm Face-Zoom (Low-Angle Reaction)",
      "last_energy_meter": "AM2",
      "active_mess_state": {
        "DAD": "Clean shirt except faint pink soap spot on right cuff",
        "BABY_LEO": "Two foam tufts on curly hair, damp blue shorts hem"
      },
      "prop_locations": {
        "hero_prop": "Red toy fire truck — sitting upside down on blue porch mat, wheel #2 slightly tilted (Stage 2: Messy/Slightly Damaged)",
        "micro_prop": "Yellow rubber duck — tucked in Leo's left hand"
      },
      "character_mood": {
        "DAD": "Playful mock-shock turning into warm grin",
        "MOM": "Amused eyebrow raise, holding kitchen towel",
        "BABY_LEO": "Cheeky proud smirk, innocent blink"
      },
      "room_zone": "R-04 Sunny Porch — Zone B (beside garden hose faucet)",
      "door_window_state": "Front screen door propped half-open with red bucket",
      "last_action_handoff": "Leo leans forward holding wet rubber duck toward Dad's nose while Mom steps in from doorway laughing."
    }
  }
}
```

---

## 5. `beat_map.json` Schema (Filmmaker Mind — Emotional & Pacing Wave)
Locked by Agent 2 BEFORE Scene 1:
```json
{
  "job_id": "...",
  "stories": {
    "s01": {
      "channel_id": "tony_baby",
      "target_scenes": 60,
      "ticking_clock": "Grandma arrives for Sunday lunch in 15 minutes!",
      "hook_architecture": "5-scene-cold-open",
      "money_moments": {
        "cold_open_hook": [1, 5],
        "mid_twist_karma_peak": [29, 30],
        "emotional_comedy_payoff": [56, 60]
      },
      "max_2_scene_danger_spot": [29, 30],
      "tension_resets_every_15_18": [16, 32, 47],
      "silent_sfx_beats_target": [1, 17, 30, 44, 54],
      "seeded_callbacks": [
        { "seed_scene": 2, "payoff_scene": 57, "object_or_line": "Squeaky yellow duck" }
      ],
      "ypp_editor_beats": [20, 40, 60],
      "acts": [
        {
          "act": 1,
          "label": "Cold-Open Hook & Reset",
          "scene_range": [1, 12],
          "energy_curve": "AM3 -> AM3 -> AM3 -> AM3 -> AM3 -> AM1 -> AM2",
          "lighting": "L-01",
          "key_goal": "Frame-1 Title/Thumbnail match -> Doorway shock -> Chase -> Peak -> Reset"
        }
      ]
    }
  }
}
```

---

## 6. Surgical Revision Protocol (`revision.json` from GUI 2)
```json
{
  "created_at": "2026-12-24T20:10:00",
  "action": "revise",
  "revisions": [
    { "story_id": "s01", "scene": "22-24", "instruction": "Make Dad reaction funnier and swap Scene 23 to ECU insert." },
    { "story_id": "s01", "scene": "47", "instruction": "Tighten dialogue to 8 words max." }
  ]
}
```
1. Parse EVERY target `story_id` + scene number or range (`"22-24"` -> `[22, 23, 24]`).
2. Locate the exact batch file(s) containing those scene numbers.
3. Read neighboring scenes (`N-1` and `N+1`) so continuity seams stay 100% invisible.
4. Rewrite **ONLY** the targeted scene objects in-place. **Never** regenerate or touch untouched scenes!
5. Re-run `validate.py` on affected batches -> `merge.py` -> full `validate.py --write-report` -> `gui.py review`.
