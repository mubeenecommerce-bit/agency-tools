#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
===============================================================================
  4-LAYER "NEVER-STUCK" YOUTUBE CHANNEL & TRANSCRIPT ENGINE (yt_4layer_fetch.py)
  Zero-API-Key · Read-Only · Multi-Layer Automatic Fallback

  Layer 1 (Fastest Clean Transcripts):
    - Channel latest N videos via yt-dlp flat-playlist / YouTube RSS feed
    - Timestamped paginated transcripts via youtube-transcript-api (jkawamoto layer)
  Layer 2 (Rate-Limit & Auto-Caption Backup):
    - yt-dlp subtitle / automatic-caption JSON3/VTT extractor (no video download!)
  Layer 3 (No-Captions Audio Failsafe):
    - yt-dlp lightweight audio stream -> local faster-whisper speech-to-text
      (auto-cleans temp audio immediately)

  Usage:
    python yt_4layer_fetch.py --input "https://www.youtube.com/@ChannelName" --max-videos 4
    python yt_4layer_fetch.py --input "https://youtu.be/abc123 https://youtu.be/def456" --json
===============================================================================
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import tempfile
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass


VIDEO_ID_RE = re.compile(
    r"(?:youtu\.be/|youtube\.com/(?:watch\?v=|shorts/|embed/|live/))([A-Za-z0-9_-]{11})"
)
BARE_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")


def extract_video_id(url_or_id: str) -> str | None:
    s = (url_or_id or "").strip()
    if BARE_ID_RE.match(s):
        return s
    m = VIDEO_ID_RE.search(s)
    return m.group(1) if m else None


def is_channel_or_playlist_url(u: str) -> bool:
    s = (u or "").strip().lower()
    if extract_video_id(u):
        return False
    return any(k in s for k in ("youtube.com/@", "youtube.com/channel/", "youtube.com/c/", "youtube.com/user/", "list="))


def _fmt_ts(seconds: float) -> str:
    sec = max(0, int(round(float(seconds or 0))))
    m, s = divmod(sec, 60)
    h, m = divmod(m, 60)
    return f"{h:02d}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


