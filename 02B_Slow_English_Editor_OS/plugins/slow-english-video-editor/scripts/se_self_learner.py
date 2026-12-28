"""Slow English Self-Evolution & Episode Memory Engine (v12.0).

Updates:
1. `D:\\Slow_English_Editor_Studio\\memory\\SLOW_ENGLISH_EDIT_MEMORY.json`
2. `D:\\Slow_English_Editor_Studio\\memory\\daily_se_evolution_log.md`
3. Per-channel `_EDIT_SKILL.md` (`## LEARNED EPISODE REFINEMENTS`)
4. Namespaced Shared DB via `database/slow_english_db_adapter.py`
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from se_channel_registry import LOCAL_STUDIO_ROOT, PLUGIN_ROOT, get_se_channel

DB_DIR = PLUGIN_ROOT / "database"
if str(DB_DIR) not in sys.path:
    sys.path.insert(0, str(DB_DIR))

from slow_english_db_adapter import SlowEnglishDBAdapter  # noqa: E402

MEMORY_JSON = LOCAL_STUDIO_ROOT / "memory" / "SLOW_ENGLISH_EDIT_MEMORY.json"
EVOLUTION_MD = LOCAL_STUDIO_ROOT / "memory" / "daily_se_evolution_log.md"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def load_se_memory() -> dict[str, Any]:
    if MEMORY_JSON.is_file():
        try:
            data = json.loads(MEMORY_JSON.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except Exception:
            pass
    return {
        "schema_version": "12.0",
        "plugin": "slow-english-video-editor",
        "code_rescue_enabled": False,
        "total_episodes_logged": 0,
        "episodes": [],
        "lessons": [],
        "updated_at": _now(),
    }


def _save_se_memory(mem: dict[str, Any]) -> None:
    mem["updated_at"] = _now()
    MEMORY_JSON.parent.mkdir(parents=True, exist_ok=True)
    MEMORY_JSON.write_text(json.dumps(mem, indent=2, ensure_ascii=False), encoding="utf-8")


def _append_evolution_log(line: str) -> None:
    EVOLUTION_MD.parent.mkdir(parents=True, exist_ok=True)
    if not EVOLUTION_MD.is_file():
        EVOLUTION_MD.write_text(
            "# Slow English Video Editor v12.0 — Daily Evolution & Learning Log\n\n"
            "> Isolated Slow English Family & Kids Memory Ledger (`code_rescue_enabled = False`).\n\n",
            encoding="utf-8",
        )
    with EVOLUTION_MD.open("a", encoding="utf-8") as fh:
        fh.write(line.rstrip() + "\n")


def record_completed_episode(
    channel_key: str,
    title: str,
    output_path: str,
    day_label: str = "",
    render_tier: str = "tier1_colab_nvidia_gpu",
    lipsync_drift_ms: float = 0.0,
    avg_luma: float = 120.0,
    lufs_measured: float = -14.0,
    subtitles_enabled: bool = True,
    ypp_props_count: int = 0,
    qc_passed: bool = True,
    notes: str = "",
) -> dict[str, Any]:
    ch = get_se_channel(channel_key)
    ep_id = f"se_{ch['key']}_{int(datetime.now().timestamp())}"
    entry = {
        "episode_id": ep_id,
        "Editor_Plugin": "slow-english-video-editor",
        "Track": "Slow English",
        "channel_key": ch["key"],
        "title": title,
        "day_label": day_label,
        "output_path": output_path,
        "render_tier": render_tier,
        "lipsync_drift_ms": float(lipsync_drift_ms),
        "avg_luma": float(avg_luma),
        "lufs_measured": float(lufs_measured),
        "subtitles_enabled": bool(subtitles_enabled),
        "ypp_props_count": int(ypp_props_count),
        "code_rescue_enabled": False,
        "qc_passed": bool(qc_passed),
        "notes": notes,
        "logged_at": _now(),
    }

    mem = load_se_memory()
    mem.setdefault("episodes", []).append(entry)
    mem["total_episodes_logged"] = len(mem["episodes"])
    _save_se_memory(mem)

    _append_evolution_log(
        f"- **[{entry['logged_at'][:19]}Z]** `{ch['code']} {ch['key']}` | **{title}** ({day_label or 'Single'}) | "
        f"Tier: `{render_tier}` | Drift: `{lipsync_drift_ms}ms` | Luma: `{avg_luma}` | "
        f"LUFS: `{lufs_measured}` | Subtitles: `{'ON' if subtitles_enabled else 'OFF'}` | "
        f"QC: `{'PASS' if qc_passed else 'FAIL'}`"
    )

    adapter = SlowEnglishDBAdapter()
    db_res = adapter.log_episode(entry)
    return {"ok": True, "episode": entry, "db": db_res}


def record_editing_lesson(
    channel_key: str,
    lesson_text: str,
    category: str = "pacing_and_lipsync",
) -> dict[str, Any]:
    ch = get_se_channel(channel_key)
    now = _now()
    lesson = {
        "channel_key": ch["key"],
        "category": category,
        "lesson_text": lesson_text.strip(),
        "created_at": now,
    }

    mem = load_se_memory()
    mem.setdefault("lessons", []).append(lesson)
    _save_se_memory(mem)

    _append_evolution_log(f"- **LESSON [{now[:10]}]** `{ch['key']}` ({category}): {lesson['lesson_text']}")

    # Append to channel's _EDIT_SKILL.md under ## LEARNED EPISODE REFINEMENTS
    skill_path = PLUGIN_ROOT / "channel_systems" / "channel_edit_skills" / str(ch["edit_skill_file"])
    if skill_path.is_file():
        with skill_path.open("a", encoding="utf-8") as fh:
            fh.write(f"- [{now[:10]}] ({category}) {lesson['lesson_text']}\n")

    adapter = SlowEnglishDBAdapter()
    db_res = adapter.add_lesson(ch["key"], category, lesson["lesson_text"])
    return {
        "ok": True,
        "lesson": lesson,
        "skill_updated": str(skill_path) if skill_path.is_file() else "",
        "db": db_res,
    }
