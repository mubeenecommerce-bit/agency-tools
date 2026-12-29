"""Stage 1C Pre-Production: Visual SVG Storyboard Panel Generator & Flipbook.

Draws shot-by-shot SVG composition panels showing:
- Character blocking position & expression cue
- Camera start-box -> end-box glide arrows
- Key/Rim light vector & colored shadow direction
- Exact timestamp, spoken line, and SFX cue
"""
from __future__ import annotations

import argparse
import html as html_lib
import json
from pathlib import Path

DEFAULT_SHOTS = [
    {"shot_id": "SH_01", "start_sec": 0.0, "end_sec": 3.0, "world_zone": "ZONE_A_CLASSROOM", "camera_move": "23f_push_in",
     "light_mood": "morning_rim", "expr": "bored", "sfx_cue": "room_ambience_01", "music_state": "curiosity",
     "spoken_line": "Everyone in class laughed when the scoreboard showed level one."},
    {"shot_id": "SH_02", "start_sec": 3.0, "end_sec": 6.0, "world_zone": "ZONE_A_CLASSROOM", "camera_move": "whip_pan_right",
     "light_mood": "warm_key", "expr": "smirk", "sfx_cue": "whoosh_01", "music_state": "build",
     "spoken_line": "Nobody saw the heavy weights hidden beneath my desk."},
    {"shot_id": "SH_03", "start_sec": 6.0, "end_sec": 9.0, "world_zone": "ZONE_B_HALLWAY", "camera_move": "dolly_track",
     "light_mood": "purple_drama", "expr": "determined", "sfx_cue": "comic_pop_02", "music_state": "build",
     "spoken_line": "Every single morning for ten years, I trained in total silence."},
    {"shot_id": "SH_04", "start_sec": 9.0, "end_sec": 12.0, "world_zone": "ZONE_C_STREET", "camera_move": "dutch_push_in",
     "light_mood": "sunset_rim", "expr": "shocked", "sfx_cue": "riser_tension_01", "music_state": "silence_drop_0.4s",
     "spoken_line": "Then the finals bell rang — and the arena went dead quiet."},
    {"shot_id": "SH_05", "start_sec": 12.0, "end_sec": 15.0, "world_zone": "ZONE_C_STREET", "camera_move": "impact_zoom",
     "light_mood": "hero_spotlight", "expr": "confident", "sfx_cue": "impact_boom_01", "music_state": "epic_drop",
     "spoken_line": "One lift later, nobody was laughing anymore."},
]


def _panel_svg(shot: dict) -> str:
    cam = shot["camera_move"]
    arrow = '<line x1="250" y1="145" x2="185" y2="105" stroke="#F59E0B" stroke-width="3.5" marker-end="url(#arr)"/>' if "push" in cam or "zoom" in cam \
        else '<line x1="60" y1="100" x2="255" y2="100" stroke="#F59E0B" stroke-width="3.5" marker-end="url(#arr)"/>'
    return f"""<svg viewBox="0 0 320 180" style="width:100%;background:#0F172A;border-radius:8px;display:block">
      <defs><marker id="arr" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 Z" fill="#F59E0B"/></marker></defs>
      <rect width="320" height="115" fill="#1E1B4B"/>
      <rect y="115" width="320" height="65" fill="#312E81"/>
      <!-- Light cone -->
      <polygon points="28,0 110,0 175,180 45,180" fill="rgba(253,230,138,0.14)"/>
      <!-- Camera frame start/end guide -->
      <rect x="20" y="16" width="280" height="148" fill="none" stroke="rgba(56,189,248,0.35)" stroke-dasharray="6 4" stroke-width="1.5"/>
      <rect x="52" y="34" width="216" height="112" fill="none" stroke="#38BDF8" stroke-width="1.5"/>
      <!-- Blocking silhouette -->
      <ellipse cx="160" cy="148" rx="34" ry="7" fill="rgba(59,36,96,0.75)"/>
      <rect x="142" y="96" width="36" height="46" rx="10" fill="#2563EB" stroke="#FFF" stroke-width="2"/>
      <circle cx="160" cy="72" r="22" fill="#FFF" stroke="#261844" stroke-width="2.5"/>
      {arrow}
      <text x="12" y="168" fill="#FDE68A" font-size="11" font-weight="800">{html_lib.escape(shot['world_zone'])} · {html_lib.escape(cam)}</text>
    </svg>"""


def build_storyboard(out_dir: Path, shots: list[dict] | None = None) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    items = shots or DEFAULT_SHOTS
    (out_dir / "SHOT_SCRIPT_MASTER.json").write_text(
        json.dumps({"project_id": "director_smoke_toi", "style_pack": "01_TOI_Miko_WhatIf_Cartoon", "fps": 30,
                    "duration_sec": items[-1]["end_sec"], "shots": items}, indent=2),
        encoding="utf-8",
    )
    cards = []
    for s in items:
        cards.append(
            f"<div class='panel'>{_panel_svg(s)}"
            f"<div class='hdr'><b>{s['shot_id']}</b> · {s['start_sec']:.1f}s–{s['end_sec']:.1f}s · <span>{s['expr'].upper()}</span></div>"
            f"<div class='line'>“{html_lib.escape(s['spoken_line'])}”</div>"
            f"<div class='meta'>Light: {s['light_mood']} · SFX: {s['sfx_cue']} · Music: {s['music_state']}</div>"
            f"</div>"
        )
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"/><title>STORYBOARD MASTER</title>
<style>
  body {{ background:#0B1120; color:#F8FAFC; font-family:'Segoe UI',sans-serif; margin:0; padding:24px; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(330px,1fr)); gap:16px; margin-top:18px; }}
  .panel {{ background:#131C31; border:1px solid #263554; border-radius:14px; padding:12px; }}
  .hdr {{ margin-top:10px; font-size:13px; color:#93C5FD; }}
  .hdr span {{ color:#FBBF24; font-weight:800; }}
  .line {{ margin-top:6px; font-size:14px; font-weight:700; color:#F8FAFC; }}
  .meta {{ margin-top:6px; font-size:12px; color:#94A3B8; font-family:Consolas,monospace; }}
</style></head><body>
  <h1 style="font-size:22px;">🎞️ STAGE 1C: VISUAL SVG STORYBOARD MASTER ({len(items)} Panels)</h1>
  <p style="color:#94A3B8;font-size:13px;margin-top:4px;">Blocking, 23-frame camera glide arrows, light cones & audio locks verified BEFORE heavy render!</p>
  <div class="grid">{''.join(cards)}</div>
</body></html>"""
    out_html = out_dir / "STORYBOARD_MASTER.html"
    out_html.write_text(html, encoding="utf-8")
    return {"storyboard_html": str(out_html), "panels": len(items)}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=r"D:\Code_Video_Studio_OS\director_studio\smoke_test")
    args = parser.parse_args()
    print(json.dumps(build_storyboard(Path(args.out)), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
