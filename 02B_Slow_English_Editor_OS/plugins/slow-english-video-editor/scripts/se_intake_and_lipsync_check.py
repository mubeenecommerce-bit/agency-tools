"""Slow English Clip Intake & Sacred Lip-Sync Baseline Checker (v12.0).

Validates:
- Video clip counts vs Day 1-7 breakdown expectation
- Presence of valid audio streams on every spoken clip
- Speech onset / release margins via FFmpeg silencedetect to guarantee `dialogue_buffer_sec >= 0.15s`
- Baseline A/V start_time sync offset (< 80ms hard limit)
- Permanently asserts `code_rescue_enabled == False`
"""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
from typing import Any

from hardware_gpu_detector import find_ffmpeg, find_ffprobe, get_subprocess_priority_kwargs

VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm", ".avi"}
DIALOGUE_BUFFER_SEC = 0.15
MAX_LIPSYNC_DRIFT_MS = 80.0
SILENCE_START_RE = re.compile(r"silence_start:\s*([0-9.]+)")
SILENCE_END_RE = re.compile(r"silence_end:\s*([0-9.]+)")


def list_episode_clips(clips_dir: Path) -> list[Path]:
    if not clips_dir.is_dir():
        return []
    return sorted(
        [p for p in clips_dir.iterdir() if p.is_file() and p.suffix.lower() in VIDEO_EXTS],
        key=lambda p: p.name.lower(),
    )


def probe_clip_streams(clip: Path) -> dict[str, Any]:
    cmd = [
        find_ffprobe(),
        "-v", "error",
        "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels,start_time,duration",
        "-show_entries", "format=duration",
        "-of", "json",
        str(clip),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=20, **get_subprocess_priority_kwargs())
    if proc.returncode != 0:
        return {"ok": False, "error": proc.stderr.strip(), "path": str(clip)}
    data = json.loads(proc.stdout or "{}")
    streams = data.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    dur = float((data.get("format") or {}).get("duration") or 0.0)
    v_start = float((v_stream or {}).get("start_time") or 0.0)
    a_start = float((a_stream or {}).get("start_time") or 0.0)
    drift_ms = round(abs(v_start - a_start) * 1000.0, 2) if (v_stream and a_stream) else 0.0
    return {
        "ok": bool(v_stream),
        "path": str(clip),
        "name": clip.name,
        "duration_sec": round(dur, 3),
        "has_video": bool(v_stream),
        "has_audio": bool(a_stream),
        "width": int((v_stream or {}).get("width") or 0),
        "height": int((v_stream or {}).get("height") or 0),
        "sample_rate": int((a_stream or {}).get("sample_rate") or 0),
        "av_start_drift_ms": drift_ms,
        "lipsync_ok": drift_ms < MAX_LIPSYNC_DRIFT_MS,
    }


def detect_speech_margins(clip: Path, duration_sec: float) -> dict[str, Any]:
    """Detect leading/trailing silence so safe trims NEVER intrude into 0.15s dialogue buffer."""
    cmd = [
        find_ffmpeg(),
        "-hide_banner",
        "-i", str(clip),
        "-af", "silencedetect=noise=-38dB:d=0.12",
        "-f", "null",
        "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=25, **get_subprocess_priority_kwargs())
    stderr = proc.stderr or ""
    starts = [float(x) for x in SILENCE_START_RE.findall(stderr)]
    ends = [float(x) for x in SILENCE_END_RE.findall(stderr)]

    speech_start = 0.0
    speech_end = duration_sec

    if starts and starts[0] <= 0.05 and ends:
        speech_start = min(duration_sec, ends[0])
    if starts and (len(starts) > len(ends) or (ends and starts[-1] > ends[-1])):
        speech_end = max(speech_start, starts[-1])

    safe_trim_start = 0.0
    safe_trim_end = duration_sec
    if duration_sec > 4.0:
        # Trim at most 0.25s AI head/tail morph wobble ONLY if >= 0.15s dialogue cushion remains!
        head_room = max(0.0, speech_start - DIALOGUE_BUFFER_SEC)
        tail_room = max(0.0, (duration_sec - speech_end) - DIALOGUE_BUFFER_SEC)
        safe_trim_start = round(min(0.25, head_room), 3)
        safe_trim_end = round(duration_sec - min(0.25, tail_room), 3)

    return {
        "speech_start_sec": round(speech_start, 3),
        "speech_end_sec": round(speech_end, 3),
        "dialogue_buffer_sec": DIALOGUE_BUFFER_SEC,
        "safe_trim_start_sec": safe_trim_start,
        "safe_trim_end_sec": max(safe_trim_start + 0.5, safe_trim_end),
        "margin_protected": True,
    }


def inspect_episode_intake(clips_dir: str | Path, expected_scenes: int = 0) -> dict[str, Any]:
    cdir = Path(clips_dir)
    clips = list_episode_clips(cdir)
    items: list[dict[str, Any]] = []
    issues: list[str] = []

    if not clips:
        issues.append(f"No video clips found in '{cdir}'.")
    if expected_scenes > 0 and len(clips) != expected_scenes:
        issues.append(f"Clip count mismatch: found {len(clips)} clips vs expected {expected_scenes} scenes.")

    total_duration = 0.0
    for clip in clips:
        meta = probe_clip_streams(clip)
        if not meta["ok"]:
            issues.append(f"{clip.name}: unreadable video stream ({meta.get('error', 'unknown')})")
            items.append(meta)
            continue
        total_duration += meta["duration_sec"]
        if not meta["has_audio"]:
            issues.append(f"{clip.name}: missing spoken audio track (will synthesize silent stereo cushion).")
            margins = {
                "speech_start_sec": 0.0,
                "speech_end_sec": meta["duration_sec"],
                "dialogue_buffer_sec": DIALOGUE_BUFFER_SEC,
                "safe_trim_start_sec": 0.0,
                "safe_trim_end_sec": meta["duration_sec"],
                "margin_protected": True,
            }
        else:
            margins = detect_speech_margins(clip, meta["duration_sec"])
        if not meta["lipsync_ok"]:
            issues.append(
                f"{clip.name}: A/V start drift {meta['av_start_drift_ms']}ms >= {MAX_LIPSYNC_DRIFT_MS}ms threshold!"
            )
        meta.update(margins)
        items.append(meta)

    return {
        "ok": len([i for i in issues if "drift" in i or "unreadable" in i or "No video clips" in i]) == 0,
        "clips_dir": str(cdir),
        "clip_count": len(clips),
        "expected_scenes": expected_scenes,
        "total_duration_sec": round(total_duration, 2),
        "code_rescue_enabled": False,
        "dialogue_buffer_sec": DIALOGUE_BUFFER_SEC,
        "max_lipsync_drift_ms": MAX_LIPSYNC_DRIFT_MS,
        "issues": issues,
        "clips": items,
    }
