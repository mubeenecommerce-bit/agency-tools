"""Dual Long-Coded Offline HTML Dashboard Builder for YT Growth Strategist v3.0.

Generates BOTH VidIQ / TubeBuddy-inspired, zero-CDN, dark-mode interactive HTML dashboards:
1. 01_Visual_Mistakes_Guide.html  — Packaging & CTR Side-by-Side, Frame-by-Frame Mistake Timeline
                                    (real FFmpeg contact sheets), Cut Speed Chart, Audio/Silence/WPM Map,
                                    and Pre-Upload Gate Checklist.
2. 02_Growth_Strategy_Playbook.html — Keep/Kill/Test 3 Decisions, Weekly Memory Delta, Outlier Radar (>=3x),
                                      Anti-Cannibalization, Exact Length Blueprint, Before vs After Hook/Story
                                      Rewrites, Comment Forensics, YPP/COPPA Shield & Production Bridge.
"""

from __future__ import annotations

import base64
import html
import json
import statistics
from datetime import datetime
from pathlib import Path
from typing import Any

from env_loader import REPORTS_DIR, ensure_dirs


def _esc(val: Any) -> str:
    return html.escape(str(val if val is not None else ""))


def _fmt_num(n: Any) -> str:
    try:
        v = int(round(float(n)))
        if v >= 1_000_000:
            return f"{v/1_000_000:.2f}M"
        if v >= 1_000:
            return f"{v/1_000:.1f}K"
        return f"{v:,}"
    except Exception:
        return "N/A"


def _fmt_dur(sec: Any) -> str:
    try:
        s = max(0, int(round(float(sec))))
        m, r = divmod(s, 60)
        return f"{m}:{r:02d}"
    except Exception:
        return "—"


def _file_b64(path_str: str) -> str:
    if not path_str:
        return ""
    p = Path(path_str)
    if not p.is_file():
        return ""
    try:
        ext = "png" if p.suffix.lower() == ".png" else "jpeg"
        return f"data:image/{ext};base64,{base64.b64encode(p.read_bytes()).decode('ascii')}"
    except Exception:
        return ""


def _svg_bar_chart(items: list[tuple[str, float, str]], unit: str = "", height: int = 190) -> str:
    if not items:
        return '<div class="muted">Data unavailable</div>'
    max_v = max(max(v for _, v, _ in items), 1.0)
    bar_w = max(24, min(74, int(520 / max(1, len(items)))))
    gap = 14
    width = max(360, len(items) * (bar_w + gap) + 40)
    bars = []
    for i, (lbl, val, color) in enumerate(items):
        bh = max(4, int((val / max_v) * (height - 54)))
        x = 24 + i * (bar_w + gap)
        y = height - 30 - bh
        short_lbl = _esc(lbl[:11])
        bars.append(
            f'<rect x="{x}" y="{y}" width="{bar_w}" height="{bh}" rx="6" fill="{color}" opacity="0.92" />'
            f'<text x="{x + bar_w/2:.1f}" y="{y - 6}" text-anchor="middle" fill="#e2e8f0" font-size="11" font-weight="700">{val:.1f}{_esc(unit)}</text>'
            f'<text x="{x + bar_w/2:.1f}" y="{height - 10}" text-anchor="middle" fill="#94a3b8" font-size="10">{short_lbl}</text>'
        )
    return (
        f'<svg viewBox="0 0 {width} {height}" width="100%" style="max-height:{height}px;display:block;">'
        f'<line x1="16" y1="{height-30}" x2="{width-12}" y2="{height-30}" stroke="#273449" stroke-width="1"/>'
        + "".join(bars)
        + "</svg>"
    )


def _svg_wpm_line(curve: list[dict[str, Any]], target_low: int = 95, target_high: int = 125) -> str:
    if not curve:
        return '<div class="muted">Transcript/WPM data unavailable (captions missing or download skipped).</div>'
    w, h = 680, 175
    pad_l, pad_r, pad_t, pad_b = 38, 18, 18, 28
    vals = [float(p.get("wpm") or 0) for p in curve]
    max_v = max(max(vals), float(target_high + 20), 60.0)
    pw, ph = w - pad_l - pad_r, h - pad_t - pad_b
    pts = []
    dots = []
    for i, p in enumerate(curve):
        x = pad_l + (i / max(1, len(curve) - 1)) * pw if len(curve) > 1 else pad_l + pw / 2
        v = float(p.get("wpm") or 0)
        y = pad_t + ph - (v / max_v) * ph
        pts.append(f"{x:.1f},{y:.1f}")
        dots.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="#38bdf8" />'
            f'<text x="{x:.1f}" y="{h-9}" text-anchor="middle" fill="#64748b" font-size="9.5">{_esc(p.get("label",""))}</text>'
        )
    y_lo = pad_t + ph - (target_low / max_v) * ph
    y_hi = pad_t + ph - (target_high / max_v) * ph
    return (
        f'<svg viewBox="0 0 {w} {h}" width="100%" style="max-height:190px;display:block;">'
        f'<rect x="{pad_l}" y="{y_hi:.1f}" width="{pw}" height="{max(2, y_lo - y_hi):.1f}" fill="#10b981" opacity="0.14"/>'
        f'<text x="{pad_l+4}" y="{max(12, y_hi+11):.1f}" fill="#34d399" font-size="9">Sweet Spot {target_low}-{target_high} WPM</text>'
        f'<polyline fill="none" stroke="#38bdf8" stroke-width="2.5" points="{" ".join(pts)}" />'
        + "".join(dots)
        + f'<text x="6" y="{pad_t+8}" fill="#94a3b8" font-size="9">{int(max_v)}</text>'
        f'<text x="6" y="{pad_t+ph}" fill="#94a3b8" font-size="9">0</text></svg>'
    )


def _svg_donut(value: float, max_val: float = 100.0, label: str = "Score", color: str = "#10b981") -> str:
    pct = max(0.0, min(1.0, value / max(1.0, max_val)))
    r = 34
    circ = 2 * 3.14159 * r
    dash = pct * circ
    return (
        f'<svg viewBox="0 0 92 92" width="84" height="84">'
        f'<circle cx="46" cy="46" r="{r}" fill="none" stroke="#1e293b" stroke-width="9"/>'
        f'<circle cx="46" cy="46" r="{r}" fill="none" stroke="{color}" stroke-width="9" '
        f'stroke-dasharray="{dash:.1f} {circ:.1f}" stroke-linecap="round" transform="rotate(-90 46 46)"/>'
        f'<text x="46" y="45" text-anchor="middle" fill="#f8fafc" font-size="16" font-weight="800">{int(round(value))}</text>'
        f'<text x="46" y="59" text-anchor="middle" fill="#94a3b8" font-size="8.5">{_esc(label)}</text></svg>'
    )