# -----------------------------------------------------------------------------
# CHANNEL DISCOVERY (yt-dlp flat-playlist -> RSS fallback)
# -----------------------------------------------------------------------------
def list_channel_videos(channel_url: str, max_videos: int = 4) -> list[dict[str, Any]]:
    url = (channel_url or "").strip()
    if not url:
        return []
    target_url = url
    if "youtube.com/" in url.lower() and not any(
        x in url.lower() for x in ("/videos", "/shorts", "/streams", "watch?v=", "list=")
    ):
        target_url = url.rstrip("/") + "/videos"

    # Primary: yt_dlp extract_flat (zero download, fast metadata)
    try:
        import yt_dlp  # type: ignore

        ydl_opts = {
            "quiet": True,
            "no_warnings": True,
            "extract_flat": True,
            "playlistend": max(1, min(15, int(max_videos or 4))),
            "skip_download": True,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(target_url, download=False)
            entries = info.get("entries") or []
            out: list[dict[str, Any]] = []
            ch_name = info.get("channel") or info.get("uploader") or info.get("title") or ""
            for e in entries:
                if not e:
                    continue
                vid = e.get("id") or extract_video_id(e.get("url") or "")
                if not vid or len(str(vid)) != 11:
                    continue
                out.append({
                    "video_id": str(vid),
                    "url": f"https://www.youtube.com/watch?v={vid}",
                    "title": e.get("title") or f"Video {vid}",
                    "duration": e.get("duration") or 0,
                    "view_count": e.get("view_count") or 0,
                    "channel": ch_name,
                    "discovery_source": "yt_dlp_flat",
                })
                if len(out) >= max_videos:
                    break
            if out:
                return out
    except Exception:
        pass

    # Fallback: YouTube Channel ID -> Official Atom RSS feed
    m_ch = re.search(r"youtube\.com/channel/(UC[A-Za-z0-9_-]{20,})", url)
    if m_ch:
        rss_url = f"https://www.youtube.com/feeds/videos.xml?channel_id={m_ch.group(1)}"
        try:
            xml_bytes = urllib.request.urlopen(rss_url, timeout=10).read()
            root = ET.fromstring(xml_bytes)
            ns = {"atom": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}
            ch_title_el = root.find("atom:title", ns)
            ch_name = ch_title_el.text if ch_title_el is not None else ""
            out = []
            for entry in root.findall("atom:entry", ns)[:max_videos]:
                vid_el = entry.find("yt:videoId", ns)
                tit_el = entry.find("atom:title", ns)
                if vid_el is not None and vid_el.text:
                    vid = vid_el.text.strip()
                    out.append({
                        "video_id": vid,
                        "url": f"https://www.youtube.com/watch?v={vid}",
                        "title": (tit_el.text or "").strip() if tit_el is not None else vid,
                        "duration": 0,
                        "view_count": 0,
                        "channel": ch_name,
                        "discovery_source": "youtube_rss",
                    })
            return out
        except Exception:
            pass
    return []


# -----------------------------------------------------------------------------
# LAYER 1: youtube-transcript-api (Fastest, Zero Download, Language Fallback)
# -----------------------------------------------------------------------------
def _fetch_layer1_transcript_api(video_id: str, langs: list[str]) -> dict[str, Any] | None:
    try:
        from youtube_transcript_api import YouTubeTranscriptApi  # type: ignore

        segments_raw: list[dict[str, Any]] = []
        used_lang = "en"

        # Support both v1.x instance API (.fetch / .list) and legacy static API (.get_transcript)
        if hasattr(YouTubeTranscriptApi, "fetch"):
            api = YouTubeTranscriptApi()
            try:
                fetched = api.fetch(video_id, languages=langs)
                used_lang = getattr(fetched, "language_code", "en") or "en"
                for snippet in fetched:
                    segments_raw.append({
                        "start": float(getattr(snippet, "start", 0.0)),
                        "duration": float(getattr(snippet, "duration", 0.0)),
                        "text": str(getattr(snippet, "text", "")).strip(),
                    })
            except Exception:
                tlist = api.list(video_id)
                first_tr = next(iter(tlist), None)
                if first_tr is not None:
                    fetched = first_tr.fetch()
                    used_lang = getattr(fetched, "language_code", "auto") or "auto"
                    for snippet in fetched:
                        segments_raw.append({
                            "start": float(getattr(snippet, "start", 0.0)),
                            "duration": float(getattr(snippet, "duration", 0.0)),
                            "text": str(getattr(snippet, "text", "")).strip(),
                        })
        else:
            raw = YouTubeTranscriptApi.get_transcript(video_id, languages=langs)
            for r in raw:
                segments_raw.append({
                    "start": float(r.get("start", 0.0)),
                    "duration": float(r.get("duration", 0.0)),
                    "text": str(r.get("text", "")).strip(),
                })

        segments = [s for s in segments_raw if s["text"]]
        if not segments:
            return None
        return {
            "layer": "Layer 1 (youtube-transcript-api / jkawamoto)",
            "language": used_lang,
            "segments": segments,
        }
    except Exception:
        return None


# -----------------------------------------------------------------------------
# LAYER 2: yt-dlp Subtitles & Auto-Captions (No Video Download!)
# -----------------------------------------------------------------------------
def _fetch_layer2_ytdlp_captions(video_id: str, langs: list[str]) -> dict[str, Any] | None:
    try:
        import yt_dlp  # type: ignore

        url = f"https://www.youtube.com/watch?v={video_id}"
        ydl_opts = {
            "quiet": True,
            "no_warnings": True,
            "skip_download": True,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            subs = info.get("subtitles") or {}
            autos = info.get("automatic_captions") or {}

            chosen_tracks = None
            chosen_lang = ""
            source_kind = "manual"
            for l in langs + list(subs.keys()) + list(autos.keys()):
                if l in subs and subs[l]:
                    chosen_tracks = subs[l]
                    chosen_lang = l
                    source_kind = "manual"
                    break
                if l in autos and autos[l]:
                    chosen_tracks = autos[l]
                    chosen_lang = l
                    source_kind = "auto"
                    break

            if not chosen_tracks:
                return None

            # Prefer json3 track for exact clean timestamps
            json3_url = ""
            for tr in chosen_tracks:
                if tr.get("ext") == "json3" and tr.get("url"):
                    json3_url = tr["url"]
                    break
            if not json3_url:
                json3_url = chosen_tracks[0].get("url") or ""
            if not json3_url:
                return None

            raw_body = urllib.request.urlopen(json3_url, timeout=15).read().decode("utf-8", "replace")
            segments: list[dict[str, Any]] = []
            if raw_body.lstrip().startswith("{"):
                data = json.loads(raw_body)
                for ev in data.get("events") or []:
                    segs = ev.get("segs") or []
                    txt = "".join(str(x.get("utf8", "")) for x in segs).replace("\n", " ").strip()
                    if txt:
                        segments.append({
                            "start": round(float(ev.get("tStartMs", 0)) / 1000.0, 2),
                            "duration": round(float(ev.get("dDurationMs", 0)) / 1000.0, 2),
                            "text": re.sub(r"\s+", " ", txt),
                        })
            else:
                # Basic VTT/XML text cleanup fallback
                lines = []
                for ln in raw_body.splitlines():
                    s = ln.strip()
                    if not s or s.startswith("WEBVTT") or "-->" in s or s.isdigit():
                        continue
                    clean = re.sub(r"<[^>]+>", "", s).strip()
                    if clean and (not lines or lines[-1] != clean):
                        lines.append(clean)
                segments = [{"start": float(i * 5), "duration": 5.0, "text": t} for i, t in enumerate(lines)]

            if not segments:
                return None
            return {
                "layer": f"Layer 2 (yt-dlp {source_kind} captions)",
                "language": chosen_lang,
                "title": info.get("title") or "",
                "duration": info.get("duration") or 0,
                "channel": info.get("channel") or info.get("uploader") or "",
                "view_count": info.get("view_count") or 0,
                "segments": segments,
            }
    except Exception:
        return None


# -----------------------------------------------------------------------------
# LAYER 3: Local faster-whisper Audio Failsafe (When Captions Are Disabled!)
# -----------------------------------------------------------------------------
def _fetch_layer3_whisper_failsafe(video_id: str, max_audio_minutes: int = 25) -> dict[str, Any] | None:
    tmp_dir = Path(tempfile.mkdtemp(prefix="yt_layer3_"))
    try:
        import yt_dlp  # type: ignore
        from faster_whisper import WhisperModel  # type: ignore

        url = f"https://www.youtube.com/watch?v={video_id}"
        out_tmpl = str(tmp_dir / f"{video_id}.%(ext)s")
        ydl_opts = {
            "quiet": True,
            "no_warnings": True,
            "format": "worstaudio/bestaudio",
            "outtmpl": out_tmpl,
            "noplaylist": True,
        }
        title = ""
        duration = 0
        channel = ""
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            title = info.get("title") or ""
            duration = int(info.get("duration") or 0)
            channel = info.get("channel") or info.get("uploader") or ""
            if duration and duration > max_audio_minutes * 60:
                return None

        audio_files = list(tmp_dir.glob(f"{video_id}.*"))
        if not audio_files:
            return None

        model = WhisperModel("tiny.en", device="cpu", compute_type="int8")
        segs_iter, tr_info = model.transcribe(str(audio_files[0]), vad_filter=True)
        segments = []
        for seg in segs_iter:
            txt = (seg.text or "").strip()
            if txt:
                segments.append({
                    "start": round(float(seg.start), 2),
                    "duration": round(float(seg.end - seg.start), 2),
                    "text": txt,
                })
        if not segments:
            return None
        return {
            "layer": "Layer 3 (faster-whisper audio failsafe)",
            "language": getattr(tr_info, "language", "en") or "en",
            "title": title,
            "duration": duration,
            "channel": channel,
            "segments": segments,
        }
    except Exception:
        return None
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def fetch_video_metadata_quick(video_id: str) -> dict[str, Any]:
    try:
        import yt_dlp  # type: ignore

        with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True, "skip_download": True}) as ydl:
            info = ydl.extract_info(f"https://www.youtube.com/watch?v={video_id}", download=False)
            return {
                "title": info.get("title") or f"Video {video_id}",
                "duration": info.get("duration") or 0,
                "channel": info.get("channel") or info.get("uploader") or "",
                "view_count": info.get("view_count") or 0,
            }
    except Exception:
        return {"title": f"Video {video_id}", "duration": 0, "channel": "", "view_count": 0}


