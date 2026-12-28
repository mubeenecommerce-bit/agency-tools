"""Pure Faceless-Only Channel & Style Registry for Faceless Editor Studio v12.0.

ISOLATION FIREWALL:
- Lists ONLY Faceless channels (`CH_001..CH_017` + `AST_001..AST_013` + custom Faceless).
- Strictly rejects any non-faceless workflow or cross-track mutation.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
STUDIO_ROOT = Path(r"D:\Faceless_Editor_Studio")
WORKSPACE_DIR = PLUGIN_ROOT / "workspace"
CUSTOM_CHANNELS_FILE = WORKSPACE_DIR / "custom_channels.json"
EDITOR_CONFIG_FILE = WORKSPACE_DIR / "editor_config.json"

COMPETITOR_POOLS: list[dict[str, Any]] = [
    {"name": "Born in Lore", "url": "https://www.youtube.com/@Borninlore/videos", "style": "AST_004+005 4-engine Netflix 2D fast cuts (2.2s/2.8s)", "recommended_for": ["born_in_lore", "three_brothers_anime", "salman_farsi_anime"]},
    {"name": "The Opening", "url": "https://www.youtube.com/@theopeningproject/videos", "style": "AST_006 35mm atmospheric cinema (3.4s/4.2s ASL)", "recommended_for": ["the_opening"]},
    {"name": "Forgotten Fleet", "url": "https://www.youtube.com/@ForgottenFleet1/videos", "style": "AST_007 5-engine naval archival doc (3.0s/4.2s ASL)", "recommended_for": ["forgotten_fleet"]},
    {"name": "Beyond the Blue", "url": "https://www.youtube.com/@OfficialBeyondTheBlue/videos", "style": "AST_008 5-engine deep-sea doc (3.8s/5.5s ASL)", "recommended_for": ["beyond_the_blue"]},
    {"name": "Fatally Curious", "url": "https://www.youtube.com/@FatallyCurious/videos", "style": "AST_009 5-engine hazard doc + risers (2.8s/3.6s ASL)", "recommended_for": ["fatally_curious"]},
    {"name": "Grim History 2D", "url": "https://www.youtube.com/@BernardAnimationOfficial/videos", "style": "AST_010 Sticky 2D hand-inked history (2.4s/3.0s ASL)", "recommended_for": ["grim_history_2d"]},
    {"name": "Lost Motors Archive", "url": "https://www.youtube.com/@BritainsLostCars1/videos", "style": "AST_011 Trans-Atlantic forensic auto + X-Ray (3.0s/3.8s ASL)", "recommended_for": ["lost_motors_archive"]},
    {"name": "Imaginary Survival POV", "url": "https://www.youtube.com/@YourImaginaryLifeYT/videos", "style": "AST_012 Flat-vector 2D snow/cabin survival (2.8s/3.8s ASL)", "recommended_for": ["imaginary_survival_pov"]},
    {"name": "Iron Chronicle Military Doc", "url": "https://www.youtube.com/@Yarnhub/videos", "style": "AST_003 5-engine Dark-3D aviation doc (2.2s/2.9s ASL)", "recommended_for": ["iron_chronicle_3d", "unreal_dark3d_aviation"]},
    {"name": "POV Science Explores", "url": "https://www.youtube.com/@RaphExplores/videos", "style": "AST_013 Simple 2D cartoon science (2.2s/2.8s ASL)", "recommended_for": ["pov_science_explores"]},
    {"name": "Depth Theory", "url": "https://www.youtube.com/@depththeoryofficial/videos", "style": "Immersion survival cuts + danger holds (2.6s/3.2s)", "recommended_for": ["depth_theory"]},
    {"name": "Deep Dive 2D", "url": "https://www.youtube.com/@DeepDive2D/videos", "style": "Word-synced 3s vector docu cuts", "recommended_for": ["deep_dive_2d"]},
]


def _fl(
    channel_id: str,
    key: str,
    name: str,
    folder: str,
    handle: str,
    ast_styles: list[str],
    palette_hex: list[str],
    hook_sec: float,
    clip_sec: float,
    tail_trim_sec: float,
    xfade: str,
    xfade_dur: float,
    bgm_mood: str,
    motion: str,
    color_grade: str,
    keywords: list[str],
    summary: str,
    status: str = "ACTIVE_V12_FACELESS",
) -> dict[str, Any]:
    return {
        "channel_id": channel_id,
        "key": key,
        "name": name,
        "folder": folder,
        "editor_plugin": "faceless-editor-studio",
        "track": "Faceless",
        "workflow_type": "faceless",
        "handle": handle,
        "ast_styles": ast_styles,
        "palette_hex": palette_hex[:3] if len(palette_hex) >= 3 else ["#0F172A", "#334155", "#D97706"],
        "requires_external_audio": True,
        "silence_trim_sec": 0.45,
        "code_rescue_enabled": True,
        "zero_blender": True,
        "mg_target_pct": "25%-35%",
        "hook_asl_sec": hook_sec,
        "target_clip_seconds": clip_sec,
        "tail_trim_sec": tail_trim_sec,
        "xfade": xfade,
        "xfade_dur": xfade_dur,
        "motion_style": motion,
        "color_grade": color_grade,
        "bgm_mood": bgm_mood,
        "bgm_duck_db": -20.0,
        "master_lufs": -14.0,
        "bible_file": "channel_systems/faceless_presets.md",
        "edit_skill_file": f"channel_edit_skills/{channel_id}_{key}_EDIT_SKILL.md",
        "status": status,
        "keywords": keywords,
        "summary": summary,
    }


FACELESS_PRESETS: dict[str, dict[str, Any]] = {
    "the_opening": _fl("CH_001", "the_opening", "CH_001 · The Opening (@theopeningproject · AST_006)", "The_Opening", "@theopeningproject", ["AST_006"], ["#1E293B", "#C89B6E", "#475569"], 3.4, 4.2, 1.0, "fade", 0.45, "minimal_solo_piano_ambient", "slow_push", "the_opening_filmic_v51", ["the opening", "opening", "ast_006", "ch_001"], "Reality-First 35mm cinema (3.4s/4.2s ASL, NO char sheets, LOCK SHEET + 60+ B-Roll)."),
    "born_in_lore": _fl("CH_002", "born_in_lore", "CH_002 · Born in Lore (@Borninlore · AST_004+005)", "Born_In_Lore", "@Borninlore", ["AST_004", "AST_005"], ["#7C2D12", "#D9A05B", "#1F2937"], 2.2, 2.8, 1.2, "slideleft", 0.15, "quirky_plucked_chamber_groove", "punch_zoom", "born_in_lore_netflix_v80", ["born in lore", "borninlore", "ast_004", "ast_005", "ch_002"], "4-engine Netflix 2D fast cuts (2.2s/2.8s ASL, 6 BIL_* + v12 templates)."),
    "forgotten_fleet": _fl("CH_003", "forgotten_fleet", "CH_003 · Forgotten Fleet (@ForgottenFleet1 · AST_007)", "Forgotten_Fleet", "@ForgottenFleet1", ["AST_007"], ["#0F172A", "#334155", "#B45309"], 3.0, 4.2, 1.0, "dissolve", 0.25, "deep_naval_brass_drone", "slow_push", "forgotten_fleet_filmic_v51", ["forgotten fleet", "naval", "ast_007", "ch_003"], "5-engine naval archival doc (3.0s/4.2s ASL, radar/map overlays)."),
    "beyond_the_blue": _fl("CH_004", "beyond_the_blue", "CH_004 · Beyond the Blue (@OfficialBeyondTheBlue · AST_008)", "Beyond_The_Blue", "@OfficialBeyondTheBlue", ["AST_008"], ["#07131D", "#1E3A5F", "#0E7490"], 3.8, 5.5, 1.0, "dissolve", 0.25, "sub_bass_ocean_pulse", "dynamic_kenburns", "beyond_the_blue_filmic_v51", ["beyond the blue", "abyss", "ocean", "ast_008", "ch_004"], "5-engine ocean doc (3.8s/5.5s ASL, shadow lift luma>=22, DEPTH_BADGE_SAFE)."),
    "fatally_curious": _fl("CH_005", "fatally_curious", "CH_005 · Fatally Curious (@FatallyCurious · AST_009)", "Fatally_Curious", "@FatallyCurious", ["AST_009"], ["#18181B", "#3F3F46", "#EA580C"], 2.8, 3.6, 1.0, "fadefast", 0.20, "tense_percussive_pulse", "dynamic_kenburns", "fatally_curious_filmic_v51", ["fatally curious", "hazard", "ast_009", "ch_005"], "5-engine extreme geography & hazards (2.8s/3.6s ASL, pressure/stress code rescue)."),
    "depth_theory": _fl("CH_006", "depth_theory", "CH_006 · Depth Theory (@depththeoryofficial)", "Depth_Theory", "@depththeoryofficial", ["AST_008"], ["#0F172A", "#1E293B", "#0EA5E9"], 2.6, 3.2, 1.0, "fadefast", 0.20, "minimal_low_rumble_synth", "tension_push", "moody_slate", ["depth theory", "ch_006"], "2nd-person immersion survival tension (2.6s/3.2s ASL).", status="STANDBY_V12"),
    "hypothetical_room": _fl("CH_007", "hypothetical_room", "CH_007 · Hypothetical & Questionverse", "Hypothetical_Room", "@hypothetical_room", ["AST_013"], ["#111827", "#374151", "#F59E0B"], 2.6, 3.4, 1.0, "dissolve", 0.20, "curious_marimba_electronic", "punch_zoom", "chalk_lab_v12", ["hypothetical", "questionverse", "ch_007"], "What-if science simulation with chalk-lab schematics (2.6s/3.4s ASL).", status="STANDBY_V12"),
    "stickman_3d_world": _fl("CH_008", "stickman_3d_world", "CH_008 · Stickman 3D World (Three.js Toon)", "Stickman_3D_World", "@stickman_3d_world", ["AST_010"], ["#1E1B4B", "#E2E8F0", "#F97316"], 2.5, 3.2, 1.2, "slideleft", 0.16, "playful_acoustic_percussion", "punch_zoom", "paper_diorama_v12", ["stickman", "ch_008"], "Three.js WebGL Toon stickman storytelling — ZERO Blender (2.5s/3.2s ASL).", status="STANDBY_V12"),
    "grim_history_2d": _fl("CH_009", "grim_history_2d", "CH_009 · Grim History 2D (@BernardAnimationOfficial · AST_010)", "Grim_History_2D", "@grim_history_2d", ["AST_010"], ["#292524", "#E7E5E4", "#A16207"], 2.4, 3.0, 1.2, "slideleft", 0.16, "dry_pizzicato_harpsichord", "punch_zoom", "grim_history_2d_filmic_v51", ["grim history 2d", "bernard", "ast_010", "ch_009"], "Sticky 2D hand-inked history (2.4s/3.0s ASL, 1.28x 2-cut)."),
    "lost_motors_archive": _fl("CH_010", "lost_motors_archive", "CH_010 · Lost Motors Archive (@BritainsLostCars1 · AST_011)", "Lost_Motors_Archive", "@lost_motors_archive", ["AST_011"], ["#07131D", "#334155", "#D97706"], 3.0, 3.8, 1.3, "dissolve", 0.22, "nostalgic_uk_strings_guitar", "dynamic_kenburns", "lost_motors_v70_transatlantic_forensic", ["lost motors archive", "lma_", "ast_011", "ch_010"], "Trans-Atlantic forensic auto + Engine SVG Code-Rescue (3.0s/3.8s ASL, 12 LMA_*)."),
    "imaginary_survival_pov": _fl("CH_011", "imaginary_survival_pov", "CH_011 · Imaginary Survival POV (@YourImaginaryLifeYT · AST_012)", "Imaginary_Survival_POV", "@imaginary_survival_pov", ["AST_012"], ["#1E242B", "#475569", "#D97706"], 2.8, 3.8, 1.2, "dissolve", 0.22, "sparse_acoustic_wind_cello", "dynamic_kenburns", "imaginary_survival_pov_filmic_v51", ["imaginary survival pov", "ast_012", "ch_011"], "Flat-vector 2D snow/amber survival (2.8s/3.8s ASL, resource HUD & route maps)."),
    "iron_chronicle_3d": _fl("CH_012", "iron_chronicle_3d", "CH_012 · Iron Chronicle Military Doc (@Yarnhub · AST_003)", "Iron_Chronicle_3D", "@iron_chronicle_3d", ["AST_003"], ["#36402F", "#5E7A99", "#60A5FA"], 2.2, 2.9, 1.2, "fadefast", 0.16, "modern_tactical_string_tension", "punch_zoom", "iron_chronicle_v70_ast003", ["iron chronicle", "yarnhub", "ast_003", "ic_", "ch_012"], "5-engine Dark-3D aviation doc (2.2s/2.9s ASL, 6 IC_* + Three.js wireframe/radar rescue)."),
    "eureka_macro_doc": _fl("CH_013", "eureka_macro_doc", "CH_013 · Eureka Macro Doc", "Eureka_Macro_Doc", "@eureka_macro_doc", ["AST_006"], ["#0B132B", "#1C2541", "#10B981"], 3.0, 3.8, 1.0, "dissolve", 0.22, "modern_editorial_pulse_piano", "slow_push", "bloomberg_editorial_v12", ["eureka", "macro", "ch_013"], "Macro economics documentary with Manim/SVG data graphs (3.0s/3.8s ASL).", status="STANDBY_V12"),
    "pov_science_explores": _fl("CH_014", "pov_science_explores", "CH_014 · POV Science Explores (@RaphExplores · AST_013)", "POV_Science_Explores", "@pov_science_explores", ["AST_013"], ["#071726", "#E8E2D5", "#22D3EE"], 2.2, 2.8, 1.2, "slideleft", 0.15, "crisp_scientific_synth_beat", "punch_zoom", "pov_science_explores_filmic_v51", ["pov science explores", "raphexplores", "ast_013", "ch_014"], "Simple 2D cartoon science (2.2s/2.8s ASL, CODE_BIO_ANATOMY_PULSE & cyan X-ray)."),
    "mythos_painted_tales": _fl("CH_015", "mythos_painted_tales", "CH_015 · Mythos Painted Tales", "Mythos_Painted_Tales", "@mythos_painted_tales", ["AST_001"], ["#1C1917", "#78350F", "#D97706"], 2.4, 2.8, 1.0, "dissolve", 0.24, "lyre_ambient_world_strings", "slow_push", "painted_tapestry_v12", ["mythos", "painted tales", "ch_015"], "Hand-painted mythological folklore with p5.js parallax (2.4s/2.8s ASL).", status="STANDBY_V12"),
    "rustborn_asmr_garage": _fl("CH_016", "rustborn_asmr_garage", "CH_016 · Rustborn ASMR Garage", "Rustborn_ASMR_Garage", "@rustborn_asmr_garage", ["AST_011"], ["#18181B", "#3F3F46", "#EAB308"], 2.8, 3.5, 1.0, "dissolve", 0.20, "zero_music_natural_foley_only", "slow_push", "garage_oil_v12", ["rustborn", "asmr", "ch_016"], "Pure restoration foley ASMR with torque-spec HUD callouts (2.8s/3.5s ASL).", status="STANDBY_V12"),
    "deep_dive_2d": _fl("CH_017", "deep_dive_2d", "CH_017 · Deep Dive 2D Director (@DeepDive2D)", "Deep_Dive_2D", "@DeepDive2D", ["AST_012"], ["#1E293B", "#334155", "#38BDF8"], 2.4, 3.0, 1.0, "wipeleft", 0.18, "rhythmic_docu_bed", "punch_zoom", "vibrant_clean", ["deep dive", "ch_017"], "Word-synced 3s vector documentary explainer (2.4s/3.0s ASL)."),
    "three_brothers_anime": _fl("AST_001", "three_brothers_anime", "AST_001 · Three Brothers Historical Anime (Cel 2D)", "Three_Brothers_Anime", "@three_brothers_anime", ["AST_001"], ["#1C2D45", "#C98532", "#7D725E"], 2.4, 3.1, 1.1, "dissolve", 0.20, "historical_oud_strings_cinematic", "dynamic_kenburns", "cel_anime_sepia_v10", ["three brothers", "ast_001"], "Hand-drawn 2D historical cel anime (2.4s/3.1s ASL)."),
    "salman_farsi_anime": _fl("AST_002", "salman_farsi_anime", "AST_002 · Salman Farsi Historical Anime (Theatrical 2D)", "Salman_Farsi_Anime", "@salman_farsi_anime", ["AST_002"], ["#1E324A", "#4D6778", "#D4882E"], 2.5, 3.2, 1.1, "dissolve", 0.22, "poetic_eastern_orchestral_drone", "slow_push", "theatrical_gold_anime_v10", ["salman farsi", "ast_002"], "Feature-film 2D historical anime (2.5s/3.2s ASL)."),
    "unreal_dark3d_aviation": _fl("AST_003", "unreal_dark3d_aviation", "AST_003 · Unreal Dark-3D Aviation Doc (Kodachrome 35mm)", "Unreal_Dark3D_Aviation", "@Yarnhub", ["AST_003"], ["#36402F", "#5E7A99", "#B56A2C"], 2.2, 2.9, 1.2, "fadefast", 0.16, "modern_tactical_string_tension", "punch_zoom", "iron_chronicle_v70_ast003", ["unreal dark3d", "ast_003"], "Kodachrome 35mm Dark-3D aviation doc (2.2s/2.9s ASL)."),
}


def load_editor_config() -> dict[str, Any]:
    cfg: dict[str, Any] = {
        "local_output_dir": r"D:\Faceless_Editor_Studio\jobs",
        "faceless_music_dir": r"D:\Video_Editor_Assets\Music_Faceless",
        "sfx_dir": r"D:\Video_Editor_Assets\SFX",
        "prerendered_cache_dir": r"D:\Faceless_Editor_Studio\motion_cache_prerendered",
        "pure_code_root": r"D:\Code_Video_Studio_OS",
        "custom_competitors": {},
        "reference_videos": {},
    }
    if EDITOR_CONFIG_FILE.is_file():
        try:
            loaded = json.loads(EDITOR_CONFIG_FILE.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                cfg.update(loaded)
        except Exception:
            pass
    return cfg


def save_editor_config(updates: dict[str, Any]) -> dict[str, Any]:
    cfg = load_editor_config()
    cfg.update({k: v for k, v in updates.items() if v is not None})
    EDITOR_CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
    EDITOR_CONFIG_FILE.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")
    return cfg


def load_all_faceless_channels() -> dict[str, dict[str, Any]]:
    channels = {k: dict(v) for k, v in FACELESS_PRESETS.items()}
    if CUSTOM_CHANNELS_FILE.is_file():
        try:
            custom = json.loads(CUSTOM_CHANNELS_FILE.read_text(encoding="utf-8"))
            if isinstance(custom, dict):
                for k, v in custom.items():
                    if isinstance(v, dict) and str(v.get("workflow_type", "faceless")).lower() == "faceless":
                        v["editor_plugin"] = "faceless-editor-studio"
                        v["track"] = "Faceless"
                        v["workflow_type"] = "faceless"
                        channels[k] = v
        except Exception:
            pass
    for k, ch in channels.items():
        skill_rel = ch.get("edit_skill_file", "")
        ch["edit_skill_exists"] = bool(skill_rel and (PLUGIN_ROOT / skill_rel).is_file())
    return channels


def resolve_faceless_channel(identifier: str) -> dict[str, Any] | None:
    ident = str(identifier or "").strip()
    if not ident:
        return None
    all_ch = load_all_faceless_channels()
    if ident in all_ch:
        return all_ch[ident]
    low = ident.lower()
    for k, ch in all_ch.items():
        if k.lower() == low or str(ch.get("channel_id", "")).lower() == low:
            return ch
    return None


def register_custom_faceless_channel(
    slug: str,
    name: str,
    handle: str = "",
    palette_hex: list[str] | None = None,
    ast_styles: list[str] | None = None,
    hook_asl_sec: float = 2.6,
    body_asl_sec: float = 3.4,
    tail_trim_sec: float = 1.1,
    bgm_mood: str = "documentary_pulse",
    notes: str = "",
) -> dict[str, Any]:
    clean_slug = re.sub(r"[^a-z0-9_]+", "_", slug.strip().lower()).strip("_")
    if not clean_slug:
        raise ValueError("Channel slug is required")
    if any(bad in clean_slug for bad in ("slow_english", "tony_baby", "miller_baby", "anna_chen")):
        raise PermissionError(
            f"ISOLATION_FIREWALL: Refusing to register Slow English channel '{clean_slug}' inside faceless-editor-studio!"
        )
    cid = f"CUST_FL_{clean_slug.upper()[:10]}"
    entry = _fl(
        channel_id=cid,
        key=clean_slug,
        name=name.strip() or clean_slug,
        folder=re.sub(r"[^A-Za-z0-9_]+", "_", name.strip() or clean_slug),
        handle=handle.strip(),
        ast_styles=ast_styles or ["AST_006"],
        palette_hex=palette_hex or ["#0F172A", "#334155", "#22D3EE"],
        hook_sec=float(hook_asl_sec),
        clip_sec=float(body_asl_sec),
        tail_trim_sec=float(tail_trim_sec),
        xfade="dissolve",
        xfade_dur=0.22,
        bgm_mood=bgm_mood,
        motion="dynamic_kenburns",
        color_grade="filmic_v12",
        keywords=[clean_slug, name.lower()],
        summary=notes or f"Auto-plugged v12.0 Faceless channel ({clean_slug}).",
    )
    existing: dict[str, Any] = {}
    if CUSTOM_CHANNELS_FILE.is_file():
        try:
            existing = json.loads(CUSTOM_CHANNELS_FILE.read_text(encoding="utf-8"))
        except Exception:
            existing = {}
    existing[clean_slug] = entry
    CUSTOM_CHANNELS_FILE.parent.mkdir(parents=True, exist_ok=True)
    CUSTOM_CHANNELS_FILE.write_text(json.dumps(existing, indent=2, ensure_ascii=False), encoding="utf-8")
    return entry
