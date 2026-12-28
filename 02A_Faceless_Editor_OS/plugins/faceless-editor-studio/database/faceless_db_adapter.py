"""Namespaced Database Adapter for Faceless Editor Studio v12.0.

HARD ISOLATION FIREWALL:
- Reads and writes ONLY rows where `Editor_Plugin == "faceless-editor-studio"`.
- IMMEDIATELY raises `PermissionError` if any caller attempts to write, update,
  or delete a row belonging to `slow-english-video-editor` or any non-faceless plugin.
- Maintains local SQLite WAL cache at `D:\\Faceless_Editor_Studio\\database\\faceless_local_cache.db`.
"""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ALLOWED_NAMESPACE = "faceless-editor-studio"
ALLOWED_TRACK = "Faceless"
FORBIDDEN_NAMESPACES = ("slow-english-video-editor", "slow_english", "slow-english")

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = Path(__file__).resolve().parent / "editor_db_config.json"
DEFAULT_SQLITE_PATH = Path(r"D:\Faceless_Editor_Studio\database\faceless_local_cache.db")


def load_db_config() -> dict[str, Any]:
    if CONFIG_PATH.is_file():
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    return {
        "schema_version": "12.0",
        "allowed_plugin_namespace": ALLOWED_NAMESPACE,
        "track": ALLOWED_TRACK,
        "video_editor_master_sheet": {
            "spreadsheet_id": "1IHxjdex4POFsbPDDnEEXLmyQdcJ9k_8zd0PmAUnEgVk",
        },
        "video_editor_master_bible_doc": {
            "document_id": "1XX0VcsdPSSGYRQWB0Z6PA0mOEe0pLpjb_AP7TX2rC7w",
        },
        "local_mirrors": {"sqlite_cache_path": str(DEFAULT_SQLITE_PATH)},
    }


def assert_faceless_row_ownership(row: dict[str, Any], operation: str = "write") -> dict[str, Any]:
    """Firewall: raise PermissionError if row targets another editor plugin namespace."""
    plugin_val = str(
        row.get("Editor_Plugin")
        or row.get("editor_plugin")
        or row.get("plugin_namespace")
        or ""
    ).strip().lower()
    track_val = str(
        row.get("Track")
        or row.get("track")
        or row.get("workflow_type")
        or ""
    ).strip().lower()

    if plugin_val and plugin_val != ALLOWED_NAMESPACE:
        raise PermissionError(
            f"NAMESPACE_FIREWALL_BLOCKED ({operation}): Faceless Editor Studio cannot touch "
            f"Editor_Plugin='{plugin_val}'. Only '{ALLOWED_NAMESPACE}' rows are permitted!"
        )
    if any(bad in plugin_val for bad in FORBIDDEN_NAMESPACES) or track_val in ("slow_english", "slow-english", "family", "baby"):
        raise PermissionError(
            f"NAMESPACE_FIREWALL_BLOCKED ({operation}): Refusing cross-track access to "
            f"Slow English row (plugin='{plugin_val}', track='{track_val}')!"
        )
    safe = dict(row)
    safe["Editor_Plugin"] = ALLOWED_NAMESPACE
    safe["Track"] = ALLOWED_TRACK
    return safe