def fetch_single_video_4layer(
    video_id: str,
    seed_meta: dict[str, Any] | None = None,
    langs: list[str] | None = None,
    allow_whisper: bool = True,
    max_chars: int = 18000,
) -> dict[str, Any]:
    pref_langs = langs or ["en", "en-US", "en-GB", "hi", "ur"]
    meta = dict(seed_meta or {})
    if not meta.get("title") or meta.get("title") == f"Video {video_id}":
        meta.update(fetch_video_metadata_quick(video_id))

    res = _fetch_layer1_transcript_api(video_id, pref_langs)
    if not res:
        res = _fetch_layer2_ytdlp_captions(video_id, pref_langs)
    if not res and allow_whisper:
        res = _fetch_layer3_whisper_failsafe(video_id)

    if not res:
        return {
            "ok": False,
            "video_id": video_id,
            "url": f"https://www.youtube.com/watch?v={video_id}",
            "title": meta.get("title") or f"Video {video_id}",
            "channel": meta.get("channel") or "",
            "duration": meta.get("duration") or 0,
            "view_count": meta.get("view_count") or 0,
            "layer": "FAILED_ALL_LAYERS",
            "error": "Transcript unavailable across Layer 1, Layer 2, and Layer 3.",
            "word_count": 0,
            "hook_30s": "",
            "transcript_timestamped": "",
            "transcript_plain": "",
        }

    segs = res["segments"]
    hook_parts = [s["text"] for s in segs if float(s.get("start", 0)) <= 35.0]
    ts_lines = [f"[{_fmt_ts(s['start'])}] {s['text']}" for s in segs]
    plain_text = re.sub(r"\s+", " ", " ".join(s["text"] for s in segs)).strip()
    ts_joined = "\n".join(ts_lines)
    truncated = False
    if max_chars and len(ts_joined) > max_chars:
        ts_joined = ts_joined[:max_chars] + "\n... [PAGINATED / TRUNCATED FOR CONTEXT SAFETY]"
        truncated = True
    words = len(plain_text.split())
    dur = int(res.get("duration") or meta.get("duration") or (segs[-1]["start"] + segs[-1].get("duration", 4)))
    wpm = round((words / max(1.0, dur / 60.0)), 1) if dur > 0 else 0.0

    return {
        "ok": True,
        "video_id": video_id,
        "url": f"https://www.youtube.com/watch?v={video_id}",
        "title": res.get("title") or meta.get("title") or f"Video {video_id}",
        "channel": res.get("channel") or meta.get("channel") or "",
        "duration": dur,
        "duration_label": _fmt_ts(dur),
        "view_count": res.get("view_count") or meta.get("view_count") or 0,
        "layer": res["layer"],
        "language": res.get("language", "en"),
        "segments_count": len(segs),
        "word_count": words,
        "estimated_wpm": wpm,
        "truncated": truncated,
        "hook_30s": " ".join(hook_parts).strip(),
        "transcript_timestamped": ts_joined,
        "transcript_plain": plain_text[:max_chars] if max_chars else plain_text,
    }


