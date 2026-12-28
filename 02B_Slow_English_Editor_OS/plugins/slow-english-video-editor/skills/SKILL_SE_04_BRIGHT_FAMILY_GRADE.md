# SKILL_SE_04 — Bright Warm 3D Family Color & Audio Continuity

## Visual Continuity Standard
1. **Bright Daylight Family LUT / FFmpeg Filter:**
   - Baseline warm family filter: `eq=brightness=0.03:contrast=1.03:saturation=1.08:gamma=1.02,colorbalance=rs=0.02:gs=0.01:bs=-0.015`
   - Keeps animated Pixar/3D family characters glowing, warm, and inviting on mobile phones and tablets.
   - Average daytime scene luma (`YAVG`) MUST stay **`>= 55`** (verified automatically by `se_qc_auditor.py`).
2. **Banned Aesthetics:**
   - ZERO dark documentary vignettes.
   - ZERO 35mm grime/dust/film-grain overlays.
   - ZERO crushed shadows or cold horror teal grades.

## Family Audio Mix Standard
1. **Dialogue Track:** `highpass=f=80` rumble clean -> `loudnorm=I=-14.0:TP=-1.0:LRA=9` broadcast master.
2. **Smooth Scene Audio Crossfades:** Apply `0.15s–0.25s` (default `0.20s`) smooth triangular/logarithmic audio crossfades (`acrossfade=d=0.20:c1=tri:c2=tri`) across non-dialogue scene boundaries to eliminate digital pops while preserving speech attack.
3. **Gentle BGM Sidechain Ducking:**
   - Under spoken dialogue: **`-19 dB`** (warm, clear, zero masking of A1–A2 pronunciation).
   - During playful non-dialogue beats/transitions: rises smoothly to **`-12 dB`**.
4. **Gentle Family Micro-SFX (`D:\Slow_English_Editor_Studio\sfx_and_bgm_bank\`):**
   - Twinkle chime, soft pop, gentle boing, doorbell ding, warm victory chord mixed at `-18 dB`.
