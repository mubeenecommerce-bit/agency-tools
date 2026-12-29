"""Extracts an exact scene range (e.g. 1..10 or 391..400) from a Day's input_file plus Cast Lock."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
STUDIO_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import analyze_breakdowns as ab  # noqa: E402

_SCENE_LINE_RE = re.compile(
    r"(?i)^(?:[#>*\-•\[\s]|\*{1,2})*(?:scene|scn|sc)[_\s#-]*0*(\d+)\b(?:\s*[:.\-—\]*]|$|\s+)"
)
_STORY_LINE_RE = re.compile(
    r"(?i)^(?:[#>*\-•\[\s*]*)?(?:(?:story|episode)\s*#?\s*0*(\d+)\b(?!\s*(?:s|sec|m|min|scenes?|clips?|w|words)\b)|video\s*#?\s*0*(\d+)\b\s*(?:[:.\-—\]\)]|$)|.*?(?:\(|\[|—|-|:)\s*(?:story|episode)\s*#?\s*0*(\d+)\b)"
)


def parse_input_scenes(input_text: str) -> list[dict]:
    """Parse ordered sequential scene blocks (1..N) from a Day's breakdown script without planning/audit pollution."""
    lines = (input_text or "").splitlines()
    scenes: list[dict] = []
    cur_story = ""
    cur_story_closet: list[str] = []
    in_closet = False
    in_planning = False
    cur_scene: dict | None = None

    for raw in lines:
        ln = raw.strip()
        cleaned = ab._STRIP_MD_RE.sub("", ln).strip()
        was_planning = in_planning
        in_planning = ab._update_planning_state(ln, cleaned, in_planning)
        if in_planning and not was_planning and cur_scene is not None:
            scenes.append(cur_scene)
            cur_scene = None
        if re.match(r"^[═=]{10,}$", ln) and cur_scene is not None:
            scenes.append(cur_scene)
            cur_scene = None
        if re.match(r"(?i)^\[SCENES?\s+\d+\s+TO\s+\d+\]", ln):
            if cur_scene is not None:
                scenes.append(cur_scene)
                cur_scene = None
            in_planning = True
            continue

        sm_pre = _SCENE_LINE_RE.match(ln)
        is_scene_line = bool(sm_pre and not in_planning and not ab._RANGE_LINE_RE.match(cleaned))
        if _STORY_LINE_RE.match(ln) and not is_scene_line and not ab._PLANNING_BULLET_SCENE_RE.match(cleaned):
            if cur_scene:
                scenes.append(cur_scene)
                cur_scene = None
            cur_story = ln.lstrip("#*>- ").strip()
            cur_story_closet = []
            in_closet = ("wardrobe" in ln.lower() or "closet" in ln.lower() or "step 0" in ln.lower())
            continue

        if in_planning:
            continue

        low = ln.lower()
        if "story closet" in low or "wardrobe" in low and not cur_scene:
            in_closet = True
        elif in_closet and not _SCENE_LINE_RE.match(ln):
            if ln:
                cur_story_closet.append(ln)
            else:
                in_closet = False

        sm = _SCENE_LINE_RE.match(ln)
        if sm and not ab._RANGE_LINE_RE.match(cleaned):
            in_closet = False
            if cur_scene:
                scenes.append(cur_scene)
            cur_scene = {
                "seq_index": len(scenes) + 1,
                "script_scene_num": int(sm.group(1)),
                "story_header": cur_story,
                "story_closet": "\n".join(cur_story_closet),
                "header": ln,
                "lines": [raw],
            }
        elif cur_scene is not None:
            cur_scene["lines"].append(raw)

    if cur_scene:
        scenes.append(cur_scene)

    for s in scenes:
        body = "\n".join(s["lines"])
        s["text"] = body
        # Extract any scripted dialogue lines
        dlg_matches = re.findall(
            r"(?im)(?:spoken\s+dialogue|dialogue(?:\s*\([^)]*\))?)\s*[:\-]\s*(.+?)(?=\s+(?:ACTION|FUN TAG|SCENE HOOK|WORD COUNT)\s*[:\-]|$)",
            body,
        )
        if not dlg_matches:
            dlg_matches = re.findall(
                r"(?im)(?:dialogue|spoken|line\s*\d*)(?:\s*\([^)]*\))?\s*[:\-]\s*(.+)$",
                body,
            )
        quoted = re.findall(r'"([^"]{3,})"', body)
        s["script_dialogue"] = " | ".join(quoted if quoted else dlg_matches).strip()
        s["has_dialogue"] = bool(
            s["script_dialogue"]
            and not any(x in s["script_dialogue"].lower() for x in ("[none]", "no dialogue", "silent"))
        )
    return scenes


def main() -> None:
    parser = argparse.ArgumentParser(description="Read exact scene chunk from locked job input_file")
    parser.add_argument("--job", required=True, help="Path to workspace/jobs/<job_id>/job.json")
    parser.add_argument("--day", type=int, default=1, help="Day number")
    parser.add_argument("--start", type=int, default=1, help="1-based start scene")
    parser.add_argument("--end", type=int, default=10, help="1-based end scene")
    args = parser.parse_args()

    jp = Path(args.job)
    if not jp.is_absolute():
        jp = STUDIO_ROOT / jp
    job = json.loads(jp.read_text(encoding="utf-8"))

    day_entry = next((d for d in job.get("days", []) if int(d["day_number"]) == args.day), None)
    if not day_entry:
        print(f"ERROR: Day {args.day} not found in {jp}")
        sys.exit(1)

    in_path = Path(day_entry["input_file"])
    if not in_path.is_absolute():
        in_path = STUDIO_ROOT / in_path
    text = in_path.read_text(encoding="utf-8", errors="replace")
    scenes = parse_input_scenes(text)

    cast_file = jp.parent / "cast_lock.json"
    if cast_file.is_file():
        cast = json.loads(cast_file.read_text(encoding="utf-8"))
        print(f"=== CAST LOCK ({cast.get('channel_folder')}) ===")
        print("ALLOWED CORE CAST:", ", ".join(cast.get("allowed_core_cast", [])))
        print("FORBIDDEN OTHER-CHANNEL CAST:", ", ".join(cast.get("forbidden_foreign_cast", [])))

    slice_scenes = [s for s in scenes if args.start <= s["seq_index"] <= args.end]
    print(f"\n=== DAY {args.day:02d} SCENES {args.start}..{args.end} (Total in Day: {len(scenes)}) ===")
    last_story = None
    for s in slice_scenes:
        if s["story_header"] != last_story and s["story_header"]:
            print(f"\n--- {s['story_header']} ---")
            if s["story_closet"]:
                print(f"[STORY CLOSET]\n{s['story_closet']}")
            last_story = s["story_header"]
        print(f"\n[SEQ_SCENE {s['seq_index']:03d}]")
        print(s["text"])


if __name__ == "__main__":
    main()
