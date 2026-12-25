"""Pro Visual Agency HTML Dashboard Builder (OverseerOS + vidIQ + Audit Style)."""

from __future__ import annotations

import html
import json
from datetime import datetime
from pathlib import Path
from typing import Any

from bridge_exporter import read_published_tracker
from env_loader import REPORTS_DIR, ensure_dirs
from yt_fetcher import cache_video_images


def _e(val: Any) -> str:
    return html.escape(str(val if val is not None else ""))


def _fmt(n: Any) -> str:
    if n is None:
        return "N/A"
    try:
        n = float(n)
    except Exception:
        return str(n)
    if n >= 1_000_000:
        return f"{n/1_000_000:.2f}M"
    if n >= 1_000:
        return f"{n/1_000:.1f}K"
    return f"{int(n):,}"


def _gauge_svg(score: int, label: str = "Agency Health") -> str:
    r = 40
    c = 2 * 3.14159 * r
    pct = max(0, min(100, int(score)))
    off = c * (1 - pct / 100.0)
    col = "#10b981" if pct >= 70 else ("#f59e0b" if pct >= 45 else "#ef4444")
    return f"""
    <div class="gauge-box">
      <svg width="104" height="104" viewBox="0 0 104 104">
        <circle cx="52" cy="52" r="{r}" fill="none" stroke="rgba(148,163,184,.2)" stroke-width="9"/>
        <circle cx="52" cy="52" r="{r}" fill="none" stroke="{col}" stroke-width="9"
          stroke-dasharray="{c:.1f}" stroke-dashoffset="{off:.1f}" stroke-linecap="round"
          transform="rotate(-90 52 52)"/>
        <text x="52" y="54" text-anchor="middle" dominant-baseline="middle" font-size="22" font-weight="800" fill="currentColor">{pct}</text>
      </svg>
      <div class="muted" style="font-size:11px;text-align:center;">{_e(label)}</div>
    </div>"""


def _donut_svg(long_v: int, short_v: int) -> str:
    tot = max(1, long_v + short_v)
    lp = round((long_v / tot) * 100, 1)
    sp = round(100 - lp, 1)
    r = 36
    c = 2 * 3.14159 * r
    l_dash = c * (lp / 100.0)
    return f"""
    <div class="row" style="gap:16px;">
      <svg width="96" height="96" viewBox="0 0 96 96">
        <circle cx="48" cy="48" r="{r}" fill="none" stroke="#f59e0b" stroke-width="12"/>
        <circle cx="48" cy="48" r="{r}" fill="none" stroke="#3b82f6" stroke-width="12"
          stroke-dasharray="{l_dash:.1f} {c:.1f}" transform="rotate(-90 48 48)"/>
      </svg>
      <div>
        <div><span class="dot" style="background:#3b82f6"></span> <b>Long-form:</b> {_fmt(long_v)} ({lp}%)</div>
        <div style="margin-top:6px;"><span class="dot" style="background:#f59e0b"></span> <b>Shorts:</b> {_fmt(short_v)} ({sp}%)</div>
      </div>
    </div>"""


def _bars_svg(rows: list[tuple[str, float, str]]) -> str:
    if not rows:
        return "<p class='muted'>Chart data unavailable.</p>"
    mx = max((r[1] for r in rows), default=1) or 1
    parts = []
    for i, (lbl, val, col) in enumerate(rows[:8]):
        y = 14 + i * 32
        w = max(8, int((val / mx) * 330))
        parts.append(
            f'<text x="4" y="{y+14}" font-size="11.5" fill="currentColor">{_e(lbl[:24])}</text>'
            f'<rect x="175" y="{y}" width="{w}" height="18" rx="5" fill="{col}"/>'
            f'<text x="{182+w}" y="{y+13}" font-size="11.5" font-weight="600" fill="currentColor">{_fmt(val)}</text>'
        )
    h = 22 + len(rows[:8]) * 32
    return f'<svg viewBox="0 0 580 {h}" style="width:100%;height:auto;">{"".join(parts)}</svg>'


def _viral_grid_card(v: dict[str, Any], channel_name: str) -> str:
    vid = v.get("video_id", "")
    imgs = cache_video_images(vid) if vid else {"thumbnail_b64": "", "frames_b64": []}
    thumb = f'<img src="{imgs["thumbnail_b64"]}" class="vgrid-thumb" alt="thumb">' if imgs["thumbnail_b64"] else ""
    out = v.get("outlier_score", 0)
    pill_cls = "pill-green" if out >= 3.0 else ("pill-blue" if out >= 1.5 else "pill-amber")
    return f"""
    <div class="vgrid-card">
      <div class="vgrid-img-wrap">
        {thumb}
        <span class="outlier-float {pill_cls}">{out}x reach</span>
      </div>
      <div class="vgrid-body">
        <div class="muted" style="font-size:11px;">{_e(channel_name)}</div>
        <a target="_blank" href="https://youtu.be/{_e(vid)}" class="vgrid-title">{_e((v.get('title') or '')[:68])}</a>
        <div class="row-between muted" style="margin-top:6px;font-size:11.5px;">
          <span>{_fmt(v.get('views'))} views</span>
          <span>{round((v.get('duration_sec') or 0)/60, 1)} min</span>
        </div>
      </div>
    </div>"""


