# SE_07 — Miller Good vs Bad (`miller_gvb`) — Dedicated Edit Skill v12.0

## Channel Identity & Locked Defaults
- **Channel Code:** `SE_07` | **Key:** `miller_gvb` | **Pool:** Pool A/B (Good vs Bad Moral Contrast)
- **Clip Duration Target:** `9s–10s` (Dual-Beat Good vs Bad contrast)
- **Lip-Sync & Rescue Lock:** `code_rescue_enabled: false` (LOCKED) · `dialogue_buffer_sec: 0.15` · `max_lipsync_drift_ms: 80`
- **A1–A2 Learning Pause Policy:** Keep `0.6s–1.1s` contrast comprehension pauses; trim ONLY dead air `> 1.8s`
- **Karaoke Subtitles Default:** `ON` (`subtitles_enabled: true`, `#FACC15` active word highlight, `<= 42 chars/line`, `bottom: 72px`)
- **YPP Teaching Prop Cap:** `max 4` overlays per 60-scene episode (preferred: `SE_10` Good vs Bad Split Banner, `SE_03`, `SE_06`, `SE_08`)

## Warm Bright 3D Palette & Audio Signature
- **Primary Hex:** `#10B981` (Good Choice Emerald)
- **Secondary Hex:** `#EF4444` (Playful Oops Coral Red) + `#F59E0B` (Sunny Gold)
- **Canvas / Card Base:** `#FFFBF5` (Clean Ivory)
- **Grade Filter:** `eq=brightness=0.03:contrast=1.04:saturation=1.09:gamma=1.02` (Zero dark grime, luma `>= 58`)
- **Warm BGM Mood:** Playful Moral-Contrast Strings & Bright Marimba (`-19 dB` under dialogue / `-12 dB` on contrast beats)
- **Audio Crossfade:** `0.18s` smooth crossfade · Master `-14.0 LUFS / -1.0 dBTP`
- **Micro-SFX Accents:** `gentle_boing.wav` on "Bad/Oops" choice, `warm_victory_chord.wav` on "Good" choice

## Pacing & Editorial Notes
- Use `SE_10_split_good_vs_bad_banner.html` cleanly at the top safe zone (`top: 44px`) during side-by-side moral comparison scenes without blocking character heads.

## LEARNED EPISODE REFINEMENTS
- *(Auto-appended by `se_self_learner.py` after completed QC passes.)*
