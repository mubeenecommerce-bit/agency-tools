# SKILL_SE_05 — Crash-Safe Day 1 to Day 7 Multi-Episode Batch Queue

## Architecture (`scripts/se_day1_to_7_batch_queue.py`)
Designed for unattended multi-day Slow English production runs (`Day_01` through `Day_07`) while protecting a 16 GB laptop and cloud GPU quotas:
1. **Persistent State Machine (`D:\Slow_English_Editor_Studio\jobs\se_batch_state.json`):**
   - Tracks every Day (`day_01..day_07`) independently: `queued`, `intake_checked`, `subtitled`, `rendering`, `qc_passed`, `completed`, `failed`.
   - Atomic write-and-rename JSON persistence after every single stage so a power cut, Colab disconnect, or chat restart resumes cleanly from the exact unfinished Day!
2. **Pre-Flight Gate Enforcement:**
   - Calls `preflight_cloud_gpu_gate.py` before launching the batch.
   - Blocks execution if `gate_passed == false` and `emergency_local_override` is not explicitly enabled.
3. **Per-Day Strict Isolation:**
   - Every Day verifies its own clips folder, `dialogue_buffer_sec = 0.15`, channel subtitle toggle, YPP prop cap (`<=4`), and `se_qc_auditor.py` lip-sync check (`<80ms`) before moving to the next Day.
4. **Auto-Cleanup Between Days:**
   - Cleans temporary intermediate concat/PNG scratch files between Days and triggers `laptop_light_shield.py` RAM hygiene so memory never snowballs across a 7-episode run.
5. **Post-Batch Colab Unit Guard:**
   - Once the final queued Day reaches `completed` (or halts on failure), emits a prominent Roman Urdu alert to immediately disconnect the Colab GPU runtime.