def _teardown_card(v: dict[str, Any], w: dict[str, Any] | None, ch_name: str, is_ours: bool = False) -> str:
    vid = v.get("video_id", "")
    imgs = cache_video_images(vid) if vid else {"thumbnail_b64": "", "frames_b64": []}
    thumb = f'<img src="{imgs["thumbnail_b64"]}" class="td-thumb">' if imgs["thumbnail_b64"] else ""
    frames = "".join(f'<img src="{f}" class="td-frame">' for f in imgs["frames_b64"])
    role_badge = '<span class="pill pill-blue">OUR VIDEO</span>' if is_ours else '<span class="pill pill-purple">COMPETITOR</span>'

    if w:
        teach = w.get("teaching") or {}
        pacing = w.get("scene_pacing") or {}
        bg = w.get("bad_vs_good_split") or {}
        leaks = ", ".join(w.get("prompt_or_template_leaks") or [])
        drops = "".join(
            f"<li><b>{_e(d.get('time',''))}:</b> {_e(d.get('issue',''))}</li>"
            for d in (w.get("boredom_or_drop_points") or [])[:3]
        )
        moments = " · ".join(
            f'<a target="_blank" href="https://youtu.be/{_e(vid)}?t={_e(str(m.get("time","0:00")).replace(":","m"))}">{_e(m.get("time",""))} {_e((m.get("note") or "")[:32])}</a>'
            for m in (w.get("key_moments") or [])[:4]
        )
        bg_line = (
            f"Bad: <b>{bg.get('bad_pct','?')}%</b> · Good: <b>{bg.get('good_pct','?')}%</b> · Karma: {_e(bg.get('karma_timestamp','?'))}"
            if bg else "Run fresh watch for Bad/Good %"
        )
        body = f"""
        <div class="grid2" style="margin-top:8px;">
          <div class="mini-box"><b>Hook (0–30s) [{_e(w.get('hook_type',''))}]:</b><br>{_e(w.get('hook_0_30s',''))}</div>
          <div class="mini-box"><b>Bad vs Good &amp; Pacing:</b><br>{bg_line}<br>{_e(pacing.get('cuts_per_min',0))} cuts/min · {_e(pacing.get('avg_scene_sec',0))}s/scene · WPM: {_e((w.get('narration') or {}).get('words_per_minute_est','?'))} · Pause: {_e((w.get('narration') or {}).get('pause_between_sentences_sec_est','?'))}s</div>
          <div class="mini-box"><b>Teaching Signals:</b><br>Badge: {_e(teach.get('level_stated','-'))} · Subtitles: {_e(teach.get('subtitles'))} · Vocab: {_e(teach.get('vocab_popups',0))} · Quiz: {_e(teach.get('quiz'))}</div>
          <div class="mini-box"><b>Repetition, Leaks &amp; Risks:</b><br>Template Similarity: <b>{_e(w.get('template_similarity_hint','?'))}</b>{f'<br>Leaks: {_e(leaks)}' if leaks else ''}<br>{_e(', '.join(w.get('avoid') or []))}</div>
        </div>
        {f'<div class="alert-warn" style="margin-top:8px;"><b>Drop-off / Boring Points:</b><ul>{drops}</ul></div>' if drops else ''}
        <div class="muted" style="margin-top:6px;"><b>Key Timestamps:</b> {moments or 'N/A'}</div>
        """
    else:
        body = "<p class='muted'>Is video par Gemini frame-watch abhi nahi chala.</p>"

    return f"""
    <div class="card {'ours-border' if is_ours else ''}">
      <div class="row-between">
        <div class="row">{role_badge} <b>{_e(ch_name)}</b> — <a target="_blank" href="https://youtu.be/{_e(vid)}">{_e(v.get('title',''))}</a></div>
        <span class="pill pill-green">{_fmt(v.get('views'))} views · {v.get('outlier_score',0)}x</span>
      </div>
      <div class="media-strip">{thumb}{frames}</div>
      {body}
    </div>"""