_SHARED_CSS = """
:root {
  --bg: #050a14; --surface: #0b1220; --card: #10192b; --card2: #162238;
  --border: #243249; --text: #f1f5f9; --muted: #94a3b8; --dim: #64748b;
  --blue: #3b82f6; --cyan: #06b6d4; --green: #10b981; --amber: #f59e0b;
  --red: #ef4444; --purple: #8b5cf6; --pink: #ec4899;
}
* { box-sizing: border-box; }
body {
  margin: 0; background: radial-gradient(circle at top right, #0e1c36 0%, var(--bg) 42%);
  color: var(--text); font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
  line-height: 1.5; font-size: 13.5px;
}
.shell { max-width: 1240px; margin: 0 auto; padding: 20px 18px 56px; }
.topbar {
  display: flex; justify-content: space-between; align-items: center; gap: 14px; flex-wrap: wrap;
  background: linear-gradient(135deg, #0e1a31, #131c31); border: 1px solid var(--border);
  border-radius: 16px; padding: 18px 22px; margin-bottom: 16px;
  box-shadow: 0 12px 32px rgba(0,0,0,0.35);
}
.brand { display: flex; align-items: center; gap: 12px; }
.logo-mark {
  width: 44px; height: 44px; border-radius: 12px; display: grid; place-items: center;
  background: linear-gradient(135deg, #3b82f6, #8b5cf6); font-weight: 900; font-size: 18px; color: #fff;
}
.brand h1 { margin: 0; font-size: 20px; letter-spacing: -0.02em; }
.brand .sub { color: var(--muted); font-size: 12px; margin-top: 2px; }
.pill {
  display: inline-flex; align-items: center; gap: 5px; padding: 4px 10px;
  border-radius: 999px; font-size: 11px; font-weight: 700; border: 1px solid var(--border);
  background: var(--card2); white-space: nowrap;
}
.p-green { color: #34d399; border-color: #065f46; background: rgba(16,185,129,0.12); }
.p-amber { color: #fbbf24; border-color: #78350f; background: rgba(245,158,11,0.12); }
.p-red { color: #f87171; border-color: #7f1d1d; background: rgba(239,68,68,0.12); }
.p-blue { color: #60a5fa; border-color: #1e40af; background: rgba(59,130,246,0.12); }
.p-purple { color: #c084fc; border-color: #581c87; background: rgba(139,92,246,0.12); }
.nav-tabs {
  display: flex; gap: 6px; flex-wrap: wrap; background: var(--surface);
  border: 1px solid var(--border); padding: 6px; border-radius: 12px; margin-bottom: 16px;
  position: sticky; top: 8px; z-index: 20; backdrop-filter: blur(8px);
}
.tab {
  border: 1px solid transparent; background: transparent; color: var(--muted);
  padding: 8px 14px; border-radius: 8px; font-weight: 700; font-size: 12.5px; cursor: pointer;
}
.tab:hover { color: var(--text); background: var(--card2); }
.tab.active { background: var(--blue); color: #fff; }
.panel { display: none; }
.panel.active { display: block; animation: fadeIn .18s ease; }
@keyframes fadeIn { from { opacity: 0; transform: translateY(4px); } to { opacity: 1; transform: none; } }
.grid-kpi { display: grid; grid-template-columns: repeat(auto-fit, minmax(175px, 1fr)); gap: 11px; margin-bottom: 14px; }
.kpi {
  background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 14px 16px;
  position: relative; overflow: hidden;
}
.kpi .lbl { font-size: 11px; text-transform: uppercase; letter-spacing: 0.05em; color: var(--muted); font-weight: 700; }
.kpi .val { font-size: 24px; font-weight: 800; margin-top: 4px; font-variant-numeric: tabular-nums; }
.kpi .hint { font-size: 11px; color: var(--dim); margin-top: 4px; }
.card {
  background: var(--card); border: 1px solid var(--border); border-radius: 14px;
  padding: 16px 18px; margin-bottom: 14px;
}
.card h2 { margin: 0 0 10px; font-size: 16px; display: flex; align-items: center; gap: 8px; }
.card h3 { margin: 12px 0 6px; font-size: 13.5px; color: #e2e8f0; }
.grid-2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap: 14px; }
.grid-3 { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 12px; }
.grid-4 { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; }
.thumb-card {
  background: var(--surface); border: 1px solid var(--border); border-radius: 12px; overflow: hidden;
  display: flex; flex-direction: column;
}
.thumb-card img { width: 100%; aspect-ratio: 16/9; object-fit: cover; display: block; background: #000; }
.thumb-body { padding: 10px 12px; flex: 1; display: flex; flex-direction: column; gap: 6px; }
.grid-img { width: 100%; border-radius: 10px; border: 1px solid var(--border); display: block; margin-top: 8px; }
table { width: 100%; border-collapse: collapse; font-size: 12.5px; }
th, td { text-align: left; padding: 9px 10px; border-bottom: 1px solid #1e293b; vertical-align: top; }
th { color: var(--muted); font-size: 11px; text-transform: uppercase; letter-spacing: 0.04em; background: var(--surface); }
tr:hover td { background: rgba(59,130,246,0.04); }
.ba-box { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 8px; }
@media (max-width: 720px) { .ba-box { grid-template-columns: 1fr; } }
.before { background: rgba(239,68,68,0.08); border: 1px solid #7f1d1d; border-radius: 10px; padding: 10px 12px; }
.after { background: rgba(16,185,129,0.08); border: 1px solid #065f46; border-radius: 10px; padding: 10px 12px; }
.kkt-keep { background: rgba(16,185,129,0.08); border: 1px solid #065f46; border-radius: 12px; padding: 14px; }
.kkt-kill { background: rgba(239,68,68,0.08); border: 1px solid #7f1d1d; border-radius: 12px; padding: 14px; }
.kkt-test { background: rgba(59,130,246,0.08); border: 1px solid #1e40af; border-radius: 12px; padding: 14px; }
ul.clean { margin: 6px 0 0; padding-left: 18px; }
ul.clean li { margin-bottom: 6px; }
.muted { color: var(--muted); font-size: 12px; }
.callout {
  background: rgba(245,158,11,0.08); border: 1px solid #78350f; border-left: 4px solid #f59e0b;
  border-radius: 10px; padding: 10px 14px; font-size: 12.5px; margin-bottom: 12px;
}
.footer { text-align: center; color: var(--dim); font-size: 11.5px; margin-top: 28px; }
.btn-link {
  display: inline-block; padding: 6px 12px; border-radius: 8px; background: var(--card2);
  border: 1px solid var(--border); color: #93c5fd; text-decoration: none; font-size: 12px; font-weight: 700;
}
.btn-link:hover { border-color: var(--blue); color: #fff; }
"""

