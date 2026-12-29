"""100% Free, Zero-Quota, Offline Local Visual Storyboard Generator (Pillow).

Used automatically whenever built-in AI image-generator hits HTTP 429 quota
limits or whenever the user prefers instant zero-quota visual verification of:
  1. Family lineup + exact ft/in & cm height hierarchy + outfit colors
  2. Primary environment / setting & lighting spec
  3. Story 1 key scenes & cast wardrobe check
  4. Story 2 / Story Closet & outfit change check
  5. 5-panel visual storyboard beat sheet
"""

from __future__ import annotations

import argparse
import json
import os
import re
import textwrap
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

COLOR_MAP: list[tuple[str, tuple[int, int, int]]] = [
    ("forest-green", (34, 94, 58)),
    ("lime-green", (110, 200, 68)),
    ("green", (46, 155, 88)),
    ("navy", (30, 50, 102)),
    ("sky-blue", (96, 178, 240)),
    ("light-blue", (130, 185, 232)),
    ("dark-blue", (34, 62, 118)),
    ("blue", (56, 124, 214)),
    ("yellow", (245, 204, 58)),
    ("mustard", (214, 162, 46)),
    ("gold", (232, 186, 56)),
    ("pink", (236, 118, 168)),
    ("light-purple", (175, 132, 224)),
    ("purple", (132, 82, 196)),
    ("rust-orange", (196, 92, 48)),
    ("orange", (235, 128, 48)),
    ("red", (214, 64, 68)),
    ("cream", (242, 234, 214)),
    ("beige", (214, 196, 166)),
    ("khaki", (190, 174, 134)),
    ("white", (242, 244, 248)),
    ("gray", (132, 142, 156)),
    ("grey", (132, 142, 156)),
    ("brown", (128, 86, 56)),
    ("black", (42, 46, 56)),
    ("denim", (72, 114, 176)),
]


def _load_font(size: int, bold: bool = False) -> ImageFont.ImageFont:
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _extract_colors(text: str, limit: int = 3) -> list[tuple[str, tuple[int, int, int]]]:
    low = (text or "").lower()
    found: list[tuple[str, tuple[int, int, int]]] = []
    seen_names: set[str] = set()
    for name, rgb in COLOR_MAP:
        if name in low and name not in seen_names:
            seen_names.add(name)
            found.append((name, rgb))
            if len(found) >= limit:
                break
    return found or [("default", (79, 70, 229)), ("accent", (16, 185, 129))]


def _parse_prompt_system(prompt_path: Path) -> dict[str, Any]:
    text = prompt_path.read_text(encoding="utf-8", errors="replace") if prompt_path.exists() else ""
    chars: list[dict[str, Any]] = []

    sections = re.split(r"(?m)^###\s+", text)
    for sec in sections[1:]:
        lines = sec.strip().splitlines()
        if not lines:
            continue
        header = lines[0].strip()
        body = "\n".join(lines[1:])
        if "DNA:" not in body and "Outfits:" not in body:
            continue
        name = re.split(r"\s*\(", header)[0].strip().title()
        cm_m = re.search(r"(\d{2,3})\s*cm", header + " " + body, re.IGNORECASE)
        ft_m = re.search(r"(\d+'\s*\d+\"?)", header + " " + body)
        cm = int(cm_m.group(1)) if cm_m else 140
        ft_str = ft_m.group(1) if ft_m else f"{cm}cm"

        dna_m = re.search(r"\*\*DNA:\*\*\s*(.+)", body)
        out_m = re.search(r"\*\*Outfits?:\*\*\s*(.+)", body)
        outfits_raw = out_m.group(1).strip() if out_m else "Default outfit"
        outfit_list = [o.strip() for o in re.split(r"\(\d+[^)]*\)", outfits_raw) if o.strip()]
        if not outfit_list:
            outfit_list = [outfits_raw]

        hair_rgb = (105, 72, 48)
        if "blonde" in body.lower() or "golden" in body.lower():
            hair_rgb = (228, 186, 84)
        elif "black hair" in body.lower() or "jet-black" in body.lower():
            hair_rgb = (36, 38, 46)
        elif "red hair" in body.lower() or "ginger" in body.lower():
            hair_rgb = (196, 86, 48)

        chars.append({
            "name": name,
            "role_header": header,
            "cm": cm,
            "ft_str": ft_str,
            "dna": dna_m.group(1).strip() if dna_m else "",
            "outfits": outfit_list,
            "hair_rgb": hair_rgb,
            "outfit1_colors": _extract_colors(outfit_list[0], 3),
            "outfit2_colors": _extract_colors(outfit_list[1] if len(outfit_list) > 1 else outfit_list[0], 3),
        })

    env_lines: list[str] = []
    if "## ENVIRONMENT" in text:
        env_sec = text.split("## ENVIRONMENT", 1)[1].split("## ", 1)[0]
        for ln in env_sec.splitlines():
            ln = ln.strip()
            if ln.startswith("- ") and "Negative" not in ln:
                env_lines.append(ln[2:].replace("**", ""))

    return {"characters": chars[:8], "environments": env_lines[:5]}


