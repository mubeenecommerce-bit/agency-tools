# SE_08 — Passion Watson Family (`passion_watson`) — Dedicated Edit Skill v12.0

## Channel Identity & Locked Defaults
- **Channel Code:** `SE_08` | **Key:** `passion_watson` | **Pool:** Pool A/B (Lively Family & School Storytelling)
- **Clip Duration Target:** `8s–10s`
- **Lip-Sync & Rescue Lock:** `code_rescue_enabled: false` (LOCKED) · `dialogue_buffer_sec: 0.15` · `max_lipsync_drift_ms: 80`
- **A1–A2 Learning Pause Policy:** Keep `0.6s–1.1s` natural dialogue pauses; trim ONLY dead air `> 1.8s`
- **Karaoke Subtitles Default:** `ON` (`subtitles_enabled: true`, `#FACC15` active word highlight, `<= 42 chars/line`, `bottom: 72px`)
- **YPP Teaching Prop Cap:** `max 4` overlays per 60-scene episode (preferred: `SE_02`, `SE_03`, `SE_04`, `SE_06`)

## Warm Bright 3D Palette & Audio Signature
- **Primary Hex:** `#EC4899` (Warm Blossom Rose)
- **Secondary Hex:** `#0EA5E9` (Cheerful Sky Blue)
- **Canvas / Card Base:** `#FFFBF5` (Warm Cream)
- **Grade Filter:** `eq=brightness=0.03:contrast=1.03:saturation=1.09:gamma=1.02` (Zero vignettes, zero grain, luma `>= 58`)
- **Warm BGM Mood:** Lively Heartfelt Family Acoustic Pop (`-19 dB` under dialogue / `-12 dB` on playful beats)
- **Audio Crossfade:** `0.20s` smooth crossfade · Master `-14.0 LUFS / -1.0 dBTP`
- **Micro-SFX Accents:** `soft_pop.wav` on expression pops, `twinkle_chime.wav` on positive family teamwork

## Pacing & Editorial Notes
- Keep energetic sister-parent dialogue snappy while strictly enforcing `0.15s` pre/post speech safety cushions.

## LEARNED EPISODE REFINEMENTS
- *(Auto-appended by `se_self_learner.py` after completed QC passes.)*
