"""Day-by-Day Self-Evolution Learner (`faceless_self_learner.py` — Faceless v12.0).

Records verified Faceless editing lessons and completed edit telemetry into:
1. `memory/CHANNEL_EDIT_MEMORY.json` (plugin mirror) & `D:\\Faceless_Editor_Studio\\memory\\FACELESS_EDIT_MEMORY.json`
2. `memory/daily_editor_evolution_log.md` (both plugin & studio)
3. Channel's `channel_edit_skills/*_EDIT_SKILL.md` (`## LEARNED EPISODE REFINEMENTS`)
4. `D:\\Faceless_Editor_Studio\\database\\faceless_local_cache.db` (strictly namespaced `faceless-editor-studio`)
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import faceless_registry as reg

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
STUDIO_ROOT = Path(r"D:\Faceless_Editor_Studio")
if str(PLUGIN_ROOT / "database") not in sys.path:
    sys.path.insert(0, str(PLUGIN_ROOT / "database"))

import faceless_db_adapter as fdb  # noqa: E402


def record_editing_lesson(
    channel_key: str,
    lesson_text: str,
    category: str = "PACING_AND_MOTION",
) -> dict[str, Any]:
    ch = reg.resolve_faceless_channel(channel_key)
    if not ch:
        raise PermissionError(f"ISOLATION_FIREWALL: Unknown/non-faceless channel '{channel_key}'.")

    now_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    line = f"- `[{now_date}] [{category.upper()}]` ({ch['channel_id']} `{ch['key']}`): {lesson_text.strip()}\n"

    # 1. Append to daily evolution logs
    for log_path in (
        PLUGIN_ROOT / "memory" / "daily_editor_evolution_log.md",
        STUDIO_ROOT / "memory" / "daily_editor_evolution_log.md",
    ):
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with log_path.open("a", encoding="utf-8") as fh:
            fh.write(line)

    # 2. Update channel memory JSONs
    for mem_path in (
        PLUGIN_ROOT / "memory" / "CHANNEL_EDIT_MEMORY.json",
        STUDIO_ROOT / "memory" / "FACELESS_EDIT_MEMORY.json",
    ):
        if mem_path.is_file():
            try:
                data = json.loads(mem_path.read_text(encoding="utf-8"))
            except Exception:
                data = {"schema_version": "12.0.0", "editor_plugin": "faceless-editor-studio", "channels": {}}
        else:
            data = {"schema_version": "12.0.0", "editor_plugin": "faceless-editor-studio", "channels": {}}
        data["updated_at"] = now_iso
        ch_mem = data.setdefault("channels", {}).setdefault(ch["key"], {
            "channel_id": ch["channel_id"],
            "workflow_type": "faceless",
            "editor_plugin": "faceless-editor-studio",
            "jobs_completed": 0,
            "recent_feedback_notes": [],
        })
        notes = ch_mem.setdefault("recent_feedback_notes", [])
        notes.append(f"[{now_date}] {lesson_text.strip()}")
        ch_mem["recent_feedback_notes"] = notes[-15:]
        mem_path.parent.mkdir(parents=True, exist_ok=True)
        mem_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    # 3. Append to channel's _EDIT_SKILL.md
    skill_path = PLUGIN_ROOT / ch.get("edit_skill_file", "")
    if skill_path.is_file():
        with skill_path.open("a", encoding="utf-8") as fh:
            fh.write(f"\n- `[{now_date}] [{category.upper()}]` {lesson_text.strip()}\n")

    # 4. Log to SQLite cache
    row_id = fdb.FacelessDBAdapter().add_lesson(ch["key"], category.upper(), lesson_text.strip())

    return {
        "ok": True,
        "lesson_id": row_id,
        "channel_key": ch["key"],
        "category": category.upper(),
        "recorded_at": now_iso,
    }
