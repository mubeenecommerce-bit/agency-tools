# SKILL_SE_01 — Sacred Lip-Sync & Spoken Dialogue Preservation

## Hard Non-Negotiable Rules
1. **`code_rescue_enabled = False` ALWAYS:** Every Slow English clip carries real spoken English voice acting synced to animated lips. NEVER drop, cover, or substitute dialogue footage with synthetic cutaway plates.
2. **`dialogue_buffer_sec = 0.15` (150ms Cushion):**
   - Measure speech onset (`speech_start_sec`) and speech release (`speech_end_sec`) using FFmpeg `silencedetect` / RMS envelope.
   - Preserve at least `0.15s` BEFORE the first syllable and `0.15s` AFTER the final consonant.
   - If a clip is `> 4.0s` and has AI head/tail morph stabilization wobble, trim **ONLY** inside the silent lead-in/lead-out while strictly maintaining `trim_start <= max(0.0, speech_start - 0.15)` and `trim_end >= min(duration, speech_end + 0.15)`.
3. **A1–A2 Learning Pause Integrity:**
   - Natural learner breathing gaps (`0.6s–1.1s`) help beginners absorb English phrases — **DO NOT CRUSH THEM!**
   - Trim **ONLY** accidental dead air exceeding **`1.8s`**, reducing it gently down to `0.85s` with `0.15s` safety padding on both ends.
4. **Lip-Sync Drift Ceiling (`< 0.08s` / 80ms):**
   - Enforce constant frame rate (`CFR`, `30fps` standard) and `48000 Hz` stereo PCM audio before concatenation (`aresample=async=1:first_pts=0`).
   - Run `se_qc_auditor.py` after assembly; any stream timestamp delta or A/V offset `>= 0.08s` fails QC automatically.
5. **1.0x Pure Speed Lock:** Never apply `setpts` or `atempo` speed distortion to spoken dialogue scenes.