def build_group_html_report(
    group_entry: dict[str, Any],
    our_metrics_list: list[dict[str, Any]],
    comp_metrics: list[dict[str, Any]],
    discovered_competitors: list[dict[str, Any]],
    watched_map: dict[str, dict[str, Any]],
    local_audits: list[dict[str, Any]],
    keywords: list[dict[str, Any]],
    topic_radar: list[dict[str, Any]],
    playbook: dict[str, Any],
    bridge_paths: dict[str, str],
    teaching_props: dict[str, Any] | None = None,
) -> dict[str, str]:
    ensure_dirs()
    today = datetime.now().strftime("%Y-%m-%d")
    out_dir = REPORTS_DIR / today
    out_dir.mkdir(parents=True, exist_ok=True)
    key = group_entry.get("key", "group")
    out_html = out_dir / f"{key}_Agency_Audit.html"
    out_md = out_dir / f"{key}_summary.md"

    # Combined KPIs
    all_our_subs = sum((m.get("subscribers") or 0) for m in our_metrics_list)
    our_avg_views = int(sum((m.get("avg_views") or 0) for m in our_metrics_list) / max(1, len(our_metrics_list))) if our_metrics_list else 0
    comp_avg_views = int(sum((m.get("avg_views") or 0) for m in comp_metrics) / max(1, len(comp_metrics))) if comp_metrics else 0
    health = int(sum((m.get("quality_score") or 50) for m in our_metrics_list) / max(1, len(our_metrics_list))) if our_metrics_list else 45

    long_total = sum((m.get("long_vs_shorts") or {}).get("long_views", 0) for m in (our_metrics_list + comp_metrics))
    short_total = sum((m.get("long_vs_shorts") or {}).get("short_views", 0) for m in (our_metrics_list + comp_metrics))

    eng_meta = playbook.get("_engine_meta") or {}
    eng_label = f"{eng_meta.get('pipeline', 'Sequential 2-Pass')} · Models: {', '.join(eng_meta.get('models_used') or ['N/A'])}"
    ypp = playbook.get("ypp_monetization_verdict") or {}
    ypp_status = ypp.get("status", "AT_RISK_NEEDS_CHANGES" if not our_metrics_list else "NEEDS_REVIEW")
    ypp_cls = "pill-green" if "SAFE" in ypp_status else ("pill-red" if "REJECT" in ypp_status else "pill-amber")

    # Charts
    bar_rows: list[tuple[str, float, str]] = [
        (f"OUR: {m.get('channel_name','')}", float(m.get("avg_views", 0)), "#10b981") for m in our_metrics_list
    ] + [
        (m.get("channel_name", ""), float(m.get("avg_views", 0)), "#3b82f6") for m in comp_metrics[:6]
    ]

    # Viral grid
    viral_cards = ""
    for cm in comp_metrics[:4]:
        for v in (cm.get("top_videos") or [])[:2]:
            viral_cards += _viral_grid_card(v, cm.get("channel_name", ""))

    # Teardown cards (OUR videos first, then Competitors)
    our_teardowns = ""
    for om in our_metrics_list:
        for v in (om.get("top_videos") or [])[:2] + (om.get("bottom_videos") or [])[:1]:
            our_teardowns += _teardown_card(v, watched_map.get(v["video_id"]), om.get("channel_name", ""), is_ours=True)

    for la in local_audits:
        mistakes = "".join(f"<li>{_e(x)}</li>" for x in (la.get("mistakes_found") or []))
        fixes = "".join(f"<li>{_e(x)}</li>" for x in (la.get("exact_fixes") or []))
        our_teardowns += f"""
        <div class="card ours-border">
          <div class="row-between"><b>LOCAL SELF-AUDIT: {_e(la.get('source_path',''))}</b><span class="pill pill-amber">YPP: {_e(la.get('ypp_verdict','?'))} | Repetition: {_e(la.get('repetition_risk','?'))}</span></div>
          <div class="grid2" style="margin-top:8px;">
            <div class="alert-bad"><b>Mistakes Found:</b><ul>{mistakes}</ul></div>
            <div class="alert-ok"><b>Exact Fixes:</b><ul>{fixes}</ul></div>
          </div>
        </div>"""

    comp_teardowns = ""
    for cm in comp_metrics[:4]:
        for v in (cm.get("top_videos") or [])[:2]:
            comp_teardowns += _teardown_card(v, watched_map.get(v["video_id"]), cm.get("channel_name", ""), is_ours=False)

    # New booming competitors table
    disc_rows = "".join(
        f"""<tr>
          <td><a target="_blank" href="{_e(d.get('url'))}"><b>{_e(d.get('name'))}</b></a></td>
          <td>{_fmt(d.get('subscribers'))}</td>
          <td>{_fmt(d.get('avg_recent_views'))}</td>
          <td>{_e(d.get('avg_video_min'))} min</td>
          <td>{_e(d.get('vs_ratio'))}x</td>
          <td><span class="pill {'pill-green' if 'Likely' in str(d.get('monetization_signal')) else 'pill-amber'}">{_e(d.get('monetization_signal'))}</span></td>
          <td><a target="_blank" href="https://youtu.be/{_e(d.get('sample_viral_video_id'))}">{_e((d.get('sample_viral_title') or '')[:46])} ({_fmt(d.get('sample_viral_views'))})</a></td>
        </tr>"""
        for d in discovered_competitors
    ) or "<tr><td colspan='7'>Discovery run karein to new booming channels yahan aayenge.</td></tr>"

    # Competitor Matrix
    comp_matrix = ""
    for m in our_metrics_list + comp_metrics:
        is_our = m in our_metrics_list
        lb = m.get("logo_b64") or ""
        logo = f'<img src="{lb}" class="avatar">' if (lb and len(lb) < 220_000) else '<span class="pill" style="padding:2px 7px;">YT</span>'
        comp_matrix += f"""
        <tr style="{'background:rgba(16,185,129,.08);' if is_our else ''}">
          <td><div class="row">{logo}<b>{_e(m.get('channel_name') or m.get('key'))}</b> {'<span class="pill pill-green">OURS</span>' if is_our else ''}</div></td>
          <td>{_fmt(m.get('subscribers'))}</td>
          <td>{_fmt(m.get('avg_views'))}</td>
          <td>{_fmt(m.get('median_views'))}</td>
          <td>{_e(m.get('vs_ratio') if m.get('vs_ratio') is not None else 'N/A')}</td>
          <td>{_e(str(m.get('engagement_pct'))+'%' if m.get('engagement_pct') is not None else 'N/A')}</td>
          <td>{_e(m.get('uploads_per_week') or 'N/A')}/wk</td>
          <td><span class="pill {'pill-green' if m.get('quality_score',0)>=70 else 'pill-amber'}">{m.get('quality_score',0)}/100</span></td>
        </tr>"""

    our_diag_cards = "".join(
        f"""<div class="card ours-border"><h4>{_e(d.get('video_or_channel'))}</h4>
        <p><b>What Went Wrong:</b> {_e(d.get('what_went_wrong'))}</p>
        <p><b>Boredom / Drop Points:</b> {_e(d.get('boredom_points'))}</p>
        <p><b>Exact Fix:</b> {_e(d.get('exact_fix'))}</p></div>"""
        for d in (playbook.get("our_videos_diagnosis") or [])
    )

    brief_cards = "".join(
        f"""<div class="card">
          <div class="row-between"><h4>Concept {i}: {_e(b.get('title'))}</h4><span class="pill pill-blue">{_e(b.get('recommended_length','10-12 min'))}</span></div>
          <p><b>Thumbnail Visual:</b> {_e(b.get('thumbnail_visual'))}</p>
          <p><b>Cold Open (Scenes 1–5):</b> {_e(b.get('cold_open_5_scenes'))}</p>
          <p><b>Target Vocab:</b> {_e(', '.join(b.get('vocab_5_words') or []))}</p>
          <p><b>Moral &amp; Twist:</b> {_e(b.get('moral_twist'))}</p>
          <p><b>Wardrobe &amp; Setting (Anti-Repetition):</b> {_e(b.get('wardrobe_setting'))}</p>
          <p><b>Editor Checklist:</b> {_e(b.get('editor_checklist'))}</p>
        </div>"""
        for i, b in enumerate(playbook.get("next_3_video_briefs") or [], 1)
    )

    strong5 = playbook.get("nichor_strong_5") or ["Sync complete — run full 5-agent analysis for deep findings."]
    faults5 = playbook.get("nichor_faults_5") or ["Add/link our channel URLs or local videos for full self-audit."]
    tasks3 = playbook.get("weekly_tasks_3") or ["Run Agent 01-05 full audit."]

    # Bad vs Good SVG stacked chart for watched videos
    bg_bars: list[str] = []
    by_y = 14
    for vid, w in list(watched_map.items())[:8]:
        bg = w.get("bad_vs_good_split") or {}
        bp = float(bg.get("bad_pct") or 0)
        gp = float(bg.get("good_pct") or 0)
        np_ = max(0.0, float(bg.get("neutral_pct") or (100.0 - bp - gp if (bp or gp) else 0)))
        if bp == 0 and gp == 0:
            continue
        tot_p = max(1.0, bp + gp + np_)
        wb = round(300 * bp / tot_p, 1)
        wg = round(300 * gp / tot_p, 1)
        wn = round(max(0.0, 300 - wb - wg), 1)
        tag = "OUR" if w.get("ownership") == "ours" else "COMP"
        bg_bars.append(
            f'<text x="4" y="{by_y+13}" font-size="11.5" fill="currentColor">{tag}: {_e(vid)}</text>'
            f'<rect x="135" y="{by_y}" width="{wb}" height="16" fill="#ef4444" rx="3"/>'
            f'<rect x="{135+wb}" y="{by_y}" width="{wg}" height="16" fill="#10b981"/>'
            f'<rect x="{135+wb+wg}" y="{by_y}" width="{wn}" height="16" fill="#64748b" rx="3"/>'
            f'<text x="442" y="{by_y+12}" font-size="11" fill="currentColor">Bad {int(bp)}% · Good {int(gp)}%</text>'
        )
        by_y += 28
    bg_svg = f'<svg viewBox="0 0 600 {max(40, by_y+6)}" style="width:100%;height:auto;">{"".join(bg_bars)}</svg>' if bg_bars else "<p class='muted'>Watch videos via Gemini to populate Bad vs Good % ratios.</p>"

    # Teaching Props & Image Lab HTML
    tp = teaching_props or {}
    tp_channels_html = ""
    for ch in (tp.get("channels_analyzed") or []):
        vid = ch.get("video_id", "")
        imgs = cache_video_images(vid) if vid else {"thumbnail_b64": "", "frames_b64": []}
        strip = "".join(f'<img src="{im}" class="td-frame">' for im in ([imgs["thumbnail_b64"]] + imgs["frames_b64"]) if im)
        props_li = "".join(f"<li>{_e(x)}</li>" for x in (ch.get("teaching_props_used") or []))
        ts_li = "".join(f"<li>{_e(x)}</li>" for x in (ch.get("exact_scenes_and_timestamps") or []))
        role_lbl = "GRACE BENCHMARK" if "grace" in str(ch.get("role", "")).lower() else ("OURS" if ch.get("role") == "ours" else "COMPETITOR")
        pill_c = "pill-green" if role_lbl == "OURS" else ("pill-purple" if "GRACE" in role_lbl else "pill-blue")
        tp_channels_html += f"""
        <div class="card {'ours-border' if role_lbl=='OURS' else ''}">
          <div class="row-between"><div><span class="pill {pill_c}">{role_lbl}</span> <b>{_e(ch.get('channel_name'))}</b> (<a target="_blank" href="https://youtu.be/{_e(vid)}">{_e(vid)}</a>)</div><span class="pill">{_e(ch.get('pause_and_wpm_style',''))}</span></div>
          <div class="media-strip">{strip}</div>
          <div class="grid2">
            <div class="mini-box"><b>Teaching Props Used:</b><ul>{props_li}</ul><b>Image &amp; Visual Style:</b><br>{_e(ch.get('image_types_and_visual_style',''))}</div>
            <div class="mini-box"><b>Exact Scenes &amp; Timestamps:</b><ul>{ts_li}</ul></div>
          </div>
        </div>"""

    tp_elems_html = "".join(
        f"""<div class="mini-box">
          <div class="row-between"><b>{_e(el.get('element_name'))}</b><span class="pill pill-green">YPP Asset</span></div>
          <p style="margin:5px 0;"><b>Image Type:</b> {_e(el.get('image_type_to_create'))}</p>
          <p style="margin:4px 0;"><b>Where in Story:</b> {_e(el.get('where_in_story'))}</p>
          <p style="margin:4px 0;"><b>Prompt Rule:</b> <code>{_e(el.get('prompt_snippet'))}</code></p>
          <p class="muted" style="margin:4px 0;"><b>YPP Benefit:</b> {_e(el.get('ypp_benefit'))}</p>
        </div>"""
        for el in (tp.get("separate_teaching_elements") or [])
    )

    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{_e(group_entry.get('name'))} — YT Agency Intelligence Dashboard</title>
