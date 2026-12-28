# SLOW ENGLISH VIDEO EDITOR v12.0 — FAMILY & KIDS MASTER PRESETS (`slow_english_presets.md`)

> **ISOLATED TRACK:** 100% Slow English Family, Sibling & Baby Storytelling Channels ONLY.
> **`code_rescue_enabled = False` PERMANENTLY LOCKED** · **`dialogue_buffer_sec = 0.15`** · **Lip-Sync Drift Ceiling `< 0.08s`** · **Warm Bright 3D Daylight Grade** · **`-14.0 LUFS / -1.0 dBTP`**.

## 1. Sacred Spoken-Dialogue Workflow (Clips Already Carry Spoken English)
- Preserve original spoken English voice acting crisp, warm, and 100% intelligible (`-14.0 LUFS / -1.0 dBTP`, gentle `80Hz` high-pass rumble cleanup).
- Never silence, cut, or speed-distort dialogue words (`1.0x` natural A1–A2 speaking speed).
- Enforce **`0.15s` (150ms)** minimum pre-speech and post-speech audio cushion on every clip.
- Trim AI generation head/tail morph stabilization (`0.15s–0.30s` max when clip `> 4.0s`) **ONLY** within verified silent margins — NEVER touching a spoken syllable!
- Preserve natural `0.6s–1.1s` A1–A2 English learner breathing pauses; trim ONLY accidental dead air `> 1.8s`.
- Smooth scene audio crossfades: `0.15s–0.25s` (default `0.20s`).

## 2. All 10 Built-In Slow English Family Channels (v12.0 Registry)
| Code | Key | Channel Name | Pool | Clip Duration | Karaoke Default | YPP Prop Cap | Primary Warm Palette | BGM Mood |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| `SE_01` | `robert` | Robert Family Stories | Pool B | 8–10s | **ON** | 4 | `#0284C7`, `#F59E0B`, `#FFFBF5` | Warm Acoustic Family Guitar |
| `SE_02` | `jack` | Jack Everyday English | Pool B | 8–10s | **ON** | 4 | `#0EA5E9`, `#F97316`, `#FFFDF7` | Cheerful Everyday Piano |
| `SE_03` | `carter` | Carter Sibling Adventures | Pool B | 8–10s | **ON** | 4 | `#10B981`, `#F59E0B`, `#F8FAFC` | Upbeat Playful Ukulele |
| `SE_04` | `andrew` | Andrew Family Talks | Pool B | 8–10s | **ON** | 4 | `#2563EB`, `#FBBF24`, `#FFFBEB` | Cozy Domestic Marimba & Piano |
| `SE_05` | `tony_baby` | Tony Baby Mischief | Pool A | 6–8s | **OFF** (Toggleable) | 3 | `#F59E0B`, `#38BDF8`, `#FFF7ED` | Bouncy Pizzicato Toddler Comedy |
| `SE_06` | `miller_baby` | Miller Baby Stories | Pool A | 6–8s | **OFF** (Toggleable) | 3 | `#FB923C`, `#34D399`, `#FFFBF5` | Sweet Nursery Music-Box & Plucks |
| `SE_07` | `miller_gvb` | Miller Good vs Bad | Pool A/B | 9–10s | **ON** | 4 | `#10B981`, `#EF4444`, `#F59E0B` | Contrast Moral Comedy & Warm Strings |
| `SE_08` | `passion_watson` | Passion Watson Family | Pool A/B | 8–10s | **ON** | 4 | `#EC4899`, `#0EA5E9`, `#FFFBF5` | Lively Heartfelt Family Pop |
| `SE_09` | `anna_daisy` | Anna Chen / Naughty Daisy | Pool A | 6–9s | **ON** | 3 | `#F43F5E`, `#FACC15`, `#FFF1F2` | Mischievous Bright Whimsy Plucks |
| `SE_10` | `husky_police` | Husky Police Rescue | Pool A/B | 9–10s | **ON** | 4 | `#0284C7`, `#F59E0B`, `#10B981` | Friendly Heroic Kids Adventure Brass |

## 3. Competitor Benchmarks Preserved (Reference Pacing Only)
### Pool A — Baby / Toddler Mischief (`tony_baby`, `miller_baby`, `miller_gvb`, `passion_watson`, `anna_daisy`, `husky_police`)
- `https://www.youtube.com/@CADailyEnglish/videos` — High stakes, crisp cut-on-action, lively SFX accents
- `https://www.youtube.com/@DGSlowEnglish/videos` — `Uh-Oh -> Freeze -> Phew` micro-suspense hold
- `https://www.youtube.com/@PaperSlowEnglish/videos` — Playful reverse-psychology timing
- `https://www.youtube.com/@LetsTalkEnglish888/videos` — Hazard proximity contrast
- `https://www.youtube.com/@MiloStoryEnglish888/videos` — Visual cause-and-effect reactions
- `https://www.youtube.com/@GraceDailyEnglish/videos` — Mute-readable first 25 seconds

### Pool B — Family & Sibling Emotional (`robert`, `jack`, `carter`, `andrew`)
- `https://www.youtube.com/@GraceDailyEnglish/videos` — Warm sibling dynamics & soft emotional beats
- `https://www.youtube.com/@FamilyStoryEnglish/videos` — Expressive reaction holds
- `https://www.youtube.com/@SlowEnglishStoriesFamily/videos` — ECU clue holds + smooth transitions
- `https://www.youtube.com/@LearnWithParkerFamily/videos` — Steady A2 listening pace
- `https://www.youtube.com/@AJFamilyEnglish/videos` — School & family comedy pacing
- `https://www.youtube.com/@K4UTalk-and-Learn/videos` — Clear phrase breathing gaps
- `https://www.youtube.com/@AnaDailyEnglishYT/videos` — Sister-brother bonding warmth
- `https://www.youtube.com/@Elisha-v2g/videos` — Natural domestic rhythm

## 4. Bright Warm Family Visual & Audio Mix Standard
- **Color Continuity:** Bright daylight warmth (`eq=brightness=0.03:contrast=1.03:saturation=1.08:gamma=1.02`, warm highlights). ZERO dark vignettes, ZERO film grain, daytime average luma `>= 55`.
- **Dialogue Track:** Normalized `-14.0 LUFS / -1.0 dBTP`, gentle `80Hz` high-pass filter.
- **Background Music (`D:\Slow_English_Editor_Studio\sfx_and_bgm_bank\`):** Sidechain-ducked **`-19 dB`** under spoken dialogue, blooming gently to **`-12 dB`** on playful non-dialogue beats.
- **Gentle Micro-SFX:** Twinkle chimes, soft pops, gentle boings, doorbell dings, warm victory chords mixed at `-18 dB` (never loud or startling).
- **Karaoke Subtitles (`SE_09`):** Toggleable per channel; `#FACC15` sunny gold active word highlight, rounded bold white text, max 2 lines `<= 42 chars/line`, `bottom: 72px` safe zone.
- **YPP Teaching Props (`SE_01..SE_12`):** Strictly capped at `3–4` overlays per 60-scene episode, positioned strictly in face-safe margins.
