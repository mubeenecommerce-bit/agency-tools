"""Agency OS v12.0 — Cloud-First Heavy Render Router (Zero Silent Local CPU Fallback).

Canonical Master Copy: D:\\Agency_Tools\\scripts\\cloud_first_render_router.py
Hardware Reality Lock: Intel Core i7-1185G7 · 16 GB RAM · Intel Iris Xe (NO local NVIDIA GPU).

Routing Ladder:
  - TIER 1 (MANDATORY DEFAULT): Google Colab NVIDIA GPU (`colab-mcp`)
  - TIER 2 (FREE CLOUD BACKUP): Kaggle Dual-T4 30hr/wk (`kaggle` CLI)
  - TIER 3 (EMERGENCY LOCAL ONLY): Intel QuickSync `h264_qsv` + `BELOW_NORMAL` priority + max 4 threads
      -> ALLOWED ONLY FOR:
         (a) lightweight `<20s` instant preview or `-c copy` lossless trim, OR
         (b) operator explicitly passed `emergency_local_override=True`!
      -> NEVER silently falls back to heavy local CPU rendering!
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import preflight_cloud_gpu_gate as gate  # noqa: E402

BELOW_NORMAL_PRIORITY_CLASS = 0x00004000


class HardCloudGpuBlockedError(RuntimeError):
    """Raised when heavy local rendering is attempted without Colab GPU or explicit override."""


def _kaggle_available() -> bool:
    return bool(importlib.util.find_spec("kaggle")) and (Path.home() / ".kaggle" / "kaggle.json").is_file()


def select_render_route(
    plugin_id: str,
    job_type: str = "full_render",
    duration_sec: float = 60.0,
    is_stream_copy: bool = False,
    emergency_local_override: bool = False,
    prefer_kaggle_backup: bool = False,
    simulate_colab_down: bool = False,
) -> dict[str, Any]:
    """Resolve safe render route or raise HardCloudGpuBlockedError."""
    pf = gate.run_preflight_gate(plugin_id=plugin_id, simulate_colab_down=simulate_colab_down)

    # Lightweight preview (<20s) or lossless -c copy trim can run locally with QuickSync safely
    is_light_local_allowed = bool(is_stream_copy or (job_type == "preview" and duration_sec <= 20.0))

    if pf["colab_gpu_live"]:
        return {
            "approved": True,
            "tier": "TIER_1_COLAB_NVIDIA_GPU",
            "encoder": "h264_nvenc",
            "ffmpeg_args": ["-c:v", "h264_nvenc", "-preset", "p4", "-rc", "vbr", "-cq", "20", "-pix_fmt", "yuv420p"],
            "auto_disconnect_after_verify": True,
            "drive_direct_mount": True,
            "preflight": pf,
            "message_ru": "✅ TIER 1 ACTIVE: Heavy render seedha Colab Cloud NVIDIA GPU (`h264_nvenc`) par chalega — render ke baad auto-disconnect!",
        }

    if prefer_kaggle_backup and _kaggle_available():
        return {
            "approved": True,
            "tier": "TIER_2_KAGGLE_CLOUD_GPU",
            "encoder": "h264_nvenc",
            "ffmpeg_args": ["-c:v", "h264_nvenc", "-preset", "p4", "-cq", "20", "-pix_fmt", "yuv420p"],
            "auto_disconnect_after_verify": True,
            "preflight": pf,
            "message_ru": "✅ TIER 2 BACKUP: Colab offline hai, job Kaggle Free Dual-T4 Cloud GPU par route ho rahi hai (0% laptop load).",
        }

    if is_light_local_allowed or emergency_local_override:
        mode = "LIGHT_PREVIEW_OR_COPY" if is_light_local_allowed else "EMERGENCY_LOCAL_QUICKSYNC_OVERRIDE"
        return {
            "approved": True,
            "tier": f"TIER_3_{mode}",
            "encoder": "h264_qsv",
            "creationflags": BELOW_NORMAL_PRIORITY_CLASS,
            "max_threads": 4,
            "ffmpeg_args": ["-threads", "4", "-c:v", "h264_qsv", "-preset", "medium", "-global_quality", "20", "-look_ahead", "0", "-pix_fmt", "nv12"],
            "fallback_cpu_args": ["-threads", "4", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p"],
            "preflight": pf,
            "message_ru": (
                "⚠️ TIER 3 LOCAL QUICKSYNC OVERRIDE ACTIVE: `h264_qsv` + `BELOW_NORMAL` priority + max 4 threads "
                "taake 16 GB laptop thanda aur lag-free rahe."
            ),
        }

    raise HardCloudGpuBlockedError(
        "⛔ HARD BLOCKED (NO SILENT LOCAL CPU FALLBACK): Colab Cloud NVIDIA GPU disconnected hai! "
        "Pehle `open_colab_browser_connection` se Colab connect kar ke Allow karein, "
        "ya Kaggle Cloud GPU backup use karein, ya explicitly `EMERGENCY LOCAL QUICKSYNC OVERRIDE` approve karein."
    )


def main() -> int:
    ap = argparse.ArgumentParser(description="Cloud-First Heavy Render Router v12.0")
    ap.add_argument("--plugin", default="faceless-editor-studio")
    ap.add_argument("--job-type", default="full_render", choices=["full_render", "preview", "batch", "whisper"])
    ap.add_argument("--duration", type=float, default=60.0)
    ap.add_argument("--stream-copy", action="store_true")
    ap.add_argument("--emergency-local-override", action="store_true")
    ap.add_argument("--simulate-colab-down", action="store_true")
    args = ap.parse_args()
    try:
        route = select_render_route(
            plugin_id=args.plugin,
            job_type=args.job_type,
            duration_sec=args.duration,
            is_stream_copy=args.stream_copy,
            emergency_local_override=args.emergency_local_override,
            simulate_colab_down=args.simulate_colab_down,
        )
        print(json.dumps(route, indent=2, ensure_ascii=False))
        return 0
    except HardCloudGpuBlockedError as exc:
        print(json.dumps({"approved": False, "error": str(exc)}, indent=2, ensure_ascii=False))
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
