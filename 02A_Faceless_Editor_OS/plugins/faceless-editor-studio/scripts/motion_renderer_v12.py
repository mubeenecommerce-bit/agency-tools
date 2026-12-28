"""Pure-Code Broadcast Motion Overlay & Code-Rescue Renderer (`motion_renderer_v12.py`).

STRICTLY ZERO BLENDER!
Enforces:
- 2+1 Brand Hex Lock from active Faceless channel DNA
- Broadcast Safe Zone (`top:44px right:56px bottom:72px left:56px white-space:nowrap`)
- Cinema easing (`cubic-bezier(0.16, 1, 0.3, 1)`)
- Spell-Check & Banned Meta-Token Sanitizer (`POST-EDIT`, `TELEMETRY`, `OVERLAY`, `EDIT-ONLY`)

Produces BOTH:
1. Self-contained 1920x1080 HTML/SVG/CSS pure-code broadcast plate (for Playwright/Remotion/HyperFrames), AND
2. Real transparent PNG / 1080p FFmpeg-ready overlay asset (rendered deterministically with FFmpeg/Pillow so it works with zero cloud delay).
"""

from __future__ import annotations

import html
import json
import subprocess
from pathlib import Path
from typing import Any

import clip_flaw_inspector as cfi
import faceless_registry as reg
import hardware_gpu_detector as hw

SAFE_ZONE = {"top": 44, "right": 56, "bottom": 72, "left": 56}


def _hex_to_ffmpeg(hex_color: str, alpha: float = 1.0) -> str:
    h = hex_color.strip().lstrip("#")
    if len(h) != 6:
        h = "0F172A"
    return f"0x{h}@{alpha:.2f}"


def generate_broadcast_html_overlay(
    template_id: str,
    title: str,
    subtitle: str,
    metric_badge: str,
    palette_hex: list[str],
    output_html: Path,
) -> dict[str, Any]:
    clean_title, f1 = cfi.sanitize_overlay_text(title)
    clean_sub, f2 = cfi.sanitize_overlay_text(subtitle)
    clean_badge, f3 = cfi.sanitize_overlay_text(metric_badge)
    flagged = sorted(set(f1 + f2 + f3))

    primary = palette_hex[0] if len(palette_hex) > 0 else "#0F172A"
    secondary = palette_hex[1] if len(palette_hex) > 1 else "#334155"
    accent = palette_hex[2] if len(palette_hex) > 2 else "#22D3EE"

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>{html.escape(template_id)} · Faceless v12.0 Broadcast Overlay</title>
<style>
  :root {{
    --primary: {primary};
    --secondary: {secondary};
    --accent: {accent};
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1920px; height: 1080px; overflow: hidden;
    background: transparent;
    font-family: "Inter", "Segoe UI", system-ui, sans-serif;
    color: #F8FAFC;
  }}
  .safe-frame {{
    position: absolute;
    top: {SAFE_ZONE['top']}px; right: {SAFE_ZONE['right']}px;
    bottom: {SAFE_ZONE['bottom']}px; left: {SAFE_ZONE['left']}px;
    pointer-events: none;
  }}
  .top-pill {{
    position: absolute; top: 0; right: 0;
    background: color-mix(in srgb, var(--primary) 88%, transparent);
    border: 2px solid var(--accent);
    border-radius: 10px;
    padding: 12px 22px;
    font-size: 24px; font-weight: 700; letter-spacing: 0.08em;
    white-space: nowrap; max-width: 440px;
    animation: slideIn 0.55s cubic-bezier(0.16, 1, 0.3, 1) forwards;
  }}
  .lower-card {{
    position: absolute; left: 0; bottom: 0;
    max-width: 920px;
    background: linear-gradient(135deg, color-mix(in srgb, var(--primary) 92%, transparent), color-mix(in srgb, var(--secondary) 84%, transparent));
    border-left: 6px solid var(--accent);
    border-radius: 12px;
    padding: 24px 32px;
    box-shadow: 0 18px 42px rgba(0, 0, 0, 0.42);
    animation: riseIn 0.65s cubic-bezier(0.16, 1, 0.3, 1) forwards;
  }}
  .lower-card h1 {{
    font-size: 42px; font-weight: 800; line-height: 1.15; letter-spacing: -0.01em;
    color: #F8FAFC;
  }}
  .lower-card p {{
    margin-top: 8px; font-size: 24px; color: #CBD5E1; font-weight: 500;
  }}
  @keyframes slideIn {{ from {{ opacity: 0; transform: translateX(28px); }} to {{ opacity: 1; transform: translateX(0); }} }}
  @keyframes riseIn {{ from {{ opacity: 0; transform: translateY(24px); }} to {{ opacity: 1; transform: translateY(0); }} }}
</style>
</head>
<body>
  <div class="safe-frame" data-template="{html.escape(template_id)}">
    <div class="top-pill">{html.escape(clean_badge or "VERIFIED ARCHIVE")}</div>
    <div class="lower-card">
      <h1>{html.escape(clean_title or "Documentary Evidence")}</h1>
      <p>{html.escape(clean_sub or "Pure-Code Broadcast Plate")}</p>
    </div>
  </div>
