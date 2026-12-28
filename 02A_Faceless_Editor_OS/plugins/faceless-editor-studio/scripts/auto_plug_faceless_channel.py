"""Auto-Plug New Faceless Channel Onboarding (`auto_plug_faceless_channel.py` — v12.0).

Strictly Faceless-only onboarding:
1. Validates channel slug & rejects Slow English cross-track names.
2. Generates `channel_edit_skills/<ID>_<slug>_EDIT_SKILL.md` with 2+1 brand hex lock.
3. Registers in `faceless_registry.py` AND `FacelessDBAdapter` (SQLite WAL + Sheet-ready row).
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import faceless_registry as reg

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
if str(PLUGIN_ROOT / "database") not in sys.path:
    sys.path.insert(0, str(PLUGIN_ROOT / "database"))

import faceless_db_adapter as fdb  # noqa: E402


def auto_plug_channel(
    channel_slug: str,
    channel_name: str,
    handle: str = "",
    palette_hex: list[str] | None = None,
    ast_styles: list[str] | None = None,
    hook_asl_sec: float = 2.6,
    body_asl_sec: float = 3.4,
    tail_trim_sec: float = 1.1,
    bgm_mood: str = "documentary_pulse",
    notes: str = "",
    dry_run: bool = False,
) -> dict[str, Any]:
    pal = palette_hex if (palette_hex and len(palette_hex) >= 3) else ["#0F172A", "#334155", "#22D3EE"]
    asts = ast_styles or ["AST_006"]

    if dry_run:
        return {
            "ok": True,
            "dry_run": True,
            "slug": channel_slug,
            "channel_name": channel_name,
            "palette_hex": pal,
            "ast_styles": asts,
            "editor_plugin": "faceless-editor-studio",
        }

    entry = reg.register_custom_faceless_channel(
        slug=channel_slug,
        name=channel_name,
        handle=handle,
        palette_hex=pal,
        ast_styles=asts,
        hook_asl_sec=hook_asl_sec,
        body_asl_sec=body_asl_sec,
        tail_trim_sec=tail_trim_sec,
        bgm_mood=bgm_mood,
        notes=notes,
    )

    skill_path = PLUGIN_ROOT / entry["edit_skill_file"]
    skill_path.parent.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    skill_md = f"""# {entry['channel_id']} · {entry['name']} — Auto-Plugged Faceless Edit Skill (`v12.0`)

> **ISOLATION LOCK:** `editor_plugin: "faceless-editor-studio"` | `track: "Faceless"` | **STRICTLY ZERO BLENDER**
> - **Channel ID / Slug:** `{entry['channel_id']}` / `{entry['key']}`
> - **Linked Visual DNA:** `{', '.join(asts)}`
> - **Notes:** {notes or 'Auto-plugged via Faceless Editor Studio v12.0'}

## 1. LOCKED 2+1 BRAND PALETTE
- **`--primary`:** `{pal[0]}` · **`--secondary`:** `{pal[1]}` · **`--accent`:** `{pal[2]}`
- **Broadcast Safe Zone:** `top:44px right:56px bottom:72px left:56px white-space:nowrap`
- **MG Editorial Restraint:** `25%–35%` · **Zero Baked AI Text**

## 2. PACING & AUDIO MASTER
- **Hook ASL:** `{hook_asl_sec}s` | **Body ASL:** `{body_asl_sec}s` | **Flow Tail-Trim:** `-{tail_trim_sec}s`
- **BGM Mood:** `{bgm_mood}` (`-20.0 dB` duck) | **VO Silence Trim:** `> 0.45s` | **Master:** `-14.0 LUFS / -1.0 dBTP`

## LEARNED EPISODE REFINEMENTS
- `[{now}] [AUTO_PLUG_v12.0]` Onboarded `{entry['key']}` cleanly into isolated `faceless-editor-studio`.
"""
    skill_path.write_text(skill_md, encoding="utf-8")

    db_row = fdb.FacelessDBAdapter().upsert_channel_spec({
        "Editor_Plugin": "faceless-editor-studio",
        "Track": "Faceless",
        "channel_key": entry["key"],
        "channel_id": entry["channel_id"],
        "display_name": entry["name"],
        "ast_styles": asts,
        "palette_hex": pal,
        "hook_asl_sec": hook_asl_sec,
        "body_asl_sec": body_asl_sec,
        "tail_trim_sec": tail_trim_sec,
        "mg_target_pct": "25%-35%",
        "edit_skill_file": entry["edit_skill_file"],
    })

    return {
        "ok": True,
        "dry_run": False,
        "slug": entry["key"],
        "channel": entry,
        "edit_skill_path": str(skill_path),
        "db_row": db_row,
    }
