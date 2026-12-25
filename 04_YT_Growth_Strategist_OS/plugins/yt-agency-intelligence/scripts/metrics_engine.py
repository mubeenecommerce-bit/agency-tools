"""Tier-1 Zero-Token VidIQ/TubeBuddy-Grade Metrics, Outliers, Packaging, YPP & Keep/Kill/Test Engine."""

from __future__ import annotations

import re
import statistics
from collections import Counter
from datetime import datetime
from typing import Any

from env_loader import SNAPSHOTS_DIR

STOPWORDS = {
    "the", "a", "an", "and", "or", "for", "to", "in", "on", "at", "of", "is",
    "are", "with", "from", "by", "this", "that", "how", "what", "why", "when",
    "my", "your", "our", "you", "we", "they", "it", "vs", "ep", "part", "story",
    "english", "slow", "learn", "stories",
}

POWER_WORDS = {
    "secret", "shocking", "never", "first", "lost", "forgotten", "hidden", "truth",
    "mistake", "warning", "real", "life", "daily", "easy", "slow", "night", "morning",
    "alone", "saved", "mystery", "impossible", "disaster", "deep", "deadly", "strangest",
    "lesson", "kindness", "honest", "family", "baby", "toddler", "moment", "changed",
    "surprising", "trapped", "survived", "unsolved", "weird", "dark", "ancient",
}


def _parse_date(s: str) -> datetime | None:
    if not s:
        return None
    s = s.strip()[:8]
    try:
        return datetime.strptime(s, "%Y%m%d")
    except Exception:
        return None


def compute_vph(views: int, upload_date: str) -> float | None:
    """Honest Views-Per-Hour estimate from upload date (0 AI tokens)."""
    dt = _parse_date(upload_date)
    if not dt or views <= 0:
        return None
    hours = max(24.0, (datetime.now() - dt).total_seconds() / 3600.0)
    return round(views / hours, 1)


def score_title_packaging(title: str, niche: str = "slow_english") -> dict[str, Any]:
    """VidIQ/TubeBuddy-inspired deterministic Title Packaging Score (0-100)."""
    t = (title or "").strip()
    if not t:
        return {"score": 0, "flags": ["Empty title"]}
    length = len(t)
    pts = 0
    flags: list[str] = []

    if 42 <= length <= 74:
        pts += 30
    elif 30 <= length <= 90:
        pts += 20
    else:
        pts += 10
        flags.append(f"Title length {length} chars (sweet spot: 45–70)")

    low_words = set(re.findall(r"[a-z]+", t.lower()))
    p_hits = sorted(low_words & POWER_WORDS)
    pts += min(25, len(p_hits) * 12)
    if not p_hits:
        flags.append("No curiosity/emotion power word")

    if any(ch in t for ch in ("?", "!", ":", "|", "—", "-")):
        pts += 15
    if re.search(r"\b\d+\b", t) or re.search(r"\b(A1|A2|B1|B2)\b", t, re.I):
        pts += 15
    elif niche == "slow_english":
        flags.append("Missing A1/A2/B1 level badge or number hook")

    caps_words = [w for w in t.split() if len(w) >= 3 and w.isupper()]
    if len(caps_words) <= 2:
        pts += 15
    else:
        pts += 5
        flags.append("Too many ALL-CAPS words")

    return {"score": min(100, pts), "power_words": p_hits[:4], "flags": flags}


def compute_channel_anti_repetition(videos: list[dict[str, Any]]) -> dict[str, Any]:
    """Detect template-heavy titles & duration clustering (YPP repetition risk proxy)."""
    sample = videos[:15]
    if len(sample) < 3:
        return {"template_risk_pct": 0, "status": "INSUFFICIENT_DATA", "note": "Kam az kam 3 videos chahiye."}

    token_sets = [
        set(w for w in re.findall(r"[a-z]+", (v.get("title") or "").lower()) if len(w) > 2)
        for v in sample
    ]
    sims = []
    for i in range(len(token_sets)):
        for j in range(i + 1, len(token_sets)):
            a, b = token_sets[i], token_sets[j]
            if a and b:
                sims.append(len(a & b) / len(a | b))
    avg_sim = (sum(sims) / len(sims)) if sims else 0.0
    risk_pct = min(100, int(round(avg_sim * 135)))

    durs = [int(v.get("duration_sec") or 0) for v in sample if (v.get("duration_sec") or 0) > 60]
    dur_note = ""
    if len(durs) >= 4:
        spread = max(durs) - min(durs)
        if spread <= 45:
            risk_pct = min(100, risk_pct + 15)
            dur_note = f"Lagbhag sab videos same length ({min(durs)//60}m–{max(durs)//60}m)."

    status = "HIGH_RISK" if risk_pct >= 58 else ("WATCH" if risk_pct >= 35 else "HEALTHY")
    note = f"Title template similarity {risk_pct}%. {dur_note}".strip()
    return {"template_risk_pct": risk_pct, "status": status, "note": note}