_SHARED_JS = """
function switchTab(id, btn) {
  document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.tab').forEach(b => b.classList.remove('active'));
  const el = document.getElementById(id);
  if (el) el.classList.add('active');
  if (btn) btn.classList.add('active');
}
"""


def build_dual_html_reports(
    group: dict[str, Any],
    our_metrics: list[dict[str, Any]],
    comp_metrics: list[dict[str, Any]],
    discovered: list[dict[str, Any]],
    local_analyses: list[dict[str, Any]],
    keywords: list[dict[str, Any]],
    radar: list[dict[str, Any]],
    memory_delta: dict[str, Any],
    synthesis: dict[str, Any],
    pre_upload_gate: list[dict[str, str]],
    keep_kill_test: dict[str, list[str]],
    studio_notes: str = "",
    bridge_paths: dict[str, str] | None = None,
) -> dict[str, str]:
    """Generate BOTH offline long-coded HTML reports inside reports/<date>/."""
    ensure_dirs()
    date_str = datetime.now().strftime("%Y-%m-%d")
    out_dir = REPORTS_DIR / date_str
    out_dir.mkdir(parents=True, exist_ok=True)
    gk = group.get("key", "group")
    gname = group.get("name", gk)
    niche = group.get("niche", "slow_english")
    now_lbl = datetime.now().strftime("%Y-%m-%d %H:%M")

    our_la = [a for a in local_analyses if a.get("ownership") == "ours"]
    comp_la = [a for a in local_analyses if a.get("ownership") != "ours"]

    # Summary KPIs
    avg_q = int(round(statistics.mean([m.get("quality_score", 0) for m in our_metrics]))) if our_metrics else 0
    avg_title = int(round(statistics.mean([m.get("avg_title_score", 0) for m in our_metrics]))) if our_metrics else 0
    our_cpm = round(statistics.mean([(a.get("pacing") or {}).get("cuts_per_min", 0) for a in our_la if (a.get("pacing") or {}).get("cuts_per_min")]), 1) if any((a.get("pacing") or {}).get("cuts_per_min") for a in our_la) else 0.0
    comp_cpm = round(statistics.mean([(a.get("pacing") or {}).get("cuts_per_min", 0) for a in comp_la if (a.get("pacing") or {}).get("cuts_per_min")]), 1) if any((a.get("pacing") or {}).get("cuts_per_min") for a in comp_la) else 0.0
    comp_durs = [m.get("median_dur_min", 0) for m in comp_metrics if (m.get("median_dur_min") or 0) > 0]
    bench_min = round(statistics.median(comp_durs), 1) if comp_durs else 10.0

    # ============================================================
    # HTML 1: 01_Visual_Mistakes_Guide.html
    # ============================================================
    thumb_cards_html = []
    # Add OUR latest thumbs first, then top 3 booming competitors
    for a in our_la[:2]:
        tm = a.get("thumbnail") or {}
        img_src = (a.get("assets") or {}).get("thumb_b64") or _file_b64((a.get("assets") or {}).get("thumb_path", ""))
        flags_html = " ".join(f'<span class="pill p-amber">{_esc(f)}</span>' for f in (tm.get("flags") or [])) or '<span class="pill p-green">Clean Pop</span>'
        thumb_cards_html.append(
            f'<div class="thumb-card">'
            f'{"<img src=\"" + img_src + "\" alt=\"our thumb\"/>" if img_src else "<div style=\"aspect-ratio:16/9;background:#0f172a;display:grid;place-items:center;color:#64748b\">No Thumb</div>"}'
            f'<div class="thumb-body"><div style="display:flex;justify-content:space-between;gap:6px"><span class="pill p-blue">OUR VIDEO</span><span class="pill p-purple">Pop {tm.get("visual_pop_score","?")}/100</span></div>'
            f'<b>{_esc((a.get("meta") or {}).get("title") or a.get("video_id"))}</b>'
            f'<div class="muted">Views: {_fmt_num((a.get("meta") or {}).get("views"))} · Bright: {tm.get("brightness","—")} · Contrast: {tm.get("contrast","—")} · Sat: {tm.get("saturation","—")}</div>'
            f'<div style="display:flex;gap:4px;flex-wrap:wrap">{flags_html}</div></div></div>'
        )
    for a in comp_la[:3]:
        tm = a.get("thumbnail") or {}
        img_src = (a.get("assets") or {}).get("thumb_b64") or _file_b64((a.get("assets") or {}).get("thumb_path", ""))
        flags_html = " ".join(f'<span class="pill p-amber">{_esc(f)}</span>' for f in (tm.get("flags") or [])) or '<span class="pill p-green">Strong Benchmark</span>'
        thumb_cards_html.append(
            f'<div class="thumb-card">'
            f'{"<img src=\"" + img_src + "\" alt=\"comp thumb\"/>" if img_src else "<div style=\"aspect-ratio:16/9;background:#0f172a;display:grid;place-items:center;color:#64748b\">No Thumb</div>"}'
            f'<div class="thumb-body"><div style="display:flex;justify-content:space-between;gap:6px"><span class="pill p-green">COMP OUTLIER</span><span class="pill p-purple">Pop {tm.get("visual_pop_score","?")}/100</span></div>'
            f'<b>{_esc((a.get("meta") or {}).get("title") or a.get("video_id"))}</b>'
            f'<div class="muted">{_esc(a.get("channel_name",""))} · Views: {_fmt_num((a.get("meta") or {}).get("views"))} · Bright: {tm.get("brightness","—")} · Contrast: {tm.get("contrast","—")}</div>'
            f'<div style="display:flex;gap:4px;flex-wrap:wrap">{flags_html}</div></div></div>'
        )

    # Frame-by-frame Contact Sheets per analyzed video
    contact_blocks = []
    for a in local_analyses[:4]:
        role_pill = '<span class="pill p-blue">OUR VIDEO</span>' if a.get("ownership") == "ours" else '<span class="pill p-green">COMPETITOR</span>'
        pac = a.get("pacing") or {}
        aud = a.get("audio") or {}
        tr = a.get("transcript") or {}
        assets = a.get("assets") or {}
        hook_b64 = _file_b64(assets.get("hook_grid_path", ""))
        tl_b64 = _file_b64(assets.get("timeline_grid_path", ""))
        fl_b64 = _file_b64(assets.get("flagged_grid_path", ""))
        issues_li = "".join(f'<li>{_esc(x)}</li>' for x in (a.get("measured_issues") or ["No critical measured threshold breached."]))
        wpm_lo, wpm_hi = (95, 120) if niche == "slow_english" else (130, 160)
        contact_blocks.append(
            f'<div class="card">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap">'
            f'<div>{role_pill} <b style="font-size:15px;margin-left:6px">{_esc((a.get("meta") or {}).get("title") or a.get("video_id"))}</b>'
            f'<div class="muted">{_esc(a.get("channel_name",""))} · Duration: {_fmt_dur((a.get("meta") or {}).get("duration_sec"))} · Transcript: {_esc(tr.get("source","none"))} · Rep: {tr.get("repetition_pct",0)}%</div></div>'
            f'<div style="display:flex;gap:6px;flex-wrap:wrap">'
            f'<span class="pill p-blue">{pac.get("cuts_per_min","—")} cuts/min</span>'
            f'<span class="pill p-amber">Longest static: {pac.get("longest_static_shot_sec","—")}s @ {_esc(pac.get("longest_static_at","—"))}</span>'
            f'<span class="pill {"p-red" if aud.get("silence_pct",0)>=12 else "p-green"}">Silence: {aud.get("silence_pct","—")}%</span>'
            f'<span class="pill p-purple">Avg WPM: {tr.get("avg_wpm","—")}</span></div></div>'
            f'<div class="grid-2" style="margin-top:10px">'
            f'<div><h3>Hook Contact Sheet (0:02 → 0:25 Click vs Delivery)</h3>{"<img class=\"grid-img\" src=\"" + hook_b64 + "\"/>" if hook_b64 else "<div class=\"muted\">Hook grid unavailable (video not downloaded locally).</div>"}</div>'
            f'<div><h3>Flagged Static Shots (Retention Drop Risk)</h3>{"<img class=\"grid-img\" src=\"" + fl_b64 + "\"/>" if fl_b64 else "<div class=\"muted\">No static shots >= 9s detected or video not downloaded!</div>"}</div>'
            f'</div>'
            f'<h3>Full Video Timeline Grid (Start → End)</h3>'
            f'{"<img class=\"grid-img\" src=\"" + tl_b64 + "\"/>" if tl_b64 else "<div class=\"muted\">Timeline grid unavailable.</div>"}'
            f'<div class="grid-2" style="margin-top:10px">'
            f'<div><h3>Audio &amp; WPM Pacing Curve</h3>{_svg_wpm_line(tr.get("wpm_per_min") or [], wpm_lo, wpm_hi)}'
            f'<div class="muted">Mean Volume: {aud.get("mean_volume_db","—")} dB · Peak: {aud.get("max_volume_db","—")} dB · Clipping: {"YES" if aud.get("clipping_risk") else "No"} · Dead-air segments: {aud.get("silence_count",0)}</div></div>'
            f'<div><h3>Measured Forensic Flags</h3><ul class="clean">{issues_li}</ul>'
            f'<h3>0–30s Hook Transcript</h3><div class="muted" style="background:#070d1a;border:1px solid #1e293b;border-radius:8px;padding:8px 10px">{_esc(tr.get("hook_0_30s_text") or "Captions/Whisper transcript unavailable.")}</div></div>'
            f'</div></div>'
        )

    # Mistake timeline table (from Antigravity Chat synthesis OR measured static shots)
    mistake_rows = list(synthesis.get("visual_mistake_timeline") or [])
    if not mistake_rows:
        for a in our_la:
            for sh in ((a.get("pacing") or {}).get("flagged_static_shots") or [])[:4]:
                mistake_rows.append({
                    "timestamp": _fmt_dur(sh["start"]),
                    "severity": "high" if sh["dur_sec"] >= 14 else "medium",
                    "measured_or_estimate": "measured",
                    "video_ref": (a.get("meta") or {}).get("title", a["video_id"])[:36],
                    "issue": f"Static shot held for {sh['dur_sec']}s (FFmpeg measured — retention drop risk).",
                    "fix": "Cut angle, zoom-in 108%, ya B-roll / vocab popup add karein har 4–6s baad.",
                })
    mistake_trs = "".join(
        f'<tr><td><b>{_esc(r.get("timestamp",""))}</b></td>'
        f'<td><span class="pill {"p-red" if r.get("severity")=="high" else ("p-amber" if r.get("severity")=="medium" else "p-blue")}">{_esc(str(r.get("severity","med")).upper())}</span></td>'
        f'<td><span class="pill p-purple">{_esc(r.get("measured_or_estimate","visual"))}</span></td>'
        f'<td>{_esc(r.get("video_ref",""))}</td>'
        f'<td>{_esc(r.get("issue",""))}</td>'
        f'<td style="color:#6ee7b7">{_esc(r.get("fix",""))}</td></tr>'
        for r in mistake_rows
    ) or '<tr><td colspan="6" class="muted">No flagged visual timeline mistakes yet — run Stage 02 (`analyze-job`) and inspect contact sheets.</td></tr>'

    # Cut speed bar chart comparison
    cut_chart_items = [
        (
            ("OUR: " if a.get("ownership") == "ours" else "CMP: ") + str(a.get("channel_name") or a["video_id"])[:8],
            float((a.get("pacing") or {}).get("cuts_per_min") or 0),
            "#3b82f6" if a.get("ownership") == "ours" else "#10b981",
        )
        for a in local_analyses
        if (a.get("pacing") or {}).get("cuts_per_min")
    ]
    sil_chart_items = [
        (
            ("OUR: " if a.get("ownership") == "ours" else "CMP: ") + str(a.get("channel_name") or a["video_id"])[:8],
            float((a.get("audio") or {}).get("silence_pct") or 0),
            "#ef4444" if float((a.get("audio") or {}).get("silence_pct") or 0) >= 12 else "#f59e0b",
        )
        for a in local_analyses
        if (a.get("audio") or {}).get("silence_pct") is not None
    ]

    gate_rows = "".join(
        f'<tr><td><b>{_esc(g["check"])}</b></td>'
        f'<td><span class="pill {"p-green" if g["status"]=="PASS" else ("p-red" if g["status"]=="FAIL" else "p-amber")}">{_esc(g["status"])}</span></td>'
        f'<td>{_esc(g["detail"])}</td></tr>'
        for g in pre_upload_gate
    )

    html1 = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=device-width,initial-scale=1.0"/>
