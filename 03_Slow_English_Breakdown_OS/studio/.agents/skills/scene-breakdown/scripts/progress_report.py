#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
===============================================================================
  SLOW ENGLISH SCENE BREAKDOWN — PROGRESS REPORT GUI (v3.0 CLEAN DRILL-DOWN)
  Zero Dropdown Clutter! Exact Human Workflow:
    Home (Today / Months / History) -> Click Channel Card ("Robert Family · Date · Time")
      -> Opens Clean Day 01 .. Day 07 Cards (Scenes 1..180 Continuous!)
        -> Open .txt / Preview / Overlay / VO / Download / Folder
  Aesthetic White & Sunny Gold · Pure Python 3 Stdlib · 127.0.0.1 · Strict UTF-8
===============================================================================
"""

import json
import mimetypes
import os
import platform
import socket
import subprocess
import sys
import threading
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

BASE_DIR = Path(__file__).resolve().parents[4]
JOBS_DIR = BASE_DIR / "jobs"
CHANNELS_DIR = BASE_DIR / "channels"
HIST_FILE = BASE_DIR / "gui_data" / "report_history.json"


def load_json(path: Path, default):
    try:
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        pass
    return default


def save_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def get_channel_display_name(cid: str) -> str:
    if not cid:
        return "Custom Channel"
    cfg = load_json(CHANNELS_DIR / cid / "channel.json", {})
    if cfg.get("name"):
        return cfg["name"]
    return cid.replace("_", " ").title()


def is_inside(target: Path, root: Path) -> bool:
    try:
        target.resolve().relative_to(root.resolve())
        return True
    except Exception:
        return False


def open_native(path_str: str):
    p = Path(path_str)
    if not p.exists():
        return False, "Path does not exist"
    sys_os = platform.system()
    if sys_os == "Windows":
        os.startfile(str(p))
    elif sys_os == "Darwin":
        subprocess.Popen(["open", str(p)])
    else:
        subprocess.Popen(["xdg-open", str(p)])
    return True, str(p)


def enrich_entry(e: dict) -> dict:
    jd = Path(e.get("job_dir", ""))
    rec = e.get("recorded_at", "")
    try:
        dt = datetime.fromisoformat(rec) if rec else datetime.fromtimestamp(jd.stat().st_mtime)
    except Exception:
        dt = datetime.now()

    job = load_json(jd / "job.json", {}) if jd.exists() else {}
    rep = load_json(jd / "report.json", {}) if jd.exists() else {}
    man = load_json(jd / "final" / "days_manifest.json", {}) if jd.exists() else {}

    ch_ids = e.get("channels") or [c.get("channel_id") for c in (job.get("channels_queue") or [])] or ["custom"]
    ch_names = [get_channel_display_name(c) for c in ch_ids]
    today_str = datetime.now().strftime("%Y-%m-%d")
    dstr = dt.strftime("%Y-%m-%d")

    return {
        "job_id": e.get("job_id") or jd.name,
        "channel_ids": ch_ids,
        "channel_title": " + ".join(ch_names),
        "date": dstr,
        "date_label": dt.strftime("%d %b %Y"),
        "time_label": dt.strftime("%I:%M %p").lstrip("0"),
        "month_key": dt.strftime("%Y-%m"),
        "month_label": dt.strftime("%B %Y"),
        "is_today": dstr == today_str,
        "recorded_at": dt.isoformat(),
        "status": rep.get("status", "PASS" if (jd / "final" / "days_manifest.json").exists() else "READY"),
        "total_days": int(rep.get("total_days") or man.get("total_days") or e.get("total_days") or 0),
        "total_scenes": int(rep.get("total_scenes") or man.get("total_scenes") or e.get("total_scenes") or 0),
        "error_count": int(rep.get("error_count", 0)),
        "master_integrity": rep.get("master_integrity_status", "—"),
        "job_dir": str(jd.resolve()) if jd.exists() else str(jd),
        "final_dir": str((jd / "final").resolve()) if (jd / "final").exists() else str(jd),
    }


def sync_missing_jobs_into_history() -> list:
    stored = load_json(HIST_FILE, {"entries": []}).get("entries", [])
    by_id = {e.get("job_id"): e for e in stored if e.get("job_id") and Path(e.get("job_dir", "")).exists()}
    if JOBS_DIR.exists():
        for d in sorted(JOBS_DIR.iterdir(), key=lambda x: x.stat().st_mtime, reverse=True):
            if not d.is_dir():
                continue
            if not ((d / "final" / "days_manifest.json").exists() or (d / "report.json").exists()):
                continue
            if d.name in by_id:
                continue
            rep = load_json(d / "report.json", {})
            man = load_json(d / "final" / "days_manifest.json", {})
            job = load_json(d / "job.json", {})
            dt = datetime.fromtimestamp(d.stat().st_mtime)
            by_id[d.name] = {
                "job_id": d.name,
                "date": dt.strftime("%Y-%m-%d"),
                "month_key": dt.strftime("%Y-%m"),
                "month_label": dt.strftime("%B %Y"),
                "recorded_at": dt.isoformat(),
                "channels": [c.get("channel_id") for c in (job.get("channels_queue") or [])] or ["custom"],
                "total_days": rep.get("total_days") or man.get("total_days") or 0,
                "total_scenes": rep.get("total_scenes") or man.get("total_scenes") or 0,
                "job_dir": str(d.resolve()),
                "final_dir": str((d / "final").resolve()),
            }
    merged = sorted(by_id.values(), key=lambda x: x.get("recorded_at", ""), reverse=True)
    save_json(HIST_FILE, {"entries": merged[:200]})
    return merged


def build_overview_payload() -> dict:
    raw_entries = load_json(HIST_FILE, {"entries": []}).get("entries", [])
    enriched = [enrich_entry(e) for e in raw_entries if Path(e.get("job_dir", "")).exists()]
    enriched.sort(key=lambda x: x["recorded_at"], reverse=True)

    today_dt = datetime.now()
    today_cards = [e for e in enriched if e["is_today"]]

    # Group cleanly by Month -> Date -> Channel Run Cards
    months_map = {}
    for e in enriched:
        mk = e["month_key"]
        m_node = months_map.setdefault(mk, {"month_key": mk, "month_label": e["month_label"], "total_runs": 0, "total_scenes": 0, "dates": {}})
        m_node["total_runs"] += 1
        m_node["total_scenes"] += e["total_scenes"]
        m_node["dates"].setdefault(e["date"], {"date": e["date"], "date_label": e["date_label"], "is_today": e["is_today"], "runs": []})["runs"].append(e)

    months = []
    for mk in sorted(months_map.keys(), reverse=True):
        m = months_map[mk]
        dates_arr = [m["dates"][d] for d in sorted(m["dates"].keys(), reverse=True)]
        months.append({
            "month_key": mk,
            "month_label": m["month_label"],
            "total_runs": m["total_runs"],
            "total_scenes": m["total_scenes"],
            "dates": dates_arr,
        })

    return {
        "ok": True,
        "today_date": today_dt.strftime("%Y-%m-%d"),
        "today_label": today_dt.strftime("%A, %d %b %Y"),
        "current_month_label": today_dt.strftime("%B %Y"),
        "today_runs": today_cards,
        "today_scenes": sum(x["total_scenes"] for x in today_cards),
        "today_days": sum(x["total_days"] for x in today_cards),
        "total_runs": len(enriched),
        "months": months,
        "history": enriched,
    }


def build_job_detail(job_dir: Path) -> dict:
    if not job_dir.exists():
        return {"ok": False, "error": "Job folder not found"}
    rep = load_json(job_dir / "report.json", {})
    man = load_json(job_dir / "final" / "days_manifest.json", {})
    job = load_json(job_dir / "job.json", {})
    meta = enrich_entry({
        "job_id": job_dir.name,
        "job_dir": str(job_dir.resolve()),
        "channels": [c.get("channel_id") for c in (job.get("channels_queue") or [])] or ["custom"],
    })
    man_by_day = {int(d["day_number"]): d for d in (man.get("days") or [])}
    days = []
    if rep.get("days"):
        for dr in rep["days"]:
            dm = man_by_day.get(int(dr["day_number"]), {})
            days.append({
                **dr,
                "episodes": dm.get("episodes") or dr.get("episodes") or [],
                "txt_file": dm.get("txt_file") or dr.get("txt_file") or "",
                "md_file": dm.get("md_file") or dr.get("md_file") or "",
                "overlay_file": dm.get("overlay_file") or dr.get("overlay_file") or "",
                "vo_file": dm.get("vo_file") or dr.get("vo_file") or "",
                "txt_size": dm.get("txt_size") or dr.get("txt_size") or 0,
            })
    elif man.get("days"):
        for dm in man["days"]:
            days.append({
                "day_number": dm["day_number"], "label": dm["label"], "status": "READY",
                "actual_scenes": dm["scenes_count"], "expected_scenes": dm["scenes_count"],
                "errors": 0, "warnings": 0, "episodes_count": dm.get("episodes_count", 0),
                "episodes": dm.get("episodes", []), "folder": dm.get("folder", ""),
                "txt_file": dm.get("txt_file", ""), "md_file": dm.get("md_file", ""),
                "overlay_file": dm.get("overlay_file", ""), "vo_file": dm.get("vo_file", ""),
                "txt_size": dm.get("txt_size", 0),
            })

    tech_files = []
    for label, rel in [
        ("scenes.csv (Excel)", "final/_master_data/scenes.csv"),
        ("scenes.jsonl (Master)", "final/_master_data/scenes.jsonl"),
        ("scenes_all_days.md", "final/_master_data/scenes_all_days.md"),
        ("report.json", "report.json"),
        ("bible.md", "bible.md"),
        ("plan.md", "plan.md"),
        ("progress.json", "progress.json"),
    ]:
        fp = job_dir / rel
        if fp.exists():
            tech_files.append({"label": label, "path": str(fp), "size": fp.stat().st_size})

    return {
        "ok": True,
        "meta": meta,
        "silent_beats": rep.get("silent_beats", 0),
        "ecu_percent": rep.get("ecu_percent", "—"),
        "sharing_zip": man.get("sharing_zip", ""),
        "sharing_zip_name": man.get("sharing_zip_name", ""),
        "sharing_zip_size": man.get("sharing_zip_size", 0),
        "sharing_zip_entries": man.get("sharing_zip_entries", []),
        "is_multi_channel": bool(man.get("is_multi_channel", False)),
        "offline_report_html": man.get("offline_report_html", ""),
        "channels_summary": man.get("channels_summary", []),
        "days": days,
        "tech_files": tech_files,
    }


HTML_PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>🎬 Scene Breakdown — Progress Report</title>
  <style>
    :root {
      --bg: #FAF9F6; --card: #FFFFFF; --soft: #F6F4EE;
      --ink: #1C1917; --ink2: #44403C; --mu: #78716C; --line: #E6E2D8;
      --gold: #F59E0B; --gold-bright: #FBBF24; --gold-soft: #FEF3C7; --gold-deep: #B45309;
      --grn: #059669; --grn-bg: #ECFDF5; --grn-line: #A7F3D0;
      --red: #DC2626; --red-bg: #FEF2F2; --red-line: #FECACA;
      --blue: #0284C7; --blue-bg: #F0F9FF; --blue-line: #BAE6FD;
      --shadow: 0 4px 16px rgba(28,25,23,0.05);
      --shadow-hover: 0 10px 26px rgba(245,158,11,0.16);
    }
    * { box-sizing: border-box; }
    body {
      margin: 0; padding: 15px 17px 44px;
      background: radial-gradient(880px 300px at 88% -8%, rgba(251,191,36,0.18), transparent 70%), var(--bg);
      color: var(--ink); font: 13.5px/1.45 "Segoe UI", system-ui, -apple-system, sans-serif;
    }
    .wrap { max-width: 960px; margin: 0 auto; }

    /* HEADER (NO DROPDOWN!) */
    .hdr {
      display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap;
      padding: 13px 17px; margin-bottom: 13px;
      background: #FFFFFF; border: 1px solid var(--line); border-radius: 14px; box-shadow: var(--shadow);
    }
    .brand { display: flex; align-items: center; gap: 10px; }
    .logo {
      width: 36px; height: 36px; border-radius: 11px; display: grid; place-items: center; font-size: 19px;
      background: linear-gradient(135deg, #FEF3C7, #FDE68A); border: 1.5px solid var(--gold);
    }
    .title { font-size: 16.5px; font-weight: 800; }
    .title span { color: var(--gold-deep); }
    .sub { font-size: 11.5px; color: var(--mu); margin-top: 1px; }
    .row { display: flex; gap: 7px; flex-wrap: wrap; align-items: center; }

    .pill {
      display: inline-flex; align-items: center; gap: 4px; font-size: 11px; font-weight: 750;
      padding: 3px 9.5px; border-radius: 99px; border: 1px solid var(--grn-line);
      background: var(--grn-bg); color: #047857; white-space: nowrap;
    }
    .pill.gold { background: var(--gold-soft); color: var(--gold-deep); border-color: #FCD34D; }
    .pill.blue { background: var(--blue-bg); color: var(--blue); border-color: var(--blue-line); }
    .pill.err { background: var(--red-bg); color: var(--red); border-color: var(--red-line); }

    .stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 9px; margin-bottom: 13px; }
    .stat { background: var(--card); border: 1px solid var(--line); border-radius: 12px; padding: 11px; text-align: center; box-shadow: var(--shadow); }
    .stat small { display: block; font-size: 10.5px; font-weight: 750; color: var(--mu); text-transform: uppercase; letter-spacing: .3px; }
    .stat strong { display: block; font-size: 20px; font-weight: 850; margin-top: 2px; }
    @media (max-width: 680px) { .stats { grid-template-columns: repeat(2, 1fr); } }

    .tabs { display: flex; gap: 7px; margin-bottom: 13px; flex-wrap: wrap; }
    .tab-btn {
      padding: 7.5px 15px; border-radius: 10px; font-size: 12.5px; font-weight: 750;
      border: 1.5px solid var(--line); background: #FFFFFF; color: var(--ink2); cursor: pointer;
    }
    .tab-btn.active {
      background: linear-gradient(135deg, var(--gold-bright), var(--gold));
      border-color: #D97706; color: #1C1917;
    }

    button, a.btn {
      display: inline-flex; align-items: center; gap: 5px; text-decoration: none;
      border: 1.5px solid var(--line); background: #FFFFFF; color: var(--ink2);
      border-radius: 8px; padding: 5.5px 11px; font-size: 12px; font-weight: 700; cursor: pointer;
      transition: all .14s;
    }
    button:hover, a.btn:hover { border-color: var(--gold); background: #FFFBEB; color: var(--ink); }
    button.gold, a.btn.gold { background: linear-gradient(135deg, var(--gold-bright), var(--gold)); border-color: #D97706; color: #1C1917; font-weight: 800; }
    button.grn { background: var(--grn-bg); border-color: #6EE7B7; color: #047857; }
    button.red { background: var(--red-bg); border-color: var(--red-line); color: var(--red); }
    input[type="text"] {
      background: var(--soft); border: 1.5px solid var(--line); border-radius: 9px;
      padding: 7px 11px; font-size: 12.5px; color: var(--ink); width: 100%;
    }

    .section-card {
      background: var(--card); border: 1px solid var(--line); border-radius: 14px;
      padding: 15px 17px; box-shadow: var(--shadow); margin-bottom: 12px;
    }
    .sec-hd { display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap; margin-bottom: 11px; }
    .sec-hd h2 { margin: 0; font-size: 14.5px; font-weight: 800; }

    /* CLICKABLE CHANNEL RUN CARD */
    .ch-card {
      display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap;
      padding: 14px 16px; border-radius: 13px; border: 1.5px solid var(--line);
      border-left: 5px solid var(--gold); background: #FFFFFF; margin-top: 10px;
      cursor: pointer; transition: all .15s ease; box-shadow: var(--shadow);
    }
    .ch-card:hover {
      border-color: var(--gold); background: #FFFDF7;
      transform: translateY(-2px); box-shadow: var(--shadow-hover);
    }
    .ch-name { font-size: 16px; font-weight: 850; color: var(--ink); display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
    .ch-meta { font-size: 12px; color: var(--mu); margin-top: 4px; display: flex; gap: 10px; flex-wrap: wrap; align-items: center; }

    /* BREADCRUMB BAR IN DRILL-DOWN */
    .crumb-bar {
      display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap;
      padding: 10px 14px; margin-bottom: 12px; border-radius: 12px;
      background: #FFFBEB; border: 1.5px solid #FCD34D;
    }
    .crumb-title { font-size: 15px; font-weight: 850; color: var(--ink); }
    .crumb-sub { font-size: 11.5px; color: #92400E; font-weight: 600; }

    /* DAY CARDS (DAY 01 -> DAY 07) */
    .day-card {
      padding: 12px 14px; border-radius: 12px; border: 1.5px solid var(--line);
      border-left: 4px solid var(--grn); background: #FFFFFF; margin-top: 9px;
    }
    .day-card:hover { border-color: #FCD34D; border-left-color: var(--grn); }
    .day-card.fail { border-left-color: var(--red); }
    .day-top { display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; }
    .day-title { font-size: 14.5px; font-weight: 850; display: flex; align-items: center; gap: 7px; flex-wrap: wrap; }
    .day-eps { font-size: 11.5px; color: var(--mu); margin-top: 4px; }
    .prog-track { height: 6px; background: #EFECE3; border-radius: 99px; overflow: hidden; margin: 7px 0 9px; }
    .prog-fill { height: 100%; background: linear-gradient(90deg, #10B981, #22C55E); border-radius: 99px; }

    /* MONTH ACCORDION */
    details.month-box {
      border: 1.5px solid var(--line); border-radius: 12px; margin-bottom: 10px; overflow: hidden; background: #FFFFFF;
    }
    details.month-box summary {
      cursor: pointer; padding: 12px 15px; font-size: 14.5px; font-weight: 800;
      background: var(--soft); display: flex; justify-content: space-between; align-items: center;
    }
    .date-group { padding: 11px 14px; border-top: 1px solid var(--line); }
    .date-label { font-size: 12px; font-weight: 800; color: var(--ink2); margin-bottom: 4px; display: flex; align-items: center; gap: 7px; }

    details.tech-box summary { cursor: pointer; font-size: 12px; font-weight: 750; color: var(--mu); }
    .modal-bg {
      position: fixed; inset: 0; background: rgba(28,25,23,0.42); backdrop-filter: blur(4px);
      display: none; align-items: center; justify-content: center; padding: 16px; z-index: 40;
    }
    .modal-bg.open { display: flex; }
    .modal {
      width: 100%; max-width: 820px; max-height: 86vh; display: flex; flex-direction: column;
      background: #FFFFFF; border: 1px solid var(--line); border-radius: 14px; overflow: hidden;
    }
    .modal-hd { display: flex; justify-content: space-between; align-items: center; gap: 8px; padding: 12px 16px; border-bottom: 1px solid var(--line); background: var(--soft); }
    .modal-body { padding: 14px 16px; overflow-y: auto; white-space: pre-wrap; font: 12px/1.55 Consolas, ui-monospace, monospace; }
    .hide { display: none !important; }
    #toast {
      position: fixed; bottom: 16px; left: 50%; transform: translate(-50%, 24px);
      background: #1E293B; color: #FFFFFF; border: 1.5px solid var(--gold);
      padding: 7px 16px; border-radius: 99px; font-size: 12px; font-weight: 700;
      opacity: 0; pointer-events: none; transition: .18s; z-index: 50;
    }
    #toast.on { opacity: 1; transform: translate(-50%, 0); }
  </style>
</head>
<body>
  <div class="wrap">
    <!-- CLEAN HEADER — ZERO DROPDOWN! -->
    <div class="hdr">
      <div class="brand">
        <div class="logo">🎬</div>
        <div>
          <div class="title">Scene Breakdown <span>Progress Report</span></div>
          <div class="sub">Click any Channel Card to open its Day 01 → Day 07 clean .txt files</div>
        </div>
      </div>
      <div class="row">
        <span class="pill gold" id="todayBadge">📅 Today</span>
        <button id="btnRefresh" type="button">🔄 Refresh</button>
      </div>
    </div>

    <div class="stats">
      <div class="stat"><small>Current Month</small><strong id="stMonth" style="font-size:15px;margin-top:6px;">—</strong></div>
      <div class="stat"><small>Today's Channels</small><strong id="stTodayRuns">0</strong></div>
      <div class="stat"><small>Today's Days</small><strong id="stTodayDays">0</strong></div>
      <div class="stat"><small>Today's Scenes</small><strong id="stTodayScenes">0</strong></div>
    </div>

    <!-- 3 MAIN TABS -->
    <div class="tabs" id="mainTabs">
      <button class="tab-btn active" data-tab="today">📅 Today</button>
      <button class="tab-btn" data-tab="months">🗓️ Months &amp; Days</button>
      <button class="tab-btn" data-tab="history">🏆 Previous History</button>
    </div>

    <!-- HOME VIEW: TAB 1 (TODAY'S CHANNEL CARDS) -->
    <div id="tabToday" class="section-card">
      <div class="sec-hd">
        <h2 id="todayHeading">📅 Today's Completed Channels</h2>
        <span class="pill blue" id="todayCountPill">0 Run(s)</span>
      </div>
      <div id="todayCards"></div>
    </div>

    <!-- HOME VIEW: TAB 2 (MONTH -> DATE -> CHANNEL CARDS) -->
    <div id="tabMonths" class="section-card hide">
      <div class="sec-hd">
        <h2>🗓️ Browse by Month &amp; Date (Today + Previous Days)</h2>
      </div>
      <div id="monthsList"></div>
    </div>

    <!-- HOME VIEW: TAB 3 (PREVIOUS HISTORY) -->
    <div id="tabHistory" class="section-card hide">
      <div class="sec-hd">
        <h2>🏆 Previous History</h2>
        <div class="row">
          <button id="btnHistRefresh" type="button">🔄 Refresh</button>
          <button id="btnHistClear" class="red" type="button">🧹 Clear History Log</button>
        </div>
      </div>
      <input id="inpHistSearch" type="text" placeholder="🔍 Search channel name, date (2026-12-24), or month..." style="margin-bottom:8px;" />
      <div style="font-size:11px;color:var(--mu);margin-bottom:6px;">Safe Clear: sirf list saaf hoti hai — aapki asal <code>.txt</code> files PC par safe rehti hain!</div>
      <div id="histCards"></div>
    </div>

    <!-- DRILL-DOWN VIEW: CLICKED CHANNEL -> DAY 01 .. DAY 07 -->
    <div id="viewDetail" class="hide">
      <div class="crumb-bar">
        <div>
          <div class="crumb-title" id="detTitle">🎬 Robert Family</div>
          <div class="crumb-sub" id="detSub">Date · Time · 7 Days · 1,260 Scenes</div>
        </div>
        <div class="row">
          <button id="btnBackHome" type="button">← Back to Channels</button>
          <button id="btnDetFolder" class="gold" type="button">📂 Open Folder</button>
        </div>
      </div>

      <div class="section-card">
        <div class="sec-hd">
          <h2>📋 Day 01 → Day N Clean Files (Scenes 1 → 180 Continuous!)</h2>
          <span class="pill" id="detStatusPill">PASS</span>
        </div>
        <div id="detShareZipBar" class="hide" style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;padding:11px 13px;margin-bottom:10px;border-radius:11px;background:linear-gradient(135deg,#FFFBEB,#ECFDF5);border:1.5px solid #F59E0B;">
          <div>
            <strong id="detZipTitle" style="font-size:13.5px;color:#1C1917;">📦 Sharing ZIP Pack</strong>
            <div id="detZipMeta" style="font-size:11.5px;color:#78350F;margin-top:2px;"></div>
          </div>
          <div class="row">
            <a id="detZipDownload" class="btn gold" href="#">⬇️ Download ZIP</a>
            <button id="detZipOpenDir" class="grn" type="button">📂 Open Folder</button>
          </div>
        </div>
        <div id="detDaysList"></div>
      </div>

      <div class="section-card" style="padding:11px 16px;">
        <details class="tech-box">
          <summary>🗄️ Technical Archive &amp; Combined Files (Excel CSV, JSONL, Bible, Plan, Report)</summary>
          <div class="row" id="detTechList" style="margin-top:9px;"></div>
        </details>
      </div>
    </div>
  </div>

  <!-- PREVIEW MODAL -->
  <div class="modal-bg" id="previewModal">
    <div class="modal">
      <div class="modal-hd">
        <strong id="pmTitle">Preview</strong>
        <div class="row">
          <button id="pmOpenNative" class="gold" type="button">📄 Open in Notepad</button>
          <button id="pmClose" type="button">✕ Close</button>
        </div>
      </div>
      <div class="modal-body" id="pmBody">Loading...</div>
    </div>
  </div>

  <div id="toast"></div>

  <script>
    const $ = id => document.getElementById(id);
    const esc = s => String(s ?? "").replace(/[&<>"']/g, m => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[m]));
    let OVERVIEW = null;
    let ACTIVE_TAB = "today";
    let CUR_DETAIL = null;
    let PREVIEW_PATH = "";

    function toast(msg) {
      const el = $("toast"); el.textContent = msg; el.classList.add("on");
      clearTimeout(window._t); window._t = setTimeout(() => el.classList.remove("on"), 2400);
    }
    function setTab(tab) {
      ACTIVE_TAB = tab;
      $("viewDetail").classList.add("hide");
      $("mainTabs").classList.remove("hide");
      document.querySelectorAll(".tab-btn").forEach(b => b.classList.toggle("active", b.dataset.tab === tab));
      $("tabToday").classList.toggle("hide", tab !== "today");
      $("tabMonths").classList.toggle("hide", tab !== "months");
      $("tabHistory").classList.toggle("hide", tab !== "history");
    }
    document.querySelectorAll(".tab-btn").forEach(b => b.onclick = () => setTab(b.dataset.tab));

    function renderChannelCard(j) {
      const ok = j.status === "PASS" || j.status === "READY";
      return `
        <div class="ch-card" onclick="openChannelRun(${JSON.stringify(j.job_dir).replace(/"/g,'&quot;')})">
          <div>
            <div class="ch-name">
              <span>🎬 ${esc(j.channel_title)}</span>
              <span class="pill ${ok ? "" : "err"}">${esc(j.status)}</span>
              ${j.is_today ? `<span class="pill gold">TODAY</span>` : ""}
            </div>
            <div class="ch-meta">
              <span>📅 <b>${esc(j.date_label)}</b></span>
              <span>⏰ <b>${esc(j.time_label)}</b></span>
              <span>📋 <b>${j.total_days}</b> Day(s)</span>
              <span>🎞️ <b>${Number(j.total_scenes || 0).toLocaleString()}</b> Scenes</span>
            </div>
          </div>
          <div class="row">
            <button type="button" class="gold" onclick="event.stopPropagation(); openChannelRun(${JSON.stringify(j.job_dir).replace(/"/g,'&quot;')})">Open ${j.total_days} Day(s) →</button>
            <button type="button" class="grn" onclick="event.stopPropagation(); openPath(${JSON.stringify(j.final_dir).replace(/"/g,'&quot;')})">📂</button>
          </div>
        </div>
      `;
    }

    function renderOverview() {
      const d = OVERVIEW;
      $("todayBadge").textContent = `📅 ${d.today_label}`;
      $("stMonth").textContent = d.current_month_label;
      $("stTodayRuns").textContent = String((d.today_runs || []).length);
      $("stTodayDays").textContent = String(d.today_days || 0);
      $("stTodayScenes").textContent = Number(d.today_scenes || 0).toLocaleString();
      $("todayHeading").textContent = `📅 Today — ${d.today_label}`;
      $("todayCountPill").textContent = `${(d.today_runs || []).length} Channel Run(s)`;

      $("todayCards").innerHTML = (d.today_runs && d.today_runs.length)
        ? d.today_runs.map(renderChannelCard).join("")
        : `<div style="color:var(--mu);padding:8px 0;">Aaj abhi koi completed channel run nahi hai — <b>Months & Days</b> ya <b>Previous History</b> check karein ya <b>Refresh</b> dabayein.</div>`;

      $("monthsList").innerHTML = (d.months && d.months.length)
        ? d.months.map((m, mi) => `
          <details class="month-box" ${mi === 0 ? "open" : ""}>
            <summary>
              <span>🗓️ ${esc(m.month_label)}</span>
              <span class="row">
                <span class="pill gold">${m.total_runs} Channel Run(s)</span>
                <span class="pill blue">${Number(m.total_scenes || 0).toLocaleString()} Scenes</span>
              </span>
            </summary>
            ${(m.dates || []).map(dg => `
              <div class="date-group">
                <div class="date-label">📅 ${esc(dg.date_label)} ${dg.is_today ? `<span class="pill">TODAY</span>` : ""}</div>
                ${(dg.runs || []).map(renderChannelCard).join("")}
              </div>
            `).join("")}
          </details>
        `).join("")
        : `<div style="color:var(--mu);">Abhi koi month record nahi mila.</div>`;

      renderHistory();
    }

    function renderHistory() {
      const q = ($("inpHistSearch").value || "").toLowerCase();
      const list = ((OVERVIEW && OVERVIEW.history) || []).filter(e => !q || JSON.stringify(e).toLowerCase().includes(q));
      $("histCards").innerHTML = list.length
        ? list.map(renderChannelCard).join("")
        : `<div style="color:var(--mu);padding:6px 0;">History empty hai (ya search match nahi hua). "Refresh" dabakar disk se dobara scan karein.</div>`;
    }

    async function openChannelRun(jobDir) {
      const r = await fetch("/api/job?dir=" + encodeURIComponent(jobDir));
      const d = await r.json();
      if (!d.ok) { toast(d.error || "Failed to load"); return; }
      CUR_DETAIL = d;
      const m = d.meta;
      $("tabToday").classList.add("hide");
      $("tabMonths").classList.add("hide");
      $("tabHistory").classList.add("hide");
      $("mainTabs").classList.add("hide");
      $("viewDetail").classList.remove("hide");

      $("detTitle").textContent = `🎬 ${m.channel_title} — ${m.date_label} (${m.time_label})`;
      $("detSub").textContent = `${m.total_days} Day(s) · ${Number(m.total_scenes || 0).toLocaleString()} Scenes · Silent: ${d.silent_beats} · ECU: ${d.ecu_percent} · Rule #0: ${m.master_integrity}`;
      $("detStatusPill").textContent = m.status === "PASS" ? `✅ ALL ${m.total_days} DAYS PASS` : m.status;
      $("detStatusPill").className = "pill " + (m.status === "PASS" ? "" : "err");

      // Flat Sharing ZIP Pack banner (Day_01.txt .. Day_0N.txt — ready to share!)
      if (d.sharing_zip) {
        $("detShareZipBar").classList.remove("hide");
        $("detZipTitle").textContent = `📦 Sharing Pack ZIP: ${d.sharing_zip_name || "Sharing_Pack.zip"}`;
        const zkb = d.sharing_zip_size ? `${Math.max(1, Math.round(d.sharing_zip_size / 1024))} KB` : "";
        const zent = (d.sharing_zip_entries || []).join(", ");
        $("detZipMeta").textContent = (d.is_multi_channel
          ? `Multi-channel clean folders (zero _Extras): ${zent}`
          : `Contains ONLY flat .txt files (no subfolders): ${zent}`) + (zkb ? ` · ${zkb}` : "");
        $("detZipDownload").href = `/api/download?path=${encodeURIComponent(d.sharing_zip)}`;
        $("detZipOpenDir").onclick = () => openPath(m.final_dir);
      } else {
        $("detShareZipBar").classList.add("hide");
      }

      // Multi-Channel Clean Grouping (Robert_Family/Day_01.txt.. + _Extras/ + Per-Channel ZIP!)
      const chSum = d.channels_summary || [];
      if (chSum.length > 0) {
        const renderDay = (day, chTitle) => {
          const ok = (day.status || "PASS") === "PASS" || day.status === "READY";
          const epText = (day.episodes || []).map(e => `<b>${e.range ? "Sc " + esc(e.range) : ""}</b> ${esc(e.title)}`).join(" &nbsp;·&nbsp; ");
          const kb = day.txt_size ? `${Math.max(1, Math.round(day.txt_size / 1024))} KB` : "";
          const dlTxt = `/api/download?path=${encodeURIComponent(day.txt_file || "")}`;
          return `
            <div class="day-card ${ok ? "" : "fail"}">
              <div class="day-top">
                <div class="day-title">
                  <span>${esc(day.label.replace("_", " "))}</span>
                  <span class="pill ${ok ? "" : "err"}">Scenes 1–${day.scenes_count ?? day.actual_scenes ?? 0}</span>
                  ${kb ? `<span class="pill gold">${kb}</span>` : ""}
                </div>
                <span class="pill blue">${day.episodes_count || 0} Episode(s)</span>
              </div>
              <div class="day-eps">${epText}</div>
              <div class="row">
                ${day.txt_file ? `<button class="gold" onclick="openPath(${JSON.stringify(day.txt_file).replace(/"/g,'&quot;')})">📄 Open ${esc(day.label)}.txt</button>` : ""}
                ${day.txt_file ? `<button onclick="previewFile(${JSON.stringify(day.txt_file).replace(/"/g,'&quot;')}, '${esc(chTitle)} · ${esc(day.label)}')">👁 Preview</button>` : ""}
                ${day.overlay_file ? `<button onclick="openPath(${JSON.stringify(day.overlay_file).replace(/"/g,'&quot;')})">🏷️ Overlay</button>` : ""}
                ${day.vo_file ? `<button onclick="openPath(${JSON.stringify(day.vo_file).replace(/"/g,'&quot;')})">🎙️ VO</button>` : ""}
                ${day.txt_file ? `<a class="btn" href="${dlTxt}">⬇️ Download</a>` : ""}
                ${day.extras_folder ? `<button onclick="openPath(${JSON.stringify(day.extras_folder).replace(/"/g,'&quot;')})">🗂️ _Extras</button>` : ""}
              </div>
            </div>`;
        };
        $("detDaysList").innerHTML = chSum.map(cs => `
          <details open style="margin-bottom:14px;border:1.5px solid var(--line);border-radius:12px;padding:12px 14px;background:#fff;">
            <summary style="cursor:pointer;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;font-weight:800;font-size:15px;">
              <span>📁 ${esc(cs.channel_name)} <span class="pill">${cs.total_days} Day(s) · ${cs.total_scenes} Scenes</span></span>
              <span class="row" onclick="event.stopPropagation()">
                ${cs.sharing_zip ? `<a class="btn gold" href="/api/download?path=${encodeURIComponent(cs.sharing_zip)}">📦 ${esc(cs.sharing_zip_name)}</a>` : ""}
                ${cs.channel_folder ? `<button class="grn" onclick="openPath(${JSON.stringify(cs.channel_folder).replace(/"/g,'&quot;')})">📂 Channel Folder</button>` : ""}
                ${cs.extras_folder ? `<button onclick="openPath(${JSON.stringify(cs.extras_folder).replace(/"/g,'&quot;')})">🗂️ _Extras</button>` : ""}
              </span>
            </summary>
            <div style="margin-top:10px;">${(cs.days || []).map(day => renderDay(day, cs.channel_name)).join("")}</div>
          </details>
        `).join("");
      } else {
        $("detDaysList").innerHTML = (d.days || []).map(day => {
          const ok = day.status === "PASS" || day.status === "READY";
          const pct = day.expected_scenes ? Math.min(100, Math.round((day.actual_scenes / day.expected_scenes) * 100)) : 100;
          const epText = (day.episodes || []).map(e => `<b>${e.range ? "Sc " + esc(e.range) : ""}</b> ${esc(e.title)}`).join(" &nbsp;·&nbsp; ");
          const kb = day.txt_size ? `${Math.round(day.txt_size / 1024)} KB` : "";
          const dlTxt = `/api/download?path=${encodeURIComponent(day.txt_file || "")}`;
          return `
            <div class="day-card ${ok ? "" : "fail"}">
              <div class="day-top">
                <div class="day-title">
                  <span>${esc(day.label.replace("_", " "))}</span>
                  <span class="pill ${ok ? "" : "err"}">${esc(day.status)} · Scenes 1–${day.actual_scenes}</span>
                  ${kb ? `<span class="pill gold">${kb}</span>` : ""}
                </div>
                <span class="pill blue">${day.episodes_count || 0} Episode(s)</span>
              </div>
              <div class="day-eps">${epText}</div>
              <div class="prog-track"><div class="prog-fill" style="width:${pct}%;"></div></div>
              <div class="row">
                ${day.txt_file ? `<button class="gold" onclick="openPath(${JSON.stringify(day.txt_file).replace(/"/g,'&quot;')})">📄 Open ${esc(day.label)}.txt</button>` : ""}
                ${day.txt_file ? `<button onclick="previewFile(${JSON.stringify(day.txt_file).replace(/"/g,'&quot;')}, '${esc(m.channel_title)} · ${esc(day.label)} (Scenes 1–${day.actual_scenes})')">👁 Preview</button>` : ""}
                ${day.overlay_file ? `<button onclick="openPath(${JSON.stringify(day.overlay_file).replace(/"/g,'&quot;')})">🏷️ Overlay</button>` : ""}
                ${day.vo_file ? `<button onclick="openPath(${JSON.stringify(day.vo_file).replace(/"/g,'&quot;')})">🎙️ VO Script</button>` : ""}
                ${day.txt_file ? `<a class="btn" href="${dlTxt}">⬇️ Download</a>` : ""}
                ${day.folder ? `<button class="grn" onclick="openPath(${JSON.stringify(day.folder).replace(/"/g,'&quot;')})">📂 Folder</button>` : ""}
              </div>
            </div>`;
        }).join("");
      }

      $("detTechList").innerHTML = (d.tech_files || []).map(t =>
        `<button type="button" onclick="openPath(${JSON.stringify(t.path).replace(/"/g,'&quot;')})">📎 ${esc(t.label)} (${Math.max(1, Math.round(t.size / 1024))} KB)</button>`
      ).join("");
      window.scrollTo({ top: 0, behavior: "smooth" });
    }

    async function openPath(p) {
      const r = await fetch("/api/open", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ path: p }) });
      const d = await r.json();
      if (d.ok) toast("Opened on PC!"); else toast(d.error || "Open failed");
    }
    async function previewFile(p, label) {
      PREVIEW_PATH = p; $("pmTitle").textContent = label; $("pmBody").textContent = "Loading...";
      $("previewModal").classList.add("open");
      const r = await fetch("/api/preview?path=" + encodeURIComponent(p));
      const d = await r.json();
      $("pmBody").textContent = d.ok ? d.content : ("Error: " + d.error);
    }
    async function loadOverview() {
      const r = await fetch("/api/overview");
      OVERVIEW = await r.json();
      renderOverview();
    }
    async function refreshFromDisk() {
      await fetch("/api/history/refresh", { method: "POST" });
      await loadOverview();
      toast("Refreshed from disk!");
    }
    async function clearHistory() {
      if (!confirm("Sirf History list saaf karein? (Aapki asal .txt files PC par bilkul safe rahengi!)")) return;
      await fetch("/api/history/clear", { method: "POST" });
      await loadOverview();
      setTab(ACTIVE_TAB);
      toast("History log cleared safely!");
    }

    $("btnBackHome").onclick = () => setTab(ACTIVE_TAB);
    $("btnDetFolder").onclick = () => CUR_DETAIL && openPath(CUR_DETAIL.meta.final_dir);
    $("btnRefresh").onclick = refreshFromDisk;
    $("btnHistRefresh").onclick = refreshFromDisk;
    $("btnHistClear").onclick = clearHistory;
    $("inpHistSearch").oninput = renderHistory;
    $("pmClose").onclick = () => $("previewModal").classList.remove("open");
    $("pmOpenNative").onclick = () => PREVIEW_PATH && openPath(PREVIEW_PATH);
    loadOverview();
  </script>
</body>
</html>
"""


