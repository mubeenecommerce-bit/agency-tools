"""Cloud-First Render Router for Slow English Video Editor v12.0.

Hierarchy:
  Tier 1: Google Colab NVIDIA GPU (`h264_nvenc` + GPU `faster-whisper`) via Drive Direct Bridge
  Tier 2: Kaggle 30 hr/week Cloud GPU Backup (`P100` / `T4x2`)
  Tier 3: Emergency Local Intel QuickSync (`h264_qsv`) ONLY when `emergency_local_override=True`!

HARD POLICY:
- NEVER silently falls back to local CPU (`libx264`).
- Raises `RuntimeError` immediately if Cloud GPUs are unavailable and `emergency_local_override` is False.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from hardware_gpu_detector import detect_hardware_encoders
from preflight_cloud_gpu_gate import run_preflight_gate

LOCAL_STUDIO_ROOT = Path(r"D:\Slow_English_Editor_Studio")


def resolve_render_route(
    job_id: str,
    emergency_local_override: bool = False,
    allow_cpu_fallback_when_override: bool = False,
) -> dict[str, Any]:
    """Select active GPU render tier or raise RuntimeError blocking silent CPU fallback."""
    preflight = run_preflight_gate(emergency_local_override=emergency_local_override)
    hw = detect_hardware_encoders()

    if preflight["colab_gpu_live"]:
        return {
            "allowed": True,
            "tier": "tier1_colab_nvidia_gpu",
            "video_codec": "h264_nvenc",
            "encoder_args": ["-c:v", "h264_nvenc", "-preset", "p4", "-cq", "19", "-pix_fmt", "yuv420p"],
            "whisper_device": "cuda",
            "auto_disconnect_required": True,
            "unit_guard_alert": (
                "COLAB UNIT GUARD: Render mukammal hote hi aur MP4 Drive/PC par verify karne ke baad "
                "FORAN Colab runtime disconnect karein taake GPU units zaya na hon!"
            ),
            "preflight": preflight,
        }

    if preflight.get("details", {}).get("colab", {}).get("kaggle_backup_ready"):
        return {
            "allowed": True,
            "tier": "tier2_kaggle_cloud_gpu",
            "video_codec": "h264_nvenc",
            "encoder_args": ["-c:v", "h264_nvenc", "-preset", "p4", "-cq", "19", "-pix_fmt", "yuv420p"],
            "whisper_device": "cuda",
            "auto_disconnect_required": False,
            "unit_guard_alert": "Kaggle Cloud GPU kernel exits automatically after upload/download.",
            "preflight": preflight,
        }

    if emergency_local_override:
        if hw.get("h264_qsv_available"):
            return {
                "allowed": True,
                "tier": "tier3_emergency_local_qsv",
                "video_codec": "h264_qsv",
                "encoder_args": ["-c:v", "h264_qsv", "-preset", "medium", "-global_quality", "21", "-pix_fmt", "yuv420p"],
                "whisper_device": "cpu",
                "auto_disconnect_required": False,
                "unit_guard_alert": "Running locally via Intel QuickSync (h264_qsv) at BELOW_NORMAL priority.",
                "preflight": preflight,
            }
        if allow_cpu_fallback_when_override and hw["encoders"].get("libx264"):
            return {
                "allowed": True,
                "tier": "tier3_emergency_local_explicit_cpu",
                "video_codec": "libx264",
                "encoder_args": ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p"],
                "whisper_device": "cpu",
                "auto_disconnect_required": False,
                "unit_guard_alert": "Running explicit emergency local libx264 at BELOW_NORMAL priority.",
                "preflight": preflight,
            }
        raise RuntimeError(
            "Cloud GPU unavailable and Intel QuickSync (h264_qsv) not available on this machine. "
            "Silent CPU encoding is strictly forbidden."
        )

    raise RuntimeError(
        "PRE-FLIGHT CLOUD-GPU GATE BLOCKED: Colab NVIDIA GPU & Kaggle Backup are both offline, "
        "and emergency_local_override=False. Silent local CPU fallback is strictly forbidden! "
        "Connect Colab GPU via open_colab_browser_connection or pass emergency_local_override=True."
    )


def write_cloud_job_manifest(
    job_id: str,
    channel_key: str,
    clips: list[str],
    route: dict[str, Any],
    extra: dict[str, Any] | None = None,
) -> Path:
    """Write Drive-bridge ready cloud manifest for Colab/Kaggle execution."""
    manifest = {
        "schema_version": "12.0",
        "plugin": "slow-english-video-editor",
        "job_id": job_id,
        "channel_key": channel_key,
        "tier": route["tier"],
        "video_codec": route["video_codec"],
        "code_rescue_enabled": False,
        "dialogue_buffer_sec": 0.15,
        "clips": clips,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "extra": extra or {},
    }
    out = LOCAL_STUDIO_ROOT / "jobs" / job_id / "se_cloud_job_manifest.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    return out
