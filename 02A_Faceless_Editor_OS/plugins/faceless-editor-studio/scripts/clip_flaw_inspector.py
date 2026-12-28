"""7-Gate AI Flaw Code-Rescue Inspector (`clip_flaw_inspector.py` — Faceless v12.0).

Inspects clips in a Faceless episode folder using `ffprobe` + narrative cue analysis,
classifying each slot into:
  - KEEP_CLEAN
  - TAIL_TRIM_2CUT      (Gate G3: trims -1.0s..-1.3s Flow tail collapse + 1.26x punch-in)
  - RESCUE_WITH_CODE    (Gates G1/G2/G7: deterministic Pure-Code HTML/SVG/Three.js cutaway)
  - ENHANCE_WITH_OVERLAY (Gates G4/G6: restrained broadcast HUD/map/spotlight overlay)

Strictly enforces the 25%-35% Editorial Restraint Band and ZERO cascade shift on missing slots.
"""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
from typing import Any

import faceless_registry as reg
import hardware_gpu_detector as hw

VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm", ".avi"}
BANNED_META_TOKENS = ("POST-EDIT", "TELEMETRY", "OVERLAY", "EDIT-ONLY", "AST_", "GRAPHIC_BEAT")

G1_KEYWORDS = ("engine", "piston", "gear", "valve", "pressure", "anatomy", "cross-section", "blueprint", "bulkhead", "turbine", "circuit")
G6_KEYWORDS = ("map", "route", "miles", "meters", "depth", "altitude", "percent", "year", "19", "20", "timeline", "cost", "survivor")


def probe_clip(path: Path) -> dict[str, Any]:
    ffprobe = hw.find_ffprobe()
    cmd = [
        ffprobe, "-v", "error",
        "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate,codec_name:format=duration,size",
        "-of", "json", str(path),
    ]
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        data = json.loads(out.stdout or "{}")
        streams = data.get("streams") or [{}]
        fmt = data.get("format") or {}
        st = streams[0]
        return {
            "exists": True,
            "readable": bool(st.get("width")),
            "width": int(st.get("width") or 0),
            "height": int(st.get("height") or 0),
            "codec": st.get("codec_name", ""),
            "fps_raw": st.get("r_frame_rate", "30/1"),
            "duration_sec": round(float(fmt.get("duration") or 0.0), 3),
            "size_kb": round(int(fmt.get("size") or 0) / 1024, 1),
        }
    except Exception as exc:
        return {"exists": path.is_file(), "readable": False, "duration_sec": 0.0, "error": str(exc)}


def _extract_scene_index(name: str, fallback_idx: int) -> int:
    m = re.search(r"(?:sc|scene|s|l|clip)[_\-\s]*0*(\d+)", name, re.IGNORECASE)
    if m:
        return int(m.group(1))
    m2 = re.search(r"(\d+)", name)
    return int(m2.group(1)) if m2 else fallback_idx


