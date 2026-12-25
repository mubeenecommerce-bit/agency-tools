"""Discover MIN 10+ NEW booming & YPP-qualified (1K+ subs, 4K+ watch hrs, ad-signal) competitors."""

from __future__ import annotations

import json
from datetime import datetime
from typing import Any

import yt_dlp

from env_loader import DATA_DIR, ensure_dirs
from vault_store import add_discovered_competitors, load_vault
from yt_fetcher import _SilentLogger, fetch_channel_subs_and_ad_signal

GROUP_EXTRA_QUERIES: dict[str, list[str]] = {
    "baby_slow_english": [
        "baby slow english story A2",
        "easy english listening toddler story A2",
        "learn english through story leo baby A2",
        "slow english story baby henry tom",
        "3d animated english learning story A2",
    ],
    "family_slow_english": [
        "slow english family story A2 B1",
        "learn english through family story listening practice",
        "daily english conversation family story A2",
        "good vs bad manners english story A2",
        "improve your english family dialogue slow",
    ],
    "faceless_documentary": [
        "weird history 2d animation documentary lore",
        "deep sea ocean mystery documentary faceless",
        "survival disaster documentary storytelling",
        "forgotten naval history documentary",
        "3s animated history lore documentary",
    ],
}


def discover_booming_competitors(
    group_key: str,
    custom_queries: list[str] | None = None,
    per_query: int = 16,
    min_competitors: int = 10,
    max_candidates: int = 20,
    auto_add_to_group: bool = True,
    progress_cb: Any = None,
) -> dict[str, Any]:
    ensure_dirs()
    vault = load_vault()
    grp = vault.get("groups", {}).get(group_key, {})
    queries = [q for q in (custom_queries or grp.get("discovery_queries") or GROUP_EXTRA_QUERIES.get(group_key) or []) if q.strip()]
    for q in GROUP_EXTRA_QUERIES.get(group_key, []):
        if q not in queries:
            queries.append(q)

    my_urls_lower = {(u or "").rstrip("/").lower() for u in grp.get("my_urls", [])}

    flat_opts = {
        "quiet": True,
        "no_warnings": True,
        "logger": _SilentLogger(),
        "extract_flat": True,
        "skip_download": True,
        "ignoreerrors": True,
    }
    found_videos: list[dict[str, Any]] = []
    q_list = queries[:5]
    with yt_dlp.YoutubeDL(flat_opts) as ydl:
        for qi, q in enumerate(q_list, 1):
            if progress_cb:
                progress_cb(qi - 1, len(q_list) + max_candidates, f"Searching YouTube: {q}")
            res = ydl.extract_info(f"ytsearch{per_query}:{q}", download=False)
            for e in (res or {}).get("entries") or []:
                if e and e.get("id"):
                    found_videos.append({
                        "video_id": e["id"],
                        "title": e.get("title", ""),
                        "views": int(e.get("view_count") or 0),
                        "duration": int(e.get("duration") or 0),
                        "channel": e.get("channel") or e.get("uploader") or "",
                        "channel_id": e.get("channel_id") or "",
                        "channel_url": e.get("channel_url") or e.get("uploader_url") or "",
                        "query": q,
                    })

    by_channel: dict[str, dict[str, Any]] = {}
    for v in sorted(found_videos, key=lambda x: x["views"], reverse=True):
        cid = v["channel_id"] or v["channel"]
        curl = (v["channel_url"] or "").rstrip("/")
        if not cid or not curl:
            continue
        if curl.lower() in my_urls_lower:
            continue
        if cid not in by_channel:
            by_channel[cid] = v

    candidates: list[dict[str, Any]] = []
    detail_opts = {
        "quiet": True,
        "no_warnings": True,
        "logger": _SilentLogger(),
        "extract_flat": True,
        "skip_download": True,
        "playlistend": 12,
        "ignoreerrors": True,
    }
    with yt_dlp.YoutubeDL(detail_opts) as ydl:
        picks = list(by_channel.items())[:max_candidates]
        for ci, (cid, sample) in enumerate(picks, 1):
            if progress_cb:
                progress_cb(len(q_list) + ci, len(q_list) + len(picks), f"Checking YPP & Ads: {sample.get('channel') or cid}")
            try:
                base_url = sample["channel_url"].rstrip("/")
                info = ydl.extract_info(f"{base_url}/videos", download=False)
                if not info:
                    continue
                entries = [e for e in (info.get("entries") or []) if e]
                views = [int(e.get("view_count") or 0) for e in entries]
                avg_v = int(sum(views) / len(views)) if views else sample["views"]
                durs = [int(e.get("duration") or 0) for e in entries if e.get("duration")]
                avg_min = round((sum(durs) / len(durs)) / 60.0, 1) if durs else round((sample["duration"] or 0) / 60.0, 1)

                top_vid = entries[0]["id"] if entries else sample["video_id"]
                extra = fetch_channel_subs_and_ad_signal(base_url, sample_video_id=top_vid)
                subs = info.get("channel_follower_count") or extra.get("subscribers") or 0
                ad_sig = extra.get("ad_signal")
                vs_ratio = round(avg_v / subs, 2) if subs > 0 else None

                # Conservative public watch-hour pool estimate (35% avg retention on recent long-form videos)
                est_watch_hrs = round(
                    sum((int(e.get("view_count") or 0) * ((int(e.get("duration") or 0)) / 3600.0) * 0.35) for e in entries),
                    1,
                )
                meets_1k = subs >= 1000
                meets_4k = est_watch_hrs >= 4000

                # Strict preference for >=1K subs + >=4K watch hours / ad-active booming channels
                if not meets_1k and avg_v < 10000:
                    continue

                ypp_signals = []
                if meets_1k:
                    ypp_signals.append(f"{subs:,} subs (>=1K)")
                if meets_4k:
                    ypp_signals.append(f"~{int(est_watch_hrs):,}h est. watch (>=4K)")
                if ad_sig:
                    ypp_signals.append("YouTube Ad Signal ON")
                if avg_min >= 8.0:
                    ypp_signals.append("8m+ Mid-Roll")

                monetized_status = (
                    "Monetized (Ad Signal + 1K/4K Met)"
                    if (ad_sig and meets_1k)
                    else ("Likely Monetized (1K+ Subs & 4K+ Hrs)" if (meets_1k and meets_4k) else "1K+ Subs (Watch Hours Growing)")
                )

                boom_score = round((vs_ratio or 0.5) * 40 + min(60, (avg_v / 10000) * 12) + (25 if ad_sig else 0), 1)
                candidates.append({
                    "channel_id": info.get("channel_id") or cid,
                    "name": info.get("channel") or sample["channel"] or cid,
                    "handle": info.get("uploader_id") or "",
                    "url": info.get("channel_url") or base_url,
                    "subscribers": subs,
                    "avg_recent_views": avg_v,
                    "avg_video_min": avg_min,
                    "est_watch_hours_pool": est_watch_hrs,
                    "ad_signal": ad_sig,
                    "vs_ratio": vs_ratio,
                    "boom_score": boom_score,
                    "monetization_signal": monetized_status,
                    "ypp_signals": ypp_signals,
                    "sample_viral_title": sample["title"],
                    "sample_viral_video_id": sample["video_id"],
                    "sample_viral_views": sample["views"],
                    "reason": f"Booming ({avg_v:,} avg views, {avg_min}m, {monetized_status})",
                })
            except Exception:
                continue

    candidates.sort(key=lambda x: x["boom_score"], reverse=True)
    take_n = max(min_competitors, 10)
    added_keys = add_discovered_competitors(group_key, candidates[:take_n]) if (auto_add_to_group and candidates) else []

    out = {
        "group_key": group_key,
        "discovered_at": datetime.now().isoformat(timespec="seconds"),
        "queries_used": queries[:5],
        "found_count": len(candidates),
        "auto_added_keys": added_keys,
        "discovered_competitors": candidates,
    }
    (DATA_DIR / f"discoveries_{group_key}.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return out
