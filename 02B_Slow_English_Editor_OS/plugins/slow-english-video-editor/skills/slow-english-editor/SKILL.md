---
name: slow-english-editor
description: Slow English Video Editor v12.0 — 100% isolated Family & Kids Storytelling Video Editor OS for 10 Slow English Channels (Robert, Jack, Carter, Andrew, Tony Baby, Miller Baby, Miller Good vs Bad, Passion Watson, Anna Chen / Naughty Daisy, Husky Police + Custom Family Channels) with Unbypassable Cloud-GPU & MCP Pre-Flight Gate, Sacred 0.15s Lip-Sync Buffer, Toggleable A1-A2 Karaoke Subtitles, 12 Bright Kid-Safe YPP Overlays, Day 1-7 Batch Queue, and -14.0 LUFS Master.
---

# Slow English Video Editor v12.0 — Master Skill (`/slow-english-editor`)

## Quick Entry Protocol
1. **Open GUI:** Call `open_slow_english_editor` (inline in chat) or `open_slow_english_editor_pane` (side pane) immediately when the user triggers `/slow-english-editor` or asks to edit Slow English episodes.
2. **UNBYPASSABLE RULE #0 GATE:** Before ANY edit, transcription, subtitle burn-in, overlay render, or Day 1–7 batch run, call **`check_preflight_mcp_gpu_gate()`** and show the **Verified Status Card** at the top of the reply!
   - If `gate_passed == false` and the user has NOT explicitly enabled `emergency_local_override`: **STOP**, explain clearly in Roman Urdu what is disconnected, call `trigger_colab_connect` / `open_colab_browser_connection` if Colab GPU is down, and wait for confirmation.
3. **Progressive Skill Loading:** Load ONLY the sub-skill required for the active step:
   - `skills/SKILL_SE_01_LIPSYNC_&_DIALOGUE.md` — Dialogue margin, `0.15s` buffer, `<80ms` drift lock, `code_rescue_enabled=False`.
   - `skills/SKILL_SE_02_SUBTITLES_&_KARAOKE.md` — Per-channel toggleable A1–A2 Word-by-Word Karaoke Subtitles (`#FACC15` highlight).
   - `skills/SKILL_SE_03_YPP_TEACHING_PROPS.md` — 12 bright kid-safe HTML/SVG overlays (`<=4` per episode, face-safe).
   - `skills/SKILL_SE_04_BRIGHT_FAMILY_GRADE.md` — Bright warm 3D family color balance, `0.15s–0.25s` audio crossfades, `-19 dB` BGM ducking, `-14.0 LUFS`.
   - `skills/SKILL_SE_05_DAY1_TO_DAY7_BATCH.md` — Crash-safe Day 1–7 multi-episode batch queue (`se_batch_state.json`).
   - `skills/SKILL_SE_06_SELF_EVOLUTION_SE.md` — Episode memory logging, `_EDIT_SKILL.md` refinements, namespaced DB sync.
   - `skills/SKILL_COLAB_DRIVE_DIRECT_BRIDGE.md` — Tier 1 Colab NVIDIA GPU Drive Direct Bridge + Auto-Disconnect Unit Guard.
   - `skills/SKILL_KAGGLE_CLOUD_GPU_BACKUP.md` — Tier 2 Kaggle 30hr/wk Cloud GPU fallback workflow.

## 10 Built-In Slow English Channels (100% Isolated)
| Code | Key | Display Name | Duration | Karaoke Default | YPP Prop Cap |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `SE_01` | `robert` | Robert Family Stories | 8–10s | ON | 4 |
| `SE_02` | `jack` | Jack Everyday English | 8–10s | ON | 4 |
| `SE_03` | `carter` | Carter Sibling Adventures | 8–10s | ON | 4 |
| `SE_04` | `andrew` | Andrew Family Talks | 8–10s | ON | 4 |
| `SE_05` | `tony_baby` | Tony Baby Mischief | 6–8s | **OFF** (toggleable) | 3 |
| `SE_06` | `miller_baby` | Miller Baby Stories | 6–8s | **OFF** (toggleable) | 3 |
| `SE_07` | `miller_gvb` | Miller Good vs Bad | 9–10s | ON | 4 |
| `SE_08` | `passion_watson` | Passion Watson Family | 8–10s | ON | 4 |
| `SE_09` | `anna_daisy` | Anna Chen / Naughty Daisy | 6–9s | ON | 3 |
| `SE_10` | `husky_police` | Husky Police Rescue | 9–10s | ON | 4 |

## Standard End-to-End Episode Pipeline
1. **Gate Check:** `check_preflight_mcp_gpu_gate()` -> verify `gate_passed == true` (or explicit `emergency_local_override`).
2. **Intake & Lip-Sync Baseline:** `check_se_intake_and_lipsync` -> verify clips, audio streams, `0.15s` speech margins, `code_rescue_enabled == False`.
3. **Channel Skill Load:** Read `channel_systems/channel_edit_skills/<channel>_EDIT_SKILL.md` + `get_se_channel_style`.
4. **Karaoke Subtitles (if enabled):** `generate_se_karaoke_subtitles` -> word-level `faster-whisper` or clean script alignment -> spell-checked `.ass` + `.srt`.
5. **YPP Teaching Overlays (`<=4`):** `render_se_ypp_teaching_overlay` -> transparent 1920x1080 PNGs in face-safe margins.
6. **Master Assembly:** `render_se_episode` -> Cloud-First GPU routing -> warm daylight grade + `0.2s` audio crossfades + `-19 dB` BGM ducking + `-14.0 LUFS / -1.0 dBTP` master + optional Premiere/CapCut XML (`export_se_timeline_xml`).
7. **Kids & Lip-Sync QC:** `run_se_kids_qc` / `verify_se_final_video` -> verify `<80ms` drift, `>=55` warm luma, zero black/freeze frames, `-14.0 LUFS`, `code_rescue_enabled == False`.
8. **Self-Evolution & Unit Guard:** `log_se_completed_edit` + `add_se_editing_lesson` -> update `D:\Slow_English_Editor_Studio\memory\` + Shared DB (namespaced strictly to `slow-english-video-editor`) -> **immediately disconnect Colab GPU runtime!**