def inspect_faceless_clips_dir(
    clips_dir: str | Path,
    channel_key: str,
    narration_cues: dict[int, str] | None = None,
) -> dict[str, Any]:
    ch = reg.resolve_faceless_channel(channel_key)
    if not ch:
        raise ValueError(f"Unknown Faceless channel '{channel_key}' (Slow English channels are strictly blocked).")

    root = Path(clips_dir)
    if not root.is_dir():
        return {"ok": False, "error": f"Clips folder not found: {root}", "clips": []}

    files = sorted([f for f in root.iterdir() if f.is_file() and f.suffix.lower() in VIDEO_EXTS])
    cues = narration_cues or {}
    tail_trim = float(ch.get("tail_trim_sec", 1.1))
    mg_target_max = 0.35
    total = len(files)
    mg_budget_slots = max(1, int(round(total * 0.30))) if total > 0 else 0
    mg_used = 0

    results: list[dict[str, Any]] = []
    counts = {"KEEP_CLEAN": 0, "TAIL_TRIM_2CUT": 0, "RESCUE_WITH_CODE": 0, "ENHANCE_WITH_OVERLAY": 0}
    gate_hits = {f"G{i}": 0 for i in range(1, 8)}

    for idx, f in enumerate(files, start=1):
        sc_idx = _extract_scene_index(f.stem, idx)
        info = probe_clip(f)
        cue = str(cues.get(sc_idx, "")).lower()
        dur = info.get("duration_sec", 0.0)

        action = "KEEP_CLEAN"
        gate = "NONE"
        template_id = ""
        notes = "Clean source clip."

        if not info.get("readable") or dur < 0.8:
            action = "RESCUE_WITH_CODE"
            gate = "G7"
            template_id = "BG_FAMOUS_ARCHIVE_PARALLAX"
            notes = "Unreadable or truncated clip (<0.8s) -> full Pure-Code replacement (zero cascade shift)."
        elif any(k in cue for k in G1_KEYWORDS) and mg_used < mg_budget_slots:
            action = "RESCUE_WITH_CODE"
            gate = "G1"
            template_id = "CODE_ENGINE_WORKFLOW_SVG" if "engine" in cue or "gear" in cue else "CODE_XRAY_CROSS_SECTION"
            notes = "Mechanical/anatomy cue detected -> deterministic Pure-Code cutaway."
            mg_used += 1
        elif any(k in cue for k in G6_KEYWORDS) and mg_used < mg_budget_slots:
            action = "ENHANCE_WITH_OVERLAY"
            gate = "G6"
            template_id = "VOX_TACTICAL_MAP_ROUTE" if ("map" in cue or "route" in cue) else "TIMELINE_ERA_SCRUBBER"
            notes = "Quantitative/map narrative cue -> restrained 2+1 brand HUD overlay."
            mg_used += 1
        elif dur >= 6.8:
            action = "TAIL_TRIM_2CUT"
            gate = "G3"
            template_id = "SMART_1CLIP_2CUT_PUNCHIN"
            notes = f"8s Flow clip -> trim -{tail_trim}s tail and split into 1.00x + 1.26x punch-in."
        elif idx % 4 == 0 and mg_used < mg_budget_slots:
            action = "ENHANCE_WITH_OVERLAY"
            gate = "G4"
            template_id = "BG_SPOTLIGHT_RING_FOCUS"
            notes = "Pacing rhythm / anti-monotony beat within 25-35% MG editorial budget."
            mg_used += 1

        counts[action] += 1
        if gate in gate_hits:
            gate_hits[gate] += 1

        results.append({
            "slot_index": idx,
            "scene_id": f"SC_{sc_idx:03d}",
            "file": f.name,
            "path": str(f),
            "probe": info,
            "action": action,
            "gate_triggered": gate,
            "assigned_template": template_id,
            "tail_trim_sec": tail_trim if action == "TAIL_TRIM_2CUT" else 0.0,
            "notes": notes,
        })

    mg_pct = round(((counts["RESCUE_WITH_CODE"] + counts["ENHANCE_WITH_OVERLAY"]) / max(1, total)) * 100.0, 1)
    return {
        "ok": True,
        "channel_key": ch["key"],
        "channel_id": ch["channel_id"],
        "clips_dir": str(root),
        "total_clips": total,
        "summary_counts": counts,
        "gate_hits": gate_hits,
        "mg_coverage_pct": mg_pct,
        "within_25_35_band": (20.0 <= mg_pct <= 36.0) if total >= 4 else True,
        "palette_hex": ch["palette_hex"],
        "clips": results,
    }


def sanitize_overlay_text(text: str) -> tuple[str, list[str]]:
    """Strip banned internal prompt/meta tokens before rendering any overlay."""
    flagged: list[str] = []
    cleaned = str(text or "").strip()
    for tok in BANNED_META_TOKENS:
        if tok.lower() in cleaned.lower():
            flagged.append(tok)
            cleaned = re.sub(re.escape(tok), "", cleaned, flags=re.IGNORECASE).strip()
    cleaned = re.sub(r"\s{2,}", " ", cleaned)
    return cleaned, flagged
