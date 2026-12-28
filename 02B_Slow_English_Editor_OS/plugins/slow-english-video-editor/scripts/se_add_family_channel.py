"""1-Click Wizard to Onboard New Custom Slow English / Kids Family Channels (v12.0).

100% isolated inside Slow English Video Editor — NEVER touches any other studio.
Creates:
1. Registry entry in `D:\\Slow_English_Editor_Studio\\database\\custom_se_channels.json`
2. Dedicated `_EDIT_SKILL.md` in `channel_systems/channel_edit_skills/`
3. Namespaced channel style record in `slow_english_db_adapter.py`
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

from se_channel_registry import CUSTOM_CHANNELS_FILE, PLUGIN_ROOT, load_all_se_channels

DB_DIR = PLUGIN_ROOT / "database"
if str(DB_DIR) not in sys.path:
    sys.path.insert(0, str(DB_DIR))

from slow_english_db_adapter import SlowEnglishDBAdapter  # noqa: E402


def _slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", name.strip().lower()).strip("_")
    return slug or "custom_family_channel"


def add_custom_family_channel(
    name: str,
    key: str = "",
    pool: str = "Pool B",
    clip_duration_range: str = "8-10s",
    target_clip_seconds: float = 9.0,
    subtitles_enabled: bool = True,
    ypp_prop_cap: int = 4,
    primary_hex: str = "#0284C7",
    secondary_hex: str = "#F59E0B",
    canvas_hex: str = "#FFFBF5",
    bgm_mood: str = "Warm Acoustic Family Piano",
) -> dict[str, Any]:
    existing = load_all_se_channels()
    clean_key = _slugify(key or name)
    next_num = len(existing) + 1
    code = f"SE_{next_num:02d}"
    skill_filename = f"{code}_{clean_key}_EDIT_SKILL.md"
    cap = max(1, min(4, int(ypp_prop_cap)))

    entry: dict[str, Any] = {
        "code": code,
        "key": clean_key,
        "name": name.strip(),
        "pool": pool.strip() or "Pool B",
        "clip_duration_range": clip_duration_range.strip() or "8-10s",
        "target_clip_seconds": float(target_clip_seconds),
        "subtitles_enabled": bool(subtitles_enabled),
        "ypp_prop_cap": cap,
        "dialogue_buffer_sec": 0.15,
        "max_lipsync_drift_ms": 80,
        "code_rescue_enabled": False,
        "palette": {
            "primary": primary_hex.strip() or "#0284C7",
            "secondary": secondary_hex.strip() or "#F59E0B",
            "canvas": canvas_hex.strip() or "#FFFBF5",
        },
        "bgm_mood": bgm_mood.strip() or "Warm Acoustic Family Piano",
        "bgm_duck_db": -19.0,
        "bgm_playful_db": -12.0,
        "audio_crossfade_sec": 0.20,
        "grade_filter": "eq=brightness=0.03:contrast=1.03:saturation=1.08:gamma=1.02",
        "edit_skill_file": skill_filename,
        "custom": True,
    }

    custom_store: dict[str, Any] = {}
    if CUSTOM_CHANNELS_FILE.is_file():
        try:
            custom_store = json.loads(CUSTOM_CHANNELS_FILE.read_text(encoding="utf-8"))
        except Exception:
            custom_store = {}
    custom_store[clean_key] = entry
    CUSTOM_CHANNELS_FILE.parent.mkdir(parents=True, exist_ok=True)
    CUSTOM_CHANNELS_FILE.write_text(json.dumps(custom_store, indent=2, ensure_ascii=False), encoding="utf-8")

    # Create dedicated _EDIT_SKILL.md
    skill_path = PLUGIN_ROOT / "channel_systems" / "channel_edit_skills" / skill_filename
    skill_path.parent.mkdir(parents=True, exist_ok=True)
    skill_md = f"""# {code} — {entry['name']} (`{clean_key}`) — Dedicated Edit Skill v12.0

## Channel Identity & Locked Defaults
- **Channel Code:** `{code}` | **Key:** `{clean_key}` | **Pool:** {entry['pool']}
- **Clip Duration Target:** `{entry['clip_duration_range']}`
- **Lip-Sync & Rescue Lock:** `code_rescue_enabled: false` (LOCKED) · `dialogue_buffer_sec: 0.15` · `max_lipsync_drift_ms: 80`
- **A1–A2 Learning Pause Policy:** Keep `0.6s–1.1s` natural learner pauses; trim ONLY dead air `> 1.8s`
- **Karaoke Subtitles Default:** `{"ON" if entry["subtitles_enabled"] else "OFF (Toggleable)"}` (`#FACC15` active word highlight, `<= 42 chars/line`, `bottom: 72px`)
- **YPP Teaching Prop Cap:** `max {cap}` overlays per 60-scene episode (face-safe margins only)

## Warm Bright 3D Palette & Audio Signature
- **Primary Hex:** `{entry['palette']['primary']}` | **Secondary Hex:** `{entry['palette']['secondary']}` | **Canvas:** `{entry['palette']['canvas']}`
- **Grade Filter:** `{entry['grade_filter']}` (Zero vignettes, zero grain, luma `>= 55`)
- **Warm BGM Mood:** {entry['bgm_mood']} (`-19 dB` under dialogue / `-12 dB` on playful beats)
- **Audio Crossfade:** `0.20s` smooth crossfade · Master `-14.0 LUFS / -1.0 dBTP`

## LEARNED EPISODE REFINEMENTS
- *(Auto-appended by `se_self_learner.py` after completed QC passes.)*
"""
    skill_path.write_text(skill_md, encoding="utf-8")

    # Sync namespaced DB style record
    adapter = SlowEnglishDBAdapter()
    adapter.save_channel_style(clean_key, entry)

    return {
        "ok": True,
        "channel": entry,
        "edit_skill_path": str(skill_path),
        "custom_channels_file": str(CUSTOM_CHANNELS_FILE),
    }