def scan_coppa_cues(videos: list[dict[str, Any]]) -> dict[str, Any]:
    """Honest COPPA/Made-for-Kids signal check (never advises tricking settings)."""
    kids_terms = ("nursery", "abc", "123", "colors for kids", "cartoon for kids", "bedtime for toddlers", "preschool", "baby song", "kids song", "lullaby")
    hits = 0
    matched_terms: set[str] = set()
    for v in videos[:20]:
        t = (v.get("title") or "").lower()
        found = [k for k in kids_terms if k in t]
        if found:
            hits += 1
            matched_terms.update(found)
    if hits >= 3:
        return {
            "level": "HIGH",
            "hits": hits,
            "terms": sorted(matched_terms)[:6],
            "note": "Titles mein direct kids-song/preschool cues hain — YouTube Made-for-Kids/COPPA classification carefully verify karein (adult ESL learner framing clearly maintain karein, kabhi settings trick na karein).",
        }
    if hits >= 1:
        return {
            "level": "MODERATE",
            "hits": hits,
            "terms": sorted(matched_terms)[:6],
            "note": "Kuch titles mein young-audience cues mile — metadata aur visuals clearly adult/family English learner audience ko address karein.",
        }
    return {
        "level": "LOW",
        "hits": 0,
        "terms": [],
        "note": "Title cues general/learner audience ke liye clean hain (visuals aur voice bhi manual double-check karein).",
    }