<title>01 Visual Mistakes Guide — {_esc(gname)} | YT Growth Strategist</title>
<style>{_SHARED_CSS}</style></head>
<body><div class="shell">
  <div class="topbar">
    <div class="brand"><div class="logo-mark">YG</div><div>
      <h1>01 · Visual Mistakes &amp; Frame Audit — {_esc(gname)}</h1>
      <div class="sub">YT Growth Strategist v3.0 · Zero-API Local FFmpeg/Whisper Forensics · Generated {_esc(now_lbl)}</div>
    </div></div>
    <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">
      <span class="pill p-green">ZERO EXTERNAL API</span>
      <span class="pill p-blue">{len(local_analyses)} Videos Audited</span>
      <a class="btn-link" href="02_Growth_Strategy_Playbook.html">Open 02 Growth Strategy →</a>
    </div>
  </div>

  <div class="callout">
    <b>Honesty Check:</b> Measured numbers (cuts/min, static shot seconds, dead-air %, WPM, thumbnail contrast) direct FFmpeg/PIL/Whisper measurements hain.
    Visual critiques contact sheets se dekhe gaye hain. Asli retention/CTR ground-truth: <b>{_esc(studio_notes or "Data unavailable — Studio CSV/metrics add karein")}</b>.
  </div>

  <div class="grid-kpi">
    <div class="kpi"><div class="lbl">Our Channel Score</div><div class="val" style="color:#60a5fa">{avg_q}/100</div><div class="hint">VidIQ-style composite</div></div>
    <div class="kpi"><div class="lbl">Our Avg Title Score</div><div class="val" style="color:#c084fc">{avg_title}/100</div><div class="hint">Packaging &amp; curiosity</div></div>
    <div class="kpi"><div class="lbl">Our Cuts / Min</div><div class="val" style="color:#fbbf24">{our_cpm or "—"}</div><div class="hint">Competitor avg: {comp_cpm or "—"} cuts/min</div></div>
    <div class="kpi"><div class="lbl">Target Length</div><div class="val" style="color:#34d399">{bench_min}m</div><div class="hint">Booming competitor median</div></div>
    <div class="kpi"><div class="lbl">Flagged Issues</div><div class="val" style="color:#f87171">{len(mistake_rows)}</div><div class="hint">Timestamped fixes below</div></div>
  </div>

  <div class="nav-tabs">
    <button class="tab active" onclick="switchTab('v_pack', this)">Packaging &amp; Thumbnails</button>
    <button class="tab" onclick="switchTab('v_frames', this)">Frame-by-Frame Contact Sheets</button>
    <button class="tab" onclick="switchTab('v_timeline', this)">Mistake Timeline Table</button>
    <button class="tab" onclick="switchTab('v_pacing', this)">Cut Speed &amp; Audio Charts</button>
    <button class="tab" onclick="switchTab('v_gate', this)">Pre-Upload Gate</button>
  </div>

  <div id="v_pack" class="panel active">
    <div class="card"><h2>Thumbnail &amp; Click-Promise Comparison (Our Latest vs Top Booming Outliers)</h2>
      <div class="muted" style="margin-bottom:10px">{_esc(synthesis.get("packaging_audit_roman_urdu") or "Brightness, contrast, saturation aur visual clutter metrics compare kiye gaye hain — mobile par clear subject pop aur emotional curiosity zaroori hai.")}</div>
      <div class="grid-3">{"".join(thumb_cards_html) or '<div class="muted">No thumbnails analyzed yet.</div>'}</div>
    </div>
  </div>

  <div id="v_frames" class="panel">
    {"".join(contact_blocks) or '<div class="card muted">Local video forensics pending — run `python main.py analyze-job --job ...`.</div>'}
  </div>

  <div id="v_timeline" class="panel">
    <div class="card"><h2>Exact Timestamp Mistake &amp; Fix Timeline</h2>
      <table><thead><tr><th>Time</th><th>Severity</th><th>Source</th><th>Video</th><th>Mistake / Drop Risk</th><th>Exact Fix</th></tr></thead>
      <tbody>{mistake_trs}</tbody></table>
    </div>
  </div>

  <div id="v_pacing" class="panel">
    <div class="grid-2">
      <div class="card"><h2>Visual Cut Speed (Cuts / Min — Higher = Faster Energy)</h2>{_svg_bar_chart(cut_chart_items, "/m")}</div>
      <div class="card"><h2>Dead-Air Silence % (Lower = Tighter Retention)</h2>{_svg_bar_chart(sil_chart_items, "%")}</div>
    </div>
    <div class="card"><h2>Audio, Voice &amp; Pacing Audit (Roman Urdu)</h2>
      <p>{_esc(synthesis.get("audio_pacing_audit_roman_urdu") or "Voiceover crisp rakhein, dead-air silences 1.1s se chhote karein, aur har 4–6 second baad visual reset / micro-zoom dein.")}</p>
    </div>
  </div>

  <div id="v_gate" class="panel">
    <div class="card"><h2>Pre-Upload Gate Checklist (Publish Se Pehle Check Karein!)</h2>
      <table><thead><tr><th>Gate Check</th><th>Status</th><th>Detail / Threshold</th></tr></thead><tbody>{gate_rows}</tbody></table>
    </div>
  </div>

  <div class="footer">YT Growth Strategist v3.0 · 100% Zero-API Offline Report · Built inside Antigravity Chat</div>
