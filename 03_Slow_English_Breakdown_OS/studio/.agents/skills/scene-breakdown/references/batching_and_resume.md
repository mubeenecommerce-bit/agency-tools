# Batching, State Schemas & Crash-Resume Protocol

## 1. Golden Batch Size & Hand-Crafted Authorship Law
- **Default batch size:** `30` scenes per file (ideal for `36 / 60 / 90 / 102 / 120 / 180 / 240 / 480` scene jobs — clean divides!).
- **Acceptable range:** `20–40` scenes per batch (`20` for dense Cluster 3 14-line adult drama beats if needed, `30` default, `40` max).
- **Never** write more than `40` scenes in a single step, never dump a full batch into chat, and **NEVER use a Python template/string-interpolation script to stamp filler scenes into `.jsonl` files** (`Rule #13` & `validate.py` `TEMPLATE_SLOP` blocker!).
- **Sequential Rule Within a Story:** Batches inside one story MUST execute strictly in order (`b01 -> b02 -> b03 ...`). Parallel writing inside the same story is FORBIDDEN because it breaks physical relay continuity (`N-1 -> N`), outfit mess `[STATE]`, and camera rhythm!

### Clean Batch File Naming
```text
jobs/<job-id>/batches/
├── s01_<slug>_b01.jsonl   # Scenes 1–30
├── s01_<slug>_b02.jsonl   # Scenes 31–60
├── s02_<slug>_b01.jsonl   # Story 2, Scenes 1–30
└── ...
```
> Note: Within every story, `scene_number` counts cleanly from `1` to `story.target_scenes`. In the merged Day deliverables (`Day_XX_Scene_Breakdown.txt`) and `final/_master_data/scenes.jsonl`, each record carries BOTH per-story `scene_number` (`1..N`) AND continuous per-Day `day_scene_number` (`1..180`) + `global_scene_number` (`1..TOTAL`)!

---

## 2. Canonical `job.json` Schema (Single Source of Truth)
```json
{
  "job_id": "Day_1_2026-12-29_190000",
  "created_at": "2026-12-29T19:00:00",
  "system_name": "Slow English Scene Breakdown System v2.0",
  "execution_mode": "Zero-API Pure Antigravity Chat (5-Agent + 100x Niche-Bending + VG-01..06)",
  "output_folder": "D:\\scene brekadwon sysetm\\jobs\\Day_1_2026-12-29_190000",
  "settings_snapshot": {
    "batch_size": 30,
    "strict_utf8": true
  },
  "channels_queue": [
    {
      "channel_id": "tony_baby",
      "channel_name": "Tony Baby",
      "handle": "@TonyDailyEnglishTV",
      "cluster": "cluster2",
      "system": "main",
      "mode": "Breakdown",
      "duration_mode": "10s",
      "word_cap": 18,
      "lighting_codes": "L-01..L-06",
      "days": [
        {
          "day_number": 1,
          "title": "Day 1",
          "target_scenes": 180,
          "clip_duration_sec": 10,
          "duration_mode": "10s",
          "count_scope": "combined",
          "stories": [
            { "title": "Story Title (Hero Prop in Frame 1!)", "idea": "...", "notes": "...", "scene_override": 60 }
          ],
          "raw_paste": ""
        }
      ]
    }
  ],
  "extra_instructions": "",
  "references": []
}
```
> When operating in **Chat Mode** (no GUI 1), Antigravity creates this exact structure before Step 2.

---