<style>
:root {{ --bg:#060b16; --card:#0f172a; --card2:#162033; --text:#f1f5f9; --muted:#94a3b8; --border:#1e293b; --blue:#3b82f6; --green:#10b981; --amber:#f59e0b; --red:#ef4444; }}
body.light {{ --bg:#f4f7fb; --card:#ffffff; --card2:#f8fafc; --text:#0f172a; --muted:#475569; --border:#cbd5e1; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; font-family:"Segoe UI",system-ui,sans-serif; background:var(--bg); color:var(--text); display:flex; min-height:100vh; font-size:13.5px; line-height:1.55; }}
aside {{ width:235px; position:sticky; top:0; height:100vh; overflow:auto; border-right:1px solid var(--border); background:var(--card); padding:18px 12px; flex-shrink:0; }}
aside a {{ display:block; padding:8px 11px; border-radius:8px; color:var(--text); text-decoration:none; font-size:13px; margin-bottom:4px; }}
aside a:hover, aside a.active {{ background:rgba(59,130,246,.16); color:#60a5fa; font-weight:600; }}
main {{ flex:1; padding:20px 26px; max-width:1240px; }}
.hero {{ background:linear-gradient(135deg,#0f172a 0%,#172554 100%); color:#f8fafc; border:1px solid #1e3a8a; border-radius:14px; padding:18px 22px; margin-bottom:16px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:14px; }}
.kpi-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(175px,1fr)); gap:10px; margin-bottom:16px; }}
.kpi {{ background:var(--card); border:1px solid var(--border); border-radius:11px; padding:12px 14px; }}
.kpi .val {{ font-size:21px; font-weight:800; margin-top:4px; }}
.card {{ background:var(--card); border:1px solid var(--border); border-radius:12px; padding:15px 18px; margin-bottom:14px; }}
.ours-border {{ border-left:4px solid var(--green); }}
.grid2 {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(280px,1fr)); gap:12px; }}
.vgrid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(235px,1fr)); gap:12px; }}
.vgrid-card {{ background:var(--card2); border:1px solid var(--border); border-radius:10px; overflow:hidden; }}
.vgrid-img-wrap {{ position:relative; }}
.vgrid-thumb {{ width:100%; height:136px; object-fit:cover; display:block; }}
.outlier-float {{ position:absolute; top:8px; right:8px; padding:3px 8px; border-radius:999px; font-size:11.5px; font-weight:800; }}
.vgrid-body {{ padding:10px 12px; }}
.vgrid-title {{ color:var(--text); text-decoration:none; font-weight:600; font-size:12.5px; display:block; margin-top:3px; }}
.mini-box {{ background:var(--card2); border:1px solid var(--border); border-radius:8px; padding:9px 11px; font-size:12.5px; }}
.row {{ display:flex; align-items:center; gap:9px; flex-wrap:wrap; }}
.row-between {{ display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap; }}
.pill {{ display:inline-block; padding:3px 9px; border-radius:999px; font-size:11.5px; font-weight:700; border:1px solid var(--border); }}
.pill-green {{ background:rgba(16,185,129,.16); color:#34d399; border-color:#059669; }}
.pill-amber {{ background:rgba(245,158,11,.16); color:#fbbf24; border-color:#d97706; }}
.pill-red {{ background:rgba(239,68,68,.16); color:#f87171; border-color:#dc2626; }}
.pill-blue {{ background:rgba(59,130,246,.16); color:#60a5fa; border-color:#2563eb; }}
.pill-purple {{ background:rgba(139,92,246,.16); color:#a78bfa; border-color:#7c3aed; }}
.alert-bad {{ background:rgba(239,68,68,.1); border:1px solid rgba(239,68,68,.35); border-radius:9px; padding:11px 14px; }}
.alert-warn {{ background:rgba(245,158,11,.1); border:1px solid rgba(245,158,11,.35); border-radius:9px; padding:11px 14px; }}
.alert-ok {{ background:rgba(16,185,129,.1); border:1px solid rgba(16,185,129,.35); border-radius:9px; padding:11px 14px; }}
.media-strip {{ display:flex; gap:6px; flex-wrap:wrap; margin:10px 0; }}
.td-thumb {{ width:190px; height:108px; object-fit:cover; border-radius:7px; }}
.td-frame {{ width:124px; height:92px; object-fit:cover; border-radius:7px; }}
.avatar {{ width:28px; height:28px; border-radius:50%; object-fit:cover; }}
.dot {{ width:10px; height:10px; border-radius:50%; display:inline-block; }}
table {{ width:100%; border-collapse:collapse; font-size:12.8px; }}
th,td {{ border-bottom:1px solid var(--border); padding:9px 7px; text-align:left; }}
th {{ color:var(--muted); font-size:11.5px; text-transform:uppercase; }}
.muted {{ color:var(--muted); }}
button, input {{ padding:7px 11px; border-radius:7px; border:1px solid var(--border); background:var(--card); color:var(--text); cursor:pointer; }}
.playbook-text {{ white-space:pre-line; font-size:13.5px; }}
@media (max-width:860px) {{ aside {{ display:none; }} }}
@media print {{ aside,.topbar {{ display:none; }} }}
</style>
</head>
<body>
<aside>
  <h3 style="margin:0 0 4px;">YT Agency OS v2</h3>
  <div class="muted" style="font-size:11px;margin-bottom:12px;">{_e(today)} · {_e(group_entry.get('name'))}</div>
  <a href="#sec-nichor" class="active">1. Nichor &amp; YPP Verdict</a>
  <a href="#sec-weekly">2. Weekly Mentor &amp; Compass</a>
  <a href="#sec-ours">3. Our Videos Self-Audit</a>
  <a href="#sec-props">4. Teaching Props &amp; Image Lab</a>
  <a href="#sec-booming">5. New Booming Competitors</a>
  <a href="#sec-viral">6. Viral Grid &amp; Teardowns</a>
  <a href="#sec-charts">7. Charts &amp; Matrix</a>
  <a href="#sec-playbook">8. Roman Urdu Playbook</a>
  <a href="#sec-bridge">9. Production Bridge</a>
</aside>
<main>
  <div class="row-between topbar" style="margin-bottom:12px;">
    <input placeholder="Search inside dashboard..." oninput="filterDashboard(this.value)" style="min-width:260px;">
    <div class="row">
      <button onclick="document.body.classList.toggle('light')">Light / Dark</button>
      <button onclick="window.print()">Print / Save PDF</button>
    </div>
  </div>

  <div class="hero">
    <div>
      <div class="row"><span class="pill pill-blue">{_e(group_entry.get('niche','').upper())}</span> <span class="pill {ypp_cls}">YPP: {_e(ypp_status)}</span> <span class="pill pill-purple">{_e(eng_label)}</span></div>
      <h1 style="margin:6px 0 4px;font-size:22px;">{_e(group_entry.get('name'))} — Executive Intelligence Report</h1>
      <div style="opacity:.82;font-size:12.5px;">Our Channels: <b>{len(our_metrics_list)}</b> | Competitors Tracked: <b>{len(comp_metrics)}</b> | New Booming Discovered: <b>{len(discovered_competitors)}</b></div>
    </div>
    {_gauge_svg(health, "Our Group Health")}
  </div>

  <div class="kpi-grid">
    <div class="kpi"><div class="muted">Our Total Subs</div><div class="val">{_fmt(all_our_subs)}</div></div>
    <div class="kpi"><div class="muted">Our Avg Views</div><div class="val">{_fmt(our_avg_views)}</div></div>
    <div class="kpi"><div class="muted">Competitor Avg Views</div><div class="val">{_fmt(comp_avg_views)}</div></div>
    <div class="kpi"><div class="muted">Watched Videos Cache</div><div class="val">{len(watched_map)}</div></div>
    <div class="kpi"><div class="muted">Top Niche Keyword</div><div class="val" style="font-size:16px;">{_e(keywords[0]['keyword'] if keywords else 'N/A')}</div></div>
  </div>

  <section id="sec-nichor" class="card">
    <h2>1. 1-Minute Nichor &amp; YPP Monetization Verdict</h2>
    <div class="alert-warn" style="margin-bottom:12px;">
      <div class="row-between"><b>Will We Get Monetized (YPP &amp; COPPA Verdict)?</b><span class="pill {ypp_cls}">{_e(ypp_status)}</span></div>
      <p style="margin:6px 0 4px;">{_e(ypp.get('will_we_monetize_roman_urdu') or 'Run Agent 02 self-audit on our videos/scripts for exact YPP judgment.')}</p>
      <p class="muted" style="margin:4px 0;"><b>Repetition Risk:</b> {_e(ypp.get('repetition_analysis',''))}</p>
      <p class="muted" style="margin:4px 0;"><b>COPPA / Made-for-Kids Warning:</b> {_e(ypp.get('coppa_made_for_kids_warning',''))}</p>
      <ul>{"".join(f"<li>{_e(x)}</li>" for x in (ypp.get('exact_ypp_fixes') or []))}</ul>
    </div>
    <div class="grid2">
      <div class="alert-ok"><h4>5 Strong Points</h4><ul>{"".join(f"<li>{_e(x)}</li>" for x in strong5[:5])}</ul></div>
      <div class="alert-bad"><h4>5 Brutal Faults</h4><ul>{"".join(f"<li>{_e(x)}</li>" for x in faults5[:5])}</ul></div>
    </div>
    <div class="card" style="margin-top:12px;margin-bottom:0;"><h4>Is Hafte Ke 3 Zaroori Kaam</h4><ol>{"".join(f"<li>{_e(x)}</li>" for x in tasks3[:3])}</ol></div>
  </section>

  <section id="sec-weekly" class="card">
    <h2>2. Weekly Mentor Guide — Where Am I Going &amp; Where Am I Failing?</h2>
    <div class="alert-warn" style="margin-bottom:12px;">
      <b>Trajectory Compass (Ham Kahan Ja Rahe Hain?):</b>
      <div class="playbook-text" style="margin-top:4px;">{_e(playbook.get('where_going_and_failing_roman_urdu') or 'Run full audit to generate your weekly trajectory compass.')}</div>
    </div>
    <div class="grid2">
      <div class="mini-box"><h4>Week 1 (Immediate Fixes)</h4><div class="playbook-text">{_e((playbook.get('weekly_roadmap_roman_urdu') or {}).get('week_1',''))}</div></div>
      <div class="mini-box"><h4>Week 2 (Hook &amp; CTR Lab)</h4><div class="playbook-text">{_e((playbook.get('weekly_roadmap_roman_urdu') or {}).get('week_2',''))}</div></div>
      <div class="mini-box"><h4>Week 3 (Length &amp; Retention)</h4><div class="playbook-text">{_e((playbook.get('weekly_roadmap_roman_urdu') or {}).get('week_3',''))}</div></div>
      <div class="mini-box"><h4>Week 4 (Review &amp; YPP Push)</h4><div class="playbook-text">{_e((playbook.get('weekly_roadmap_roman_urdu') or {}).get('week_4',''))}</div></div>
    </div>
  </section>

  <section id="sec-ours" class="card">
    <h2>3. Our Own Videos &amp; Local Scripts Audit (Mistakes &amp; Drop Points)</h2>
    {our_diag_cards}
    {our_teardowns or '<p class="alert-warn">Abhi aapke apne channel links ya local MP4/script paths link nahi hain. GUI mein "My Channels" ya "Local Scripts/Videos" paste karein taake Gemini aapki apni videos check kar ke ghaltiyan bataye!</p>'}
  </section>

  <section id="sec-props" class="card">
    <h2>4. Teaching Props &amp; Visual ESL Image Lab (Grace Daily English + Leaders vs Ours)</h2>
    <div class="alert-ok" style="margin-bottom:12px;">
      <b>Pass 1 Teaching Props Verdict:</b>
      <div class="playbook-text" style="margin-top:4px;">{_e(playbook.get('teaching_props_verdict_roman_urdu') or tp.get('grace_daily_secrets_roman_urdu') or 'Tab 2 mein "5. Analyze Teaching Props & Images (Grace + Comps)" run karein taake Grace Daily English aur top channels ke whiteboards, mom-teaching cutaways, aur image props ka deep audit yahan aaye!')}</div>
    </div>
    <div class="grid2" style="margin-bottom:12px;">
      <div class="mini-box"><h4>Hamare Channels Mein Teaching Props Gaps</h4><div class="playbook-text">{_e(tp.get('our_teaching_props_gaps_roman_urdu') or 'Run Teaching Props Lab for exact gap diagnosis.')}</div></div>
      <div class="mini-box"><h4>Kaunsi Images &amp; Teaching Props Hamein Banani Hain?</h4><div class="playbook-text">{_e(tp.get('recommended_images_and_props_roman_urdu') or playbook.get('teaching_props_integration_roman_urdu') or 'Run Teaching Props Lab for exact image & prop specs.')}</div></div>
    </div>
    {tp_channels_html}
    {f'<h3 style="margin-top:14px;">Separate Teaching Prop Elements Blueprint (Ready for Scenes &amp; Prompting Maker)</h3><div class="grid2">{tp_elems_html}</div>' if tp_elems_html else ''}
  </section>

  <section id="sec-booming" class="card">
    <h2>5. New Booming &amp; Likely-Monetized Competitors Discovered in Market</h2>
    <table><thead><tr><th>Channel</th><th>Subs</th><th>Avg Views</th><th>Avg Length</th><th>V/S Ratio</th><th>YPP Signals</th><th>Sample Viral Video</th></tr></thead><tbody>{disc_rows}</tbody></table>
  </section>

  <section id="sec-viral" class="card">
    <h2>6. Viral Outliers Grid &amp; Frame-by-Frame Video Teardowns</h2>
    <div class="vgrid">{viral_cards or '<p class="muted">Sync competitors first.</p>'}</div>
    <h3 style="margin-top:16px;">Frame-by-Frame Teardowns (Thumbnail + 3 Keyframes)</h3>
    {comp_teardowns or '<p class="muted">Watch videos via Gemini to populate teardowns.</p>'}
  </section>

  <section id="sec-charts" class="card">
    <h2>7. Visual Analytics, Bad-vs-Good % &amp; Competitor Matrix</h2>
    <div class="grid2">
      <div class="mini-box"><h4>Average Views Comparison (Green = Ours, Blue = Competitors)</h4>{_bars_svg(bar_rows)}</div>
      <div class="mini-box"><h4>Watched Videos: Bad vs Good Character Screen-Time %</h4>{bg_svg}<h4 style="margin-top:10px;">Long-Form vs Shorts View Split</h4>{_donut_svg(long_total, short_total)}<h4 style="margin-top:10px;">Real Niche Keywords (0 AI Tokens)</h4><div>{"".join(f'<span class="pill">{_e(k["keyword"])} ({k["videos"]})</span> ' for k in keywords[:14])}</div></div>
    </div>
    <table style="margin-top:12px;"><thead><tr><th>Channel</th><th>Subs</th><th>Avg Views</th><th>Median</th><th>V/S</th><th>Eng %</th><th>Freq</th><th>Score</th></tr></thead><tbody>{comp_matrix}</tbody></table>
  </section>

  <section id="sec-playbook" class="card">
    <h2>8. Deep Roman Urdu Playbook (Length, Script, Visuals, Teaching Props, Future Plan)</h2>
    <div class="grid2">
      <div class="mini-box"><h4>Exact Video Length Strategy</h4><div class="playbook-text">{_e(playbook.get('length_strategy_roman_urdu') or 'Run full audit.')}</div></div>
      <div class="mini-box"><h4>Future Plan (Per Channel Differentiation)</h4><div class="playbook-text">{_e(playbook.get('future_channel_plan_roman_urdu') or 'Run full audit.')}</div></div>
      <div class="mini-box"><h4>Scriptwriting Guide</h4><div class="playbook-text">{_e(playbook.get('scriptwriting_guide_roman_urdu') or 'Run full audit.')}</div></div>
      <div class="mini-box"><h4>Visual Changes Guide</h4><div class="playbook-text">{_e(playbook.get('visual_changes_guide_roman_urdu') or 'Run full audit.')}</div></div>
    </div>
    <div class="grid2" style="margin-top:12px;">
      <div class="mini-box"><h4>Retention &amp; Teaching Elements Blueprint</h4><div class="playbook-text">{_e(playbook.get('retention_blueprint_roman_urdu') or 'Run full audit.')}</div></div>
      <div class="mini-box"><h4>Pass 2: Teaching Props &amp; Image Integration Guide</h4><div class="playbook-text">{_e(playbook.get('teaching_props_integration_roman_urdu') or tp.get('recommended_images_and_props_roman_urdu') or 'Run full audit.')}</div></div>
    </div>
    <div class="grid2" style="margin-top:12px;">
      <div class="mini-box"><b>30 Days:</b> {_e((playbook.get('strategy_30_60_90') or {}).get('day_30',''))}</div>
      <div class="mini-box"><b>60 Days:</b> {_e((playbook.get('strategy_30_60_90') or {}).get('day_60',''))}</div>
      <div class="mini-box"><b>90 Days:</b> {_e((playbook.get('strategy_30_60_90') or {}).get('day_90',''))}</div>
    </div>
  </section>

  <section id="sec-bridge" class="card">
    <h2>9. Direct Production Bridge (Prompting Maker / Faceless Studio / Video Editor)</h2>
    {brief_cards}
    <p class="muted"><b>Exported Files:</b> <code>{_e(bridge_paths.get('brief_md',''))}</code> | <code>{_e(bridge_paths.get('editor_spec_json',''))}</code> | <code>{_e(bridge_paths.get('patterns_json',''))}</code></p>
  </section>
</main>
<script>
function filterDashboard(q) {{
  q = (q || '').toLowerCase();
  document.querySelectorAll('main section').forEach(s => {{
    s.style.display = !q || s.innerText.toLowerCase().includes(q) ? 'block' : 'none';
  }});
}}
</script>
</body></html>"""

    out_html.write_text(html_doc, encoding="utf-8")
    out_md.write_text(
        f"# {group_entry.get('name')} Agency Audit ({today})\n- HTML: `{out_html}`\n- YPP Status: `{ypp_status}`\n- Bridge: `{bridge_paths.get('brief_md','')}`\n",
        encoding="utf-8",
    )
    return {"html_path": str(out_html), "summary_md": str(out_md)}
