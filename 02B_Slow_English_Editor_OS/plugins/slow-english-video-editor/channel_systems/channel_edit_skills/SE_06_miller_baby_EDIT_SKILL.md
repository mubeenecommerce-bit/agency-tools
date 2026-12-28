# SE_06 — Miller Baby Stories (`miller_baby`) — Dedicated Edit Skill v12.0

## Channel Identity & Locked Defaults
- **Channel Code:** `SE_06` | **Key:** `miller_baby` | **Pool:** Pool A (Baby / Toddler Mischief & Family Warmth)
- **Clip Duration Target:** `6s–8s`
- **Lip-Sync & Rescue Lock:** `code_rescue_enabled: false` (LOCKED) · `dialogue_buffer_sec: 0.15` · `max_lipsync_drift_ms: 80`
- **A1–A2 Learning Pause Policy:** Keep `0.6s–1.0s` cute reaction pauses; trim ONLY dead air `> 1.8s`
- **Karaoke Subtitles Default:** **`OFF` (User-Toggleable!)** (`subtitles_enabled: false` by default; toggleable ON per-channel in Tab 3)
- **YPP Teaching Prop Cap:** `max 3` overlays per 60-scene episode (preferred: `SE_11`, `SE_03`, `SE_12`)

## Warm Bright 3D Palette & Audio Signature
- **Primary Hex:** `#FB923C` (Soft Apricot Orange)
- **Secondary Hex:** `#34D399` (Mint Nursery Green)
- **Canvas / Card Base:** `#FFFBF5` (Ivory Milk Cream)
- **Grade Filter:** `eq=brightness=0.04:contrast=1.03:saturation=1.09:gamma=1.02` (Zero vignettes, zero grain, luma `>= 60`)
- **Warm BGM Mood:** Sweet Nursery Music-Box & Playful Plucks (`-19 dB` under dialogue / `-12 dB` on playful beats)
- **Audio Crossfade:** `0.16s` smooth crossfade · Master `-14.0 LUFS / -1.0 dBTP`
- **Micro-SFX Accents:** `twinkle_chime.wav` on baby giggle/discovery, `gentle_boing.wav` on playful mishaps

## Pacing & Editorial Notes
- Highlight cute cause-and-effect baby expressions; never cover baby's eyes or smile with badges.

## LEARNED EPISODE REFINEMENTS
- *(Auto-appended by `se_self_learner.py` after completed QC passes.)*