## 3. `progress.json` Schema (Crash-Safe Resume Tracker)
Updated immediately after every batch passes `validate.py`:
```json
{
  "job_id": "Day_1_2026-12-29_190000",
  "status": "in_progress",
  "updated_at": "2026-12-29T19:20:00",
  "preflight": {
    "agent1_bible_locked": true,
    "agent2_niche_bent_hooks_locked": true,
    "user_approved": true
  },
  "stories": [
    {
      "story_id": "s01",
      "channel_id": "tony_baby",
      "day_number": 1,
      "title": "Baby Leo's Sticker Fever Doctor Prank",
      "target_scenes": 60,
      "completed_scenes": 30,
      "status": "in_progress",
      "batches": [
        {
          "batch_id": "s01_b01",
          "file": "batches/s01_sticker_fever_b01.jsonl",
          "start_scene": 1,
          "end_scene": 30,
          "status": "PASS",
          "validator_errors": 0,
          "validator_warnings": 0,
          "completed_at": "2026-12-29T19:18:10"
        },
        {
          "batch_id": "s01_b02",
          "file": "batches/s01_sticker_fever_b02.jsonl",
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
6. Resume hand-crafting from that exact batch forward until all stories reach `100% PASS`.

---

## 4. `world_state.json` Schema (Filmmaker Mind — 5-Point Continuity Ledger, Leak-Free!)
Updated at the end of EVERY batch so zero physical amnesia ever happens across 120–480 scenes:
```json
{
  "job_id": "...",
  "stories": {
    "s01": {
      "as_of_scene": 30,
      "last_camera_shot": "Tight 60%-Frame Facial Close-Up (Low-Angle Reaction)",
      "last_energy_meter": "AM2",
      "active_mess_state": {
        "DAD": "Three red star stickers on cheeks and beard, clean teal shirt",
        "BABY_LEO": "Toy stethoscope around neck, clean yellow sneakers"
      },
      "prop_locations": {
        "hero_prop": "Sheet of glossy red star stickers — half-peeled in Leo's right hand (Stage 2: Active Prank)",
        "micro_prop": "Green plastic toy stethoscope — resting on Dad's chest"
      },
      "character_mood": {
        "DAD": "Secretly scheming reverse-psychology doctor grin",
        "MOM": "Hiding amused laugh behind kitchen mug",
        "BABY_LEO": "Proud mischievous doctor pose"
      },
      "room_zone": "Sunny Living Room Sofa — beside teal sofa cushion and oak coffee table",
      "door_window_state": "Kitchen archway open into sunlit hallway",
      "last_action_handoff": "Dad sits up dramatically holding his forehead while Baby Leo lifts the toy stethoscope with wide curious eyes."
    }
  }
}
```

---

## 5. `beat_map.json` Schema (100x Niche-Bent + Overlapping Loops + End-Only `MAX 1` Bokeh Finale)
Locked by Agent 2 BEFORE Scene 1:
```json
{
  "job_id": "...",
  "stories": {
    "s01": {
      "channel_id": "tony_baby",
      "duration_mode": "10s",
      "target_scenes": 60,
      "niche_bent_thesis": "[1x Paint Spill Rejected] -> [Talking Baby Leo Mischief] x [Reverse-Psychology Sticker Fever Doctor Duel] = [100x Outlier]",
      "skyscraper_flaws_fixed": [
        "Beats @PaperSlowEnglish 56.5 WPM caveman fragments with 88-98 WPM crisp 14-17w A1-A2 dialogue",
        "Beats @TonyDailyEnglishTV old front-door PSA mismatch with 100% Frame-1 red star stickers on Dad's face",
        "Zero mid-story whiteboard breaks + End-Only MAX 1 55%/45% Golden-Hour Bokeh YPP Finale"
      ],
      "ticking_clock": "Grandma arrives for family photo lunch in 15 minutes!",
      "hook_architecture": "grace-6-subbeat-hardcut-30s",
      "money_moments": {
        "cold_open_hook": [1, 3],
        "mid_twist_grounded_fall_peak": [28, 29],
        "bokeh_celebration_payoff": [58, 60]
      },
      "vg05_grounded_fall_scene": 28,
      "overlapping_open_loops_90s": [9, 18, 27, 36, 45, 54],
      "silent_sfx_beats_target": [14, 41],
      "seeded_callbacks": [
        { "seed_scene": 2, "payoff_scene": 59, "object_or_line": "Green broccoli spoon medicine" }
      ],
      "mid_story_teaching_scenes": [],
      "ypp_finale_scene": 60,
      "ypp_finale_format": "VG-06_LEFT_55_CELEBRATION_RIGHT_45_GOLDEN_BOKEH",
      "acts": [
        {
          "act": 1,
          "label": "Grace 6-Sub-Beat Hard-Cut Hook & High-Stakes Cover-Up Launch",
          "scene_range": [1, 12],
          "energy_curve": "AM3 -> AM3 -> AM3 -> AM2 -> AM2 -> AM3",
          "lighting": "L-01",
          "key_goal": "Frame-1 red star stickers on Dad's face -> 60% Face-CU shock -> Reverse-psychology trap locked (ZERO S06 soothing!)"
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
  "created_at": "2026-12-29T20:10:00",
  "action": "revise",
  "revisions": [
    { "story_id": "s01", "scene": "22-24", "instruction": "Make Dad reaction funnier and swap Scene 23 to tight 60% Face-CU." },
    { "story_id": "s01", "scene": "47", "instruction": "Expand dialogue to 16w anti-starvation ping-pong." }
  ]
}
```
1. Parse EVERY target `story_id` + scene number or range (`"22-24"` -> `[22, 23, 24]`).
2. Locate the exact batch file(s) containing those scene numbers.
3. Read neighboring scenes (`N-1` and `N+1`) so continuity seams stay 100% invisible.
4. Rewrite **ONLY** the targeted scene objects in-place obeying `VG-01..VG-06`. **Never** regenerate or touch untouched scenes!
5. Re-run `validate.py` on affected batches -> `merge.py` -> full `validate.py --write-report` -> `gui.py review`.
