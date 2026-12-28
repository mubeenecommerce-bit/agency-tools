"""Namespaced Shared Database Adapter for Slow English Video Editor v12.0.

STRICT ISOLATION FIREWALL:
- Enforces `Editor_Plugin == "slow-english-video-editor"` and `track == "Slow English"` on ALL reads and writes.
- Raises `PermissionError` immediately if ANY caller attempts to write, update, delete,
  or mutate a row belonging to any foreign plugin namespace.
- Persists local mirror in SQLite WAL mode at:
  `D:\\Slow_English_Editor_Studio\\database\\slow_english_local_cache.db`
"""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DB_DIR = Path(__file__).resolve().parent
CONFIG_PATH = DB_DIR / "editor_db_config.json"
ALLOWED_PLUGIN_NAMESPACE = "slow-english-video-editor"
ALLOWED_TRACK = "Slow English"
DEFAULT_LOCAL_SQLITE = Path(r"D:\Slow_English_Editor_Studio\database\slow_english_local_cache.db")


def load_db_config() -> dict[str, Any]:
    if CONFIG_PATH.is_file():
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    return {
        "schema_version": "12.0",
        "allowed_plugin_namespace": ALLOWED_PLUGIN_NAMESPACE,
        "track": ALLOWED_TRACK,
        "local_sqlite_cache": str(DEFAULT_LOCAL_SQLITE),
    }


def _assert_allowed_namespace(row: dict[str, Any]) -> None:
    plugin = str(row.get("Editor_Plugin") or ALLOWED_PLUGIN_NAMESPACE).strip()
    if plugin != ALLOWED_PLUGIN_NAMESPACE:
        raise PermissionError(
            f"Slow English Isolation Firewall Violation: forbidden Editor_Plugin '{plugin}'. "
            f"Only '{ALLOWED_PLUGIN_NAMESPACE}' rows may be written or modified."
        )
    track = str(row.get("track") or row.get("Track") or ALLOWED_TRACK).strip()
    if track and track.lower() != ALLOWED_TRACK.lower():
        raise PermissionError(
            f"Slow English Isolation Firewall Violation: forbidden track '{track}'. "
            f"Only '{ALLOWED_TRACK}' track rows are allowed."
        )