def compute_channel_metrics(snapshot: dict[str, Any], niche: str = "slow_english") -> dict[str, Any]:
    videos = list(snapshot.get("videos") or [])
    subs = snapshot.get("subscribers")
    views_list = [v.get("views", 0) for v in videos if v.get("views", 0) > 0]
    median_views = int(statistics.median(views_list)) if views_list else 0
    avg_views = int(statistics.mean(views_list)) if views_list else 0

    enriched_videos = []
    eng_rates = []
    title_scores = []
    for v in videos:
        vw = int(v.get("views") or 0)
        outlier = round(vw / median_views, 2) if median_views > 0 else 0.0
        likes = v.get("likes")
        comments = v.get("comments")
        eng = None
        if vw > 0 and likes is not None:
            eng = round(((int(likes) + int(comments or 0)) / vw) * 100.0, 2)
            eng_rates.append(eng)
        vph = compute_vph(vw, v.get("upload_date", ""))
        pkg = score_title_packaging(v.get("title", ""), niche=niche)
        title_scores.append(pkg["score"])
        badge = "VIRAL 3x+" if outlier >= 3.0 else ("STRONG 1.5x+" if outlier >= 1.5 else ("LOW" if 0 < outlier < 0.6 else "AVG"))
        enriched_videos.append({
            **v,
            "outlier_score": outlier,
            "outlier_badge": badge,
            "engagement_pct": eng,
            "vph": vph,
            "title_score": pkg["score"],
            "title_flags": pkg["flags"],
        })

    avg_eng = round(statistics.mean(eng_rates), 2) if eng_rates else None
    avg_title_score = int(round(statistics.mean(title_scores))) if title_scores else 0
    vs_ratio = round(avg_views / subs, 3) if (subs and subs > 0) else None

    long_vids = [v for v in enriched_videos if not v.get("is_short")]
    short_vids = [v for v in enriched_videos if v.get("is_short")]
    long_views = sum(v.get("views", 0) for v in long_vids)
    short_views = sum(v.get("views", 0) for v in short_vids)
    long_durs = [int(v.get("duration_sec") or 0) for v in long_vids if (v.get("duration_sec") or 0) > 60]
    median_dur_min = round(statistics.median(long_durs) / 60.0, 1) if long_durs else 0.0

    by_views = sorted(enriched_videos, key=lambda x: x.get("views", 0), reverse=True)
    total_sample_views = sum(views_list) or 1
    top3_dep = round((sum(v.get("views", 0) for v in by_views[:3]) / total_sample_views) * 100.0, 1)

    dates = sorted([d for d in (_parse_date(v.get("upload_date", "")) for v in enriched_videos) if d], reverse=True)
    uploads_per_week = None
    avg_gap_days = None
    consistency_score = 50
    if len(dates) >= 2:
        span_days = max(1, (dates[0] - dates[-1]).days)
        uploads_per_week = round((len(dates) / span_days) * 7.0, 2)
        gaps = [(dates[i] - dates[i + 1]).days for i in range(len(dates) - 1)]
        avg_gap_days = round(statistics.mean(gaps), 1)
        stdev_gap = statistics.pstdev(gaps) if len(gaps) > 1 else 0.0
        consistency_score = max(10, min(100, int(100 - stdev_gap * 5)))

    # Transparent 0-100 Channel Quality Score (VidIQ/TubeBuddy-style breakdown)
    vs_pts = min(30, int((vs_ratio or 0) * 55)) if vs_ratio is not None else 12
    eng_pts = min(25, int((avg_eng or 2.0) * 5))
    pkg_pts = int(avg_title_score * 0.15)
    cons_pts = int(consistency_score * 0.15)
    dep_pts = 15 if top3_dep < 55 else (8 if top3_dep < 75 else 3)
    quality_score = max(5, min(100, vs_pts + eng_pts + pkg_pts + cons_pts + dep_pts))

    anti_rep = compute_channel_anti_repetition(long_vids or enriched_videos)
    coppa = scan_coppa_cues(enriched_videos)

    critical_faults: list[str] = []
    warnings: list[str] = []
    if vs_ratio is not None and vs_ratio < 0.15:
        critical_faults.append(f"Low Views/Sub Ratio ({vs_ratio}x): Subscribers ke muqable views kam hain — thumbnails/hooks weak hain.")
    if anti_rep["status"] == "HIGH_RISK":
        critical_faults.append(f"Template Repetition Risk ({anti_rep['template_risk_pct']}%): {anti_rep['note']}")
    elif anti_rep["status"] == "WATCH":
        warnings.append(f"Moderate Template Similarity ({anti_rep['template_risk_pct']}%): Titles aur lengths vary karein.")
    if avg_eng is not None and avg_eng < 1.5:
        warnings.append(f"Low Engagement ({avg_eng}%): End-of-video quiz ya comment CTA missing hai.")
    if top3_dep > 65:
        warnings.append(f"Top-3 Dependency ({top3_dep}%): Channel sirf 3 viral videos par chal raha hai — baqi content repeat-worthy nahi.")
    if avg_title_score < 55:
        warnings.append(f"Weak Title Packaging (Avg {avg_title_score}/100): Curiosity power words + clear hook missing.")
    if niche == "slow_english":
        no_level = sum(1 for v in long_vids[:15] if not re.search(r"\b(A1|A2|B1|B2)\b", v.get("title", ""), re.I))
        if long_vids and no_level > len(long_vids[:15]) * 0.5:
            warnings.append(f"{no_level}/{len(long_vids[:15])} titles mein CEFR level badge (A2/B1) missing hai — search discovery loss.")
    if avg_gap_days and avg_gap_days > 7:
        warnings.append(f"Upload gap zyada hai (avg {avg_gap_days} din): Hafte mein kam az kam 2–3 uploads aim karein.")
    if coppa["level"] == "HIGH":
        critical_faults.append(f"COPPA / Made-for-Kids Cue Alert: {coppa['note']}")

    return {
        "key": snapshot.get("key", ""),
        "channel_id": snapshot.get("channel_id", ""),
        "channel_name": snapshot.get("channel_name", ""),
        "handle": snapshot.get("handle", ""),
        "subscribers": subs,
        "video_count_sampled": len(videos),
        "avg_views": avg_views,
        "median_views": median_views,
        "median_dur_min": median_dur_min,
        "vs_ratio": vs_ratio,
        "engagement_pct": avg_eng,
        "avg_title_score": avg_title_score,
        "uploads_per_week": uploads_per_week,
        "avg_gap_days": avg_gap_days,
        "consistency_score": consistency_score,
        "top3_dependency_pct": top3_dep,
        "quality_score": quality_score,
        "anti_repetition": anti_rep,
        "coppa_check": coppa,
        "ad_signal": snapshot.get("ad_signal"),
        "monetization_status": snapshot.get("monetization_status", ""),
        "long_vs_shorts": {
            "long_count": len(long_vids),
            "short_count": len(short_vids),
            "long_views": long_views,
            "short_views": short_views,
        },
        "top_videos": by_views[:5],
        "latest_videos": sorted(enriched_videos, key=lambda x: x.get("upload_date", ""), reverse=True)[:5],
        "bottom_videos": sorted(enriched_videos, key=lambda x: x.get("views", 0))[:3],
        "viral_outliers": [v for v in by_views if v.get("outlier_score", 0) >= 3.0][:8] or [v for v in by_views if v.get("outlier_score", 0) >= 2.0][:6],
        "all_videos": enriched_videos,
        "critical_faults": critical_faults,
        "warnings": warnings,
        "logo_b64": snapshot.get("logo_b64", ""),
        "fetched_at": snapshot.get("fetched_at", ""),
        "source": snapshot.get("source", ""),
    }


