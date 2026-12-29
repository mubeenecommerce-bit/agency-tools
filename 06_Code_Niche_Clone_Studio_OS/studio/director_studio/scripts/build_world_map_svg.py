"""Stage 1B Pre-Production: Top-Down World Map & Spatial Coordinate Registry.

Prevents wall-clipping, floating characters, and shot continuity breaks by locking
FG / MG / BG parallax depth zones, prop anchors, and light directions in:
  - world_coords.json
  - WORLD_MAP_BOARD.html
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def build_world_map(out_dir: Path, world_id: str = "toi_school_and_street_v1") -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    coords = {
        "world_id": world_id,
        "dimensions": {"width_m": 24, "depth_m": 16, "canvas_px": [1280, 720]},
        "parallax_layers": {
            "BG_SKY_HILLS": {"speed": 0.18, "blur_px": 4.0},
            "MG_ARCHITECTURE": {"speed": 0.62, "blur_px": 1.2},
            "ACT_CHARACTERS": {"speed": 1.00, "blur_px": 0.0},
            "FG_SILHOUETTES": {"speed": 1.32, "blur_px": 6.5},
        },
        "zones": [
            {"id": "ZONE_A_CLASSROOM", "label": "Classroom Stage", "rect": [40, 40, 440, 280], "floor_y": 540,
             "anchors": {"hero_desk": [210, 210], "rival_desk": [340, 210], "teacher_board": [260, 82], "door": [468, 175]}},
            {"id": "ZONE_B_HALLWAY", "label": "Locker Hallway", "rect": [500, 40, 280, 280], "floor_y": 555,
             "anchors": {"locker_bank": [540, 90], "hall_center": [640, 195], "exit_doors": [640, 308]}},
            {"id": "ZONE_C_STREET", "label": "Sunset Ink Street", "rect": [40, 350, 740, 220], "floor_y": 565,
             "anchors": {"crosswalk": [240, 455], "lamp_post": [420, 395], "arena_gate": [670, 450]}},
        ],
        "collision_bounds": [
            {"id": "wall_north", "x1": 40, "y1": 40, "x2": 780, "y2": 52},
            {"id": "divider_hall", "x1": 480, "y1": 40, "x2": 500, "y2": 320},
        ],
        "light_sources": [
            {"id": "sun_key", "pos": [120, 40], "color": "#FDE68A", "shadow_hex": "#3B2460", "angle_deg": 38},
            {"id": "rim_neon", "pos": [760, 520], "color": "#38BDF8", "shadow_hex": "#2E1065", "angle_deg": 215},
        ],
    }
    json_path = out_dir / "world_coords.json"
    json_path.write_text(json.dumps(coords, indent=2), encoding="utf-8")

    zones_svg = ""
    for z in coords["zones"]:
        x, y, w, h = z["rect"]
        zones_svg += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="rgba(37,99,235,0.14)" stroke="#38BDF8" stroke-width="2.5"/>'
        zones_svg += f'<text x="{x+14}" y="{y+26}" fill="#93C5FD" font-size="15" font-weight="800">{z["label"].upper()} (floorY={z["floor_y"]})</text>'
        for aname, (ax, ay) in z["anchors"].items():
            zones_svg += f'<circle cx="{ax}" cy="{ay}" r="7" fill="#F59E0B" stroke="#FFF" stroke-width="2"/>'
            zones_svg += f'<text x="{ax+12}" y="{ay+5}" fill="#FDE68A" font-size="12" font-weight="700">{aname}</text>'

    lights_svg = "".join(
        f'<circle cx="{l["pos"][0]}" cy="{l["pos"][1]}" r="18" fill="{l["color"]}" opacity="0.35"/>'
        f'<circle cx="{l["pos"][0]}" cy="{l["pos"][1]}" r="6" fill="{l["color"]}"/>'
        for l in coords["light_sources"]
    )

    html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"/><title>WORLD MAP BOARD — {world_id}</title>
<style>
  body {{ background:#0B1120; color:#F8FAFC; font-family:'Segoe UI',sans-serif; margin:0; padding:24px; }}
  .wrap {{ max-width:1180px; margin:auto; }}
  .card {{ background:#131C31; border:1px solid #263554; border-radius:16px; padding:18px; margin-top:16px; }}
  .layers {{ display:grid; grid-template-columns:repeat(4,1fr); gap:12px; margin-top:14px; }}
  .pill {{ background:#0F172A; border:1px solid #334155; border-radius:10px; padding:12px; font-size:13px; }}
</style></head><body><div class="wrap">
  <h1 style="font-size:22px;">🗺️ STAGE 1B: TOP-DOWN WORLD MAP & COORDINATE LOCK — {world_id}</h1>
  <p style="color:#94A3B8;font-size:13px;margin-top:4px;">Prevents wall clipping, floating feet, and camera disorientation across all 35–48 shots · ZERO BLENDER</p>
  <div class="card">
    <svg viewBox="0 0 820 600" style="width:100%;background:#090F1D;border-radius:12px;display:block">
      <defs><pattern id="g" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="rgba(148,163,184,0.12)"/></pattern></defs>
      <rect width="820" height="600" fill="url(#g)"/>
      {zones_svg}
      {lights_svg}
    </svg>
    <div class="layers">
      <div class="pill"><b>BG SKY/HILLS</b><br/>Parallax: 0.18x · Blur: 4px</div>
      <div class="pill"><b>MG SETS</b><br/>Parallax: 0.62x · Blur: 1.2px</div>
      <div class="pill"><b>ACTORS</b><br/>Parallax: 1.00x · Sharp</div>
      <div class="pill"><b>FG DEPTH</b><br/>Parallax: 1.32x · Blur: 6.5px</div>
    </div>
  </div>
</div></body></html>"""
    html_path = out_dir / "WORLD_MAP_BOARD.html"
    html_path.write_text(html, encoding="utf-8")
    return {"world_html": str(html_path), "coords_json": str(json_path), "zones": len(coords["zones"])}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=r"D:\Code_Video_Studio_OS\director_studio\smoke_test")
    args = parser.parse_args()
    print(json.dumps(build_world_map(Path(args.out)), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
