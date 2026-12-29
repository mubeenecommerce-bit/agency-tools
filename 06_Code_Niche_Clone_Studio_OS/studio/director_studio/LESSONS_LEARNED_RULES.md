# PURE-CODE CARTOON STUDIO — PERMANENT LESSONS LEARNED & ANTI-JANK MEMORY LOG (v13.0)

> **MANDATORY PRE-READ BEFORE ANY PURE-CODE CARTOON BUILD:** Every mistake caught during real renders, creator breakdowns, or reviews MUST live here so no future agent or run ever repeats it!

---

## [2026-12-28] Post-Mortem #1 — TOI 2-Min Nursery Match (`v1 -> v4`)
- **MISTAKE:** `AdditiveBlending` sunlight patches on cream nursery rug blew out highlights to `#FFFFFF` washed white.
  - **PERMANENT FIX:** Use normal alpha-blended warm golden-butter shafts (`rgba(255, 246, 200, 0.78)`) over a mid-toned warm rug (`#E6D8BE`) so shadow vs sunbeam contrast matches reference exposure (`luma ~124–134`).
- **MISTAKE:** 3D alphabet blocks (`0.22m`) and foreground convertible dashboard (`y=1.42`) were oversized and clipped/obscured characters in Shots 9, 10, 69, 70.
  - **PERMANENT FIX:** Always use true metric proportions (`hero ~1.5–1.7m`, `baby ~0.95–1.05m`, `toy blocks 0.115m`, `dashboard <= 0.92m`). Always run `--stills` inspection BEFORE full render!
- **MISTAKE:** Foreground OTS/close-up sprites placed too close to camera (`<0.9m`) caused chin/head cropping; hand-held props drawn before head rendered behind head.
  - **PERMANENT FIX:** Keep `>= 1.25m` camera-to-foreground clearance; always layer foreground arms/held props AFTER the head pass!

## [2026-12-28] Post-Mortem #2 — Superman Midnight Storm 1-Min (Why It Felt Janky!)
- **MISTAKE #1 (Raw Unbeveled Boxes):** Hand-coded sharp `BoxGeometry` bed/desk/cable car instead of using our installed **`what-if-kit/engine/`** (`core.js` beveled `{ hull: 1, b: 0.05 }` + `people.js` 3D articulated rigs) or **`story-animation-studio`**!
  - **PERMANENT FIX:** **HARD BAN on hand-coding raw primitive boxes!** Always run one of our **5 Installed Pure-Code Production Engines** (`what-if-kit`, `story-animation-studio`, `toon-town-3d`, `AgentCut1/agentcut-kits`).
- **MISTAKE #2 (Stiff Front Sprite + No Floor Shadows + No DOF):** Flat sprite without ground contact shadow or optical DOF blur.
  - **PERMANENT FIX:** Use articulated 3D toon rigs (`people.js`) or `story-animation-studio` multi-yaw rig WITH directional floor shadows + optical DOF (`ap: 0.02–0.05` / `blur: 14`).
- **MISTAKE #3 (Dark Frame 0 `luma = 16.0` + Empty Wall + Bed Clipping + Close Raindrop):**
  - **PERMANENT FIX:** Enforce **3-Layer Depth (FG + MG + Textured BG)**, **Night Luminance Floor (`luma >= 24`)**, `+0.4m` clearance for lifted objects, and clamp weather particles behind camera near-plane (`z < camZ - 1.4`).
- **MISTAKE #4 (Flat Single-Shot Lightning Hit):** No pre-hit silence breath or B&W impact frame.
  - **PERMANENT FIX:** Enforce **The Hit in 4 Shots** (`Threat -> 0.6s Silence -> 0.35s B&W Impact + New Angle + Shake -> Aftermath + Opponent Shocked Face`)!

## [2026-12-28] Post-Mortem #3 — Stickman Pat (99.8M Views) + All 7 Viral Creator Playbooks + `AgentCut MISTAKES.md`
- **ONE GLOBAL CLOCK ACROSS CUTS (Miko Teleport Fix):** Continuous multi-shot runs, punches, or speeding vehicles MUST read from ONE shared global timeline clock `t` so subjects NEVER jump backwards across cuts!
- **73% SILENT ACTION COLD OPEN:** Open straight into peak visual action (`2–4s` short / `10–20s` long-form) BEFORE the first spoken word, freeze/cut right before the answer!
- **SIMPLE HERO vs. DETAILED WORLD/ENEMIES:** Keep hero ultra-readable (round head, simple outfit, 1 signature mark) while enemies & architecture are bigger and richly detailed (shutters, flower boxes, chimneys, street lamps — NEVER bare boxes!).
- **WHOEVER CAUSES AN ACTION MUST BE VISIBLE IN THE SHOT** + **BOTH HANDS TRAVEL TOGETHER** on held brooms/ropes/bars!
- **HANDS & FACE FIXES (`AgentCut channel-cartoon-copy/MISTAKES.md`):**
  - Head `~1.4×` default size sitting directly on hoodie collar (zero floating gap!); flat bright white face (no muddy grey shading); single heavy straight upper eyelid line touching pupil (`flat`/`smirk` resting face, NOT drugged!).
  - Wrist starts inside cuff; rotate arm around **grip point**, not just shoulder; layer far-fingers -> rope -> near-fingers; if a hand still looks bad after 3 fixes, tuck it in pockets/behind prop!
  - One render at a time on 16 GB laptop (multiple simultaneous Chromium renders crash RAM!).