</div><script>{_SHARED_JS}</script></body></html>"""

    visual_path = out_dir / "01_Visual_Mistakes_Guide.html"
    visual_path.write_text(html1, encoding="utf-8")

    # ============================================================
    # HTML 2: 02_Growth_Strategy_Playbook.html
    # ============================================================
    ypp = synthesis.get("ypp_coppa_verdict") or {}
    ypp_status = ypp.get("status") or (
        "AT_RISK_NEEDS_CHANGES" if any((m.get("anti_repetition") or {}).get("status") == "HIGH_RISK" for m in our_metrics) else "SAFE_WITH_MONITORING"
    )
    ypp_cls = "p-red" if "HIGH" in ypp_status else ("p-amber" if "RISK" in ypp_status else "p-green")

    kkt = synthesis.get("keep_kill_test") or keep_kill_test
    keep_li = "".join(f'<li>{_esc(x)}</li>' for x in (kkt.get("keep") or []))
    kill_li = "".join(f'<li>{_esc(x)}</li>' for x in (kkt.get("kill") or []))
    test_li = "".join(f'<li>{_esc(x)}</li>' for x in (kkt.get("test") or []))

    # Weekly memory delta HTML
    deltas = memory_delta.get("deltas") or {}
    def _d_badge(k: str) -> str:
        d = deltas.get(k) or {}
        if d.get("delta") is None:
            return '<span class="muted">Baseline</span>'
        v = d["delta"]
        cls = "p-green" if v > 0 else ("p-red" if v < 0 else "p-blue")
        sign = "+" if v > 0 else ""
        pct = f' ({sign}{d["pct"]}%)' if d.get("pct") is not None else ""
        return f'<span class="pill {cls}">{sign}{v}{pct}</span>'

    fixed_li = "".join(f'<li>{_esc(x)}</li>' for x in (memory_delta.get("fixed_mistakes") or ["Pichle run se koi nayi fixed mistake record nahi."]))
    rep_li = "".join(f'<li>{_esc(x)}</li>' for x in (memory_delta.get("repeated_mistakes") or ["Koi repeated mistake nahi!"]))
    new_li = "".join(f'<li>{_esc(x)}</li>' for x in (memory_delta.get("new_mistakes") or ["Koi nayi critical issue detect nahi hui."]))

    # Channel comparison table
    ch_rows = "".join(
        f'<tr><td><span class="pill p-blue">OUR</span> <b>{_esc(m.get("channel_name"))}</b></td>'
        f'<td>{_fmt_num(m.get("subscribers"))}</td><td>{_fmt_num(m.get("avg_views"))}</td>'
        f'<td>{m.get("vs_ratio") if m.get("vs_ratio") is not None else "—"}x</td>'
        f'<td>{m.get("median_dur_min","—")}m</td>'
        f'<td>{m.get("avg_title_score","—")}/100</td>'
        f'<td><span class="pill {"p-red" if (m.get("anti_repetition") or {}).get("status")=="HIGH_RISK" else "p-green"}">{(m.get("anti_repetition") or {}).get("template_risk_pct",0)}%</span></td>'
        f'<td><b>{m.get("quality_score",0)}/100</b></td></tr>'
        for m in our_metrics
    ) + "".join(
        f'<tr><td><span class="pill p-green">CMP</span> <b>{_esc(m.get("channel_name"))}</b></td>'
        f'<td>{_fmt_num(m.get("subscribers"))}</td><td>{_fmt_num(m.get("avg_views"))}</td>'
        f'<td>{m.get("vs_ratio") if m.get("vs_ratio") is not None else "—"}x</td>'
        f'<td>{m.get("median_dur_min","—")}m</td>'
        f'<td>{m.get("avg_title_score","—")}/100</td>'
        f'<td>{(m.get("anti_repetition") or {}).get("template_risk_pct",0)}%</td>'
        f'<td><b>{m.get("quality_score",0)}/100</b></td></tr>'
        for m in comp_metrics[:8]
    )

    # Outlier Radar (>= 3x)
    radar_rows = "".join(
        f'<tr><td><b>{_esc(r.get("title"))}</b><div class="muted">{_esc(r.get("channel"))} · {_fmt_dur(r.get("duration_sec"))}</div></td>'
        f'<td>{_fmt_num(r.get("views"))}</td>'
        f'<td>{_esc(r.get("vph") if r.get("vph") is not None else "—")}/h</td>'
        f'<td><span class="pill {"p-red" if float(r.get("outlier",0))>=3 else "p-amber"}">{r.get("outlier",0)}x</span></td>'
        f'<td><b>{r.get("topic_score_25",0)}/25</b></td></tr>'
        for r in radar[:8]
    ) or '<tr><td colspan="5" class="muted">No outliers found yet.</td></tr>'

    # Before vs After Hook Rewrites & Storytelling Fixes
    hook_cards = "".join(
        f'<div class="card"><h3>{_esc(h.get("video_title",""))}</h3>'
        f'<div class="ba-box"><div class="before"><span class="pill p-red">BEFORE</span><p>{_esc(h.get("before",""))}</p></div>'
        f'<div class="after"><span class="pill p-green">AFTER</span><p>{_esc(h.get("after",""))}</p></div></div>'
        f'<div class="muted" style="margin-top:6px"><b>Kyun Behtar:</b> {_esc(h.get("why",""))}</div></div>'
        for h in (synthesis.get("hook_rewrites") or [])
    ) or '<div class="card muted">Hook rewrites Antigravity Chat Stage 03 (`chat_synthesis.json`) se populate hotay hain.</div>'

    story_cards = "".join(
        f'<div class="card"><h3>{_esc(s.get("scene_or_timestamp",""))} — {_esc(s.get("problem",""))}</h3>'
        f'<div class="ba-box"><div class="before"><span class="pill p-red">BEFORE</span><p>{_esc(s.get("before",""))}</p></div>'
        f'<div class="after"><span class="pill p-green">AFTER</span><p>{_esc(s.get("after",""))}</p></div></div></div>'
        for s in (synthesis.get("storytelling_fixes") or [])
    ) or '<div class="card muted">Scene-break &amp; storytelling rewrites Stage 03 (`chat_synthesis.json`) mein add karein.</div>'

    # Anti-cannibalization table
    ac_rows = "".join(
        f'<tr><td><b>{_esc(a.get("channel",""))}</b></td><td>{_esc(a.get("unique_angle",""))}</td><td>{_esc(a.get("length_target",""))}</td><td>{_esc(a.get("avoid_overlap",""))}</td></tr>'
        for a in (synthesis.get("anti_cannibalization_plan") or [])
    ) or "".join(
        f'<tr><td><b>{_esc(m.get("channel_name",""))}</b></td><td>Distinct series theme / lead character lock karein</td><td>{bench_min}m</td><td>Doosre channels ke title templates aur thumbnails repeat na karein</td></tr>'
        for m in our_metrics
    )

    # Comment Forensics aggregated
    all_req, all_q, all_crit, all_praise = [], [], [], []
    for a in local_analyses:
        cf = a.get("comments") or {}
        tag = "OUR" if a.get("ownership") == "ours" else "CMP"
        for x in (cf.get("requests") or [])[:4]:
            all_req.append(f"[{tag}] {x['text']} ({x['likes']}♥)")
        for x in (cf.get("questions_confusion") or [])[:4]:
            all_q.append(f"[{tag}] {x['text']} ({x['likes']}♥)")
        for x in (cf.get("criticism") or [])[:4]:
            all_crit.append(f"[{tag}] {x['text']} ({x['likes']}♥)")
        for x in (cf.get("praise") or [])[:3]:
            all_praise.append(f"[{tag}] {x['text']} ({x['likes']}♥)")

    # Newly discovered booming channels
    disc_rows = "".join(
        f'<tr><td><b>{_esc(d.get("name",""))}</b><div class="muted">{_esc(d.get("handle",""))}</div></td>'
        f'<td>{_fmt_num(d.get("subscribers"))}</td><td>{_fmt_num(d.get("avg_recent_views"))}</td>'
        f'<td>{d.get("avg_video_min","—")}m</td>'
        f'<td><span class="pill p-green">{_esc(d.get("monetization_signal",""))}</span></td>'
        f'<td><b>{d.get("boom_score",0)}</b></td></tr>'
        for d in discovered[:10]
    ) or '<tr><td colspan="6" class="muted">No newly discovered channels in this run.</td></tr>'

    # Next 3 briefs
    brief_cards = "".join(
        f'<div class="card"><h3>Concept {i}: {_esc(b.get("title",""))}</h3>'
        f'<div class="muted">Length: <b>{_esc(b.get("recommended_length", f"{bench_min} min"))}</b> · Wardrobe/Setting: {_esc(b.get("wardrobe_setting",""))}</div>'
        f'<ul class="clean">'
        f'<li><b>Thumbnail:</b> {_esc(b.get("thumbnail_visual",""))}</li>'
        f'<li><b>Cold Open (0–30s):</b> {_esc(b.get("cold_open_5_scenes",""))}</li>'
        f'<li><b>Key Words / Vocab:</b> {_esc(", ".join(b.get("vocab_5_words") or []))}</li>'
        f'<li><b>Moral / Twist:</b> {_esc(b.get("moral_twist",""))}</li>'
        f'<li><b>Editor Checklist:</b> {_esc(b.get("editor_checklist",""))}</li></ul></div>'
        for i, b in enumerate((synthesis.get("next_3_video_briefs") or []), 1)
    ) or '<div class="card muted">Production Bridge briefs exported in `exports/`.</div>'

    score_chart = _svg_bar_chart(
        [(m.get("channel_name", "")[:8], float(m.get("quality_score", 0)), "#3b82f6") for m in our_metrics[:4]]
        + [(m.get("channel_name", "")[:8], float(m.get("quality_score", 0)), "#10b981") for m in comp_metrics[:4]],
        "",
    )
    kw_pills = " ".join(f'<span class="pill p-blue">{_esc(k["keyword"])} ({k["videos"]})</span>' for k in keywords[:16]) or '<span class="muted">No keywords</span>'

    html2 = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=device-width,initial-scale=1.0"/>
<title>02 Growth Strategy Playbook — {_esc(gname)} | YT Growth Strategist</title>
<style>{_SHARED_CSS}</style></head>
<body><div class="shell">
  <div class="topbar">
    <div class="brand"><div class="logo-mark">GS</div><div>
      <h1>02 · Growth Strategy Playbook — {_esc(gname)}</h1>
      <div class="sub">YT Growth Strategist v3.0 · Weekly Memory + VidIQ/TubeBuddy Engine · Generated {_esc(now_lbl)}</div>
    </div></div>
    <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">
      <span class="pill {ypp_cls}">YPP: {_esc(ypp_status)}</span>
      <span class="pill p-purple">SEQUENTIAL · NO /SWARM</span>
      <a class="btn-link" href="01_Visual_Mistakes_Guide.html">← Open 01 Visual Mistakes Guide</a>
    </div>
  </div>

  <div class="card" style="display:flex;align-items:center;gap:18px;flex-wrap:wrap;background:linear-gradient(135deg,#0f1f3d,#0d1527)">
    {_svg_donut(avg_q, 100, "SCORE", "#3b82f6")}
    <div style="flex:1;min-width:260px">
      <h2 style="margin-bottom:4px">Executive Debrief (Roman Urdu)</h2>
      <div>{_esc(synthesis.get("executive_summary_roman_urdu") or memory_delta.get("summary_roman_urdu") or "Weekly audit data tayyar hai — niche Keep / Kill / Test aur Outlier Radar review karein.")}</div>
    </div>
  </div>

  <div class="grid-3" style="margin-bottom:14px">
    <div class="kkt-keep"><h3 style="margin:0;color:#34d399">✅ KEEP (Yeh Rakhein)</h3><ul class="clean">{keep_li}</ul></div>
    <div class="kkt-kill"><h3 style="margin:0;color:#f87171">🛑 KILL (Yeh Band Karein)</h3><ul class="clean">{kill_li}</ul></div>
    <div class="kkt-test"><h3 style="margin:0;color:#60a5fa">🧪 TEST (Is Haftay 1 Tajurba)</h3><ul class="clean">{test_li}</ul></div>
  </div>

  <div class="nav-tabs">
    <button class="tab active" onclick="switchTab('g_mem', this)">Weekly Memory Delta</button>
    <button class="tab" onclick="switchTab('g_bench', this)">Channels &amp; Outliers (3x+)</button>
    <button class="tab" onclick="switchTab('g_hooks', this)">Hooks &amp; Storytelling</button>
    <button class="tab" onclick="switchTab('g_comments', this)">Comment Forensics</button>
    <button class="tab" onclick="switchTab('g_ypp', this)">YPP / COPPA &amp; Bridge</button>
  </div>

  <div id="g_mem" class="panel active">
    <div class="grid-kpi">
      <div class="kpi"><div class="lbl">Avg Quality Score</div><div class="val">{avg_q}</div><div class="hint">{_d_badge("avg_quality_score")}</div></div>
      <div class="kpi"><div class="lbl">Avg Views</div><div class="val">{_fmt_num((memory_delta.get("current_snapshot") or {}).get("avg_views", 0))}</div><div class="hint">{_d_badge("avg_views")}</div></div>
      <div class="kpi"><div class="lbl">Total Subscribers</div><div class="val">{_fmt_num((memory_delta.get("current_snapshot") or {}).get("total_subs", 0))}</div><div class="hint">{_d_badge("total_subs")}</div></div>
      <div class="kpi"><div class="lbl">Our Outliers</div><div class="val">{(memory_delta.get("current_snapshot") or {}).get("our_outliers", 0)}</div><div class="hint">{_d_badge("our_outliers")}</div></div>
    </div>
    <div class="card"><h2>Weekly Delta vs Previous Audit ({_esc(memory_delta.get("previous_date") or "Baseline Run")})</h2>
      <p>{_esc(memory_delta.get("summary_roman_urdu",""))}</p>
      <div class="grid-3">
        <div class="kkt-keep"><b>🎉 Fixed Mistakes</b><ul class="clean">{fixed_li}</ul></div>
        <div class="kkt-kill"><b>🔁 Repeated Mistakes</b><ul class="clean">{rep_li}</ul></div>
        <div class="kkt-test"><b>🆕 New Signals</b><ul class="clean">{new_li}</ul></div>
      </div>
    </div>
    <div class="card"><h2>Anti-Cannibalization Plan (Channels Aapas Mein Na Takrayein)</h2>
      <table><thead><tr><th>Channel</th><th>Unique Angle</th><th>Length Target</th><th>Avoid Overlap</th></tr></thead><tbody>{ac_rows}</tbody></table>
    </div>
  </div>

  <div id="g_bench" class="panel">
    <div class="card"><h2>Quality Score Benchmark (Blue = Ours, Green = Competitors)</h2>{score_chart}</div>
    <div class="card"><h2>Channel Leaderboard (VidIQ / TubeBuddy Metrics)</h2>
      <table><thead><tr><th>Channel</th><th>Subs</th><th>Avg Views</th><th>V/S</th><th>Med Len</th><th>Title Score</th><th>Rep Risk</th><th>Score</th></tr></thead><tbody>{ch_rows}</tbody></table>
    </div>
    <div class="card"><h2>Outlier Radar (&gt;= 3x Viral Topics) &amp; Niche Keywords</h2>
      <div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:12px">{kw_pills}</div>
      <table><thead><tr><th>Outlier Video</th><th>Views</th><th>VPH</th><th>Outlier</th><th>Topic /25</th></tr></thead><tbody>{radar_rows}</tbody></table>
    </div>
    <div class="card"><h2>Newly Discovered Booming Competitors</h2>
      <table><thead><tr><th>Channel</th><th>Subs</th><th>Avg Views</th><th>Avg Len</th><th>Monetization Signal*</th><th>Boom</th></tr></thead><tbody>{disc_rows}</tbody></table>
      <div class="muted" style="margin-top:6px">*Public ad-signal / 1K+ subs estimate only — exact competitor revenue/monetization status is private.</div>
    </div>
  </div>

  <div id="g_hooks" class="panel">
    <div class="card"><h2>Exact Video Duration &amp; Structure Strategy</h2>
      <p>{_esc(synthesis.get("length_strategy_roman_urdu") or f"Booming competitor median length {bench_min} min hai. Pehle 0–15s conflict hook, mid-video pattern interrupt, aur crisp payoff/quiz structure use karein.")}</p>
    </div>
    <h2 style="margin:12px 0 8px">CTR, Hook &amp; First 30s Rewrites (Before → After)</h2>
    {hook_cards}
    <h2 style="margin:14px 0 8px">Storytelling &amp; Scene-Break Mistakes (Before → After)</h2>
    {story_cards}
  </div>

  <div id="g_comments" class="panel">
    <div class="card"><h2>Comment-Section Forensics (Honest Analytics Substitute)</h2>
      <p>{_esc(synthesis.get("comment_forensics_summary_roman_urdu") or "Real YouTube comments scan kiye gaye hain taake audience demands, confusions aur drop clues bina private analytics ke nikal sakein.")}</p>
      <div class="grid-2">
        <div class="kkt-test"><b>💡 Topic / Character Requests</b><ul class="clean">{"".join(f"<li>{_esc(x)}</li>" for x in all_req[:8]) or "<li class='muted'>No requests captured.</li>"}</ul></div>
        <div class="kkt-kill"><b>⚠️ Criticism / Drop Signals</b><ul class="clean">{"".join(f"<li>{_esc(x)}</li>" for x in all_crit[:8]) or "<li class='muted'>No criticism signals captured.</li>"}</ul></div>
        <div class="card" style="margin:0"><b>❓ Audience Questions / Confusion</b><ul class="clean">{"".join(f"<li>{_esc(x)}</li>" for x in all_q[:8]) or "<li class='muted'>No questions captured.</li>"}</ul></div>
        <div class="kkt-keep"><b>❤️ Top Praise (What's Working)</b><ul class="clean">{"".join(f"<li>{_esc(x)}</li>" for x in all_praise[:6]) or "<li class='muted'>No praise captured.</li>"}</ul></div>
      </div>
    </div>
  </div>

  <div id="g_ypp" class="panel">
    <div class="card"><h2>Honest YPP Monetization &amp; COPPA Safety Shield</h2>
      <div style="margin-bottom:8px"><span class="pill {ypp_cls}" style="font-size:13px">{_esc(ypp_status)}</span></div>
      <p><b>Template Repetition Check:</b> {_esc(ypp.get("repetition_note") or "Har episode mein setting, wardrobe, conflict aur hook structure visibly change karein.")}</p>
      <p><b>COPPA / Made-for-Kids Note:</b> {_esc(ypp.get("coppa_note") or "Audience setting 100% honest rakhein; adult/family ESL learner framing clearly maintain karein.")}</p>
      <ul class="clean">{"".join(f"<li>{_esc(x)}</li>" for x in (ypp.get("action_items") or ["Template-based intros aur duplicate lengths khatam karein."]))}</ul>
    </div>
    <h2 style="margin:12px 0 8px">Next Week Ready-to-Produce Briefs (Production Bridge)</h2>
    {brief_cards}
    <div class="card"><h2>Bridge Export Files</h2>
      <ul class="clean">
        <li><code>{_esc((bridge_paths or {}).get("brief_md",""))}</code></li>
        <li><code>{_esc((bridge_paths or {}).get("editor_spec_json",""))}</code></li>
        <li><code>{_esc((bridge_paths or {}).get("patterns_json",""))}</code></li>
      </ul>
    </div>
  </div>

  <div class="footer">YT Growth Strategist v3.0 · Live Cross-Question Ready inside Antigravity Chat · Zero External API</div>
</div><script>{_SHARED_JS}</script></body></html>"""

    playbook_path = out_dir / "02_Growth_Strategy_Playbook.html"
    playbook_path.write_text(html2, encoding="utf-8")

    # Compact markdown summary
    summary_md = out_dir / f"{gk}_weekly_summary.md"
    summary_md.write_text(
        "\n".join([
            f"# YT Growth Strategist v3.0 — {gname} ({date_str})",
            f"- **Visual Guide HTML:** `{visual_path}`",
            f"- **Growth Playbook HTML:** `{playbook_path}`",
            f"- **Memory Delta:** {memory_delta.get('summary_roman_urdu', '')}",
            f"- **YPP Status:** {ypp_status}",
            "",
            "## Keep / Kill / Test",
            *[f"- KEEP: {x}" for x in (kkt.get("keep") or [])],
            *[f"- KILL: {x}" for x in (kkt.get("kill") or [])],
            *[f"- TEST: {x}" for x in (kkt.get("test") or [])],
        ]),
        encoding="utf-8",
    )

    return {
        "visual_guide_html": str(visual_path),
        "strategy_playbook_html": str(playbook_path),
        "summary_md": str(summary_md),
    }
