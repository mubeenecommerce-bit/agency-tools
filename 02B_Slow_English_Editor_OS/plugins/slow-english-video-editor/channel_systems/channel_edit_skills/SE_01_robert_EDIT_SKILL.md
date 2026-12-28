# SE_01 — Robert Family Stories (`robert`) — Dedicated Edit Skill v12.0

## Channel Identity & Locked Defaults
- **Channel Code:** `SE_01` | **Key:** `robert` | **Pool:** Pool B (Family & Sibling Emotional)
- **Clip Duration Target:** `8s–10s` (Dual-Beat 10s supported)
- **Lip-Sync & Rescue Lock:** `code_rescue_enabled: false` (LOCKED) · `dialogue_buffer_sec: 0.15` · `max_lipsync_drift_ms: 80`
- **A1–A2 Learning Pause Policy:** Keep `0.6s–1.1s` natural learner pauses; trim ONLY dead air `> 1.8s`
- **Karaoke Subtitles Default:** `ON` (`subtitles_enabled: true`, `#FACC15` active word highlight, `<= 42 chars/line`, `bottom: 72px`)
- **YPP Teaching Prop Cap:** `max 4` overlays per 60-scene episode (preferred: `SE_02`, `SE_03`, `SE_04`, `SE_06`, face-safe margins only)

## Warm Bright 3D Palette & Audio Signature
- **Primary Hex:** `#0284C7` (Warm Sky Blue)
- **Secondary Hex:** `#F59E0B` (Sunny Gold)
- **Canvas / Card Base:** `#FFFBF5` (Soft Ivory Cream)
- **Grade Filter:** `eq=brightness=0.03:contrast=1.03:saturation=1.08:gamma=1.02` (Zero vignettes, zero grain, luma `>= 55`)
- **Warm BGM Mood:** Warm Acoustic Family Guitar & Soft Rhodes (`-19 dB` under dialogue / `-12 dB` on non-dialogue beats)
- **Audio Crossfade:** `0.20s` smooth crossfade · Master `-14.0 LUFS / -1.0 dBTP`
- **Micro-SFX Accents:** `soft_pop.wav` on vocab flashcards, `warm_victory_chord.wav` on moral lesson outro

## Pacing & Editorial Notes
- Hold expressive dad/sibling reaction beats `0.35s` after emotional lines before cutting.
- Open with a 1-line warm cliffhanger sting (`SE_01`) ONLY if the opening clip has `>= 1.5s` establishing breath.

## LEARNED EPISODE REFINEMENTS
- *(Auto-appended by `se_self_learner.py` after completed QC passes.)*