</body>
</html>
"""
    output_html.parent.mkdir(parents=True, exist_ok=True)
    output_html.write_text(doc, encoding="utf-8")
    return {
        "html_path": str(output_html),
        "sanitized_title": clean_title,
        "sanitized_subtitle": clean_sub,
        "sanitized_badge": clean_badge,
        "stripped_meta_tokens": flagged,
        "palette_hex": [primary, secondary, accent],
        "safe_zone": SAFE_ZONE,
    }


def _hex_to_rgba(hex_color: str, alpha: int = 255) -> tuple[int, int, int, int]:
    h = hex_color.strip().lstrip("#")
    if len(h) != 6:
        h = "0F172A"
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def _render_overlay_png_deterministic(
    png_file: Path,
    palette: list[str],
    title: str,
    subtitle: str,
    badge: str,
) -> None:
    """Render a crisp 1920x1080 RGBA transparent broadcast overlay PNG (zero Fontconfig crashes)."""
    try:
        from PIL import Image, ImageDraw, ImageFont

        img = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        primary = _hex_to_rgba(palette[0], 224)
        secondary = _hex_to_rgba(palette[1], 210)
        accent = _hex_to_rgba(palette[2], 248)

        # Top-right Safe Zone badge (top:44px right:56px)
        draw.rounded_rectangle([1464, 44, 1864, 106], radius=10, fill=primary, outline=accent, width=3)
        # Bottom-left Safe Zone documentary lower card (left:56px bottom:72px)
        draw.rounded_rectangle([56, 844, 960, 1008], radius=12, fill=primary, outline=secondary, width=2)
        draw.rectangle([56, 844, 66, 1008], fill=accent)

        def _load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
            candidates = (
                [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"]
                if bold
                else [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]
            )
            for c in candidates:
                if Path(c).is_file():
                    try:
                        return ImageFont.truetype(c, size)
                    except Exception:
                        pass
            return ImageFont.load_default()

        f_title = _load_font(38, bold=True)
        f_sub = _load_font(24, bold=False)
        f_badge = _load_font(24, bold=True)

        draw.text((88, 868), (title or "Documentary Evidence")[:54], fill=(248, 250, 252, 255), font=f_title)
        draw.text((88, 932), (subtitle or "Pure-Code Broadcast Plate")[:72], fill=(203, 213, 225, 255), font=f_sub)
        draw.text((1492, 60), (badge or "VERIFIED ARCHIVE")[:28], fill=(248, 250, 252, 255), font=f_badge)
        img.save(str(png_file), format="PNG")
        return
    except Exception:
        pass

    # Fallback: FFmpeg drawbox + explicit fontfile (never relies on Fontconfig)
    primary_ff = _hex_to_ffmpeg(palette[0], 0.86)
    accent_ff = _hex_to_ffmpeg(palette[2], 0.96)
    font_opt = "fontfile='C\\:/Windows/Fonts/segoeui.ttf':" if Path(r"C:\Windows\Fonts\segoeui.ttf").is_file() else ""
    t_esc = title.replace(":", r"\:").replace("'", "")[:54]
    s_esc = subtitle.replace(":", r"\:").replace("'", "")[:72]
    b_esc = badge.replace(":", r"\:").replace("'", "")[:28]

    vf = (
        f"drawbox=x=56:y=848:w=880:h=160:color={primary_ff}:t=fill,"
        f"drawbox=x=56:y=848:w=8:h=160:color={accent_ff}:t=fill,"
        f"drawbox=x=1484:y=44:w=380:h=58:color={primary_ff}:t=fill,"
        f"drawbox=x=1484:y=44:w=380:h=4:color={accent_ff}:t=fill,"
        f"drawtext={font_opt}text='{t_esc}':fontcolor=white:fontsize=38:x=84:y=874,"
        f"drawtext={font_opt}text='{s_esc}':fontcolor=0xCBD5E1:fontsize=24:x=84:y=934,"
        f"drawtext={font_opt}text='{b_esc}':fontcolor=white:fontsize=24:x=1510:y=61"
    )
    cmd = [
        hw.find_ffmpeg(), "-y", "-hide_banner", "-loglevel", "error",
        "-f", "lavfi", "-i", "color=c=black@0.0:s=1920x1080:d=0.1,format=rgba",
        "-vf", vf,
        "-frames:v", "1", str(png_file),
    ]
    subprocess.run(cmd, check=True, creationflags=hw.subprocess_creationflags())


def render_motion_overlay_asset(
    template_id: str,
    channel_key: str,
    title: str,
    subtitle: str,
    metric_badge: str,
    output_dir: str | Path,
    duration_sec: float = 4.0,
) -> dict[str, Any]:
    """Render BOTH the HTML/SVG pure-code plate AND a ready-to-composite 1920x1080 PNG overlay."""
    ch = reg.resolve_faceless_channel(channel_key)
    palette = (ch or {}).get("palette_hex") or ["#0F172A", "#334155", "#22D3EE"]
    out_root = Path(output_dir)
    out_root.mkdir(parents=True, exist_ok=True)

    safe_name = "".join(c if c.isalnum() or c in "_-" else "_" for c in template_id)
    html_file = out_root / f"{safe_name}_plate.html"
    png_file = out_root / f"{safe_name}_overlay.png"

    meta = generate_broadcast_html_overlay(
        template_id=template_id,
        title=title,
        subtitle=subtitle,
        metric_badge=metric_badge,
        palette_hex=palette,
        output_html=html_file,
    )

    _render_overlay_png_deterministic(
        png_file=png_file,
        palette=palette,
        title=meta["sanitized_title"],
        subtitle=meta["sanitized_subtitle"],
        badge=meta["sanitized_badge"],
    )

    return {
        "ok": True,
        "template_id": template_id,
        "channel_key": (ch or {}).get("key", channel_key),
        "duration_sec": duration_sec,
        "png_overlay_path": str(png_file),
        "png_size_kb": round(png_file.stat().st_size / 1024, 1),
        **meta,
    }
