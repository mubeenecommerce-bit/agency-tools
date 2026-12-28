# SE_02 — Jack Everyday English (`jack`) — Dedicated Edit Skill v12.0

## Channel Identity & Locked Defaults
- **Channel Code:** `SE_02` | **Key:** `jack` | **Pool:** Pool B (Family & Everyday Comedy)
- **Clip Duration Target:** `8s–10s`
- **Lip-Sync & Rescue Lock:** `code_rescue_enabled: false` (LOCKED) · `dialogue_buffer_sec: 0.15` · `max_lipsync_drift_ms: 80`
- **A1–A2 Learning Pause Policy:** Keep `0.6s–1.1s` natural learner pauses; trim ONLY dead air `> 1.8s`
- **Karaoke Subtitles Default:** `ON` (`subtitles_enabled: true`, `#FACC15` active word highlight, `<= 42 chars/line`, `bottom: 72px`)
- **YPP Teaching Prop Cap:** `max 4` overlays per 60-scene episode (preferred: `SE_03`, `SE_04`, `SE_07`, `SE_08`)

## Warm Bright 3D Palette & Audio Signature
- **Primary Hex:** `#0EA5E9` (Bright Morning Sky)
- **Secondary Hex:** `#F97316` (Friendly Tangerine)
- **Canvas / Card Base:** `#FFFDF7` (Warm Sunlight Cream)
- **Grade Filter:** `eq=brightness=0.03:contrast=1.03:saturation=1.09:gamma=1.02` (Zero vignettes, zero grain, luma `>= 55`)
- **Warm BGM Mood:** Cheerful Everyday Upright Piano & Light Claps (`-19 dB` under dialogue / `-12 dB` on non-dialogue beats)
- **Audio Crossfade:** `0.18s` smooth crossfade · Master `-14.0 LUFS / -1.0 dBTP`
- **Micro-SFX Accents:** `doorbell_ding.wav` for home visits, `twinkle_chime.wav` for new A2 daily phrases

## Pacing & Editorial Notes
- Highlight school/kitchen practical daily phrases with `SE_04_phrase_meaning_ribbon.html` in top-right safe margin.
- Keep comedic double-take reaction frames intact for `0.4s` before transitioning.

## LEARNED EPISODE REFINEMENTS
- *(Auto-appended by `se_self_learner.py` after completed QC passes.)*
