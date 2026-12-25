"""Path helpers and safe .env loader for YT Growth Strategist v3.0 (Zero-API)."""

from __future__ import annotations

import os
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
VAULT_DIR = PLUGIN_ROOT / "vault"
DATA_DIR = PLUGIN_ROOT / "data"
SNAPSHOTS_DIR = DATA_DIR / "snapshots"
VIDEO_CACHE_DIR = DATA_DIR / "video_cache"
ANALYSIS_DIR = DATA_DIR / "analysis"
IMAGES_DIR = DATA_DIR / "images"
MEMORY_DIR = PLUGIN_ROOT / "memory"
REPORTS_DIR = PLUGIN_ROOT / "reports"
EXPORTS_DIR = PLUGIN_ROOT / "exports"
IMPORTS_DIR = PLUGIN_ROOT / "imports"
GUI_DIR = PLUGIN_ROOT / "gui"
WORKSPACE_DIR = PLUGIN_ROOT / "workspace"

PLUGINS_ROOT = PLUGIN_ROOT.parent
EXISTING_PLUGINS = {
    "prompting_maker": PLUGINS_ROOT / "prompting-maker-system",
    "faceless_agency": PLUGINS_ROOT / "faceless-agency-studio",
    "video_editor": PLUGINS_ROOT / "video-editor-studio",
}


def ensure_dirs() -> None:
    for d in (
        VAULT_DIR,
        SNAPSHOTS_DIR,
        VIDEO_CACHE_DIR,
        ANALYSIS_DIR,
        IMAGES_DIR,
        MEMORY_DIR,
        REPORTS_DIR,
        EXPORTS_DIR,
        IMPORTS_DIR,
        WORKSPACE_DIR,
    ):
        d.mkdir(parents=True, exist_ok=True)


def load_env() -> dict[str, str]:
    """Kept only for backward compatibility (LOCAL_OUTPUT_DIR, etc.) — no external AI APIs are used."""
    env: dict[str, str] = {}
    env_file = PLUGIN_ROOT / ".env"
    if env_file.is_file():
        for raw in env_file.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k, v = k.strip(), v.strip().strip('"').strip("'")
            if k:
                env[k] = v
                os.environ.setdefault(k, v)
    return env