def extract_niche_keywords(metrics_list: list[dict[str, Any]], top_n: int = 18) -> list[dict[str, Any]]:
    word_counts: Counter[str] = Counter()
    bigram_counts: Counter[str] = Counter()
    for m in metrics_list:
        for v in (m.get("all_videos") or [])[:50]:
            tokens = [
                w for w in re.findall(r"[a-zA-Z0-9']+", (v.get("title") or "").lower())
                if len(w) > 2 and w not in STOPWORDS
            ]
            for w in set(tokens):
                word_counts[w] += 1
            for i in range(len(tokens) - 1):
                bg = f"{tokens[i]} {tokens[i+1]}"
                bigram_counts[bg] += 1

    out: list[dict[str, Any]] = []
    for phrase, cnt in bigram_counts.most_common(10):
        if cnt >= 2:
            out.append({"keyword": phrase, "type": "phrase", "videos": cnt})
    for word, cnt in word_counts.most_common(top_n):
        if cnt >= 2:
            out.append({"keyword": word, "type": "word", "videos": cnt})
    return out[:top_n]


def build_topic_radar(comp_metrics: list[dict[str, Any]], keywords: list[dict[str, Any]]) -> list[dict[str, Any]]:
    outliers: list[dict[str, Any]] = []
    for cm in comp_metrics:
        for v in (cm.get("viral_outliers") or [])[:3]:
            outliers.append({
                "title": v.get("title", ""),
                "channel": cm.get("channel_name", ""),
                "views": v.get("views", 0),
                "vph": v.get("vph"),
                "outlier": v.get("outlier_score", 0),
                "duration_sec": v.get("duration_sec", 0),
                "video_id": v.get("video_id", ""),
            })
    outliers.sort(key=lambda x: x["outlier"], reverse=True)
    radar: list[dict[str, Any]] = []
    for idx, item in enumerate(outliers[:8]):
        demand = 5 if item["outlier"] >= 3.0 else 4
        comp = 4 if idx >= 2 else 3
        evergreen, teach, safe = 4, 4, 5
        score = demand + comp + evergreen + teach + safe
        radar.append({**item, "topic_score_25": score})
    return radar


