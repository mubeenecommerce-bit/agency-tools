"""Weekly Memory Delta Engine for YT Growth Strategist v3.0.

Stores compact weekly snapshots per channel group and calculates:
- WoW deltas (avg views, subscribers, V/S ratio, quality score, outliers)
- Fixed mistakes (present last run, resolved now)
- Repeated mistakes (still present — flagged RED)
- New issues & newly discovered booming competitors
"""

from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any

from env_loader import MEMORY_DIR, ensure_dirs


def _group_mem_dir(group_key: str) -> Path:
    ensure_dirs()
    d = MEMORY_DIR / (group_key or "default")
    d.mkdir(parents=True, exist_ok=True)
    return d


def _atomic_write(path: Path, data: Any) -> None:
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def load_weekly_history(group_key: str) -> list[dict[str, Any]]:
    hf = _group_mem_dir(group_key) / "weekly_history.json"
    if not hf.is_file():
        return []
    try:
        data = json.loads(hf.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def compute_memory_delta(
    group_key: str,
    our_metrics: list[dict[str, Any]],
    comp_metrics: list[dict[str, Any]],
    discovered: list[dict[str, Any]],
    active_issues: list[str],
    experiment_note: str = "",
) -> dict[str, Any]:
    """Compare current run metrics/issues against the previous saved weekly snapshot."""
    hist = load_weekly_history(group_key)
    prev = hist[0] if hist else None

    total_subs = sum(int(m.get("subscribers") or 0) for m in our_metrics)
    avg_views_mean = int(round(sum(int(m.get("avg_views") or 0) for m in our_metrics) / max(1, len(our_metrics)))) if our_metrics else 0
    avg_score = int(round(sum(int(m.get("quality_score") or 0) for m in our_metrics) / max(1, len(our_metrics)))) if our_metrics else 0
    vs_vals = [float(m["vs_ratio"]) for m in our_metrics if m.get("vs_ratio") is not None]
    avg_vs = round(sum(vs_vals) / len(vs_vals), 3) if vs_vals else None
    our_outliers = sum(len(m.get("viral_outliers") or []) for m in our_metrics)
    comp_outliers = sum(len(m.get("viral_outliers") or []) for m in comp_metrics)
    disc_handles = sorted({str(d.get("handle") or d.get("name") or "") for d in discovered if d.get("handle") or d.get("name")})

    # Normalize issue strings for stable comparison (prefix before colon)
    def _norm_issue(s: str) -> str:
        s = (s or "").strip()
        head = s.split(":")[0].strip().lower()
        return head[:64] if head else s.lower()[:64]

    curr_norm = {_norm_issue(x): x for x in active_issues if x}
    curr_keys = set(curr_norm.keys())

    if not prev:
        return {
            "has_previous": False,
            "previous_date": None,
            "current_snapshot": {
                "date": datetime.now().strftime("%Y-%m-%d"),
                "recorded_at": datetime.now().isoformat(timespec="seconds"),
                "total_subs": total_subs,
                "avg_views": avg_views_mean,
                "avg_quality_score": avg_score,
                "avg_vs_ratio": avg_vs,
                "our_outliers": our_outliers,
                "comp_outliers": comp_outliers,
                "active_issues": list(curr_norm.values())[:20],
                "issue_keys": sorted(curr_keys),
                "discovered_names": disc_handles[:20],
                "experiment_note": experiment_note,
            },
            "deltas": {},
            "fixed_mistakes": [],
            "repeated_mistakes": [],
            "new_mistakes": list(curr_norm.values())[:10],
            "new_competitors": disc_handles[:8],
            "summary_roman_urdu": (
                "Yeh is group ka pehla baseline snapshot hai — Memory vault mein save ho gaya hai! "
                "Agle haftay ke audit mein exact Fixed vs Repeated mistakes aur WoW growth delta khud nikal aayega."
            ),
        }

    prev_keys = set(prev.get("issue_keys") or [_norm_issue(x) for x in (prev.get("active_issues") or [])])
    prev_issue_map = {_norm_issue(x): x for x in (prev.get("active_issues") or [])}
    prev_disc = set(prev.get("discovered_names") or [])

    fixed = [prev_issue_map.get(k, k) for k in sorted(prev_keys - curr_keys)]
    repeated = [curr_norm.get(k, k) for k in sorted(prev_keys & curr_keys)]
    new_issues = [curr_norm.get(k, k) for k in sorted(curr_keys - prev_keys)]
    new_comps = [c for c in disc_handles if c not in prev_disc][:8]

    def _diff_num(curr_v: float | int | None, prev_v: float | int | None) -> dict[str, Any]:
        if curr_v is None or prev_v is None:
            return {"curr": curr_v, "prev": prev_v, "delta": None, "pct": None}
        d = round(curr_v - prev_v, 3)
        pct = round(((curr_v - prev_v) / prev_v) * 100.0, 1) if prev_v not in (0, 0.0) else None
        return {"curr": curr_v, "prev": prev_v, "delta": d, "pct": pct}

    deltas = {
        "total_subs": _diff_num(total_subs, prev.get("total_subs")),
        "avg_views": _diff_num(avg_views_mean, prev.get("avg_views")),
        "avg_quality_score": _diff_num(avg_score, prev.get("avg_quality_score")),
        "avg_vs_ratio": _diff_num(avg_vs, prev.get("avg_vs_ratio")),
        "our_outliers": _diff_num(our_outliers, prev.get("our_outliers")),
    }

    score_d = deltas["avg_quality_score"]["delta"] or 0
    direction = "UPAR GAYI" if score_d > 0 else ("NEECHE GIRI" if score_d < 0 else "STABLE RAHI")
    summary = (
        f"Pichle run ({prev.get('date', 'prev')}) ke muqable quality {direction} "
        f"(Score {prev.get('avg_quality_score', 0)} → {avg_score}, Avg Views {prev.get('avg_views', 0):,} → {avg_views_mean:,}). "
        f"Fixed: {len(fixed)} | Repeated: {len(repeated)} | New: {len(new_issues)}."
    )

    return {
        "has_previous": True,
        "previous_date": prev.get("date"),
        "previous_experiment": prev.get("experiment_note", ""),
        "current_snapshot": {
            "date": datetime.now().strftime("%Y-%m-%d"),
            "recorded_at": datetime.now().isoformat(timespec="seconds"),
            "total_subs": total_subs,
            "avg_views": avg_views_mean,
            "avg_quality_score": avg_score,
            "avg_vs_ratio": avg_vs,
            "our_outliers": our_outliers,
            "comp_outliers": comp_outliers,
            "active_issues": list(curr_norm.values())[:20],
            "issue_keys": sorted(curr_keys),
            "discovered_names": disc_handles[:20],
            "experiment_note": experiment_note,
        },
        "deltas": deltas,
        "fixed_mistakes": fixed[:10],
        "repeated_mistakes": repeated[:10],
        "new_mistakes": new_issues[:10],
        "new_competitors": new_comps,
        "summary_roman_urdu": summary,
    }


def save_weekly_snapshot(group_key: str, memory_delta: dict[str, Any]) -> str:
    """Persist snapshot into weekly_history.json (keeps latest 26 weeks)."""
    d = _group_mem_dir(group_key)
    snap = memory_delta.get("current_snapshot") or {}
    if not snap:
        return ""
    hist = load_weekly_history(group_key)
    # Replace if same date already exists so repeated runs on the same day stay clean
    today = snap.get("date")
    hist = [h for h in hist if h.get("date") != today]
    hist.insert(0, snap)
    hf = d / "weekly_history.json"
    _atomic_write(hf, hist[:26])
    run_file = d / f"run_{today}.json"
    _atomic_write(run_file, {**memory_delta, "saved_at": datetime.now().isoformat(timespec="seconds")})
    return str(hf)
