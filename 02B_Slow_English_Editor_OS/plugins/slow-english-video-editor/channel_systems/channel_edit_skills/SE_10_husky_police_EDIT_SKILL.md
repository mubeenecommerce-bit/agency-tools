# SE_10 — Husky Police Rescue (`husky_police`) — Dedicated Edit Skill v12.0

## Channel Identity & Locked Defaults
- **Channel Code:** `SE_10` | **Key:** `husky_police` | **Pool:** Pool A/B (Friendly Heroic Kids Rescue Adventure)
- **Clip Duration Target:** `9s–10s` (Action-Rescue Dual-Beat)
- **Lip-Sync & Rescue Lock:** `code_rescue_enabled: false` (LOCKED) · `dialogue_buffer_sec: 0.15` · `max_lipsync_drift_ms: 80`
- **A1–A2 Learning Pause Policy:** Keep `0.6s–1.0s` rescue instruction pauses; trim ONLY dead air `> 1.8s`
- **Karaoke Subtitles Default:** `ON` (`subtitles_enabled: true`, `#FACC15` active word highlight, `<= 42 chars/line`, `bottom: 72px`)
- **YPP Teaching Prop Cap:** `max 4` overlays per 60-scene episode (preferred: `SE_01`, `SE_03`, `SE_05`, `SE_06`)

## Warm Bright 3D Palette & Audio Signature
- **Primary Hex:** `#0284C7` (Friendly Rescue Badge Blue)
- **Secondary Hex:** `#F59E0B` (Heroic Gold Star) + `#10B981` (Safe Rescue Emerald)
- **Canvas / Card Base:** `#FFFBF5` (Bright Daylight Ivory)
- **Grade Filter:** `eq=brightness=0.03:contrast=1.04:saturation=1.09:gamma=1.02` (Crisp sunny daytime rescue vibe, zero dark shadows, luma `>= 58`)
- **Warm BGM Mood:** Friendly Heroic Kids Adventure Brass & Light Percussion (`-19 dB` under dialogue / `-12 dB` on chase/rescue beats)
- **Audio Crossfade:** `0.18s` smooth crossfade · Master `-14.0 LUFS / -1.0 dBTP`
- **Micro-SFX Accents:** `doorbell_ding.wav` / dispatch chime on mission call, `warm_victory_chord.wav` on successful rescue

## Pacing & Editorial Notes
- Keep Husky Police's expressive bark/dialogue cues completely unclipped (`0.15s` pre/post cushion).
- Ensure bright, friendly, non-scary daylight color grading across all rescue scenes.

## LEARNED EPISODE REFINEMENTS
- *(Auto-appended by `se_self_learner.py` after completed QC passes.)*