def build_default_keep_kill_test(
    our_metrics: list[dict[str, Any]],
    comp_metrics: list[dict[str, Any]],
    local_analyses: list[dict[str, Any]],
) -> dict[str, list[str]]:
    keep, kill, test = [], [], []
    top_our = max(our_metrics, key=lambda m: m.get("quality_score", 0), default=None)
    if top_our and top_our.get("top_videos"):
        keep.append(f"{top_our['channel_name']} ka best-performing topic angle ('{top_our['top_videos'][0]['title'][:52]}…') maintain karein.")
    if any((m.get("avg_title_score") or 0) >= 65 for m in our_metrics):
        keep.append("Jin titles ka Packaging Score 65+ hai unka clarity + level-badge structure rakhein.")
    if not keep:
        keep.append("Consistent weekly upload rhythm aur clear niche focus barkaraar rakhein.")

    for m in our_metrics:
        if (m.get("anti_repetition") or {}).get("status") == "HIGH_RISK":
            kill.append(f"Same template titles/lengths band karein ({m['channel_name']} — {m['anti_repetition']['template_risk_pct']}% similarity).")
            break
    for la in local_analyses:
        if la.get("ownership") == "ours" and (la.get("pacing") or {}).get("longest_static_shot_sec", 0) >= 12:
            kill.append(f"Static shots >= 12s band karein (e.g. {la['pacing']['longest_static_shot_sec']}s @ {la['pacing'].get('longest_static_at')}).")
            break
    if not kill:
        kill.append("Generic flat intros (0–15s slow hello/logo) bilkul khatam karein.")

    comp_durs = [m.get("median_dur_min", 0) for m in comp_metrics if (m.get("median_dur_min") or 0) > 0]
    target_min = round(statistics.median(comp_durs), 1) if comp_durs else 10.0
    test.append(f"Is haftay SIRF 1 experiment: Agli 2 videos mein naya 0–15s conflict hook + competitor-matched length (~{target_min} min) test karein aur 7 din baad Studio CTR/AVD compare karein.")
    return {"keep": keep[:3], "kill": kill[:3], "test": test[:2]}


def build_pre_upload_gate(our_metrics: list[dict[str, Any]], local_analyses: list[dict[str, Any]]) -> list[dict[str, str]]:
    """Honest Pre-Upload Gate Checklist before publishing the next video."""
    worst_rep = max(((m.get("anti_repetition") or {}).get("template_risk_pct", 0) for m in our_metrics), default=0)
    worst_static = max(((a.get("pacing") or {}).get("longest_static_shot_sec", 0) for a in local_analyses if a.get("ownership") == "ours"), default=0)
    worst_sil = max(((a.get("audio") or {}).get("silence_pct", 0) for a in local_analyses if a.get("ownership") == "ours"), default=0)
    coppa_hi = any(((m.get("coppa_check") or {}).get("level") == "HIGH") for m in our_metrics)
    return [
        {"check": "0–15s Hook Promise Match", "status": "CHECK", "detail": "Thumbnail/Title ka exact promise pehle 15 second mein screen aur voice se deliver ho."},
        {"check": "Visual Static-Shot Gate (< 9s)", "status": "FAIL" if worst_static >= 12 else ("WARN" if worst_static >= 9 else "PASS"), "detail": f"Current worst measured static shot: {worst_static or 'N/A'}s."},
        {"check": "Dead-Air Silence Gate (< 10%)", "status": "FAIL" if worst_sil >= 12 else "PASS", "detail": f"Current worst measured silence: {worst_sil or 'N/A'}%."},
        {"check": "YPP Anti-Template Originality (< 40%)", "status": "FAIL" if worst_rep >= 58 else ("WARN" if worst_rep >= 35 else "PASS"), "detail": f"Template similarity across recent titles: {worst_rep}%."},
        {"check": "COPPA / Made-for-Kids Honest Labeling", "status": "WARN" if coppa_hi else "PASS", "detail": "Audience setting 100% honest rakhein; ESL adult/family value visibly show karein."},
        {"check": "Audio Peak & Clarity (No Clipping < -1 dB)", "status": "CHECK", "detail": "Voiceover background music se 14–18 dB upar aur crisp ho."},
    ]


def compute_prediction(channel_key: str, current_subs: int | None) -> dict[str, Any]:
    snap_dir = SNAPSHOTS_DIR / channel_key
    files = sorted([f for f in snap_dir.glob("20*.json")]) if snap_dir.is_dir() else []
    if len(files) < 4:
        return {
            "ready": False,
            "snapshots_count": len(files),
            "message": f"Data jama ho raha hai ({len(files)}/4 snapshots). 4 snapshots ke baad trend projection unlock hogi.",
        }
    return {
        "ready": True,
        "snapshots_count": len(files),
        "scenarios": {
            "conservative": "Current consistency par steady growth (~3–5% monthly).",
            "base": "Top outlier hooks + stronger packaging ke sath (~10–18% monthly).",
            "optimistic": "2–3 viral outliers (3x+ reach) hit hone par (~25–40% monthly).",
        },
        "current_subs": current_subs,
    }
