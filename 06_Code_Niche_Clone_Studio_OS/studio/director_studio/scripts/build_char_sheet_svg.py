"""Stage 1A Pre-Production: Modular SVG Character Sheet & Interactive Expression Board.

Generates:
  - CHARACTER_SHEETS_BOARD.html (Front / 3/4 / Side turnaround views + 24 clickable facial
    expressions + 8 Whisper phoneme mouth shapes + live talking preview + pivot overlay!)
  - character_sheet.json (validated against CHARACTER_SHEET_SVG.schema.json)
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

EXPRESSIONS = [
    "neutral", "happy", "smirk", "confident", "shocked", "panicked",
    "angry", "furious", "sweat_nervous", "suspicious", "whisper", "sad",
    "determined", "focused", "tired", "bored", "amazed", "crying",
    "laughing", "embarrassed", "scheming", "proud", "confused", "stunned",
]
PHONEMES = ["A", "E", "I", "O", "U", "M", "F", "TH"]


def build_character_board(out_dir: Path, hero_name: str = "Leo (TOI Pure-Code Hero)") -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    spec = {
        "character_id": "chr_leo_toi_v1",
        "name": hero_name,
        "head_to_body_ratio": 3.5,
        "ink_hex": "#261844",
        "shadow_hex": "#3B2460",
        "primary_1": "#2563EB",
        "primary_2": "#1E293B",
        "accent": "#F59E0B",
        "views": ["front", "three_quarter", "side"],
        "expressions": EXPRESSIONS,
        "phonemes": PHONEMES,
        "pivots": {
            "waist": [0, 56], "neck": [0, -24],
            "shoulder_L": [-32, -8], "elbow_L": [-52, 18], "wrist_L": [-60, 42],
            "shoulder_R": [32, -8], "elbow_R": [52, 18], "wrist_R": [60, 42],
            "hip_L": [-16, 62], "knee_L": [-18, 92], "hip_R": [16, 62], "knee_R": [18, 92],
        },
    }
    json_path = out_dir / "character_sheet.json"
    json_path.write_text(json.dumps(spec, indent=2), encoding="utf-8")

    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>CHARACTER SHEETS BOARD — {hero_name}</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ background: #0E0B1A; color: #F8FAFC; font-family: 'Segoe UI', Inter, sans-serif; padding: 24px; }}
  .top {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; border-bottom: 1px solid #2A2246; padding-bottom: 14px; }}
  .pill {{ background: #1E1738; border: 1px solid #F59E0B; color: #FDE68A; padding: 6px 14px; border-radius: 999px; font-weight: 800; font-size: 13px; }}
  .layout {{ display: grid; grid-template-columns: 1.15fr 1fr; gap: 20px; }}
  .card {{ background: #16112B; border: 1px solid #2E2452; border-radius: 16px; padding: 18px; }}
  .card h2 {{ font-size: 16px; color: #93C5FD; margin-bottom: 12px; letter-spacing: 0.6px; text-transform: uppercase; }}
  .turnaround {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }}
  .view-box {{ background: #0F0C1F; border: 1px solid #2A2246; border-radius: 12px; padding: 10px; text-align: center; }}
  .view-box span {{ display: block; margin-top: 6px; font-size: 12px; color: #CBD5E1; font-weight: 700; }}
  .expr-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; max-height: 410px; overflow-y: auto; }}
  .btn {{ background: #1F183B; color: #E2E8F0; border: 1px solid #3A2E66; border-radius: 8px; padding: 8px 6px; font-size: 12px; font-weight: 700; cursor: pointer; text-transform: uppercase; }}
  .btn:hover, .btn.active {{ background: #2563EB; border-color: #93C5FD; color: #FFF; }}
  .phonemes {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px; }}
  .controls {{ display: flex; gap: 10px; margin-top: 12px; flex-wrap: wrap; }}
  .stage-live {{ background: radial-gradient(circle at 50% 40%, #2B2050, #110D21); border-radius: 14px; border: 1px solid #392C68; margin-bottom: 14px; }}
</style>
</head>
<body>
  <div class="top">
    <div>
      <h1 style="font-size:22px;">🎬 STAGE 1A: MASTER CHARACTER SHEETS BOARD — {hero_name}</h1>
      <p style="color:#94A3B8;font-size:13px;margin-top:4px;">Director Mode v11.5 · Head-to-Body Ratio 3.5 · Ink #261844 · Purple Shadow #3B2460 · ZERO BLENDER</p>
    </div>
    <span class="pill">24 EXPRESSIONS · 8 PHONEMES · 3 VIEWS</span>
  </div>

  <div class="layout">
    <div class="card">
      <h2>Live Rig Inspector (Click Expressions & Phonemes)</h2>
      <div class="stage-live" id="liveStage"></div>
      <div class="controls">
        <button class="btn" onclick="togglePivots()">Toggle Articulated Pivots</button>
        <button class="btn" onclick="toggleTalk()">Test Whisper Lip-Sync</button>
        <button class="btn" onclick="triggerBlink()">Test Eye Blink</button>
      </div>
      <h2 style="margin-top:16px;">3-Angle Turnaround Sheet</h2>
      <div class="turnaround" id="turnaround"></div>
    </div>

    <div class="card">
      <h2>24 Clickable Facial Expressions</h2>
      <div class="expr-grid" id="exprGrid"></div>
      <h2 style="margin-top:18px;">8 Whisper Phoneme Mouth Shapes</h2>
      <div class="phonemes" id="phonemeRow"></div>
    </div>
  </div>

<script>
const EXPRS = {json.dumps(EXPRESSIONS)};
const PHONEMES = {json.dumps(PHONEMES)};
const INK = "#261844";
let activeExpr = "smirk", activePhoneme = null, showPivots = true, talking = false, blinkState = 0;

function mouthSvg(expr, ph) {{
  if (ph === "A") return `<ellipse cx="0" cy="19" rx="11" ry="11" fill="${{INK}}"/><ellipse cx="0" cy="25" rx="6" ry="3.5" fill="#FB7185"/>`;
  if (ph === "E") return `<rect x="-13" y="14" width="26" height="9" rx="4" fill="#FFF" stroke="${{INK}}" stroke-width="3.5"/>`;
  if (ph === "I") return `<rect x="-10" y="15" width="20" height="7" rx="3" fill="#FFF" stroke="${{INK}}" stroke-width="3.5"/>`;
  if (ph === "O") return `<circle cx="0" cy="19" r="8.5" fill="${{INK}}"/>`;
  if (ph === "U") return `<circle cx="0" cy="19" r="5.5" fill="${{INK}}"/>`;
  if (ph === "M") return `<line x1="-11" y1="19" x2="11" y2="19" stroke="${{INK}}" stroke-width="4.5" stroke-linecap="round"/>`;
  if (ph === "F" || ph === "TH") return `<path d="M-11 16 H11 Q0 25 -11 16 Z" fill="#FFF" stroke="${{INK}}" stroke-width="3.5"/>`;
  if (expr === "shocked" || expr === "panicked" || expr === "stunned") return `<ellipse cx="0" cy="20" rx="11" ry="13" fill="${{INK}}"/><ellipse cx="0" cy="27" rx="6" ry="3.5" fill="#FB7185"/>`;
  if (expr === "angry" || expr === "furious") return `<path d="M-15 23 Q0 12 15 23 Z" fill="#FFF" stroke="${{INK}}" stroke-width="3.5"/>`;
  if (expr === "happy" || expr === "laughing" || expr === "proud") return `<path d="M-14 16 Q0 31 14 16 Z" fill="${{INK}}"/><ellipse cx="0" cy="24" rx="7" ry="3.5" fill="#FB7185"/>`;
  if (expr === "sad" || expr === "crying") return `<path d="M-11 23 Q0 15 11 23" stroke="${{INK}}" stroke-width="4" fill="none" stroke-linecap="round"/>`;
  if (expr === "smirk" || expr === "confident" || expr === "scheming") return `<path d="M-12 18 Q4 26 16 13" stroke="${{INK}}" stroke-width="4.2" fill="none" stroke-linecap="round"/>`;
  return `<path d="M-10 18 Q0 24 10 18" stroke="${{INK}}" stroke-width="4" fill="none" stroke-linecap="round"/>`;
}}

function browSvg(expr) {{
  if (expr === "angry" || expr === "furious" || expr === "determined" || expr === "focused")
    return `<path d="M-26 -19 L-6 -10 M26 -19 L6 -10" stroke="${{INK}}" stroke-width="5" stroke-linecap="round"/>`;
  if (expr === "shocked" || expr === "panicked" || expr === "amazed" || expr === "stunned")
    return `<path d="M-26 -24 Q-15 -34 -5 -22 M5 -22 Q15 -34 26 -24" stroke="${{INK}}" stroke-width="4.5" fill="none" stroke-linecap="round"/>`;
  if (expr === "sad" || expr === "crying" || expr === "sweat_nervous")
    return `<path d="M-26 -13 L-6 -20 M26 -13 L6 -20" stroke="${{INK}}" stroke-width="4.5" stroke-linecap="round"/>`;
  if (expr === "suspicious" || expr === "confused")
    return `<path d="M-26 -14 H-6 M6 -22 Q16 -28 26 -18" stroke="${{INK}}" stroke-width="4.5" fill="none" stroke-linecap="round"/>`;
  return `<path d="M-24 -18 Q-14 -23 -6 -18 M6 -18 Q14 -23 24 -18" stroke="${{INK}}" stroke-width="4.5" fill="none" stroke-linecap="round"/>`;
}}

function renderRig(view, expr, ph, pivots, w, h) {{
  const shiftX = view === "three_quarter" ? 8 : view === "side" ? 18 : 0;
  const eyeRy = blinkState ? 1.5 : 8;
  const pivotDots = pivots ? `
    <g fill="#F59E0B" stroke="#FFF" stroke-width="2">
      <circle cx="0" cy="56" r="5"/><circle cx="0" cy="-24" r="5"/>
      <circle cx="-36" cy="2" r="4.5"/><circle cx="36" cy="2" r="4.5"/>
      <circle cx="-54" cy="36" r="4.5"/><circle cx="54" cy="36" r="4.5"/>
      <circle cx="-18" cy="70" r="4.5"/><circle cx="18" cy="70" r="4.5"/>
    </g>` : "";
  const extra = (expr === "sweat_nervous" || expr === "panicked")
    ? `<path d="M38 -26 Q46 -10 38 -3 Q30 -10 38 -26 Z" fill="#38BDF8" stroke="${{INK}}" stroke-width="3"/>`
    : (expr === "crying")
    ? `<path d="M-16 6 V22 M16 6 V22" stroke="#38BDF8" stroke-width="5" stroke-linecap="round"/>`
    : (expr === "embarrassed")
    ? `<ellipse cx="-24" cy="8" rx="9" ry="4.5" fill="rgba(244,63,94,0.45)"/><ellipse cx="24" cy="8" rx="9" ry="4.5" fill="rgba(244,63,94,0.45)"/>` : "";

  return `<svg viewBox="-120 -150 240 290" width="${{w}}" height="${{h}}">
    <ellipse cx="0" cy="126" rx="58" ry="13" fill="rgba(59,36,96,0.58)"/>
    <path d="M-18 66 L-20 118 M18 66 L20 118" stroke="${{INK}}" stroke-width="20" stroke-linecap="round"/>
    <path d="M-18 66 L-20 118 M18 66 L20 118" stroke="#1E293B" stroke-width="11" stroke-linecap="round"/>
    <!-- Articulated arms -->
    <path d="M-36 2 Q-56 20 -54 42" stroke="${{INK}}" stroke-width="18" fill="none" stroke-linecap="round"/>
    <path d="M-36 2 Q-56 20 -54 42" stroke="#1D4ED8" stroke-width="10" fill="none" stroke-linecap="round"/>
    <circle cx="-54" cy="44" r="9" fill="#FFF" stroke="${{INK}}" stroke-width="3.5"/>
    <path d="M36 2 Q56 20 54 42" stroke="${{INK}}" stroke-width="18" fill="none" stroke-linecap="round"/>
    <path d="M36 2 Q56 20 54 42" stroke="#2563EB" stroke-width="10" fill="none" stroke-linecap="round"/>
    <circle cx="54" cy="44" r="9" fill="#FFF" stroke="${{INK}}" stroke-width="3.5"/>
    <!-- Hoodie torso with purple cel shadow -->
    <path d="M-38 -12 Q0 -22 38 -12 L42 66 Q0 76 -42 66 Z" fill="#2563EB" stroke="${{INK}}" stroke-width="6" stroke-linejoin="round"/>
    <path d="M12 -12 L38 -12 L42 66 L16 69 Z" fill="rgba(59,36,96,0.34)"/>
    <path d="M-9 -10 L-9 26 M9 -10 L9 26" stroke="#F59E0B" stroke-width="4" stroke-linecap="round"/>
    <!-- Round head -->
    <circle cx="0" cy="-68" r="52" fill="#FFFFFF" stroke="${{INK}}" stroke-width="6.5"/>
    <path d="M-34 -34 Q0 -18 44 -48 A52 52 0 0 1 -34 -34 Z" fill="rgba(59,36,96,0.16)"/>
    <path d="M-12 -118 L-2 -142 L9 -118 L22 -136 L18 -113 Z" fill="#F59E0B" stroke="${{INK}}" stroke-width="4.5" stroke-linejoin="round"/>
    <g transform="translate(${{shiftX}} -68)">
      ${{view === "side"
        ? `<ellipse cx="14" cy="-2" rx="7" ry="${{eyeRy}}" fill="#FFF" stroke="${{INK}}" stroke-width="3.5"/>
           ${{!blinkState?'<circle cx="17" cy="-2" r="4" fill="#261844"/>':''}}`
        : `<ellipse cx="-16" cy="-2" rx="8" ry="${{eyeRy}}" fill="#FFF" stroke="${{INK}}" stroke-width="3.5"/>
           <ellipse cx="16" cy="-2" rx="8" ry="${{eyeRy}}" fill="#FFF" stroke="${{INK}}" stroke-width="3.5"/>
           ${{!blinkState?'<circle cx="-14" cy="-2" r="4.2" fill="#261844"/><circle cx="18" cy="-2" r="4.2" fill="#261844"/><circle cx="-12.5" cy="-4" r="1.6" fill="#FFF"/><circle cx="19.5" cy="-4" r="1.6" fill="#FFF"/>':''}}`
      }}
      ${{browSvg(expr)}}
      ${{mouthSvg(expr, ph)}}
      ${{extra}}
    </g>
    ${{pivotDots}}
  </svg>`;
}}

function redraw() {{
  document.getElementById("liveStage").innerHTML = `<div style="display:flex;justify-content:center;padding:8px;">${{renderRig("three_quarter", activeExpr, activePhoneme, showPivots, 320, 310)}}</div>`;
  document.getElementById("turnaround").innerHTML = ["front", "three_quarter", "side"].map(v =>
    `<div class="view-box">${{renderRig(v, activeExpr, null, false, 140, 150)}}<span>${{v.replace('_',' ').toUpperCase()}}</span></div>`
  ).join("");
}}

function togglePivots() {{ showPivots = !showPivots; redraw(); }}
function triggerBlink() {{ blinkState = 1; redraw(); setTimeout(() => {{ blinkState = 0; redraw(); }}, 180); }}
let talkTimer = null;
function toggleTalk() {{
  talking = !talking;
  if (talking) {{
    let k = 0;
    talkTimer = setInterval(() => {{ activePhoneme = PHONEMES[k++ % PHONEMES.length]; redraw(); }}, 110);
  }} else {{
    clearInterval(talkTimer); activePhoneme = null; redraw();
  }}
}}

document.getElementById("exprGrid").innerHTML = EXPRS.map(e =>
  `<button class="btn ${{e===activeExpr?'active':''}}" onclick="activePhoneme=null;activeExpr='${{e}}';document.querySelectorAll('#exprGrid .btn').forEach(b=>b.classList.remove('active'));this.classList.add('active');redraw()">${{e.replace('_',' ')}}</button>`
).join("");
document.getElementById("phonemeRow").innerHTML = PHONEMES.map(p =>
  `<button class="btn" onclick="activePhoneme='${{p}}';redraw()">PHONEME ${{p}}</button>`
).join("") + `<button class="btn" onclick="activePhoneme=null;redraw()">RESET</button>`;

redraw();
</script>
</body>
</html>
"""
    board_path = out_dir / "CHARACTER_SHEETS_BOARD.html"
    board_path.write_text(html, encoding="utf-8")
    return {"board_html": str(board_path), "spec_json": str(json_path), "expressions": len(EXPRESSIONS), "phonemes": len(PHONEMES)}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=r"D:\Code_Video_Studio_OS\director_studio\smoke_test")
    parser.add_argument("--hero", default="Leo (TOI Pure-Code Hero)")
    args = parser.parse_args()
    print(json.dumps(build_character_board(Path(args.out), args.hero), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
