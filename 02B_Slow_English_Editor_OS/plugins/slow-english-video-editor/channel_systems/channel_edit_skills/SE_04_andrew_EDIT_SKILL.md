# SE_04 — Andrew Family Talks (`andrew`) — Dedicated Edit Skill v12.0

## Channel Identity & Locked Defaults
- **Channel Code:** `SE_04` | **Key:** `andrew` | **Pool:** Pool B (Warm Domestic Listening)
- **Clip Duration Target:** `8s–10s`
- **Lip-Sync & Rescue Lock:** `code_rescue_enabled: false` (LOCKED) · `dialogue_buffer_sec: 0.15` · `max_lipsync_drift_ms: 80`
- **A1–A2 Learning Pause Policy:** Keep `0.7s–1.1s` steady A2 listening pauses; trim ONLY dead air `> 1.8s`
- **Karaoke Subtitles Default:** `ON` (`subtitles_enabled: true`, `#FACC15` active word highlight, `<= 42 chars/line`, `bottom: 72px`)
- **YPP Teaching Prop Cap:** `max 4` overlays per 60-scene episode (preferred: `SE_02`, `SE_04`, `SE_07`, `SE_06`)

## Warm Bright 3D Palette & Audio Signature
- **Primary Hex:** `#2563EB` (Friendly Royal Sky)
- **Secondary Hex:** `#FBBF24` (Warm Honey Gold)
- **Canvas / Card Base:** `#FFFBEB` (Warm Parchment Cream)
- **Grade Filter:** `eq=brightness=0.03:contrast=1.02:saturation=1.07:gamma=1.02` (Zero vignettes, zero grain, luma `>= 55`)
- **Warm BGM Mood:** Cozy Domestic Marimba & Soft Piano (`-19 dB` under dialogue / `-12 dB` on non-dialogue beats)
- **Audio Crossfade:** `0.22s` smooth crossfade · Master `-14.0 LUFS / -1.0 dBTP`
- **Micro-SFX Accents:** `twinkle_chime.wav` for Listen & Repeat prompts, `warm_victory_chord.wav` for closing lesson

## Pacing & Editorial Notes
- Ideal for calm, crystal-clear pronunciation pacing — avoid abrupt cuts during emotional parent-child advice moments.

## LEARNED EPISODE REFINEMENTS
- *(Auto-appended by `se_self_learner.py` after completed QC passes.)*
