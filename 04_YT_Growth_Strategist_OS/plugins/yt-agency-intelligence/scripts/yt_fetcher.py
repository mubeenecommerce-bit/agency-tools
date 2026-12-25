"""Tier-0 YouTube Data Fetcher (YouTube Data API v3 when key set, else zero-key yt_dlp + HTML sub/ad parser)."""

from __future__ import annotations

import base64
import json
import re
from datetime import datetime
from typing import Any

import requests
import yt_dlp

from env_loader import IMAGES_DIR, SNAPSHOTS_DIR, ensure_dirs, load_env


class _SilentLogger:
    def debug(self, msg: str) -> None:
        pass

    def warning(self, msg: str) -> None:
        pass

    def error(self, msg: str) -> None:
        pass


def _clean_channel_url(url: str) -> str:
    u = (url or "").strip().rstrip("/")
    if not u:
        return ""
    if u.endswith(("/videos", "/shorts", "/streams", "/playlists")):
        u = u.rsplit("/", 1)[0]
    return u


def _parse_human_number(text: str) -> int | None:
    if not text:
        return None
    s = text.lower().replace(",", "").strip()
    m = re.search(r"([0-9]+(?:\.[0-9]+)?)\s*(thousand|million|billion|k|m|b)?", s)
    if not m:
        return None
    val = float(m.group(1))
    unit = (m.group(2) or "").lower()
    mult = {"k": 1_000, "thousand": 1_000, "m": 1_000_000, "million": 1_000_000, "b": 1_000_000_000, "billion": 1_000_000_000}.get(unit, 1)
    return int(round(val * mult))


def fetch_channel_subs_and_ad_signal(channel_url: str, sample_video_id: str = "") -> dict[str, Any]:
    """Read real public subscriber count text + public ad-serving signal on a channel's video."""
    subs = None
    total_videos_hint = None
    try:
        r = requests.get(
            _clean_channel_url(channel_url),
            headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "en-US,en;q=0.9"},
            timeout=12,
        )
        t = r.text
        # Match pageHeaderViewModel accessibilityLabel first (avoids featured-channels shelf false matches)
        m_page = re.search(r'"accessibilityLabel":"([0-9][0-9.,]*\s*(?:thousand|million|billion|[KMB])?\s*subscribers?(?:,\s*[0-9,]+\s*videos?)?)"', t, re.I)
        m_hdr = re.search(r'"content":"([0-9][0-9.,]*\s*(?:thousand|million|billion|[KMB])?\s*subscribers?)"', t, re.I)
        m_acc = re.search(r'"subscriberCountText":\{"accessibility":\{"accessibilityData":\{"label":"([^"]+)"', t)
        sub_match = (m_page.group(1) if m_page else "") or (m_hdr.group(1) if m_hdr else "") or (m_acc.group(1) if m_acc else "")
        if sub_match:
            subs = _parse_human_number(sub_match)
        m_vid = re.search(r'"([0-9,]+)\s*videos?"', m_page.group(1) if m_page else "", re.I) or re.search(r'"content":"([0-9,]+)\s*videos?"', t, re.I)
        if m_vid:
            total_videos_hint = _parse_human_number(m_vid.group(1))
        if not sample_video_id:
            vm = re.search(r'"videoId":"([A-Za-z0-9_-]{11})"', t)
            if vm:
                sample_video_id = vm.group(1)
    except Exception:
        pass

    ad_signal = None
    if sample_video_id:
        try:
            wt = requests.get(
                f"https://www.youtube.com/watch?v={sample_video_id}",
                headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "en-US,en;q=0.9"},
                timeout=12,
            ).text
            ad_signal = ('"adPlacements"' in wt) or ('"playerAds"' in wt) or ("yt_ad" in wt) or ('"isMonetizationEnabled":true' in wt)
        except Exception:
            ad_signal = None

    return {"subscribers": subs, "total_videos_hint": total_videos_hint, "ad_signal": ad_signal}


def _cache_image_b64(url: str, filename: str) -> str:
    if not url:
        return ""
    ensure_dirs()
    out = IMAGES_DIR / filename
    if not out.is_file():
        try:
            r = requests.get(url, timeout=12)
            if r.status_code == 200 and r.content:
                out.write_bytes(r.content)
        except Exception:
            return ""
    if not out.is_file():
        return ""
    ext = "png" if out.suffix.lower() == ".png" else "jpeg"
    return f"data:image/{ext};base64,{base64.b64encode(out.read_bytes()).decode('ascii')}"