class ReportHandler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send_json(self, payload, status=200):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        qs = parse_qs(parsed.query)
        if parsed.path in ("/", "/index.html"):
            body = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if parsed.path == "/api/overview":
            return self._send_json(build_overview_payload())
        if parsed.path == "/api/job":
            raw_d = qs.get("dir", [""])[0]
            fp = Path(raw_d)
            if not is_inside(fp, BASE_DIR):
                return self._send_json({"ok": False, "error": "Outside workspace"}, 403)
            return self._send_json(build_job_detail(fp))
        if parsed.path == "/api/preview":
            fp = Path(qs.get("path", [""])[0])
            if not is_inside(fp, BASE_DIR) or not fp.is_file():
                return self._send_json({"ok": False, "error": "File not accessible"}, 403)
            txt = fp.read_text(encoding="utf-8", errors="replace")
            if len(txt) > 120000:
                txt = txt[:120000] + "\n\n... [Preview capped at 120 KB — click 'Open in Notepad' for the full file!]"
            return self._send_json({"ok": True, "content": txt})
        if parsed.path == "/api/download":
            fp = Path(qs.get("path", [""])[0])
            if not is_inside(fp, BASE_DIR) or not fp.is_file():
                return self._send_json({"ok": False, "error": "File not accessible"}, 403)
            data = fp.read_bytes()
            ctype = mimetypes.guess_type(fp.name)[0] or "text/plain"
            self.send_response(200)
            self.send_header("Content-Type", f"{ctype}; charset=utf-8")
            self.send_header("Content-Disposition", f'attachment; filename="{fp.name}"')
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        return self._send_json({"ok": False, "error": "Not found"}, 404)

    def do_POST(self):
        if self.path == "/api/open":
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length).decode("utf-8") or "{}") if length else {}
            fp = Path(body.get("path", ""))
            if not is_inside(fp, BASE_DIR):
                return self._send_json({"ok": False, "error": "Path outside workspace"}, 403)
            ok, msg = open_native(str(fp))
            return self._send_json({"ok": ok, "opened": msg if ok else "", "error": "" if ok else msg})
        if self.path == "/api/history/refresh":
            entries = sync_missing_jobs_into_history()
            return self._send_json({"ok": True, "count": len(entries)})
        if self.path == "/api/history/clear":
            save_json(HIST_FILE, {"entries": []})
            return self._send_json({"ok": True, "count": 0})
        return self._send_json({"ok": False, "error": "Not found"}, 404)


def find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main():
    no_browser = "--no-browser" in sys.argv[1:]
    sync_missing_jobs_into_history()
    port = find_free_port()
    url = f"http://127.0.0.1:{port}/"
    srv = HTTPServer(("127.0.0.1", port), ReportHandler)
    print("===================================================================", flush=True)
    print("  SCENE BREAKDOWN — PROGRESS REPORT GUI v3.0 (DRILL-DOWN)", flush=True)
    print(f"  URL: {url}", flush=True)
    print("===================================================================", flush=True)
    if not no_browser:
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()
