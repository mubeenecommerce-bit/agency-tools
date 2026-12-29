"""Populates all 9 Split-File Director Mode Agent Specs & 10 Viral Pure-Code Style Packs."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(r"D:\Code_Video_Studio_OS")
AGENTS_DIR = ROOT / "director_studio" / "agents"
STYLES_DIR = ROOT / "style_packs"

AGENTS = [
    ("01_director_showrunner.md", "@director-showrunner", "director/SHOT_SCRIPT_MASTER.json",
     "Controls overall pacing (35-48 shots per 2-min proof, 2.2s-3.5s avg), emotional arc, continuity, and holds VETO power to bounce flat or weak shots back into refinement."),
    ("02_char_sheet_rigger.md", "@char-sheet-rigger", "assets/characters/",
     "Builds modular SVG Character Sheets (Front, 3/4, Side views), 18-30 facial expressions, 8 Whisper phoneme mouths (A/E/I/O/U/M/F/TH), articulated limb pivots, blinks, and breathing cycles."),
    ("03_world_mapper_art.md", "@world-mapper-art", "assets/worlds/",
     "Builds top-down WORLD_MAP.svg + world_coords.json with locked X/Y/Z bounds, FG/MG/BG parallax depth layers, props, and pure-code Three.js WebGL 3D sets (STRICTLY ZERO BLENDER)."),
    ("04_storyboard_svg_architect.md", "@storyboard-svg-architect", "storyboard/",
     "Generates 35-48 visual SVG Storyboard panels + interactive STORYBOARD_MASTER.html showing character blocking, camera start/end arrows, lighting angle, and spoken timestamps before heavy rendering."),
    ("05_camera_motion_director.md", "@camera-motion-director", "camera/camera_rig.js",
     "Drives 23-frame eased slow-in/out glides, focal push-ins, whip-pans, shot-reverse-shot cuts, Dutch tilts, parallax speed multipliers, and subtle handheld breathing (zero robotic linear snaps)."),
    ("06_lighting_shader_director.md", "@lighting-shader-director", "lighting/lookdev_rig.js",
     "Applies key/rim light direction, colored purple/indigo shadows (min_shadow_luma >= 22, zero crushed pure black), thick variable ink outlines, volumetric sun/lamp shafts, and depth-of-field blur."),
    ("07_heavy_frame_animator.md", "@heavy-frame-animator", "animation/frame_engine.js",
     "Runs high-density 30/60fps motion (3,600-7,200 active frames per 2 min): anticipation, overshoot, squash-and-stretch, cloth/hair drag, rain/dust/embers, and speed-lines (zero dead holds > 1.0s)."),
    ("08_sound_sfx_foley_director.md", "@sound-sfx-foley-director", "audio/sfx_timeline.json",
     "Maps frame-accurate SFX & foley from assets_bank/sfx_pack/ (footsteps, whip whooshes, comic pops, expression hits, risers, room ambience) locked to every cut and beat."),
    ("09_music_mix_master_director.md", "@music-mix-master-director", "audio/music_mix_master.py",
     "Arranges dynamic emotional CC0 score (curiosity -> build -> 0.4s silence drop before twist -> impact), -20 dB smooth VO auto-ducking, and EBU R128 -14.0 LUFS / -1.0 dBTP master."),
]

STYLE_PACKS = [
    ("01_TOI_Miko_WhatIf_Cartoon", "TOI / Miko 'What If' Cartoon", "SVG Rig + Three.js Toon (ZERO Blender)", "@TOI-Histoire (3.3M-11M views)",
     {"bg": "#1B152C", "p1": "#2563EB", "p2": "#9D174D", "accent": "#F59E0B", "ink": "#261844", "shadow": "#3B2460"},
     ["T011", "T012", "T013", "T014", "T015", "T016", "T021", "T022", "T081", "T100"]),
    ("02_2D_In_3D_Ink_World", "2D Characters in 3D Ink World", "Three.js WebGL + Remotion", "Mr omi / 29M-View Mystery & History",
     {"bg": "#171429", "p1": "#3B82F6", "p2": "#4C1D95", "accent": "#F59E0B", "ink": "#18122B", "shadow": "#3B0764"},
     ["T021", "T022", "T023", "T027", "T028", "T011", "T082", "T097", "T098", "T100"]),
    ("03_Roblox_LowPoly_Story", "'In This Town' Roblox / Low-Poly Story", "Three.js WebGL Low-Poly", "Viral Low-Poly & Town Stories (5M+)",
     {"bg": "#111827", "p1": "#0EA5E9", "p2": "#334155", "accent": "#FACC15", "ink": "#0F172A", "shadow": "#312E81"},
     ["T024", "T023", "T025", "T027", "T028", "T076", "T083", "T091", "T095", "T100"]),
    ("04_Stickman_SVG_Ink", "Stickman / Ink-Line Narrative", "SVG Line-Art + GSAP + HyperFrames", "Stickman Psychology & Money (2M+)",
     {"bg": "#F4EFE6", "p1": "#1F2937", "p2": "#475569", "accent": "#DC2626", "ink": "#18181B", "shadow": "#64748B"},
     ["T016", "T015", "T076", "T077", "T066", "T071", "T084", "T089", "T096", "T100"]),
    ("05_HandPainted_Parallax_p5", "Hand-Painted / Kurzgesagt 2D Parallax", "p5.js + p5.brush + HyperFrames", "Zero-Slop Editorial Explainers",
     {"bg": "#121A2B", "p1": "#0EA5E9", "p2": "#1E3A8A", "accent": "#F97316", "ink": "#0B1120", "shadow": "#1E293B"},
     ["T001", "T002", "T046", "T049", "T071", "T085", "T089", "T097", "T099", "T100"]),
    ("06_Vox_Tactical_Map_Doc", "Vox / Johnny Harris Tactical Map & Doc", "Remotion Maps + HyperFrames", "Geopolitics, Naval & War Docs",
     {"bg": "#0C1520", "p1": "#38BDF8", "p2": "#1E293B", "accent": "#F59E0B", "ink": "#090F17", "shadow": "#1E293B"},
     ["T051", "T052", "T053", "T054", "T055", "T058", "T004", "T005", "T074", "T100"]),
    ("07_ZackD_3D_Mechanical_Anatomy", "3D Mechanical & Anatomy X-Ray Cutaway", "Three.js + SVG X-Ray Cutaways", "Auto X-Ray (CH_010) & Science (CH_014)",
     {"bg": "#07131D", "p1": "#38BDF8", "p2": "#0F2940", "accent": "#EF4444", "ink": "#040B11", "shadow": "#0F172A"},
     ["T031", "T032", "T033", "T034", "T040", "T041", "T042", "T043", "T061", "T100"]),
    ("08_Manim_Tech_Finance", "3Blue1Brown / Fireship Dark Tech & Finance", "Manim Community + Motion Canvas + Remotion", "AI Tech, Math & Macro Finance",
     {"bg": "#090D16", "p1": "#38BDF8", "p2": "#1E293B", "accent": "#22C55E", "ink": "#05070C", "shadow": "#1E293B"},
     ["T050", "T061", "T062", "T063", "T066", "T068", "T069", "T070", "T093", "T100"]),
    ("09_PS2_Retro_VHS_Cinema", "PS2 / Retro VHS / Sims Stylized Cinema", "Three.js Low-Poly + WebGL CRT/VHS", "Nostalgic Gen-Z Lore (CH_002)",
     {"bg": "#120E1D", "p1": "#818CF8", "p2": "#312E81", "accent": "#FB7185", "ink": "#090612", "shadow": "#2E1065"},
     ["T030", "T026", "T009", "T086", "T087", "T090", "T095", "T097", "T099", "T100"]),
    ("10_Clone_Any_Reference_Auto", "Clone-Any-Reference Auto-Director", "30fps Forensics + 9-Agent Director Mode", "Any Future Breakout YouTube Video",
     {"bg": "#0B1120", "p1": "#38BDF8", "p2": "#1E293B", "accent": "#F59E0B", "ink": "#090D16", "shadow": "#1E1B4B"},
     ["T001", "T011", "T021", "T031", "T051", "T061", "T071", "T081", "T091", "T100"]),
]


def main() -> int:
    AGENTS_DIR.mkdir(parents=True, exist_ok=True)
    for fname, handle, owned, resp in AGENTS:
        (AGENTS_DIR / fname).write_text(
            f"# {handle}\n\n"
            f"- **Split-File Ownership:** `{owned}` (NEVER overwrite another department's files!)\n"
            f"- **Engine Rule:** 100% Pure Code — STRICTLY ZERO BLENDER.\n"
            f"- **Precision Responsibility:** {resp}\n"
            f"- **QA Gate:** Must pass 3-Pass `heavy_frame_refiner.py` audit (>= 95/100 Director Score).\n",
            encoding="utf-8",
        )

    summary = []
    for folder, title, engine, bench, pal, templates in STYLE_PACKS:
        p = STYLES_DIR / folder
        p.mkdir(parents=True, exist_ok=True)
        spec = {
            "id": folder,
            "title": title,
            "engine": engine,
            "benchmark": bench,
            "zero_blender": True,
            "palette_2plus1": pal,
            "recommended_templates": templates,
            "requires_2min_pro_proof": True,
            "director_mode_supported": True,
        }
        (p / "STYLE_PACK.json").write_text(json.dumps(spec, indent=2), encoding="utf-8")
        (p / "README.md").write_text(
            f"# {title}\n\n- **Engine:** {engine} (STRICTLY ZERO BLENDER)\n- **Benchmark:** {bench}\n"
            f"- **Templates:** `{', '.join(templates)}`\n- **Gate:** Mandatory 2-Minute Pro Proof before full 15–20 min episode production.\n",
            encoding="utf-8",
        )
        summary.append(spec)

    (STYLES_DIR / "ALL_10_STYLES_INDEX.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps({"agents_written": len(AGENTS), "style_packs_written": len(summary)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