def filter_faceless_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return ONLY rows explicitly belonging to `faceless-editor-studio`."""
    out: list[dict[str, Any]] = []
    for r in rows:
        if not isinstance(r, dict):
            continue
        p = str(r.get("Editor_Plugin") or r.get("editor_plugin") or "").strip().lower()
        t = str(r.get("Track") or r.get("track") or r.get("workflow_type") or "").strip().lower()
        if p == ALLOWED_NAMESPACE or (not p and t == "faceless"):
            out.append(r)
    return out


class FacelessDBAdapter:
    """SQLite WAL local cache + Cloud Sheet payload firewall for Faceless Editor Studio v12.0."""

    def __init__(self, db_path: Path | str | None = None) -> None:
        cfg = load_db_config()
        resolved = db_path or cfg.get("local_mirrors", {}).get("sqlite_cache_path") or DEFAULT_SQLITE_PATH
        self.db_path = Path(resolved)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.config = cfg
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=15.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        conn.execute("PRAGMA busy_timeout=5000;")
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS channels_edit_specs (
                    channel_key TEXT PRIMARY KEY,
                    channel_id TEXT NOT NULL,
                    editor_plugin TEXT NOT NULL CHECK(editor_plugin = 'faceless-editor-studio'),
                    track TEXT NOT NULL CHECK(track = 'Faceless'),
                    display_name TEXT NOT NULL,
                    ast_styles_json TEXT NOT NULL DEFAULT '[]',
                    palette_hex_json TEXT NOT NULL DEFAULT '[]',
                    hook_asl_sec REAL NOT NULL DEFAULT 2.8,
                    body_asl_sec REAL NOT NULL DEFAULT 3.6,
                    tail_trim_sec REAL NOT NULL DEFAULT 1.1,
                    mg_target_pct TEXT NOT NULL DEFAULT '25%-35%',
                    edit_skill_file TEXT NOT NULL DEFAULT '',
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS jobs_and_rescues (
                    job_id TEXT PRIMARY KEY,
                    editor_plugin TEXT NOT NULL CHECK(editor_plugin = 'faceless-editor-studio'),
                    track TEXT NOT NULL CHECK(track = 'Faceless'),
                    channel_key TEXT NOT NULL,
                    video_title TEXT NOT NULL,
                    render_tier TEXT NOT NULL DEFAULT 'colab_gpu',
                    status TEXT NOT NULL DEFAULT 'queued',
                    clips_total INTEGER NOT NULL DEFAULT 0,
                    code_rescued INTEGER NOT NULL DEFAULT 0,
                    overlays_applied INTEGER NOT NULL DEFAULT 0,
                    lufs_measured REAL,
                    output_mp4 TEXT DEFAULT '',
                    qc_report_html TEXT DEFAULT '',
                    metadata_json TEXT NOT NULL DEFAULT '{}',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS evolution_lessons (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    editor_plugin TEXT NOT NULL CHECK(editor_plugin = 'faceless-editor-studio'),
                    channel_key TEXT NOT NULL,
                    category TEXT NOT NULL,
                    lesson_text TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS preflight_audit_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    checked_at TEXT NOT NULL,
                    gate_passed INTEGER NOT NULL,
                    colab_gpu_live INTEGER NOT NULL,
                    workspace_auth_live INTEGER NOT NULL,
                    ram_percent REAL NOT NULL,
                    details_json TEXT NOT NULL
                );
                """
            )

    def upsert_channel_spec(self, row: dict[str, Any]) -> dict[str, Any]:
        safe = assert_faceless_row_ownership(row, operation="upsert_channel_spec")
        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        key = str(safe.get("channel_key") or safe.get("key") or "").strip()
        if not key:
            raise ValueError("channel_key is required")
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO channels_edit_specs (
                    channel_key, channel_id, editor_plugin, track, display_name,
                    ast_styles_json, palette_hex_json, hook_asl_sec, body_asl_sec,
                    tail_trim_sec, mg_target_pct, edit_skill_file, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(channel_key) DO UPDATE SET
                    channel_id=excluded.channel_id,
                    display_name=excluded.display_name,
                    ast_styles_json=excluded.ast_styles_json,
                    palette_hex_json=excluded.palette_hex_json,
                    hook_asl_sec=excluded.hook_asl_sec,
                    body_asl_sec=excluded.body_asl_sec,
                    tail_trim_sec=excluded.tail_trim_sec,
                    mg_target_pct=excluded.mg_target_pct,
                    edit_skill_file=excluded.edit_skill_file,
                    updated_at=excluded.updated_at
                """,
                (
                    key,
                    str(safe.get("channel_id") or f"CH_{key.upper()}"),
                    ALLOWED_NAMESPACE,
                    ALLOWED_TRACK,
                    str(safe.get("display_name") or safe.get("name") or key),
                    json.dumps(safe.get("ast_styles") or []),
                    json.dumps(safe.get("palette_hex") or []),
                    float(safe.get("hook_asl_sec") or 2.8),
                    float(safe.get("body_asl_sec") or safe.get("target_clip_seconds") or 3.6),
                    float(safe.get("tail_trim_sec") or 1.1),
                    str(safe.get("mg_target_pct") or "25%-35%"),
                    str(safe.get("edit_skill_file") or ""),
                    now,
                ),
            )
        return safe

    def list_channel_specs(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM channels_edit_specs WHERE editor_plugin = ? ORDER BY channel_id, channel_key",
                (ALLOWED_NAMESPACE,),
            ).fetchall()
        return [dict(r) for r in rows]

    def upsert_job(self, row: dict[str, Any]) -> dict[str, Any]:
        safe = assert_faceless_row_ownership(row, operation="upsert_job")
        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        job_id = str(safe.get("job_id") or "").strip()
        if not job_id:
            raise ValueError("job_id is required")
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO jobs_and_rescues (
                    job_id, editor_plugin, track, channel_key, video_title,
                    render_tier, status, clips_total, code_rescued, overlays_applied,
                    lufs_measured, output_mp4, qc_report_html, metadata_json,
                    created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(job_id) DO UPDATE SET
                    render_tier=excluded.render_tier,
                    status=excluded.status,
                    clips_total=excluded.clips_total,
                    code_rescued=excluded.code_rescued,
                    overlays_applied=excluded.overlays_applied,
                    lufs_measured=excluded.lufs_measured,
                    output_mp4=excluded.output_mp4,
                    qc_report_html=excluded.qc_report_html,
                    metadata_json=excluded.metadata_json,
                    updated_at=excluded.updated_at
                """,
                (
                    job_id,
                    ALLOWED_NAMESPACE,
                    ALLOWED_TRACK,
                    str(safe.get("channel_key") or ""),
                    str(safe.get("video_title") or "Untitled"),
                    str(safe.get("render_tier") or "colab_gpu"),
                    str(safe.get("status") or "queued"),
                    int(safe.get("clips_total") or 0),
                    int(safe.get("code_rescued") or 0),
                    int(safe.get("overlays_applied") or 0),
                    safe.get("lufs_measured"),
                    str(safe.get("output_mp4") or ""),
                    str(safe.get("qc_report_html") or ""),
                    json.dumps(safe.get("metadata") or {}),
                    str(safe.get("created_at") or now),
                    now,
                ),
            )
        return safe

    def list_jobs(self, limit: int = 50) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM jobs_and_rescues WHERE editor_plugin = ? ORDER BY updated_at DESC LIMIT ?",
                (ALLOWED_NAMESPACE, limit),
            ).fetchall()
        return [dict(r) for r in rows]

    def add_lesson(self, channel_key: str, category: str, lesson_text: str, editor_plugin: str = ALLOWED_NAMESPACE) -> int:
        assert_faceless_row_ownership({"Editor_Plugin": editor_plugin, "Track": ALLOWED_TRACK}, operation="add_lesson")
        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        with self._connect() as conn:
            cur = conn.execute(
                "INSERT INTO evolution_lessons (editor_plugin, channel_key, category, lesson_text, created_at) VALUES (?, ?, ?, ?, ?)",
                (ALLOWED_NAMESPACE, channel_key, category, lesson_text, now),
            )
            return int(cur.lastrowid or 0)

    def log_preflight(self, status: dict[str, Any]) -> None:
        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        tel = status.get("laptop_telemetry") or {}
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO preflight_audit_log (checked_at, gate_passed, colab_gpu_live, workspace_auth_live, ram_percent, details_json) VALUES (?, ?, ?, ?, ?, ?)",
                (
                    now,
                    1 if status.get("gate_passed") else 0,
                    1 if status.get("colab_gpu_live") else 0,
                    1 if status.get("workspace_auth_live") else 0,
                    float(tel.get("ram_percent") or 0.0),
                    json.dumps(status),
                ),
            )

    def prepare_sheet_row_for_sync(self, row: dict[str, Any]) -> dict[str, Any]:
        """Validate namespace before pushing any row to Google Sheet VIDEO_EDITOR_MASTER_DB."""
        return assert_faceless_row_ownership(row, operation="sheet_sync")


if __name__ == "__main__":
    adapter = FacelessDBAdapter()
    print(json.dumps({
        "status": "OK",
        "sqlite_path": str(adapter.db_path),
        "wal_enabled": True,
        "namespace": ALLOWED_NAMESPACE,
        "sheet_id": adapter.config.get("video_editor_master_sheet", {}).get("spreadsheet_id"),
    }, indent=2))