def _extract_story_beats(input_path: Path) -> list[dict[str, str]]:
    text = input_path.read_text(encoding="utf-8", errors="replace") if input_path.exists() else ""
    scenes = re.findall(r"(?im)^(?:scene|scn)\s*#?\s*0*(\d+)[^\n]*", text)
    raw_lines = [ln.strip() for ln in text.splitlines() if ln.strip() and not ln.strip().startswith("#")]
    beats = []
    if raw_lines:
        idxs = [0, len(raw_lines) // 4, len(raw_lines) // 2, (3 * len(raw_lines)) // 4, len(raw_lines) - 1]
        labels = ["1. VISUAL HOOK", "2. RISING ACTION", "3. PEAK PROP / ACTION", "4. WARDROBE / TWIST", "5. FINAL PAYOFF"]
        for lbl, idx in zip(labels, idxs):
            snippet = raw_lines[min(idx, len(raw_lines) - 1)][:110]
            beats.append({"label": lbl, "text": snippet})
    else:
        for i in range(1, 6):
            beats.append({"label": f"{i}. STORY BEAT", "text": "Script beat ready for Veo JSON generation."})
    return beats


def _draw_header(draw: ImageDraw.ImageDraw, title: str, subtitle: str) -> None:
    draw.rectangle([0, 0, 1280, 86], fill=(15, 23, 42))
    draw.rectangle([0, 84, 1280, 88], fill=(16, 185, 129))
    draw.text((28, 16), title, font=_load_font(28, True), fill=(248, 250, 252))
    draw.text((28, 52), subtitle, font=_load_font(16, False), fill=(148, 163, 184))
    draw.rounded_rectangle([1010, 22, 1252, 62], radius=16, fill=(16, 185, 129))
    draw.text((1030, 32), "FREE LOCAL PREVIEW", font=_load_font(16, True), fill=(6, 40, 28))


def _draw_avatar(draw: ImageDraw.ImageDraw, cx: int, base_y: int, cm: int, ch: dict[str, Any], use_alt_outfit: bool = False) -> None:
    scale = max(0.45, min(1.08, cm / 178.0))
    total_h = int(340 * scale)
    head_r = int(38 * (0.72 + 0.28 * scale))
    top_y = base_y - total_h
    cols = ch["outfit2_colors"] if use_alt_outfit else ch["outfit1_colors"]
    top_rgb = cols[0][1]
    bot_rgb = cols[1][1] if len(cols) > 1 else (58, 88, 138)
    shoe_rgb = cols[2][1] if len(cols) > 2 else (238, 240, 245)

    # Shadow
    draw.ellipse([cx - 45, base_y - 8, cx + 45, base_y + 10], fill=(12, 18, 32))

    # Legs / Pants
    leg_top = top_y + head_r * 2 + int(total_h * 0.34)
    leg_bot = base_y - 16
    draw.rounded_rectangle([cx - 26, leg_top, cx - 4, leg_bot], radius=8, fill=bot_rgb)
    draw.rounded_rectangle([cx + 4, leg_top, cx + 26, leg_bot], radius=8, fill=bot_rgb)

    # Shoes
    draw.rounded_rectangle([cx - 30, base_y - 20, cx - 2, base_y], radius=7, fill=shoe_rgb)
    draw.rounded_rectangle([cx + 2, base_y - 20, cx + 30, base_y], radius=7, fill=shoe_rgb)

    # Torso / Shirt
    torso_top = top_y + head_r * 2 - 4
    torso_w = int(38 * (0.85 + 0.2 * scale))
    draw.rounded_rectangle([cx - torso_w, torso_top, cx + torso_w, leg_top + 10], radius=14, fill=top_rgb)

    # Arms
    draw.rounded_rectangle([cx - torso_w - 14, torso_top + 6, cx - torso_w + 2, leg_top - 8], radius=7, fill=(252, 214, 192))
    draw.rounded_rectangle([cx + torso_w - 2, torso_top + 6, cx + torso_w + 14, leg_top - 8], radius=7, fill=(252, 214, 192))

    # Head + Hair + Eyes
    hy = top_y + head_r
    draw.ellipse([cx - head_r - 4, hy - head_r - 6, cx + head_r + 4, hy + 4], fill=ch["hair_rgb"])
    draw.ellipse([cx - head_r, hy - head_r + 6, cx + head_r, hy + head_r], fill=(253, 218, 198))
    # Pink cheeks & eyes
    draw.ellipse([cx - 16, hy - 4, cx - 6, hy + 6], fill=(42, 34, 34))
    draw.ellipse([cx + 6, hy - 4, cx + 16, hy + 6], fill=(42, 34, 34))
    draw.ellipse([cx - 24, hy + 6, cx - 10, hy + 16], fill=(246, 168, 174))
    draw.ellipse([cx + 10, hy + 6, cx + 24, hy + 16], fill=(246, 168, 174))
    draw.arc([cx - 10, hy + 6, cx + 10, hy + 20], start=10, end=170, fill=(170, 74, 78), width=3)


def generate_all(job_path: str, out_dir_override: str = "") -> list[str]:
    jp = Path(job_path)
    job = json.loads(jp.read_text(encoding="utf-8"))
    root_dir = jp.parent.parent

    prompt_file = root_dir / job.get("prompt_system_file", "")
    parsed = _parse_prompt_system(prompt_file)
    chars = parsed["characters"]
    envs = parsed["environments"]

    day1 = job["days"][0]
    input_path = root_dir / day1.get("input_file", "")
    beats = _extract_story_beats(input_path)

    sb_dir = Path(out_dir_override or day1.get("storyboard_dir") or (Path(day1["final_output_dir"]) / "storyboard_preview"))
    sb_dir.mkdir(parents=True, exist_ok=True)
    # Remove old free images if regenerating
    created: list[str] = []

    ch_label = job.get("channel_label", job.get("channel_folder", "Channel"))
    f_title = _load_font(20, True)
    f_body = _load_font(15, False)
    f_sm = _load_font(13, False)

    # 1. Family & Height Hierarchy Lineup
    img1 = Image.new("RGB", (1280, 720), (19, 28, 49))
    d1 = ImageDraw.Draw(img1)
    _draw_header(d1, f"01 · FAMILY & HEIGHT HIERARCHY LINEUP — {ch_label}", f"Locked Prompt: {job.get('prompt_system_file', '')} | Zero-Quota Visual Height & Outfit Check")
    base_y = 540
    for h_cm in (180, 150, 120, 90):
        y = base_y - int(340 * (h_cm / 178.0))
        d1.line([(60, y), (1220, y)], fill=(42, 58, 92), width=1)
        d1.text((16, y - 9), f"{h_cm}cm", font=f_sm, fill=(100, 116, 139))
    d1.line([(60, base_y), (1220, base_y)], fill=(71, 85, 105), width=2)

    if chars:
        spacing = 1100 // max(1, len(chars))
        for i, ch in enumerate(chars):
            cx = 110 + spacing // 2 + i * spacing
            _draw_avatar(d1, cx, base_y, ch["cm"], ch, False)
            d1.text((cx - 58, base_y + 18), ch["name"][:16], font=f_title, fill=(248, 250, 252))
            d1.text((cx - 58, base_y + 44), f"{ch['ft_str']} ({ch['cm']} cm)", font=f_body, fill=(52, 211, 153))
            for ci, (cname, crgb) in enumerate(ch["outfit1_colors"][:3]):
                sx = cx - 58 + ci * 36
                d1.rounded_rectangle([sx, base_y + 72, sx + 28, base_y + 92], radius=4, fill=crgb, outline=(226, 232, 240))
    else:
        d1.text((80, 280), "Custom Channel: Characters will follow your pasted Custom Prompt DNA.", font=f_title, fill=(226, 232, 240))
    p1 = sb_dir / "01_family_lineup.png"
    img1.save(p1)
    created.append(str(p1))

    # 2. Primary Setting & Lighting Card
    img2 = Image.new("RGB", (1280, 720), (17, 25, 44))
    d2 = ImageDraw.Draw(img2)
    _draw_header(d2, f"02 · PRIMARY SETTING, LIGHTING & PROP LOCK — {ch_label}", "Stylized Pixar-Disney 3D CGI · 3-Point Warm Lighting · 16:9 Full-Bleed Frame")
    # Stylized cozy room silhouette + palette
    d2.rounded_rectangle([40, 120, 740, 640], radius=16, fill=(30, 41, 59), outline=(56, 189, 248), width=2)
    d2.rectangle([70, 150, 410, 360], fill=(186, 230, 253))  # warm sunlit window
    d2.rectangle([236, 150, 244, 360], fill=(248, 250, 252))
    d2.rectangle([70, 250, 410, 258], fill=(248, 250, 252))
    d2.rounded_rectangle([120, 430, 560, 570], radius=18, fill=(217, 119, 6))  # sofa
    d2.rounded_rectangle([150, 410, 260, 460], radius=10, fill=(56, 189, 248))
    d2.rounded_rectangle([390, 410, 500, 460], radius=10, fill=(244, 114, 182))
    d2.ellipse([590, 450, 690, 550], fill=(250, 204, 21))  # star glow prop accent
    d2.text((70, 592), "Warm Daylight + Soft Golden Rim Light · Clean Child-Safe Set", font=f_body, fill=(226, 232, 240))

    d2.rounded_rectangle([770, 120, 1240, 640], radius=16, fill=(15, 23, 42), outline=(71, 85, 105), width=1)
    d2.text((796, 142), "LOCKED ENVIRONMENT NOTES:", font=f_title, fill=(56, 189, 248))
    ey = 185
    for ev in (envs or ["Warm modern family setting with large sunlit windows and clean textures."]):
        for wrapped in textwrap.wrap("• " + ev, width=44):
            d2.text((796, ey), wrapped, font=f_body, fill=(226, 232, 240))
            ey += 24
        ey += 10
    p2 = sb_dir / "02_primary_setting.png"
    img2.save(p2)
    created.append(str(p2))

    # 3. Story 1 Action & Outfit 1 Lock
    img3 = Image.new("RGB", (1280, 720), (15, 23, 42))
    d3 = ImageDraw.Draw(img3)
    _draw_header(d3, f"03 · STORY 1 KEY ACTION & OUTFIT 1 CHECK — {ch_label}", f"Day 1 · Scenes Detected: {day1.get('scenes_detected', 0)} · Clip: {job.get('clip_seconds', 10)}s")
    y_card = 120
    for ch in chars[:5]:
        d3.rounded_rectangle([40, y_card, 1240, y_card + 102], radius=12, fill=(30, 41, 59), outline=(51, 65, 85))
        d3.text((64, y_card + 12), f"{ch['name']} — {ch['ft_str']} ({ch['cm']} cm)", font=f_title, fill=(248, 250, 252))
        outfit_txt = ch["outfits"][0] if ch["outfits"] else "Default Outfit"
        for li, wline in enumerate(textwrap.wrap(f"Outfit 1: {outfit_txt}", width=95)[:2]):
            d3.text((64, y_card + 44 + li * 22), wline, font=f_body, fill=(203, 213, 225))
        for ci, (_, crgb) in enumerate(ch["outfit1_colors"][:3]):
            d3.rounded_rectangle([1070 + ci * 46, y_card + 30, 1106 + ci * 46, y_card + 68], radius=6, fill=crgb, outline=(248, 250, 252))
        y_card += 114
    p3 = sb_dir / "03_story1_key_action.png"
    img3.save(p3)
    created.append(str(p3))

    # 4. Story 2 / Outfit Change & Story Closet Check
    img4 = Image.new("RGB", (1280, 720), (19, 28, 49))
    d4 = ImageDraw.Draw(img4)
    _draw_header(d4, f"04 · STORY 2 WARDROBE & CLOTHING CHANGE AUDIT — {ch_label}", "Per-Story Clothes Protocol Check: Outfit 1 vs Story Closet / Outfit 2")
    if chars:
        spacing = 1100 // max(1, len(chars))
        for i, ch in enumerate(chars):
            cx = 110 + spacing // 2 + i * spacing
            _draw_avatar(d4, cx, 470, ch["cm"], ch, use_alt_outfit=True)
            d4.text((cx - 58, 488), ch["name"][:16], font=f_title, fill=(248, 250, 252))
            alt_txt = ch["outfits"][1] if len(ch["outfits"]) > 1 else ch["outfits"][0]
            for li, wl in enumerate(textwrap.wrap(alt_txt, width=22)[:3]):
                d4.text((cx - 58, 518 + li * 18), wl, font=f_sm, fill=(186, 230, 253))
    p4 = sb_dir / "04_story2_wardrobe_check.png"
    img4.save(p4)
    created.append(str(p4))

    # 5. 5-Panel Storyboard Summary Strip
    img5 = Image.new("RGB", (1280, 720), (11, 17, 32))
    d5 = ImageDraw.Draw(img5)
    _draw_header(d5, f"05 · 5-BEAT STORYBOARD SUMMARY — {ch_label}", "Script Beat Flow Verified Before 120 / 240 Scene JSON Generation")
    coords = [(40, 120, 420, 390), (440, 120, 820, 390), (840, 120, 1240, 390), (140, 415, 620, 685), (650, 415, 1140, 685)]
    accents = [(79, 70, 229), (2, 132, 199), (16, 185, 129), (217, 119, 6), (219, 39, 119)]
    for (x1, y1, x2, y2), beat, acc in zip(coords, beats[:5], accents):
        d5.rounded_rectangle([x1, y1, x2, y2], radius=14, fill=(24, 34, 58), outline=acc, width=2)
        d5.rounded_rectangle([x1 + 14, y1 + 14, x2 - 14, y1 + 48], radius=8, fill=acc)
        d5.text((x1 + 24, y1 + 22), beat["label"], font=f_body, fill=(255, 255, 255))
        ty = y1 + 66
        for wl in textwrap.wrap(beat["text"], width=36)[:6]:
            d5.text((x1 + 18, ty), wl, font=f_body, fill=(226, 232, 240))
            ty += 24
    p5 = sb_dir / "05_storyboard_5panel_summary.png"
    img5.save(p5)
    created.append(str(p5))

    return created


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate 5 Free Local Visual Storyboard PNGs (Zero Quota)")
    parser.add_argument("--job", default="workspace/active_job.json", help="Path to active_job.json")
    parser.add_argument("--out-dir", default="", help="Optional storyboard output directory")
    args = parser.parse_args()
    paths = generate_all(args.job, args.out_dir)
    print(json.dumps({"ok": True, "mode": "free_local_renderer", "images": paths}, indent=2))


if __name__ == "__main__":
    main()