- **DRAWABLE-SCRIPT + 1 REAL TRUE FACT + HUMANIZE:** If you can't draw a sentence, cut it! Ground impossible feats with 1 verified real-world number immediately after. Never synthesize ugly beeps — use our **80+ real CC0 `.ogg` SFX** in `story-animation-studio/sfx/`!
- **5-POINT SIDE-BY-SIDE FIX LOOP (NEVER SAY "MAKE IT BETTER!"):** Check (1) Camera moving vs frozen, (2) Hero scale vs world, (3) Real shadows vs flat light, (4) Face matches emotion & uncropped, (5) Detailed place vs empty room — fix ONE biggest bug per pass!
- **YOUTUBE AUTO-DUBBING (13× VIEWS) & Z-FIGHTING:** Design language-neutral visual stories for 12-language auto-dubbing (`460K -> 6.1M` avg); offset coplanar decals/doors/posters `>= 0.015m` (`polygonOffset: true`)!
- **WINDOWS COMPATIBILITY PATCH (`story-animation-studio/scripts/common.py`):** Always normalize URL slashes before `os.path.join` on Windows and prefer ANGLE-GPU (`--use-angle=d3d11`) over CPU SwiftShader for 5–10× faster rendering!

## [2026-12-28] Post-Mortem #4 — Blocky 3D Helmets (`DOOM vs IRON`) vs. True `@TOI-Histoire` Hybrid Breakthrough (`TOI x Captain America vs Hulk`)
- **MISTAKE:** Gluing square `box()` helmets/masks onto 3D heads destroyed facial expressions & charm (looked like cheap Roblox/Minecraft blocks, nobody on YouTube would watch it!).
- **PERMANENT BREAKTHROUGH LAW (CHARACTER DATABASE FIRST!):**
  1. **ALWAYS build & visually inspect `01_CHARACTER_DATABASE_SHEET.jpg` FIRST** before writing any long episode!
  2. **For TOI / Superhero / Cartoon Stories:** Use **`story-animation-studio` smooth cel-shaded vector rigs (`#2c125c` plum-indigo outlines, ZERO blocky 3D cubes, 100% open expressive TOI eyes & mouth!)** composited cleanly inside **high-craft painted 2D French/TOI background plates** (empty sets, zero characters/text) + real CC0 `story-animation-studio/sfx/` + flying cel-shaded glass/rubble FX + `-14.0 LUFS` master!
  3. **Edge-to-Edge Plate Bleed:** Size painted Three.js backdrop planes slightly oversized (`w >= 30, h >= 16.9, y ~ 1.35`) so camera shake NEVER reveals a 4px black edge strip; keep flying glass/debris shards clear of central character faces!


---

## [2026-12-28] Post-Mortem #4 — v14.0 Master Harvest (`what-if-studio` + `roundhead-soft3d` + `Inkorama v2.0` + `cel-story Iris Xe` + `Tech Fire 76k Frames`)
- **INTEL IRIS XE NATIVE GPU SPEED (`cel-story` + `Inkorama`):** Always pass ANGLE D3D11 (`--use-angle=d3d11` / `INKORAMA_GL=d3d11`) on Windows 11 Intel Iris Xe for `~25 ms/frame` hardware WebGL rendering (55s clip in ~70s); offload 500–620 shot full episodes & 15-language `VoiceStudio` dubbing to Colab NVIDIA GPU (`colab-mcp` / `google-colab-cli v0.8.1`).
- **SKYDOME & REAL 3D WINDOWS:** Keep `skyDome` radius `48` inside camera `far: 60` (prevents black corners!); bus/train/car/shop windows MUST be real transparent openings showing sliding 3D exteriors/interiors — NEVER flat painted stickers!
- **COUNTERS, DOORS & SILHOUETTE TRAPS:** Shop counters `0.72–0.80m` high (chest-up visibility); doors open **inward** (outward hides actors); actors in side doorways stand slightly **in front of frame** (never sliced by frame, never faded in like ghosts); check start AND end of camera moves so plants/lamps behind heads never look like accidental horns/hats!
- **SEATED & ARM-LOWERING ANATOMY:** Seated actors require hip on seat + **bent knee** (straight leg reads as standing); raised arms bow **elbows outside head**; lowering hands from head/ears moves **OUT first, then down** so hands never cross over the face mid-shot; sparkles/sweat drops sit **BESIDE head**, never on cheek!
- **REAL RECORDED SITUATIONAL MUSIC (ZERO CODE-SYNTH BEEPS):** Never synthesize raw oscillator music in code; crossfade real CC0/Mixkit tracks per scene situation (`-15 to -19 dB` under voice, full silence drop before the big rule/impact, `-14.0 LUFS`).
- **1 FPS MID-SHOT AUDIT + PIECEWISE SPLICE:** Start/end shot sheets miss mid-shot hand/face collisions — always inspect a **`1 fps` contact sheet** of the rendered MP4 and splice ONLY fixed shot frame ranges via `--budget` / `--at` + FFmpeg trim/concat!
