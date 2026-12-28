# SE_05 — Tony Baby Mischief (`tony_baby`) — Dedicated Edit Skill v12.0

## Channel Identity & Locked Defaults
- **Channel Code:** `SE_05` | **Key:** `tony_baby` | **Pool:** Pool A (Baby / Toddler Mischief)
- **Clip Duration Target:** `6s–8s` (Snappy physical comedy beats)
- **Lip-Sync & Rescue Lock:** `code_rescue_enabled: false` (LOCKED) · `dialogue_buffer_sec: 0.15` · `max_lipsync_drift_ms: 80`
- **A1–A2 Learning Pause Policy:** Keep `0.6s–1.0s` visual reaction beats; trim ONLY accidental dead air `> 1.8s`
- **Karaoke Subtitles Default:** **`OFF` (User-Toggleable!)** (`subtitles_enabled: false` by default so toddler comedy frames stay 100% uncluttered; can be toggled ON in Tab 3)
- **YPP Teaching Prop Cap:** `max 3` overlays per 60-scene episode (preferred: `SE_11`, `SE_03`, `SE_12`, strictly corner-safe!)

## Warm Bright 3D Palette & Audio Signature
- **Primary Hex:** `#F59E0B` (Playful Sunny Gold)
- **Secondary Hex:** `#38BDF8` (Baby Sky Blue)
- **Canvas / Card Base:** `#FFF7ED` (Warm Peach Cream)
- **Grade Filter:** `eq=brightness=0.04:contrast=1.03:saturation=1.10:gamma=1.02` (Extra-bright nursery warmth, zero grain, luma `>= 60`)
- **Warm BGM Mood:** Bouncy Pizzicato Toddler Comedy Strings (`-19 dB` under dialogue / `-12 dB` on mischief beats)
- **Audio Crossfade:** `0.15s` crisp-smooth crossfade · Master `-14.0 LUFS / -1.0 dBTP`
- **Micro-SFX Accents:** `gentle_boing.wav` on funny toddler tumbles/surprises, `soft_pop.wav` on mischief props

## Pacing & Editorial Notes
- Honor `Uh-Oh -> Freeze -> Phew` micro-suspense comedic rhythm without dropping any spoken parent/baby reactions.
- Keep first 25 seconds visually clear even on mute.

## LEARNED EPISODE REFINEMENTS
- *(Auto-appended by `se_self_learner.py` after completed QC passes.)*
