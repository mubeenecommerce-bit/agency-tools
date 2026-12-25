"""100% Zero-API Local Video Forensics Engine for YT Growth Strategist v3.0.

Uses ONLY local tools:
- yt_dlp: metadata, thumbnails, top comments, auto-captions/subtitles, and analysis-only MP4
- ffmpeg / ffprobe: exact scene-cut detection, static-shot detection, silence detection, audio loudness, labeled keyframes
- YouTube auto-captions (fast) with local OpenAI Whisper fallback: word-by-word timestamps, WPM curve, repetition ratio
- PIL / cv2 / numpy: thumbnail visual forensics + labeled contact sheet grids (hook_grid.jpg, timeline_grid.jpg, flagged_grid.jpg)
"""

from __future__ import annotations

import base64
import json
import os
import re
import shutil
import subprocess
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
import requests
import yt_dlp
from PIL import Image, ImageDraw, ImageStat

from env_loader import ANALYSIS_DIR, VIDEO_CACHE_DIR, ensure_dirs


class _SilentLogger:
    def debug(self, msg: str) -> None:
        pass

    def warning(self, msg: str) -> None:
        pass

    def error(self, msg: str) -> None:
        pass


def check_local_tools() -> dict[str, Any]:
    """Verify local CLI tools and Python vision/audio libraries instantly (no heavy torch import)."""
    import importlib.util

    tools: dict[str, Any] = {
        "yt_dlp": importlib.util.find_spec("yt_dlp") is not None,
        "ffmpeg": bool(shutil.which("ffmpeg")),
        "ffprobe": bool(shutil.which("ffprobe")),
        "ffmpeg_path": shutil.which("ffmpeg") or "",
        "ffprobe_path": shutil.which("ffprobe") or "",
        "whisper": importlib.util.find_spec("whisper") is not None,
        "faster_whisper": importlib.util.find_spec("faster_whisper") is not None,
        "pillow": importlib.util.find_spec("PIL") is not None,
        "opencv": importlib.util.find_spec("cv2") is not None,
    }
    tools["ready_core"] = bool(tools["yt_dlp"] and tools["ffmpeg"] and tools["ffprobe"])
    return tools


