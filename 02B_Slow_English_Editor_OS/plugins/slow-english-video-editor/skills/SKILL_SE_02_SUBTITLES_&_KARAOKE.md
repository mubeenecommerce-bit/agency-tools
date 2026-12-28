# SKILL_SE_02 — Toggleable A1–A2 Word-by-Word Karaoke Subtitles

## Per-Channel Subtitle Defaults
- **Default ON (`subtitles_enabled = true`):** `robert`, `jack`, `carter`, `andrew`, `miller_gvb`, `passion_watson`, `anna_daisy`, `husky_police` (and new Story/Dialogue custom channels).
- **Default OFF & User-Toggleable (`subtitles_enabled = false`):** `tony_baby`, `miller_baby` (visual toddler mischief stories where clean uncluttered picture is preferred unless the operator toggles captions ON in Tab 3!).

## Typography & Safe-Zone Specification (`SE_09_karaoke_subtitle_engine.py`)
- **Canvas:** `1920x1080` PlayRes.
- **Font:** Rounded friendly bold sans (`Nunito ExtraBold`, `Fredoka`, `Arial Rounded MT Bold`, or `Segoe UI Bold`), `62px`.
- **Colors:**
  - Upcoming/base words: crisp pure white (`#FFFFFF`).
  - Active spoken word highlight: warm sunny gold (`#FACC15` -> ASS `&H0015CCFA&`).
  - Outline & soft drop shadow: deep readable navy-charcoal (`#0F172A`, outline `4px`, shadow `2px`, rounded semi-opaque pill backing).
- **Layout:** Maximum **2 lines**, **`<= 42 characters per line`**, bottom-centered inside Broadcast Safe Zone (`MarginV = 72`, `MarginL = 96`, `MarginR = 96`).
- **Timing & Alignment:**
  - Extract word-level timestamps via `faster-whisper` (Cloud GPU Tier 1 preferred) OR exact transcript alignment fallback for synthetic/silent test scenes.
  - Apply `0.15s` visibility buffer on cue ends so learners finish reading each sentence comfortably.
  - Run built-in Python spell-check & meta-token sanitizer before saving `.ass` and `.srt` files.
