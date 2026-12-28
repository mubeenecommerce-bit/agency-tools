# SKILL_SE_03 — Bright Kid-Safe YPP Teaching Overlays (Cap <= 4)

## Educational YPP Value Without Clutter
To maximize YouTube Partner Program (YPP) educational value and learner retention while keeping family storytelling pure and expressive:
1. **Hard Episode Cap:** Maximum **`3–4` teaching overlays per 60-scene episode** (`<= 3` on Baby channels, `<= 4` on Story/Dialogue channels). Enforced automatically in `se_ypp_prop_renderer.py`.
2. **Face-Safe Margin Law:**
   - NEVER place overlays across the center third (`x: 560..1360, y: 220..820`) where character faces, eyes, and moving mouths appear!
   - Approved safe zones: Top-Left badge (`top: 48px; left: 64px`), Top-Right vocab card (`top: 48px; right: 64px`), Bottom Safe Ribbon above subtitles (`bottom: 175px`), or Full-Screen dedicated Chapter/Outro/Quiz cards ONLY on non-dialogue transition beats.
3. **12 Bright Kid-Safe Library (`overlays_slow_english/`):**
   - `SE_01` Cold Open Cliffhanger Sting
   - `SE_02` Act Chapter Card Warm
   - `SE_03` Vocab Flashcard Pop
   - `SE_04` Phrase Meaning Ribbon
   - `SE_05` Character Intro Badge
   - `SE_06` Moral Lesson Outro Card
   - `SE_07` Listen & Repeat Prompt
   - `SE_08` Quiz Question Countdown
   - `SE_09` Karaoke Subtitle Engine (ASS/SRT)
   - `SE_10` Split Good vs Bad Banner
   - `SE_11` Baby Mischief Sparkle Pop
   - `SE_12` Subscribe Family Endcard
4. **Zero Meta-Leak & Clean Spelling:** Reject any overlay text containing `POST-EDIT`, `OVERLAY`, `EDIT-ONLY`, `TELEMETRY`, or raw prompt tags before PNG rendering.
