# SE_03 — Carter Sibling Adventures (`carter`) — Dedicated Edit Skill v12.0

## Channel Identity & Locked Defaults
- **Channel Code:** `SE_03` | **Key:** `carter` | **Pool:** Pool B (Family & Sibling Adventures)
- **Clip Duration Target:** `8s–10s`
- **Lip-Sync & Rescue Lock:** `code_rescue_enabled: false` (LOCKED) · `dialogue_buffer_sec: 0.15` · `max_lipsync_drift_ms: 80`
- **A1–A2 Learning Pause Policy:** Keep `0.6s–1.1s` natural learner pauses; trim ONLY dead air `> 1.8s`
- **Karaoke Subtitles Default:** `ON` (`subtitles_enabled: true`, `#FACC15` active word highlight, `<= 42 chars/line`, `bottom: 72px`)
- **YPP Teaching Prop Cap:** `max 4` overlays per 60-scene episode (preferred: `SE_02`, `SE_03`, `SE_05`, `SE_06`)

## Warm Bright 3D Palette & Audio Signature
- **Primary Hex:** `#10B981` (Fresh Meadow Emerald)
- **Secondary Hex:** `#F59E0B` (Sunny Amber)
- **Canvas / Card Base:** `#FFFBF5` (Soft Cream)
- **Grade Filter:** `eq=brightness=0.03:contrast=1.03:saturation=1.08:gamma=1.02` (Zero vignettes, zero grain, luma `>= 55`)
- **Warm BGM Mood:** Upbeat Playful Ukulele & Acoustic Strums (`-19 dB` under dialogue / `-12 dB` on non-dialogue beats)
- **Audio Crossfade:** `0.20s` smooth crossfade · Master `-14.0 LUFS / -1.0 dBTP`
- **Micro-SFX Accents:** `soft_pop.wav` on clue reveals, `twinkle_chime.wav` on sibling teamwork beats

## Pacing & Editorial Notes
- Preserve outdoor/yard daylight vibrancy and clear brother-sister turn-taking dialogue gaps.
- Keep `SE_05_character_intro_badge.html` strictly in upper-left margin away from faces.

## LEARNED EPISODE REFINEMENTS
- *(Auto-appended by `se_self_learner.py` after completed QC passes.)*
