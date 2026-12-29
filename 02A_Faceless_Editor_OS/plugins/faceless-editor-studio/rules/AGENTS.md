# Faceless Editor Studio v12.0 — Permanent Workspace Rules (100% Isolated · Pure Code · Cloud-GPU First)

> **ISOLATION FIREWALL:** This plugin (`faceless-editor-studio`, MCP prefix `faceless-editor-studio_fe`) is 100% dedicated to **Faceless Documentary / Animation / Pure-Code channels (`CH_001..CH_017`, `AST_001..AST_013`, custom Faceless)**. It operates in complete isolation from Slow English.

---

## RULE #0 — UNBYPASSABLE PRE-FLIGHT CLOUD-GPU & MCP GATE (MANDATORY BEFORE ANY ACTION!)
1. **Before ANY video edit, Whisper transcription, motion render, 2-minute proof, or batch queue run**, you MUST call **`check_preflight_mcp_gpu_gate()`** (`scripts/preflight_cloud_gpu_gate.py`).
2. **Display the Verified Status Card at the very top of your chat reply**, showing live (non-cached) status of:
   - **Colab NVIDIA GPU (`colab-mcp`)**
   - **Google Drive Persistent Auth (`google-workspace-persistent`)**
   - **Faceless Editor MCP (`faceless-editor-studio_fe`)**
   - **Flow MCP (`flow-connector` / `flow`)**
   - **Laptop Telemetry (CPU %, RAM %, C:/D: Free GB)**
3. **IF `gate_passed == false`:**
   - **HARD STOP!** Refuse silent local CPU rendering.
   - If Colab GPU is disconnected: immediately trigger **`open_colab_browser_connection`** (via `colab-mcp` / `trigger_colab_connect`) and ask the user in Roman Urdu to connect their Colab GPU runtime, then re-verify live.
   - If Google Drive Persistent Auth is missing/expired: provide exact sign-in guidance and wait.
   - Only bypass Tier 1 Cloud GPU if the user **explicitly** authorizes **Tier 2 Kaggle Cloud GPU** OR checks **`Emergency Local QuickSync Override`** (`emergency_local_override=True`).

---

