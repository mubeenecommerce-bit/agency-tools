"""Standalone Slow English Family Channel Registry & Settings Store (v12.0).

100% isolated to Slow English Family & Kids channels.
`code_rescue_enabled` is ALWAYS False and cannot be flipped to True.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parent
PLUGIN_ROOT = SCRIPTS_DIR.parent
LOCAL_STUDIO_ROOT = Path(r"D:\Slow_English_Editor_Studio")
CUSTOM_CHANNELS_FILE = LOCAL_STUDIO_ROOT / "database" / "custom_se_channels.json"
SETTINGS_FILE = LOCAL_STUDIO_ROOT / "database" / "se_editor_settings.json"

BUILTIN_SE_CHANNELS: dict[str, dict[str, Any]] = {
    "robert": {
        "code": "SE_01",
        "key": "robert",
        "name": "Robert Family Stories",
        "pool": "Pool B",
        "clip_duration_range": "8-10s",
        "target_clip_seconds": 9.5,
        "subtitles_enabled": True,
        "ypp_prop_cap": 4,
        "dialogue_buffer_sec": 0.15,
        "max_lipsync_drift_ms": 80,
        "code_rescue_enabled": False,
        "palette": {"primary": "#0284C7", "secondary": "#F59E0B", "canvas": "#FFFBF5"},
        "bgm_mood": "Warm Acoustic Family Guitar & Soft Rhodes",
        "bgm_duck_db": -19.0,
        "bgm_playful_db": -12.0,
        "audio_crossfade_sec": 0.20,
        "grade_filter": "eq=brightness=0.03:contrast=1.03:saturation=1.08:gamma=1.02",
        "edit_skill_file": "SE_01_robert_EDIT_SKILL.md",
    },
    "jack": {
        "code": "SE_02",
        "key": "jack",
        "name": "Jack Everyday English",
        "pool": "Pool B",
        "clip_duration_range": "8-10s",
        "target_clip_seconds": 9.0,
        "subtitles_enabled": True,
        "ypp_prop_cap": 4,
        "dialogue_buffer_sec": 0.15,
        "max_lipsync_drift_ms": 80,
        "code_rescue_enabled": False,
        "palette": {"primary": "#0EA5E9", "secondary": "#F97316", "canvas": "#FFFDF7"},
        "bgm_mood": "Cheerful Everyday Upright Piano",
        "bgm_duck_db": -19.0,
        "bgm_playful_db": -12.0,
        "audio_crossfade_sec": 0.18,
        "grade_filter": "eq=brightness=0.03:contrast=1.03:saturation=1.09:gamma=1.02",
        "edit_skill_file": "SE_02_jack_EDIT_SKILL.md",
    },
    "carter": {
        "code": "SE_03",
        "key": "carter",
        "name": "Carter Sibling Adventures",
        "pool": "Pool B",
        "clip_duration_range": "8-10s",
        "target_clip_seconds": 9.0,
        "subtitles_enabled": True,
        "ypp_prop_cap": 4,
        "dialogue_buffer_sec": 0.15,
        "max_lipsync_drift_ms": 80,
        "code_rescue_enabled": False,
        "palette": {"primary": "#10B981", "secondary": "#F59E0B", "canvas": "#FFFBF5"},
        "bgm_mood": "Upbeat Playful Ukulele",
        "bgm_duck_db": -19.0,
        "bgm_playful_db": -12.0,
        "audio_crossfade_sec": 0.20,
        "grade_filter": "eq=brightness=0.03:contrast=1.03:saturation=1.08:gamma=1.02",
        "edit_skill_file": "SE_03_carter_EDIT_SKILL.md",
    },
    "andrew": {
        "code": "SE_04",
        "key": "andrew",
        "name": "Andrew Family Talks",
        "pool": "Pool B",
        "clip_duration_range": "8-10s",
        "target_clip_seconds": 9.5,
        "subtitles_enabled": True,
        "ypp_prop_cap": 4,
        "dialogue_buffer_sec": 0.15,
        "max_lipsync_drift_ms": 80,
        "code_rescue_enabled": False,
        "palette": {"primary": "#2563EB", "secondary": "#FBBF24", "canvas": "#FFFBEB"},
        "bgm_mood": "Cozy Domestic Marimba & Soft Piano",
        "bgm_duck_db": -19.0,
        "bgm_playful_db": -12.0,
        "audio_crossfade_sec": 0.22,
        "grade_filter": "eq=brightness=0.03:contrast=1.02:saturation=1.07:gamma=1.02",
        "edit_skill_file": "SE_04_andrew_EDIT_SKILL.md",
    },
    "tony_baby": {
        "code": "SE_05",
        "key": "tony_baby",
        "name": "Tony Baby Mischief",
        "pool": "Pool A",
        "clip_duration_range": "6-8s",
        "target_clip_seconds": 6.5,
        "subtitles_enabled": False,
        "ypp_prop_cap": 3,
        "dialogue_buffer_sec": 0.15,
        "max_lipsync_drift_ms": 80,
        "code_rescue_enabled": False,
        "palette": {"primary": "#F59E0B", "secondary": "#38BDF8", "canvas": "#FFF7ED"},
        "bgm_mood": "Bouncy Pizzicato Toddler Comedy Strings",
        "bgm_duck_db": -19.0,
        "bgm_playful_db": -12.0,
        "audio_crossfade_sec": 0.15,
        "grade_filter": "eq=brightness=0.04:contrast=1.03:saturation=1.10:gamma=1.02",
        "edit_skill_file": "SE_05_tony_baby_EDIT_SKILL.md",
    },
    "miller_baby": {
        "code": "SE_06",
        "key": "miller_baby",
        "name": "Miller Baby Stories",
        "pool": "Pool A",
        "clip_duration_range": "6-8s",
        "target_clip_seconds": 6.5,
        "subtitles_enabled": False,
        "ypp_prop_cap": 3,
        "dialogue_buffer_sec": 0.15,
        "max_lipsync_drift_ms": 80,
        "code_rescue_enabled": False,
        "palette": {"primary": "#FB923C", "secondary": "#34D399", "canvas": "#FFFBF5"},
        "bgm_mood": "Sweet Nursery Music-Box & Playful Plucks",
        "bgm_duck_db": -19.0,
        "bgm_playful_db": -12.0,
        "audio_crossfade_sec": 0.16,
        "grade_filter": "eq=brightness=0.04:contrast=1.03:saturation=1.09:gamma=1.02",
        "edit_skill_file": "SE_06_miller_baby_EDIT_SKILL.md",
    },
    "miller_gvb": {
        "code": "SE_07",
        "key": "miller_gvb",
        "name": "Miller Good vs Bad",
        "pool": "Pool A/B",
        "clip_duration_range": "9-10s",
        "target_clip_seconds": 9.5,
        "subtitles_enabled": True,
        "ypp_prop_cap": 4,
        "dialogue_buffer_sec": 0.15,
        "max_lipsync_drift_ms": 80,
        "code_rescue_enabled": False,
        "palette": {"primary": "#10B981", "secondary": "#EF4444", "canvas": "#FFFBF5"},
        "bgm_mood": "Playful Moral-Contrast Strings & Bright Marimba",
        "bgm_duck_db": -19.0,
        "bgm_playful_db": -12.0,
        "audio_crossfade_sec": 0.18,
        "grade_filter": "eq=brightness=0.03:contrast=1.04:saturation=1.09:gamma=1.02",
        "edit_skill_file": "SE_07_miller_gvb_EDIT_SKILL.md",
    },
    "passion_watson": {
        "code": "SE_08",
        "key": "passion_watson",
        "name": "Passion Watson Family",
        "pool": "Pool A/B",
        "clip_duration_range": "8-10s",
        "target_clip_seconds": 9.0,
        "subtitles_enabled": True,
        "ypp_prop_cap": 4,
        "dialogue_buffer_sec": 0.15,
        "max_lipsync_drift_ms": 80,
        "code_rescue_enabled": False,
        "palette": {"primary": "#EC4899", "secondary": "#0EA5E9", "canvas": "#FFFBF5"},
        "bgm_mood": "Lively Heartfelt Family Acoustic Pop",
        "bgm_duck_db": -19.0,
        "bgm_playful_db": -12.0,
        "audio_crossfade_sec": 0.20,
        "grade_filter": "eq=brightness=0.03:contrast=1.03:saturation=1.09:gamma=1.02",
        "edit_skill_file": "SE_08_passion_watson_EDIT_SKILL.md",
    },
    "anna_daisy": {
        "code": "SE_09",
        "key": "anna_daisy",
        "name": "Anna Chen / Naughty Daisy",
        "pool": "Pool A",
        "clip_duration_range": "6-9s",
        "target_clip_seconds": 7.5,
        "subtitles_enabled": True,
        "ypp_prop_cap": 3,
        "dialogue_buffer_sec": 0.15,
        "max_lipsync_drift_ms": 80,
        "code_rescue_enabled": False,
        "palette": {"primary": "#F43F5E", "secondary": "#FACC15", "canvas": "#FFF1F2"},
        "bgm_mood": "Mischievous Bright Whimsy Plucks",
        "bgm_duck_db": -19.0,
        "bgm_playful_db": -12.0,
        "audio_crossfade_sec": 0.16,
        "grade_filter": "eq=brightness=0.04:contrast=1.03:saturation=1.10:gamma=1.02",
        "edit_skill_file": "SE_09_anna_daisy_EDIT_SKILL.md",
    },
    "husky_police": {
        "code": "SE_10",
        "key": "husky_police",
        "name": "Husky Police Rescue",
        "pool": "Pool A/B",
        "clip_duration_range": "9-10s",
        "target_clip_seconds": 9.5,
        "subtitles_enabled": True,
        "ypp_prop_cap": 4,
        "dialogue_buffer_sec": 0.15,
        "max_lipsync_drift_ms": 80,
        "code_rescue_enabled": False,
        "palette": {"primary": "#0284C7", "secondary": "#F59E0B", "canvas": "#FFFBF5"},
        "bgm_mood": "Friendly Heroic Kids Adventure Brass",
        "bgm_duck_db": -19.0,
        "bgm_playful_db": -12.0,
        "audio_crossfade_sec": 0.18,
        "grade_filter": "eq=brightness=0.03:contrast=1.04:saturation=1.09:gamma=1.02",
        "edit_skill_file": "SE_10_husky_police_EDIT_SKILL.md",
    },
}


def load_all_se_channels() -> dict[str, dict[str, Any]]:
    merged: dict[str, dict[str, Any]] = {k: dict(v) for k, v in BUILTIN_SE_CHANNELS.items()}
    if CUSTOM_CHANNELS_FILE.is_file():
        try:
            custom = json.loads(CUSTOM_CHANNELS_FILE.read_text(encoding="utf-8"))
            if isinstance(custom, dict):
                for k, v in custom.items():
                    if isinstance(v, dict):
                        entry = dict(v)
                        entry["code_rescue_enabled"] = False
                        entry["dialogue_buffer_sec"] = max(0.15, float(entry.get("dialogue_buffer_sec", 0.15)))
                        merged[k] = entry
        except Exception:
            pass
    return merged


def get_se_channel(channel_key: str) -> dict[str, Any]:
    channels = load_all_se_channels()
    key = channel_key.strip().lower()
    if key in channels:
        return channels[key]
    for c in channels.values():
        if c.get("code", "").lower() == key or c.get("name", "").lower() == key:
            return c
    raise KeyError(f"Unknown Slow English channel: '{channel_key}'")


def load_se_settings() -> dict[str, Any]:
    defaults = {
        "local_studio_root": str(LOCAL_STUDIO_ROOT),
        "sfx_and_bgm_dir": str(LOCAL_STUDIO_ROOT / "sfx_and_bgm_bank"),
        "jobs_dir": str(LOCAL_STUDIO_ROOT / "jobs"),
        "memory_dir": str(LOCAL_STUDIO_ROOT / "memory"),
        "inbox_bridge_dir": str(LOCAL_STUDIO_ROOT / "inbox_bridge"),
        "default_fps": 30,
        "default_resolution": "1920x1080",
        "emergency_local_override_default": False,
        "code_rescue_enabled": False,
    }
    if SETTINGS_FILE.is_file():
        try:
            saved = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
            if isinstance(saved, dict):
                defaults.update(saved)
        except Exception:
            pass
    defaults["code_rescue_enabled"] = False
    return defaults


def save_se_settings(updates: dict[str, Any]) -> dict[str, Any]:
    cfg = load_se_settings()
    cfg.update(updates)
    cfg["code_rescue_enabled"] = False
    SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
    SETTINGS_FILE.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")
    return cfg