def _fmt_ts(sec: float) -> str:
    sec = max(0, int(round(sec)))
    m, s = divmod(sec, 60)
    h, m = divmod(m, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def _img_to_b64(path: Path, max_w: int = 960, quality: int = 78) -> str:
    if not path.is_file():
        return ""
    try:
        with Image.open(path) as im:
            im = im.convert("RGB")
            if im.width > max_w:
                nh = int(im.height * (max_w / im.width))
                im = im.resize((max_w, nh), Image.Resampling.LANCZOS)
            from io import BytesIO
            buf = BytesIO()
            im.save(buf, format="JPEG", quality=quality)
            return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")
    except Exception:
        return ""


def analyze_thumbnail_metrics(thumb_path: Path) -> dict[str, Any]:
    """Compute objective thumbnail visual metrics using PIL & OpenCV/numpy."""
    if not thumb_path.is_file():
        return {"ok": False}
    try:
        with Image.open(thumb_path) as im:
            rgb = im.convert("RGB")
            w, h = rgb.size
            stat = ImageStat.Stat(rgb)
            mean_rgb = stat.mean
            std_rgb = stat.stddev
            brightness = round(0.299 * mean_rgb[0] + 0.587 * mean_rgb[1] + 0.114 * mean_rgb[2], 1)
            contrast = round(sum(std_rgb) / 3.0, 1)
            hsv = rgb.convert("HSV")
            saturation = round(ImageStat.Stat(hsv).mean[1], 1)
            arr_gray = np.asarray(rgb.convert("L"), dtype=np.float32)
            gx = np.abs(np.diff(arr_gray, axis=1))
            gy = np.abs(np.diff(arr_gray, axis=0))
            edge_density = round(float((gx.mean() + gy.mean()) / 2.0), 1)
            sharpness = round(float(np.var(np.diff(arr_gray, n=2, axis=1))), 1)

        flags: list[str] = []
        if brightness < 65:
            flags.append("Too Dark (mobile CTR risk)")
        elif brightness > 215:
            flags.append("Overexposed / Washed Out")
        if contrast < 42:
            flags.append("Low Contrast (weak subject pop)")
        if saturation < 48:
            flags.append("Low Color Pop (dull next to competitors)")
        if edge_density > 26:
            flags.append("High Visual Clutter (check text readability)")

        # Transparent 0-100 visual pop score
        b_pts = 25 if 95 <= brightness <= 185 else (18 if 70 <= brightness <= 205 else 10)
        c_pts = min(30, int(contrast * 0.48))
        s_pts = min(25, int(saturation * 0.25))
        e_pts = 20 if 8 <= edge_density <= 20 else 11
        pop_score = max(10, min(100, b_pts + c_pts + s_pts + e_pts))

        return {
            "ok": True,
            "width": w,
            "height": h,
            "brightness": brightness,
            "contrast": contrast,
            "saturation": saturation,
            "edge_density": edge_density,
            "sharpness": sharpness,
            "visual_pop_score": pop_score,
            "flags": flags,
        }
    except Exception as e:
        return {"ok": False, "error": str(e)}


def analyze_comments_forensics(comments_raw: list[dict[str, Any]]) -> dict[str, Any]:
    """Mine real audience comments as an honest analytics substitute."""
    if not comments_raw:
        return {
            "total_fetched": 0,
            "praise": [],
            "requests": [],
            "questions_confusion": [],
            "criticism": [],
            "top_keywords": [],
            "summary_note": "Comments disabled ya fetch nahi hue.",
        }

    praise_kw = ("love", "great", "amazing", "best", "helpful", "thank", "awesome", "cute", "good", "perfect", "beautiful", "clear")
    req_kw = ("please make", "next video", "more", "part 2", "part two", "can you", "wish", "request", "episode", "topic", "please do", "would love")
    q_kw = ("?", "what does", "how do", "why", "meaning", "explain", "confused", "understand", "which", "who is")
    crit_kw = ("boring", "slow", "fast", "ai", "weird", "glitch", "bad", "stop", "repetitive", "same", "loud", "quiet", "music", "robot", "wrong", "mistake", "hate", "annoying")
    stop = {"the", "and", "for", "that", "this", "with", "you", "your", "are", "was", "have", "very", "really", "from", "video", "story", "english", "please", "thank", "thanks", "love", "like", "just", "but", "not", "can", "will", "all", "one", "more"}

    praise, reqs, qs, crits = [], [], [], []
    words: Counter[str] = Counter()

    sorted_c = sorted(comments_raw, key=lambda x: int(x.get("like_count") or 0), reverse=True)
    for c in sorted_c[:120]:
        txt = re.sub(r"\s+", " ", str(c.get("text") or "")).strip()
        if len(txt) < 4:
            continue
        low = txt.lower()
        item = {"text": txt[:220], "likes": int(c.get("like_count") or 0), "author": str(c.get("author") or "")[:32]}
        if any(k in low for k in crit_kw):
            if len(crits) < 8:
                crits.append(item)
        if any(k in low for k in req_kw):
            if len(reqs) < 8:
                reqs.append(item)
        if any(k in low for k in q_kw):
            if len(qs) < 8:
                qs.append(item)
        if any(k in low for k in praise_kw):
            if len(praise) < 6:
                praise.append(item)
        for tok in re.findall(r"[a-zA-Z]{4,}", low):
            if tok not in stop:
                words[tok] += 1

    return {
        "total_fetched": len(comments_raw),
        "praise": praise,
        "requests": reqs,
        "questions_confusion": qs,
        "criticism": crits,
        "top_keywords": [{"word": w, "count": cnt} for w, cnt in words.most_common(12)],
        "summary_note": f"{len(comments_raw)} comments scanned — Requests: {len(reqs)}, Questions: {len(qs)}, Criticism/Drop signals: {len(crits)}.",
    }


def _parse_vtt_or_srt(path: Path) -> list[dict[str, Any]]:
    """Parse VTT/SRT subtitle file into compact timestamped segments."""
    if not path.is_file():
        return []
    raw = path.read_text(encoding="utf-8", errors="ignore")
    ts_re = re.compile(r"(\d{1,2}:)?(\d{2}):(\d{2})[.,](\d{3})\s*-->\s*(\d{1,2}:)?(\d{2}):(\d{2})[.,](\d{3})")

    def _to_sec(h: str | None, m: str, s: str, ms: str) -> float:
        return (int(h[:-1]) * 3600 if h else 0) + int(m) * 60 + int(s) + int(ms) / 1000.0

    segs: list[dict[str, Any]] = []
    lines = raw.splitlines()
    i = 0
    last_clean = ""
    while i < len(lines):
        m = ts_re.search(lines[i])
        if m:
            start = _to_sec(m.group(1), m.group(2), m.group(3), m.group(4))
            end = _to_sec(m.group(5), m.group(6), m.group(7), m.group(8))
            i += 1
            buf = []
            while i < len(lines) and lines[i].strip():
                t = re.sub(r"<[^>]+>", "", lines[i]).strip()
                t = t.replace("&amp;", "&").replace("&gt;", ">").replace("&lt;", "<").replace("&#39;", "'")
                if t and not t.isdigit():
                    buf.append(t)
                i += 1
            text = re.sub(r"\s+", " ", " ".join(buf)).strip()
            if text and text != last_clean:
                # Avoid YouTube auto-caption rolling duplicates
                if last_clean and text.startswith(last_clean):
                    text_new = text[len(last_clean):].strip()
                    last_clean = text
                    text = text_new
                else:
                    last_clean = text
                if text:
                    segs.append({"start": round(start, 2), "end": round(end, 2), "text": text})
        i += 1
    return segs


def _compute_transcript_metrics(segments: list[dict[str, Any]], duration_sec: float, source: str) -> dict[str, Any]:
    if not segments:
        return {
            "source": "none",
            "word_count": 0,
            "avg_wpm": 0,
            "hook_0_30s_text": "",
            "hook_0_30s_wpm": 0,
            "wpm_per_min": [],
            "avg_sentence_words": 0,
            "repetition_pct": 0.0,
            "segments": [],
        }
    full_text = " ".join(s["text"] for s in segments)
    words = re.findall(r"[A-Za-z0-9']+", full_text)
    total_w = len(words)
    dur_min = max(0.2, (duration_sec or segments[-1]["end"] or 60) / 60.0)
    avg_wpm = int(round(total_w / dur_min))

    hook_segs = [s for s in segments if s["start"] < 30.0]
    hook_text = " ".join(s["text"] for s in hook_segs).strip()
    hook_words = len(re.findall(r"[A-Za-z0-9']+", hook_text))
    hook_wpm = int(round(hook_words / 0.5)) if hook_words else 0

    buckets: dict[int, int] = {}
    for s in segments:
        mi = int(s["start"] // 60)
        buckets[mi] = buckets.get(mi, 0) + len(re.findall(r"[A-Za-z0-9']+", s["text"]))
    wpm_curve = [{"min": m, "label": f"{m}:00", "wpm": cnt} for m, cnt in sorted(buckets.items())[:25]]

    sents = [x.strip() for x in re.split(r"[.!?]+", full_text) if len(x.strip().split()) >= 2]
    avg_sent_w = round(sum(len(s.split()) for s in sents) / len(sents), 1) if sents else 0.0

    # 3-gram repetition ratio (spots robotic/looped AI scripts!)
    low_w = [w.lower() for w in words]
    trigrams = [" ".join(low_w[i:i + 3]) for i in range(max(0, len(low_w) - 2))]
    tri_counts = Counter(trigrams)
    repeated_tri = sum(c - 1 for c in tri_counts.values() if c > 1)
    rep_pct = round((repeated_tri / max(1, len(trigrams))) * 100.0, 1)

    return {
        "source": source,
        "word_count": total_w,
        "avg_wpm": avg_wpm,
        "hook_0_30s_text": hook_text[:650],
        "hook_0_30s_wpm": hook_wpm,
        "wpm_per_min": wpm_curve,
        "avg_sentence_words": avg_sent_w,
        "repetition_pct": rep_pct,
        "segments": segments[:180],  # compact cap
    }


def _run_whisper_local(media_path: Path, model_size: str = "tiny") -> list[dict[str, Any]]:
    try:
        import whisper  # type: ignore
        model = whisper.load_model(model_size)
        res = model.transcribe(str(media_path), fp16=False, verbose=False)
        out = []
        for s in (res.get("segments") or []):
            t = str(s.get("text") or "").strip()
            if t:
                out.append({"start": round(float(s.get("start") or 0), 2), "end": round(float(s.get("end") or 0), 2), "text": t})
        return out
    except Exception:
        return []


def _ffprobe_info(video_path: Path) -> dict[str, Any]:
    try:
        cmd = [
            "ffprobe", "-v", "quiet", "-print_format", "json",
            "-show_format", "-show_streams", str(video_path),
        ]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        info = json.loads(r.stdout or "{}")
        fmt = info.get("format") or {}
        vstream = next((s for s in (info.get("streams") or []) if s.get("codec_type") == "video"), {})
        astream = next((s for s in (info.get("streams") or []) if s.get("codec_type") == "audio"), {})
        fps_raw = vstream.get("r_frame_rate", "0/1")
        fps = 0.0
        if "/" in str(fps_raw):
            n, d = str(fps_raw).split("/", 1)
            fps = round(float(n) / max(1.0, float(d)), 2)
        return {
            "duration_sec": round(float(fmt.get("duration") or 0), 2),
            "size_mb": round(int(fmt.get("size") or 0) / (1024 * 1024), 2),
            "width": int(vstream.get("width") or 0),
            "height": int(vstream.get("height") or 0),
            "fps": fps,
            "audio_codec": astream.get("codec_name", ""),
            "sample_rate": int(astream.get("sample_rate") or 0),
        }
    except Exception:
        return {"duration_sec": 0.0}


def _detect_scene_cuts_ffmpeg(video_path: Path, duration_sec: float, threshold: float = 0.28) -> dict[str, Any]:
    """Measure real scene-cut timestamps & longest static shots using FFmpeg."""
    cuts: list[float] = []
    try:
        cmd = [
            "ffmpeg", "-hide_banner", "-i", str(video_path),
            "-filter:v", f"select='gt(scene,{threshold})',showinfo",
            "-f", "null", "-",
        ]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        for m in re.finditer(r"pts_time:([0-9]+(?:\.[0-9]+)?)", r.stderr or ""):
            t = round(float(m.group(1)), 2)
            if not cuts or (t - cuts[-1]) >= 0.4:
                cuts.append(t)
    except Exception:
        pass

    dur = max(1.0, duration_sec or (cuts[-1] if cuts else 60.0))
    bounds = [0.0] + [c for c in cuts if 0.3 < c < dur - 0.3] + [dur]
    shot_lengths = [round(bounds[i + 1] - bounds[i], 2) for i in range(len(bounds) - 1)]
    cuts_per_min = round((len(cuts) / dur) * 60.0, 1)
    avg_shot = round(sum(shot_lengths) / max(1, len(shot_lengths)), 2)
    longest_idx = int(np.argmax(shot_lengths)) if shot_lengths else 0
    longest_shot = shot_lengths[longest_idx] if shot_lengths else 0.0
    static_shots = [
        {"start": round(bounds[i], 1), "end": round(bounds[i + 1], 1), "dur_sec": shot_lengths[i]}
        for i in range(len(shot_lengths))
        if shot_lengths[i] >= 9.0
    ]
    static_shots.sort(key=lambda x: x["dur_sec"], reverse=True)

    return {
        "cut_count": len(cuts),
        "cut_timestamps": cuts[:150],
        "cuts_per_min": cuts_per_min,
        "avg_shot_sec": avg_shot,
        "longest_static_shot_sec": longest_shot,
        "longest_static_at": _fmt_ts(bounds[longest_idx]) if shot_lengths else "0:00",
        "flagged_static_shots": static_shots[:10],
    }


def _detect_silence_and_loudness(video_path: Path, duration_sec: float) -> dict[str, Any]:
    silences: list[dict[str, float]] = []
    mean_db = None
    max_db = None
    try:
        cmd = [
            "ffmpeg", "-hide_banner", "-i", str(video_path),
            "-af", "silencedetect=noise=-34dB:d=1.1,volumedetect",
            "-vn", "-f", "null", "-",
        ]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        stderr = r.stderr or ""
        cur_start: float | None = None
        for line in stderr.splitlines():
            ms = re.search(r"silence_start:\s*([0-9.]+)", line)
            me = re.search(r"silence_end:\s*([0-9.]+)\s*\|\s*silence_duration:\s*([0-9.]+)", line)
            if ms:
                cur_start = float(ms.group(1))
            elif me:
                end_t = float(me.group(1))
                dur_t = float(me.group(2))
                st_t = cur_start if cur_start is not None else max(0.0, end_t - dur_t)
                silences.append({"start": round(st_t, 2), "end": round(end_t, 2), "dur": round(dur_t, 2)})
                cur_start = None
        mm = re.search(r"mean_volume:\s*(-?[0-9.]+)\s*dB", stderr)
        mx = re.search(r"max_volume:\s*(-?[0-9.]+)\s*dB", stderr)
        if mm:
            mean_db = float(mm.group(1))
        if mx:
            max_db = float(mx.group(1))
    except Exception:
        pass

    tot_sil = round(sum(s["dur"] for s in silences), 1)
    dur = max(1.0, duration_sec or 1.0)
    return {
        "silence_count": len(silences),
        "total_silence_sec": tot_sil,
        "silence_pct": round((tot_sil / dur) * 100.0, 1),
        "silences": silences[:20],
        "mean_volume_db": mean_db,
        "max_volume_db": max_db,
        "clipping_risk": bool(max_db is not None and max_db >= -0.3),
    }


def _extract_frame(video_path: Path, ts_sec: float, out_path: Path, width: int = 420) -> bool:
    try:
        cmd = [
            "ffmpeg", "-y", "-ss", f"{max(0.0, ts_sec):.2f}", "-i", str(video_path),
            "-frames:v", "1", "-vf", f"scale={width}:-1", "-q:v", "4", str(out_path),
        ]
        subprocess.run(cmd, capture_output=True, timeout=25)
        return out_path.is_file()
    except Exception:
        return False


def _build_contact_grid(items: list[tuple[Path, str]], out_path: Path, cols: int = 2, tile_w: int = 420, tile_h: int = 236) -> bool:
    valid = [(p, lbl) for p, lbl in items if p.is_file()]
    if not valid:
        return False
    rows = (len(valid) + cols - 1) // cols
    canvas = Image.new("RGB", (cols * tile_w + (cols + 1) * 8, rows * tile_h + (rows + 1) * 8), (8, 12, 22))
    draw = ImageDraw.Draw(canvas)
    for idx, (fp, lbl) in enumerate(valid):
        r, c = divmod(idx, cols)
        x = 8 + c * (tile_w + 8)
        y = 8 + r * (tile_h + 8)
        try:
            with Image.open(fp) as im:
                im = im.convert("RGB").resize((tile_w, tile_h), Image.Resampling.LANCZOS)
                canvas.paste(im, (x, y))
        except Exception:
            continue
        # Label badge
        draw.rectangle([x + 6, y + 6, x + min(tile_w - 12, 10 + len(lbl) * 7), y + 28], fill=(0, 0, 0))
        draw.text((x + 12, y + 11), lbl, fill=(255, 220, 80))
    canvas.save(out_path, format="JPEG", quality=82)
    return True


def analyze_video_local(
    video_url: str,
    video_id: str,
    ownership: str = "ours",
    channel_name: str = "",
    force: bool = False,
    use_whisper: bool = False,
    keep_mp4: bool = False,
    skip_download: bool = False,
    max_comments: int = 80,
) -> dict[str, Any]:
    """Full 100% Zero-API local video forensics for one YouTube video."""
    ensure_dirs()
    cache_file = VIDEO_CACHE_DIR / f"{video_id}_local.json"
    if cache_file.is_file() and not force:
        try:
            cached = json.loads(cache_file.read_text(encoding="utf-8"))
            if cached.get("version") == 3:
                return cached
        except Exception:
            pass

    out_dir = ANALYSIS_DIR / video_id
    out_dir.mkdir(parents=True, exist_ok=True)
    frames_dir = out_dir / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)

    # 1. Fetch metadata, thumbnail, comments & auto-captions (NO API KEY)
    meta: dict[str, Any] = {}
    comments_raw: list[dict[str, Any]] = []
    info_opts = {
        "quiet": True,
        "no_warnings": True,
        "logger": _SilentLogger(),
        "skip_download": True,
        "getcomments": True,
        "extractor_args": {"youtube": {"max_comments": [str(max_comments), "all", "20", "0"]}},
        "writeautomaticsub": True,
        "writesubtitles": True,
        "subtitleslangs": ["en", "en-US", "en-GB"],
        "subtitlesformat": "vtt/srt",
        "outtmpl": str(out_dir / "subs.%(ext)s"),
        "ignoreerrors": True,
    }
    try:
        with yt_dlp.YoutubeDL(info_opts) as ydl:
            info = ydl.extract_info(video_url, download=True)
            if info:
                meta = {
                    "title": info.get("title") or "",
                    "views": int(info.get("view_count") or 0),
                    "likes": info.get("like_count"),
                    "comments_count": info.get("comment_count"),
                    "duration_sec": int(info.get("duration") or 0),
                    "upload_date": info.get("upload_date") or "",
                    "tags": list(info.get("tags") or [])[:30],
                    "description": (info.get("description") or "")[:800],
                    "channel": info.get("channel") or channel_name,
                }
                comments_raw = list(info.get("comments") or [])
    except Exception as e:
        meta["meta_error"] = str(e)

    # Save & analyze thumbnail
    thumb_path = out_dir / "thumb.jpg"
    if not thumb_path.is_file():
        for url_t in (f"https://i.ytimg.com/vi/{video_id}/maxresdefault.jpg", f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg"):
            try:
                rt = requests.get(url_t, timeout=10)
                if rt.status_code == 200 and len(rt.content) > 4000:
                    thumb_path.write_bytes(rt.content)
                    break
            except Exception:
                continue
    thumb_metrics = analyze_thumbnail_metrics(thumb_path)
    comments_forensics = analyze_comments_forensics(comments_raw)

    # Parse captions if downloaded
    sub_segs: list[dict[str, Any]] = []
    sub_src = "none"
    for ext in ("*.vtt", "*.srt"):
        files = sorted(out_dir.glob(ext))
        if files:
            sub_segs = _parse_vtt_or_srt(files[0])
            if sub_segs:
                sub_src = "youtube_captions"
                break

    # 2. Download analysis-only MP4 (<=480p for fast local FFmpeg/Whisper analysis)
    mp4_path = out_dir / "video.mp4"
    downloaded = mp4_path.is_file()
    dl_error = ""
    if not skip_download and not downloaded:
        dl_opts = {
            "quiet": True,
            "no_warnings": True,
            "logger": _SilentLogger(),
            "format": "best[height<=480][ext=mp4]/best[height<=720][ext=mp4]/worst[ext=mp4]/best",
            "outtmpl": str(mp4_path),
            "merge_output_format": "mp4",
            "ignoreerrors": False,
        }
        try:
            with yt_dlp.YoutubeDL(dl_opts) as ydl:
                ydl.download([video_url])
            downloaded = mp4_path.is_file()
        except Exception as e:
            dl_error = str(e)[:200]
            downloaded = False

    # 3. FFmpeg / FFprobe forensic analysis + Labeled Contact Sheets
    probe: dict[str, Any] = {}
    pacing: dict[str, Any] = {}
    audio: dict[str, Any] = {}
    hook_grid_path = out_dir / "hook_grid.jpg"
    timeline_grid_path = out_dir / "timeline_grid.jpg"
    flagged_grid_path = out_dir / "flagged_grid.jpg"
    extracted_frames: list[dict[str, Any]] = []

    if downloaded and mp4_path.is_file():
        probe = _ffprobe_info(mp4_path)
        dur = float(probe.get("duration_sec") or meta.get("duration_sec") or 60)
        pacing = _detect_scene_cuts_ffmpeg(mp4_path, dur)
        audio = _detect_silence_and_loudness(mp4_path, dur)

        # Hook frames (0:02, 0:08, 0:15, 0:25)
        hook_ts = [t for t in (2, 8, 15, 25) if t < dur]
        hook_items = []
        for idx, t in enumerate(hook_ts):
            fp = frames_dir / f"hook_{idx}.jpg"
            if _extract_frame(mp4_path, t, fp):
                hook_items.append((fp, f"HOOK {_fmt_ts(t)}"))
                extracted_frames.append({"role": "hook", "ts": t, "label": _fmt_ts(t), "path": str(fp)})
        _build_contact_grid(hook_items, hook_grid_path, cols=2)

        # Timeline frames (8 evenly spaced across full video)
        tl_count = 8
        tl_ts = [round((dur * (i + 0.5)) / tl_count, 1) for i in range(tl_count)]
        tl_items = []
        for idx, t in enumerate(tl_ts):
            fp = frames_dir / f"tl_{idx}.jpg"
            if _extract_frame(mp4_path, t, fp):
                tl_items.append((fp, f"TL {_fmt_ts(t)}"))
                extracted_frames.append({"role": "timeline", "ts": t, "label": _fmt_ts(t), "path": str(fp)})
        _build_contact_grid(tl_items, timeline_grid_path, cols=4, tile_w=320, tile_h=180)

        # Flagged static-shot frames (top 4 longest static shots!)
        flagged = (pacing.get("flagged_static_shots") or [])[:4]
        fl_items = []
        for idx, sh in enumerate(flagged):
            mid = (float(sh["start"]) + float(sh["end"])) / 2.0
            fp = frames_dir / f"static_{idx}.jpg"
            if _extract_frame(mp4_path, mid, fp):
                lbl = f"STATIC {int(sh['dur_sec'])}s @ {_fmt_ts(sh['start'])}"
                fl_items.append((fp, lbl))
                extracted_frames.append({"role": "flagged_static", "ts": round(mid, 1), "label": lbl, "path": str(fp)})
        if fl_items:
            _build_contact_grid(fl_items, flagged_grid_path, cols=2)

        # Whisper fallback if captions missing OR forced
        if (not sub_segs or use_whisper):
            w_segs = _run_whisper_local(mp4_path, model_size="tiny")
            if w_segs:
                sub_segs = w_segs
                sub_src = "local_whisper_tiny"

        # Clean up temporary competitor MP4 unless user passed --keep-mp4
        if not keep_mp4 and ownership != "ours":
            try:
                mp4_path.unlink(missing_ok=True)
            except Exception:
                pass
        elif not keep_mp4 and mp4_path.stat().st_size > 150 * 1024 * 1024:
            # Protect disk if an unusually huge file was downloaded
            mp4_path.unlink(missing_ok=True)
    else:
        # Fallback: fetch public YouTube storyboards/frames 1/2/3 if video download skipped/failed
        fb_items = []
        for n in (1, 2, 3):
            fp = frames_dir / f"yt_f{n}.jpg"
            if not fp.is_file():
                try:
                    rf = requests.get(f"https://i.ytimg.com/vi/{video_id}/{n}.jpg", timeout=8)
                    if rf.status_code == 200 and rf.content:
                        fp.write_bytes(rf.content)
                except Exception:
                    continue
            if fp.is_file():
                fb_items.append((fp, f"YT FRAME {n}"))
        if fb_items:
            _build_contact_grid(fb_items, timeline_grid_path, cols=3, tile_w=320, tile_h=180)

    dur_final = float(probe.get("duration_sec") or meta.get("duration_sec") or 0)
    transcript = _compute_transcript_metrics(sub_segs, dur_final, sub_src)

    # Objective measured warnings list
    measured_issues: list[str] = []
    if pacing.get("longest_static_shot_sec", 0) >= 12.0:
        measured_issues.append(f"Long Static Shot: {pacing['longest_static_shot_sec']}s @ {pacing.get('longest_static_at')} (risk of viewer drop)")
    if pacing.get("cuts_per_min", 0) and pacing["cuts_per_min"] < 5.0:
        measured_issues.append(f"Slow Visual Pacing: {pacing['cuts_per_min']} cuts/min (avg shot {pacing.get('avg_shot_sec')}s)")
    if audio.get("silence_pct", 0) >= 12.0:
        measured_issues.append(f"Excess Dead Air: {audio['silence_pct']}% silence ({audio.get('total_silence_sec')}s total)")
    if audio.get("clipping_risk"):
        measured_issues.append(f"Audio Clipping Risk: max peak {audio.get('max_volume_db')} dB")
    if transcript.get("repetition_pct", 0) >= 18.0:
        measured_issues.append(f"High Script Repetition: {transcript['repetition_pct']}% repeated 3-grams (YPP template risk)")
    for tf in (thumb_metrics.get("flags") or []):
        measured_issues.append(f"Thumbnail: {tf}")

    result: dict[str, Any] = {
        "version": 3,
        "video_id": video_id,
        "url": video_url,
        "ownership": ownership,
        "analyzed_at": datetime.now().isoformat(timespec="seconds"),
        "channel_name": meta.get("channel") or channel_name,
        "meta": meta,
        "downloaded_mp4": downloaded,
        "download_error": dl_error,
        "probe": probe,
        "pacing": pacing,
        "audio": audio,
        "transcript": transcript,
        "thumbnail": thumb_metrics,
        "comments": comments_forensics,
        "measured_issues": measured_issues,
        "assets": {
            "thumb_path": str(thumb_path) if thumb_path.is_file() else "",
            "hook_grid_path": str(hook_grid_path) if hook_grid_path.is_file() else "",
            "timeline_grid_path": str(timeline_grid_path) if timeline_grid_path.is_file() else "",
            "flagged_grid_path": str(flagged_grid_path) if flagged_grid_path.is_file() else "",
            "thumb_b64": _img_to_b64(thumb_path, max_w=640, quality=76),
            "frames": extracted_frames[:16],
        },
    }
    cache_file.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    return result


def get_cached_local_analysis(video_id: str) -> dict[str, Any] | None:
    p = VIDEO_CACHE_DIR / f"{video_id}_local.json"
    if not p.is_file():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return None
