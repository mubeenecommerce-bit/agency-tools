"""Hardware GPU & Encoder Detector for Faceless Editor Studio v12.0.

Detects available H.264 encoders (`h264_nvenc`, `h264_qsv`, `h264_amf`, `h264_mf`, `libx264`),
enforces Windows `BELOW_NORMAL_PRIORITY_CLASS` (`0x00004000`), and caps local threads to 4
so the 16 GB Intel i7-1185G7 laptop never stalls during emergency QuickSync overrides.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from typing import Any

BELOW_NORMAL_PRIORITY_CLASS = 0x00004000
MAX_LOCAL_THREADS = 4


def find_ffmpeg() -> str:
    return shutil.which("ffmpeg") or "ffmpeg"


def find_ffprobe() -> str:
    return shutil.which("ffprobe") or "ffprobe"


def _probe_encoder_usable(ffmpeg_bin: str, encoder: str) -> bool:
    """Quick 1-frame null test to prove hardware encoder actually initializes on this machine."""
    try:
        cmd = [
            ffmpeg_bin, "-hide_banner", "-loglevel", "error",
            "-f", "lavfi", "-i", "color=c=0x101824:s=320x180:d=0.1:r=10",
            "-frames:v", "1", "-c:v", encoder, "-f", "null", "-",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=8)
        return res.returncode == 0
    except Exception:
        return False


def detect_hardware_encoders(run_live_probe: bool = False) -> dict[str, Any]:
    ffmpeg_bin = find_ffmpeg()
    listed: list[str] = []
    try:
        out = subprocess.run(
            [ffmpeg_bin, "-hide_banner", "-encoders"],
            capture_output=True, text=True, timeout=8,
        ).stdout
        for enc in ("h264_nvenc", "h264_qsv", "h264_amf", "h264_mf", "libx264"):
            if enc in out:
                listed.append(enc)
    except Exception:
        listed = ["libx264"]

    usable: list[str] = []
    if run_live_probe:
        for enc in listed:
            if _probe_encoder_usable(ffmpeg_bin, enc):
                usable.append(enc)
    else:
        usable = list(listed)

    preferred = "libx264"
    for candidate in ("h264_nvenc", "h264_qsv", "h264_amf", "h264_mf", "libx264"):
        if candidate in usable:
            preferred = candidate
            break

    cpu_count = os.cpu_count() or 4
    safe_threads = min(MAX_LOCAL_THREADS, max(2, cpu_count // 2))
    return {
        "ffmpeg_path": ffmpeg_bin,
        "ffprobe_path": find_ffprobe(),
        "listed_encoders": listed,
        "usable_encoders": usable,
        "recommended_local_encoder": preferred,
        "qsv_available": "h264_qsv" in usable,
        "nvenc_available": "h264_nvenc" in usable,
        "amf_available": "h264_amf" in usable,
        "windows_priority_flag": BELOW_NORMAL_PRIORITY_CLASS if sys.platform == "win32" else 0,
        "max_local_threads": safe_threads,
    }


def build_local_ffmpeg_video_args(encoder: str = "auto", crf: int = 20) -> list[str]:
    info = detect_hardware_encoders(run_live_probe=(encoder == "auto"))
    enc = info["recommended_local_encoder"] if encoder == "auto" else encoder
    threads = str(info["max_local_threads"])
    if enc == "h264_nvenc":
        return ["-c:v", "h264_nvenc", "-preset", "p4", "-cq", str(crf), "-pix_fmt", "yuv420p"]
    if enc == "h264_qsv":
        return ["-c:v", "h264_qsv", "-global_quality", str(crf + 2), "-look_ahead", "0", "-pix_fmt", "nv12", "-threads", threads]
    if enc == "h264_amf":
        return ["-c:v", "h264_amf", "-quality", "balanced", "-pix_fmt", "yuv420p", "-threads", threads]
    if enc == "h264_mf":
        return ["-c:v", "h264_mf", "-b:v", "8M", "-pix_fmt", "nv12", "-threads", threads]
    return ["-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf), "-pix_fmt", "yuv420p", "-threads", threads]


def subprocess_creationflags() -> int:
    return BELOW_NORMAL_PRIORITY_CLASS if sys.platform == "win32" else 0


if __name__ == "__main__":
    print(json.dumps(detect_hardware_encoders(run_live_probe=True), indent=2))