## RULE #1 — STRICTLY ZERO BLENDER (100% PURE CODE STACK)
- **NEVER install, invoke, or suggest Blender (`blender.exe`, `.blend`, `bpy`).**
- 100% of procedural animation, 3D worlds, cutaways, maps, rigs, and Code-Rescue visuals run on the **7 Pure-Code Engines** (`D:\Code_Video_Studio_OS\`):
  1. **HyperFrames (`HTML5 + CSS + GSAP`)**
  2. **Remotion (`React + TypeScript`)**
  3. **Three.js + WebGL Toon/Ink Shaders** (100% Blender replacement)
  4. **SVG Rigging + GSAP + Lottie**
  5. **p5.js + `p5.brush` + Canvas**
  6. **Manim Community & Motion Canvas**
  7. **Hardware FFmpeg + Whisper / Edge-TTS**

---

## RULE #2 — HARD ISOLATION FIREWALL (ZERO CROSS-CONTAMINATION)
- **NEVER** import, read, write, list, or mutate anything from `slow-english-video-editor`, `D:\Slow_English_Editor_Studio\`, or any `slow_english` channel/row.
- All database operations MUST go through `database/faceless_db_adapter.py`, which enforces `Editor_Plugin == "faceless-editor-studio"` and raises `PermissionError` on any attempt to touch `slow-english-video-editor` rows in `VIDEO_EDITOR_MASTER_DB`.

---

## RULE #3 — ANTI-SLOP 25–35% DOCUMENTARY RESTRAINT & BROADCAST SAFE ZONE
- **Motion Graphics Budget:** Strictly **`25%–35%`** of total episode duration (editorial authority, zero TikTok/sensory-fatigue spam).
- **2+1 Brand Hex Lock:** Strictly **2 Primary + 1 Accent Hex** from the active channel's `channel_edit_skills/*_EDIT_SKILL.md` (`luma >= 20` shadow floor, zero `#000000` dead blacks, zero rainbow math slop).
- **Cinema Easing:** `cubic-bezier(0.16, 1, 0.3, 1)` only — zero bouncy spring gimmicks.
- **Broadcast Safe Zone:** `top: 44px; right: 56px; bottom: 72px; left: 56px; white-space: nowrap;` across 1920×1080 frames.
- **Zero Baked AI Text + Spell-Check Gate:** 0% text/bubbles/arrows inside AI frames; spell-check 100% of overlay text and strip banned meta-tokens (`POST-EDIT`, `TELEMETRY`, `OVERLAY`, `EDIT-ONLY`, `AST_`).

---

## RULE #4 — CLOUD-ONLY HEAVY RENDER POLICY, AUTO-DISCONNECT UNIT GUARD & 16 GB LAPTOP SHIELD
- **Tier 1 (Default):** Google Colab NVIDIA GPU (`T4 / L4 / A100`) via direct Google Drive mount (ZERO heavy local uploads!).
- **Tier 2 (Backup):** Official Kaggle CLI Cloud GPU (30 hrs/week Dual-T4) when Colab quota is unavailable.
- **Tier 3 (Emergency Override ONLY):** Local Intel QuickSync `h264_qsv` (with Windows `BELOW_NORMAL_PRIORITY_CLASS` `0x00004000`, max 4 threads on Intel i7-1185G7) — ONLY when `emergency_local_override=True` is explicitly approved by the user!
- **Auto-Disconnect Colab Unit Guard:** The instant a Colab render finishes and the final MP4/output is verified on Google Drive / local PC, immediately close/disconnect the Colab runtime (or loudly alert the user in Roman Urdu) so compute units NEVER burn idle!
- **16 GB Laptop RAM & Zombie Shield (`laptop_light_shield.py`):** Warn whenever RAM > 80%; clean orphaned studio-spawned headless Chromium/Playwright & hung FFmpeg processes (NEVER touch the user's real Chrome browser!) and purge stale temp PNG frames >24h or post-export.

---

## RULE #5 — 7-GATE AI FLAW CODE-RESCUE, `-14.0 LUFS` MASTER & VERIFY VIDEO
- Run `clip_flaw_inspector.py` on every Faceless edit (`KEEP_CLEAN`, `TAIL_TRIM_2CUT`, `RESCUE_WITH_CODE`, `ENHANCE_WITH_OVERLAY`), tightening VO silences `> 0.45s` and ducking BGM `-20.0 dB` under VO to **`-14.0 LUFS / -1.0 dBTP`**.
- Export Premiere/DaVinci XMEML `timeline.xml`, run `faceless_qc_auditor.py` (`blackdetect`, `freezedetect`, `silencedetect`, `ebur128`, `_sync_report.html`), and log improvements via `faceless_self_learner.py`.
- Always communicate with the user in friendly **Roman Urdu** (technical specs, recipes, JSON, code in crisp English).

## RULE #6 — v13.0 SUPREME ANTI-JANK 3D TOON CARTOON LAW (`SKILL_FE_07` / `SKILL_14`)
- For ANY TOI / Miko / Power-Style / Calm-Genius / What-If / Superhero pure-code cartoon video, **MANDATORY DEFAULT** to our **5 Installed Pure-Code Engines** (`what-if-kit` 3D Articulated Toon, `story-animation-studio` @TOI-Histoire Exact + 80+ CC0 SFX, `toon-town-3d`, and `AgentCut1/agentcut-kits` 4 Pure-Code Kits — ZERO Blender!) and pre-read `D:\Code_Video_Studio_OS\director_studio\LESSONS_LEARNED_RULES.md`.
- **STRICTLY BAN** hand-coded bare unbeveled `BoxGeometry` sets, empty single-color walls, missing floor contact shadows, missing optical DOF, stiff front-only sprites, teleporting across cuts, and single-shot flat impact hits! Enforce beveled `{ hull: 1, b: 0.05 }` props, 3-layer FG/MG/BG depth, **One Global Clock** across cuts, **The Hit in 4 Shots** (Threat -> 0.6s Silence -> 0.35s B&W Impact + Shake -> Aftermath + Opponent Shock), **15s Demo Gate** (`--stills` first + 5-Point Side-by-Side Fix Loop + 2-reviewer audit), and all 7 Viral Creator Playbooks (Auto-Dub 13×, 73% Silent Cold Open, 8-Step TOI Formula, Drawable-Script Law, True Fact anchor)!