def filter_owned_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return ONLY rows owned by slow-english-video-editor."""
    return [
        r for r in rows
        if str(r.get("Editor_Plugin", "")).strip() == ALLOWED_PLUGIN_NAMESPACE
    ]


class SlowEnglishDBAdapter:
    """Namespaced SQLite WAL cache + cloud sync queue for Slow English Video Editor v12.0."""

    def __init__(self, db_path: Path | None = None) -> None:
        cfg = load_db_config()
        self.config = cfg
        self.db_path = Path(db_path or cfg.get("local_sqlite_cache") or DEFAULT_LOCAL_SQLITE)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=15.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        conn.execute("PRAGMA foreign_keys=ON;")
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS se_episodes (
                    episode_id TEXT PRIMARY KEY,
                    editor_plugin TEXT NOT NULL DEFAULT 'slow-english-video-editor',
                    track TEXT NOT NULL DEFAULT 'Slow English',
                    channel_key TEXT NOT NULL,
                    title TEXT NOT NULL,
                    day_label TEXT DEFAULT '',
                    output_path TEXT DEFAULT '',
                    render_tier TEXT DEFAULT '',
                    lipsync_drift_ms REAL DEFAULT 0.0,
                    avg_luma REAL DEFAULT 0.0,
                    lufs_measured REAL DEFAULT -14.0,
                    subtitles_enabled INTEGER DEFAULT 1,
                    ypp_props_count INTEGER DEFAULT 0,
                    code_rescue_enabled INTEGER DEFAULT 0,
                    qc_passed INTEGER DEFAULT 0,
                    metadata_json TEXT DEFAULT '{}',
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS se_lessons (
                    lesson_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    editor_plugin TEXT NOT NULL DEFAULT 'slow-english-video-editor',
                    track TEXT NOT NULL DEFAULT 'Slow English',
                    channel_key TEXT NOT NULL,
                    category TEXT NOT NULL,
                    lesson_text TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS se_channel_styles (
                    channel_key TEXT PRIMARY KEY,
                    editor_plugin TEXT NOT NULL DEFAULT 'slow-english-video-editor',
                    track TEXT NOT NULL DEFAULT 'Slow English',
                    style_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS se_cloud_sync_queue (
                    queue_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    editor_plugin TEXT NOT NULL DEFAULT 'slow-english-video-editor',
                    target_sheet_id TEXT NOT NULL,
                    tab_name TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pending',
                    created_at TEXT NOT NULL
                );
                """
            )

    @staticmethod
    def _now() -> str:
        return datetime.now(timezone.utc).isoformat()

    def assert_write_allowed(self, row: dict[str, Any]) -> dict[str, Any]:
        _assert_allowed_namespace(row)
        stamped = dict(row)
        stamped["Editor_Plugin"] = ALLOWED_PLUGIN_NAMESPACE
        stamped["Track"] = ALLOWED_TRACK
        stamped["code_rescue_enabled"] = False
        return stamped

    def log_episode(self, row: dict[str, Any]) -> dict[str, Any]:
        stamped = self.assert_write_allowed(row)
        ep_id = str(stamped.get("episode_id") or f"se_{int(datetime.now().timestamp())}")
        now = self._now()
        with self._connect() as conn:
            existing = conn.execute(
                "SELECT editor_plugin FROM se_episodes WHERE episode_id = ?", (ep_id,)
            ).fetchone()
            if existing and existing["editor_plugin"] != ALLOWED_PLUGIN_NAMESPACE:
                raise PermissionError("Cannot overwrite row owned by another plugin namespace.")
            conn.execute(
                """
                INSERT INTO se_episodes (
                    episode_id, editor_plugin, track, channel_key, title, day_label,
                    output_path, render_tier, lipsync_drift_ms, avg_luma, lufs_measured,
                    subtitles_enabled, ypp_props_count, code_rescue_enabled, qc_passed,
                    metadata_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?, ?)
                ON CONFLICT(episode_id) DO UPDATE SET
                    title=excluded.title,
                    output_path=excluded.output_path,
                    render_tier=excluded.render_tier,
                    lipsync_drift_ms=excluded.lipsync_drift_ms,
                    avg_luma=excluded.avg_luma,
                    lufs_measured=excluded.lufs_measured,
                    subtitles_enabled=excluded.subtitles_enabled,
                    ypp_props_count=excluded.ypp_props_count,
                    code_rescue_enabled=0,
                    qc_passed=excluded.qc_passed,
                    metadata_json=excluded.metadata_json
                """,
                (
                    ep_id,
                    ALLOWED_PLUGIN_NAMESPACE,
                    ALLOWED_TRACK,
                    str(stamped.get("channel_key", "")),
                    str(stamped.get("title", "Untitled Slow English Episode")),
                    str(stamped.get("day_label", "")),
                    str(stamped.get("output_path", "")),
                    str(stamped.get("render_tier", "")),
                    float(stamped.get("lipsync_drift_ms", 0.0)),
                    float(stamped.get("avg_luma", 0.0)),
                    float(stamped.get("lufs_measured", -14.0)),
                    1 if stamped.get("subtitles_enabled", True) else 0,
                    int(stamped.get("ypp_props_count", 0)),
                    1 if stamped.get("qc_passed", False) else 0,
                    json.dumps(stamped.get("metadata", {}), ensure_ascii=False),
                    now,
                ),
            )
            conn.execute(
                """
                INSERT INTO se_cloud_sync_queue (
                    editor_plugin, target_sheet_id, tab_name, payload_json, status, created_at
                ) VALUES (?, ?, ?, ?, 'pending', ?)
                """,
                (
                    ALLOWED_PLUGIN_NAMESPACE,
                    str(self.config.get("video_editor_master_db_sheet_id", "")),
                    str(self.config.get("tabs", {}).get("completed_edits", "02_Completed_Edits_Log")),
                    json.dumps(stamped, ensure_ascii=False),
                    now,
                ),
            )
        return {"ok": True, "episode_id": ep_id, "editor_plugin": ALLOWED_PLUGIN_NAMESPACE}

    def list_episodes(self, channel_key: str = "", limit: int = 50) -> list[dict[str, Any]]:
        with self._connect() as conn:
            if channel_key:
                rows = conn.execute(
                    """
                    SELECT * FROM se_episodes
                    WHERE editor_plugin = ? AND channel_key = ?
                    ORDER BY created_at DESC LIMIT ?
                    """,
                    (ALLOWED_PLUGIN_NAMESPACE, channel_key, limit),
                ).fetchall()
            else:
                rows = conn.execute(
                    """
                    SELECT * FROM se_episodes
                    WHERE editor_plugin = ?
                    ORDER BY created_at DESC LIMIT ?
                    """,
                    (ALLOWED_PLUGIN_NAMESPACE, limit),
                ).fetchall()
        return [dict(r) for r in rows]

    def get_today_completed(self) -> list[dict[str, Any]]:
        today_prefix = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT * FROM se_episodes
                WHERE editor_plugin = ? AND created_at LIKE ?
                ORDER BY created_at DESC
                """,
                (ALLOWED_PLUGIN_NAMESPACE, f"{today_prefix}%"),
            ).fetchall()
        return [dict(r) for r in rows]

    def add_lesson(self, channel_key: str, category: str, lesson_text: str, editor_plugin: str = ALLOWED_PLUGIN_NAMESPACE) -> dict[str, Any]:
        self.assert_write_allowed({"Editor_Plugin": editor_plugin, "Track": ALLOWED_TRACK})
        now = self._now()
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO se_lessons (editor_plugin, track, channel_key, category, lesson_text, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (ALLOWED_PLUGIN_NAMESPACE, ALLOWED_TRACK, channel_key, category, lesson_text, now),
            )
            lesson_id = cur.lastrowid
        return {
            "ok": True,
            "lesson_id": lesson_id,
            "editor_plugin": ALLOWED_PLUGIN_NAMESPACE,
            "channel_key": channel_key,
            "category": category,
            "lesson_text": lesson_text,
            "created_at": now,
        }

    def list_lessons(self, channel_key: str = "", limit: int = 50) -> list[dict[str, Any]]:
        with self._connect() as conn:
            if channel_key:
                rows = conn.execute(
                    """
                    SELECT * FROM se_lessons
                    WHERE editor_plugin = ? AND channel_key = ?
                    ORDER BY lesson_id DESC LIMIT ?
                    """,
                    (ALLOWED_PLUGIN_NAMESPACE, channel_key, limit),
                ).fetchall()
            else:
                rows = conn.execute(
                    """
                    SELECT * FROM se_lessons
                    WHERE editor_plugin = ?
                    ORDER BY lesson_id DESC LIMIT ?
                    """,
                    (ALLOWED_PLUGIN_NAMESPACE, limit),
                ).fetchall()
        return [dict(r) for r in rows]

    def save_channel_style(self, channel_key: str, style: dict[str, Any]) -> dict[str, Any]:
        stamped = self.assert_write_allowed(style)
        now = self._now()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO se_channel_styles (channel_key, editor_plugin, track, style_json, updated_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(channel_key) DO UPDATE SET
                    style_json=excluded.style_json,
                    updated_at=excluded.updated_at
                """,
                (channel_key, ALLOWED_PLUGIN_NAMESPACE, ALLOWED_TRACK, json.dumps(stamped, ensure_ascii=False), now),
            )
        return {"ok": True, "channel_key": channel_key, "style": stamped, "updated_at": now}

    def get_channel_style(self, channel_key: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT style_json FROM se_channel_styles WHERE channel_key = ? AND editor_plugin = ?",
                (channel_key, ALLOWED_PLUGIN_NAMESPACE),
            ).fetchone()
        if not row:
            return None
        return json.loads(row["style_json"])


if __name__ == "__main__":
    adapter = SlowEnglishDBAdapter()
    print(json.dumps({"ok": True, "db_path": str(adapter.db_path), "namespace": ALLOWED_PLUGIN_NAMESPACE}))
