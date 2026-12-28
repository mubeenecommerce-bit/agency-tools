# Slow English Video Editor v12.0 — Permanent Isolated Plugin Rules

> **STRICT HARD ISOLATION FIREWALL:** This plugin (`slow-english-video-editor`) is 100% standalone and dedicated exclusively to **Slow English Family, Sibling & Baby Storytelling Channels**. It shares ZERO executable code, ZERO presets, ZERO visual grading, and ZERO database rows with any other studio track.

## RULE #0 — UNBYPASSABLE PRE-FLIGHT CLOUD-GPU & MCP GATE (HARD LAW)
1. **Before ANY video edit, Whisper transcription, karaoke subtitle build, overlay render, or Day 1–7 batch queue**, you MUST call **`check_preflight_mcp_gpu_gate()`**.
2. Display the **Verified Status Card** at the very top of your chat response showing live status for:
   - Colab NVIDIA GPU (`colab_gpu_live`)
   - Google Workspace / Drive Persistent Auth (`workspace_auth_live`)
   - Slow English Editor MCP (`active_editor_mcp_live`)
   - Flow MCP (`flow_mcp_status`)
   - Laptop RAM / Disk Telemetry (`laptop_telemetry`)
3. **If `gate_passed == false`:**
   - **HARD STOP immediately.**
   - **NEVER** silently fall back to local CPU encoding (`libx264`).
   - If Colab GPU is disconnected, call `trigger_colab_connect` / `open_colab_browser_connection` and wait for the user to connect their Cloud GPU runtime OR explicitly authorize `emergency_local_override=True` (Intel QuickSync `h264_qsv` ONLY).

## RULE #1 — LIP-SYNC & DIALOGUE SACRED LAW
1. **`code_rescue_enabled = False` IS PERMANENTLY LOCKED** across every channel, preset, job, and batch queue. Spoken-dialogue family clips are NEVER replaced with synthetic cutaway graphics.
2. **`dialogue_buffer_sec = 0.15`** (150ms minimum pre-speech and post-speech audio cushion) MUST be preserved on every spoken sentence. Never clip the first syllable or last consonant.
3. **Lip-Sync Drift Hard Fail:** Any A/V drift **`>= 0.08s` (80ms)** FAILS Kids/Family QC (`se_qc_auditor.py`) and blocks final delivery until repaired.
4. **Natural A1–A2 Learning Pauses:** Preserve natural `0.6s–1.1s` learner breathing gaps so non-native English learners can process every phrase. Trim **ONLY** accidental dead air **`> 1.8s`** while keeping `0.15s` speech cushions intact.
5. **1.0x Natural Speed:** Never speed-ramp or time-stretch spoken English dialogue.

## RULE #2 — BRIGHT WARM 3D FAMILY COLOR & AUDIO CONTINUITY
1. **Warm Daylight Family Grade:** Keep skin tones, living rooms, schools, and nurseries bright, inviting, and vibrant (`brightness +0.03`, `saturation 1.08`, warm golden daylight highlights).
2. **ZERO Dark Grime:** Strictly ban dark documentary vignettes, heavy contrast crushes, desaturated teal/slate shadows, or 35mm film grain.
3. **Smooth Family Audio Mix:**
   - Dialogue Track: `-14.0 LUFS / -1.0 dBTP` broadcast master, gentle `80Hz` high-pass rumble cleanup.
   - Smooth `0.15s–0.25s` audio crossfades at scene transitions (zero digital clicks/pops).
   - Gentle BGM Ducking: **`-19 dB`** under spoken dialogue, blooming softly to **`-12 dB`** on playful non-dialogue beats.
   - Micro-SFX (`D:\Slow_English_Editor_Studio\sfx_and_bgm_bank\`): gentle chimes, soft pops, playful boings at `-18 dB` (never harsh or startling).

## RULE #3 — CHANNEL-BY-CHANNEL TOGGLEABLE A1–A2 KARAOKE SUBTITLES
1. **Default ON (8 Story / Dialogue Channels):** `robert`, `jack`, `carter`, `andrew`, `miller_gvb`, `passion_watson`, `anna_daisy`, `husky_police`.
2. **Default OFF & User-Toggleable (2 Baby / Toddler Visual Channels):** `tony_baby`, `miller_baby`.
3. **Readability Lock:** Rounded bold white typography, active spoken word highlighted in warm sunny gold **`#FACC15`**, crisp dark outline/pill shadow, maximum **2 lines**, **`<= 42 characters/line`**, positioned inside bottom safe zone (`bottom: 72px`), with mandatory Python spell-check before burn-in.

## RULE #4 — YPP TEACHING PROP CAP (FACE-SAFE KID-SAFE RULE)
1. **Strict Cap:** Maximum **`3–4`** bright kid-safe YPP teaching overlays (`SE_01..SE_12`) per 60-scene episode (vocab flashcards, phrase ribbons, chapter cards, quiz countdowns, moral outro).
2. **Face-Safe Placement:** Overlays MUST sit in upper-left, upper-right, or lower safe banner margins — **NEVER** covering character eyes, faces, or moving mouths.
3. **No Meta-Leak:** Ban visible internal production words (`POST-EDIT`, `OVERLAY`, `TELEMETRY`, `EDIT-ONLY`, `PROMPT`, `SCENE_ID`).

## RULE #5 — CLOUD-ONLY HEAVY RENDER POLICY & 16 GB LAPTOP SHIELD
1. **Render Routing Hierarchy (`cloud_first_render_router.py`):**
   - **Tier 1 (Primary):** Google Colab NVIDIA GPU (`h264_nvenc` + GPU `faster-whisper`) via Drive Direct Bridge.
   - **Tier 2 (Backup):** Kaggle 30 hr/week Cloud GPU (`P100` / `T4x2`).
   - **Tier 3 (Emergency ONLY):** Local Intel QuickSync `h264_qsv` **ONLY** when the user explicitly toggles `emergency_local_override=True`!
2. **Auto-Disconnect Colab Unit Guard:** The instant a Cloud GPU render finishes and the final MP4 is verified back on local disk or Google Drive, immediately disconnect the Colab runtime (or loudly alert the user in Roman Urdu) so zero compute units burn idle!
3. **16 GB Laptop RAM & Zombie Shield:** Run `laptop_light_shield.py` (`run_laptop_light_cleanup`) to keep RAM clean (terminating only stale headless render helpers and temp caches — NEVER touching the user's real Chrome browser!).

## RULE #6 — NAMESPACED SHARED DATABASE & LANGUAGE SPLIT
1. **Namespace Isolation:** Every read/write through `database/slow_english_db_adapter.py` enforces `Editor_Plugin == "slow-english-video-editor"` and `track == "Slow English"`. Attempting to touch any foreign plugin row raises `PermissionError`.
2. **Language Split:** Communicate with the user in friendly, clear **Roman Urdu**. Write all subtitles, teaching cards, QC reports, `_EDIT_SKILL.md` refinements, and technical logs in crisp **Production English**.
