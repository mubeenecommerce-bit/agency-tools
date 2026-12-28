"""Hardware GPU Encoder Detector for Slow English Video Editor v12.0.

Detects available FFmpeg hardware encoders (`h264_qsv`, `h264_nvenc`, `h264_amf`,
`h264_mf`, `libx264`) and provides Windows BELOW_NORMAL subprocess priority flags
to keep 16 GB laptops responsive during emergency local renders.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from typing import Any

BELOW_NORMAL_PRIORITY_CLASS = 0x00004000


def find_ffmpeg() -> str:
    return shutil.which("ffmpeg") or "ffmpeg"


def find_ffprobe() -> str:
    return shutil.which("ffprobe") or "ffprobe"


def get_subprocess_priority_kwargs() -> dict[str, Any]:
    if os.name == "nt":
        return {"creationflags": BELOW_NORMAL_PRIORITY_CLASS}
    return {}


def detect_hardware_encoders() -> dict[str, Any]:
    ffmpeg_bin = find_ffmpeg()
    available: dict[str, bool] = {
        "h264_qsv": False,
        "h264_nvenc": False,
        "h264_amf": False,
        "h264_mf": False,
        "libx264": False,
    }
    error = ""
    try:
        proc = subprocess.run(
            [ffmpeg_bin, "-hide_banner", "-encoders"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        out = (proc.stdout or "") + "\n" + (proc.stderr or "")
        for enc in list(available.keys()):
            if f" {enc} " in out or f" {enc}\n" in out:
                available[enc] = True
    except Exception as exc:
        error = str(exc)

    preferred_local_gpu = "none"
    for cand in ("h264_qsv", "h264_nvenc", "h264_amf", "h264_mf"):
        if available.get(cand):
            preferred_local_gpu = cand
            break

    return {
        "ffmpeg_path": ffmpeg_bin,
        "ffprobe_path": find_ffprobe(),
        "encoders": available,
        "h264_qsv_available": available["h264_qsv"],
        "preferred_local_gpu": preferred_local_gpu,
        "below_normal_priority": os.name == "nt",
        "error": error,
    }


if __name__ == "__main__":
    print(json.dumps(detect_hardware_encoders(), indent=2))
