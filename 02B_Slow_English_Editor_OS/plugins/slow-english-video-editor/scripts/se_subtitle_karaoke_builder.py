"""Slow English A1-A2 Word-by-Word Karaoke Subtitle Builder (v12.0).

Uses `faster-whisper` for real word-level speech timing (with clean script alignment
fallback when processing synthetic tones or silent test clips), then delegates to
`overlays_slow_english/SE_09_karaoke_subtitle_engine.py` for `#FACC15` highlight ASS/SRT output.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

from hardware_gpu_detector import find_ffprobe, get_subprocess_priority_kwargs

SCRIPTS_DIR = Path(__file__).resolve().parent
PLUGIN_ROOT = SCRIPTS_DIR.parent
OVERLAYS_DIR = PLUGIN_ROOT / "overlays_slow_english"
if str(OVERLAYS_DIR) not in sys.path:
    sys.path.insert(0, str(OVERLAYS_DIR))

import SE_09_karaoke_subtitle_engine as karaoke_engine  # noqa: E402


def _probe_duration(media_path: Path) -> float:
    try:
        proc = subprocess.run(
            [find_ffprobe(), "-v", "error", "-show_entries", "format=duration", "-of", "json", str(media_path)],
            capture_output=True,
            text=True,
            timeout=15,
            **get_subprocess_priority_kwargs(),
        )
        return float((json.loads(proc.stdout or "{}").get("format") or {}).get("duration") or 0.0)
    except Exception:
        return 0.0


def extract_words_with_whisper(
    media_path: Path,
    model_size: str = "tiny.en",
    device: str = "cpu",
) -> tuple[list[dict[str, Any]], str]:
    """Run faster-whisper word_timestamps=True cleanly; returns (words, source_tag)."""
    try:
        from faster_whisper import WhisperModel  # type: ignore

        compute = "float16" if device == "cuda" else "int8"
        model = WhisperModel(model_size, device=device, compute_type=compute)
        segments, _info = model.transcribe(str(media_path), language="en", word_timestamps=True, vad_filter=True)
        words: list[dict[str, Any]] = []
        for seg in segments:
            if getattr(seg, "words", None):
                for w in seg.words:
                    txt = (w.word or "").strip()
                    if txt:
                        words.append({"word": txt, "start": float(w.start), "end": float(w.end)})
            else:
                txt = (seg.text or "").strip()
                if txt:
                    toks = txt.split()
                    step = max(0.08, (float(seg.end) - float(seg.start)) / max(1, len(toks)))
                    for i, tok in enumerate(toks):
                        words.append({
                            "word": tok,
                            "start": float(seg.start) + i * step,
                            "end": float(seg.start) + (i + 1) * step,
                        })
        return words, f"faster-whisper:{model_size}:{device}"
    except Exception as exc:
        return [], f"whisper_unavailable:{exc}"


def build_episode_karaoke_subtitles(
    media_path: str | Path,
    out_dir: str | Path,
    base_name: str = "episode_karaoke",
    fallback_transcript: str = "",
    whisper_model: str = "tiny.en",
    whisper_device: str = "cpu",
    prefer_fallback_transcript: bool = False,
) -> dict[str, Any]:
    """Generate spell-checked A1-A2 `.ass` (karaoke `#FACC15`) and `.srt` files."""
    mpath = Path(media_path)
    odir = Path(out_dir)
    odir.mkdir(parents=True, exist_ok=True)
    out_ass = odir / f"{base_name}.ass"
    out_srt = odir / f"{base_name}.srt"

    words: list[dict[str, Any]] = []
    source = "none"

    if not prefer_fallback_transcript and mpath.is_file():
        words, source = extract_words_with_whisper(mpath, model_size=whisper_model, device=whisper_device)

    if not words and fallback_transcript.strip():
        dur = _probe_duration(mpath) if mpath.is_file() else 10.0
        if dur <= 0.1:
            dur = max(4.0, len(fallback_transcript.split()) * 0.45)
        words = karaoke_engine.synthesize_timed_words_from_script(fallback_transcript, total_duration_sec=dur)
        source = "clean_transcript_alignment"

    if not words:
        return {
            "ok": False,
            "error": "No spoken words detected by Whisper and no fallback_transcript provided.",
            "source": source,
            "ass_path": "",
            "srt_path": "",
        }

    built = karaoke_engine.build_karaoke_ass_and_srt(
        words=words,
        out_ass=out_ass,
        out_srt=out_srt,
        dialogue_buffer_sec=0.15,
    )
    return {
        "ok": True,
        "source": source,
        **built,
    }