def run_4layer_pipeline(
    raw_input: str,
    max_videos: int = 4,
    allow_whisper: bool = True,
    max_chars_per_video: int = 16000,
) -> dict[str, Any]:
    tokens = [t.strip() for t in re.split(r"[\s,]+", (raw_input or "").strip()) if t.strip()]
    if not tokens:
        return {"ok": False, "error": "Please provide a YouTube channel URL or 1-6 video URLs.", "videos": []}

    targets: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for tok in tokens:
        vid = extract_video_id(tok)
        if vid:
            if vid not in seen_ids:
                seen_ids.add(vid)
                targets.append({"video_id": vid, "url": f"https://www.youtube.com/watch?v={vid}"})
        elif is_channel_or_playlist_url(tok) or tok.startswith("@"):
            ch_url = f"https://www.youtube.com/{tok}" if tok.startswith("@") else tok
            discovered = list_channel_videos(ch_url, max_videos=max_videos)
            for d in discovered:
                if d["video_id"] not in seen_ids:
                    seen_ids.add(d["video_id"])
                    targets.append(d)

    targets = targets[: max(1, min(10, int(max_videos or 4)))]
    if not targets:
        return {"ok": False, "error": "Could not resolve any YouTube video IDs from input.", "videos": []}

    results = [
        fetch_single_video_4layer(
            t["video_id"],
            seed_meta=t,
            allow_whisper=allow_whisper,
            max_chars=max_chars_per_video,
        )
        for t in targets
    ]
    ok_cnt = sum(1 for r in results if r.get("ok"))
    return {
        "ok": ok_cnt > 0,
        "requested_count": len(targets),
        "succeeded_count": ok_cnt,
        "videos": results,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="4-Layer Never-Stuck YouTube Channel & Transcript Engine")
    ap.add_argument("--input", required=True, help="Channel URL (@handle / /videos) or space-separated video URLs")
    ap.add_argument("--max-videos", type=int, default=4, help="Max videos to fetch from a channel (default: 4)")
    ap.add_argument("--no-whisper", action="store_true", help="Disable Layer 3 faster-whisper audio fallback")
    ap.add_argument("--max-chars", type=int, default=16000, help="Max transcript chars per video")
    ap.add_argument("--out", default="", help="Optional JSON output file path")
    ap.add_argument("--json", action="store_true", help="Print full JSON to stdout")
    args = ap.parse_args()

    payload = run_4layer_pipeline(
        raw_input=args.input,
        max_videos=args.max_videos,
        allow_whisper=not args.no_whisper,
        max_chars_per_video=args.max_chars,
    )
    if args.out:
        out_p = Path(args.out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"[4-LAYER YOUTUBE] Succeeded: {payload.get('succeeded_count', 0)}/{payload.get('requested_count', 0)}")
        for v in payload.get("videos", []):
            print(f"  - [{v.get('layer')}] {v.get('title')} ({v.get('duration_label', '00:00')} | {v.get('word_count')}w | ~{v.get('estimated_wpm', 0)} WPM)")
            if v.get("hook_30s"):
                print(f"    Hook 0-30s: {v['hook_30s'][:180]}...")
    return 0 if payload.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