def cache_video_images(video_id: str) -> dict[str, str]:
    thumb = _cache_image_b64(f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg", f"{video_id}_hq.jpg")
    frames = [
        _cache_image_b64(f"https://i.ytimg.com/vi/{video_id}/{n}.jpg", f"{video_id}_f{n}.jpg")
        for n in (1, 2, 3)
    ]
    return {"thumbnail_b64": thumb, "frames_b64": [f for f in frames if f]}


def _fetch_tab_entries(tab_url: str, limit: int = 30, is_short: bool = False) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    opts = {
        "quiet": True,
        "no_warnings": True,
        "logger": _SilentLogger(),
        "extract_flat": True,
        "skip_download": True,
        "playlistend": limit,
        "ignoreerrors": True,
    }
    meta: dict[str, Any] = {}
    items: list[dict[str, Any]] = []
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(tab_url, download=False)
        if not info:
            return meta, items
        thumbs = info.get("thumbnails") or []
        logo_url = ""
        for t in thumbs:
            if t.get("url") and ("yt3.googleusercontent" in t["url"] or "avatar" in str(t.get("id", "")).lower()):
                logo_url = t["url"]
        if not logo_url and thumbs:
            logo_url = thumbs[-1].get("url", "")
        meta = {
            "channel_id": info.get("channel_id") or info.get("id") or "",
            "channel_name": info.get("channel") or info.get("uploader") or info.get("title") or "",
            "handle": info.get("uploader_id") or "",
            "subscribers": info.get("channel_follower_count"),
            "description": (info.get("description") or "")[:400],
            "logo_url": logo_url,
            "channel_url": info.get("channel_url") or _clean_channel_url(tab_url),
        }
        for e in (info.get("entries") or []):
            if not e or not e.get("id"):
                continue
            vid = e["id"]
            dur = e.get("duration") or 0
            items.append({
                "video_id": vid,
                "url": f"https://www.youtube.com/watch?v={vid}",
                "title": e.get("title") or "",
                "views": int(e.get("view_count") or 0),
                "duration_sec": int(dur) if dur else 0,
                "is_short": bool(is_short or (dur and dur <= 62)),
                "upload_date": e.get("upload_date") or "",
                "likes": None,
                "comments": None,
                "tags": [],
                "description": "",
            })
    return meta, items


def _enrich_videos(videos: list[dict[str, Any]], max_enrich: int = 7) -> None:
    if not videos:
        return
    by_views = sorted(videos, key=lambda x: x.get("views", 0), reverse=True)
    picks: list[dict[str, Any]] = []
    seen: set[str] = set()
    for v in (by_views[:3] + by_views[-2:] + videos[:3]):
        vid = v["video_id"]
        if vid not in seen:
            seen.add(vid)
            picks.append(v)
        if len(picks) >= max_enrich:
            break

    opts = {"quiet": True, "no_warnings": True, "logger": _SilentLogger(), "skip_download": True, "ignoreerrors": True}
    with yt_dlp.YoutubeDL(opts) as ydl:
        for v in picks:
            try:
                d = ydl.extract_info(v["url"], download=False)
                if not d:
                    continue
                v["views"] = int(d.get("view_count") or v["views"] or 0)
                v["likes"] = d.get("like_count")
                v["comments"] = d.get("comment_count")
                v["upload_date"] = d.get("upload_date") or v["upload_date"]
                v["duration_sec"] = int(d.get("duration") or v["duration_sec"] or 0)
                v["tags"] = list(d.get("tags") or [])[:40]
                v["description"] = (d.get("description") or "")[:600]
                v["enriched"] = True
            except Exception:
                continue


def sync_channel(url: str, key: str, max_videos: int = 30, enrich_top: int = 7) -> dict[str, Any]:
    ensure_dirs()
    env = load_env()
    clean = _clean_channel_url(url)
    if not clean:
        raise ValueError(f"Channel '{key}' ka YouTube URL set nahi hai.")

    meta_v, long_vids = _fetch_tab_entries(f"{clean}/videos", limit=max_videos, is_short=False)
    meta_s, short_vids = _fetch_tab_entries(f"{clean}/shorts", limit=15, is_short=True)
    meta = meta_v if meta_v.get("channel_id") else meta_s
    seen: set[str] = set()
    merged: list[dict[str, Any]] = []
    for v in (long_vids + short_vids):
        if v["video_id"] not in seen:
            seen.add(v["video_id"])
            merged.append(v)
    _enrich_videos(merged, max_enrich=enrich_top)

    top_vid = merged[0]["video_id"] if merged else ""
    extra = fetch_channel_subs_and_ad_signal(clean, sample_video_id=top_vid)
    subs = meta.get("subscribers") or extra.get("subscribers")

    # Estimate long-form watch hours pool conservatively (assuming 35% avg retention on sampled long-form videos)
    long_watch_pool_hrs = round(
        sum((v.get("views", 0) * ((v.get("duration_sec") or 0) / 3600.0) * 0.35) for v in merged if not v.get("is_short")),
        1,
    )
    ypp_1k_met = (subs is not None and subs >= 1000)
    ypp_4k_signal = long_watch_pool_hrs >= 4000
    mon_status = (
        "Monetized (Ad Signal + 1K+ Subs)"
        if (extra.get("ad_signal") and ypp_1k_met)
        else ("YPP Eligible Signals (1K+ Subs & 4K+ Est. Watch Hrs)" if (ypp_1k_met and ypp_4k_signal) else ("Subs Ready (Need Watch Hours)" if ypp_1k_met else "Growing / Pre-1K Subs"))
    )

    data = {
        **meta,
        "subscribers": subs,
        "ad_signal": extra.get("ad_signal"),
        "est_watch_hours_pool": long_watch_pool_hrs,
        "monetization_status": mon_status,
        "total_views": None,
        "video_count": extra.get("total_videos_hint") or len(merged),
        "videos": merged,
        "source": "yt_dlp_plus_html_signals",
        "key": key,
        "fetched_at": datetime.now().isoformat(timespec="seconds"),
        "logo_b64": _cache_image_b64(meta.get("logo_url", ""), f"{key}_logo.jpg"),
    }

    snap_dir = SNAPSHOTS_DIR / key
    snap_dir.mkdir(parents=True, exist_ok=True)
    today = datetime.now().strftime("%Y-%m-%d")
    (snap_dir / f"{today}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    (snap_dir / "latest.json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return data


def load_latest_snapshot(key: str) -> dict[str, Any] | None:
    p = SNAPSHOTS_DIR / key / "latest.json"
    if not p.is_file():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return None
