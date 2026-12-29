"""Transparent, report-only scene header, line-number, gap, duplicate & output counter (Protocol 2 Verify Gate)."""

from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
STUDIO_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import analyze_breakdowns as ab  # noqa: E402
import validate_veo_json as val  # noqa: E402

_SCENE_LINE_RE = re.compile(
    r"(?i)^(?:[#>*\-•\[\s]|\*{1,2})*(?:scene|scn|sc)[_\s#-]*0*(\d+)\b(?:\s*[:.\-—\]*]|$|\s+)"
)
_STORY_LINE_RE = re.compile(
    r"(?i)^(?:[#>*\-•\[\s*]*)?(?:(?:story|episode)\s*#?\s*0*(\d+)\b(?!\s*(?:s|sec|secs|second|seconds|m|min|mins|scenes?|clips?|w|words)\b)(?:\s*[:.\-—\]\)\*]|$|\s+)|video\s*#?\s*0*(\d+)\b\s*(?:[:.\-—\]\)]|$))"
)
_EMBEDDED_STORY_RE = re.compile(
    r"(?im)(?:^|[\(\[\—\-:]\s*)(?:story|episode)\s*#?\s*0*(\d+)\b(?:\s*[:.\-—\]\)]|\s+(?:scenes?|clips?)\b)"
)


def compute_gap_and_duplicate_report(scene_entries: list[dict[str, Any]]) -> dict[str, Any]:
    """Analyze gaps and duplicates while supporting both continuous (1..240) and per-story reset (1..60 x 4) numbering."""
    if not scene_entries:
        return {
            "numbering_mode": "empty",
            "gaps": [],
            "duplicates": [],
            "segments": [],
        }

    # Split into segments whenever numbering drops sharply (e.g. 60 -> 1)
    segments: list[list[dict[str, Any]]] = [[]]
    prev_num = 0
    for entry in scene_entries:
        num = int(entry["scene_num"])
        if prev_num >= 5 and (num == 1 or (num <= 2 and num < prev_num - 3)):
            segments.append([])
        segments[-1].append(entry)
        prev_num = num

    numbering_mode = "per_story_reset" if len(segments) > 1 else "continuous"
    gaps: list[dict[str, Any]] = []
    duplicates: list[dict[str, Any]] = []
    seg_summaries: list[dict[str, Any]] = []

    for seg_idx, seg in enumerate(segments, start=1):
        nums = [int(e["scene_num"]) for e in seg]
        lo, hi = min(nums), max(nums)
        present = set(nums)
        missing = [n for n in range(lo, hi + 1) if n not in present]
        for m in missing:
            gaps.append({"segment": seg_idx, "missing_scene": m})

        by_num: dict[int, list[int]] = {}
        for e in seg:
            by_num.setdefault(int(e["scene_num"]), []).append(int(e["line"]))
        for snum, lines in sorted(by_num.items()):
            if len(lines) > 1:
                duplicates.append({"segment": seg_idx, "scene": snum, "lines": lines})

        seg_summaries.append({
            "segment": seg_idx,
            "count": len(seg),
            "first_scene": nums[0],
            "first_line": seg[0]["line"],
            "last_scene": nums[-1],
            "last_line": seg[-1]["line"],
            "missing": missing,
        })

    return {
        "numbering_mode": numbering_mode,
        "gaps": gaps,
        "duplicates": duplicates,
        "segments": seg_summaries,
    }


def analyze_day_text(text: str) -> dict[str, Any]:
    """Read raw Day script verbatim and report exact scene headers, line numbers, gaps, and duplicates without modifying anything."""
    raw_bytes = len((text or "").encode("utf-8"))
    sha256 = hashlib.sha256((text or "").encode("utf-8")).hexdigest() if (text or "").strip() else ""

    primary_entries: list[dict[str, Any]] = []
    table_entries: list[dict[str, Any]] = []
    clip_entries: list[dict[str, Any]] = []
    story_headers: list[dict[str, Any]] = []
    in_planning = False

    for line_no, raw_ln in enumerate((text or "").splitlines(), start=1):
        ln = raw_ln.strip()
        if not ln:
            continue
        cleaned = ab._STRIP_MD_RE.sub("", ln).strip()

        if re.match(r"(?i)^\[SCENES?\s+\d+\s+TO\s+\d+\]", ln):
            in_planning = True
            continue

        in_planning = ab._update_planning_state(ln, cleaned, in_planning)

        m_st = _STORY_LINE_RE.match(ln)
        m_emb = _EMBEDDED_STORY_RE.search(ln) if not m_st else None
        if (m_st or m_emb) and not ab._PLANNING_BULLET_SCENE_RE.match(cleaned):
            is_scene_line = bool(_SCENE_LINE_RE.match(ln) and not in_planning and not ab._RANGE_LINE_RE.match(cleaned))
            if not is_scene_line:
                st_num = int((m_st.group(1) or m_st.group(2)) if m_st else m_emb.group(1))
                story_headers.append({"story_num": st_num, "line": line_no, "header": ln[:100]})
                continue

        if in_planning or ab._RANGE_LINE_RE.match(cleaned):
            continue

        sm = _SCENE_LINE_RE.match(ln)
        if sm:
            primary_entries.append({"scene_num": int(sm.group(1)), "line": line_no, "header": ln[:90]})
            continue

        mt = ab._TABLE_SCENE_RE.match(ln)
        if mt:
            table_entries.append({"scene_num": int(mt.group(1)), "line": line_no, "header": ln[:90]})
            continue

        mc = ab._CLIP_HEADER_RE.match(cleaned)
        if mc:
            clip_entries.append({"scene_num": int(mc.group(1)), "line": line_no, "header": ln[:90]})

    entries = primary_entries or table_entries or clip_entries
    gap_rep = compute_gap_and_duplicate_report(entries)

    stories_detected = len(ab.extract_story_blocks(text)) if entries else len(story_headers)
    return {
        "bytes": raw_bytes,
        "sha256": sha256,
        "total_scene_headers": len(entries),
        "first_scene": entries[0]["scene_num"] if entries else 0,
        "first_line": entries[0]["line"] if entries else 0,
        "last_scene": entries[-1]["scene_num"] if entries else 0,
        "last_line": entries[-1]["line"] if entries else 0,
        "numbering_mode": gap_rep["numbering_mode"],
        "gaps": gap_rep["gaps"],
        "duplicates": gap_rep["duplicates"],
        "segments": gap_rep["segments"],
        "stories_detected": stories_detected,
        "story_headers": story_headers,
    }


def compare_with_output(staging_dir: Path, expected_count: int) -> dict[str, Any]:
    files = val.sort_scene_files(glob.glob(str(staging_dir / "scene_*.json")))
    nums: list[int] = []
    for f in files:
        m = re.search(r"(\d+)", Path(f).name)
        if m:
            nums.append(int(m.group(1)))
    present = set(nums)
    missing_out = [n for n in range(1, expected_count + 1) if n not in present] if expected_count > 0 else []
    extra_out = [n for n in nums if expected_count > 0 and n > expected_count]
    return {
        "output_count": len(files),
        "expected_count": expected_count,
        "exact_match": (len(files) == expected_count and not missing_out and not extra_out) if expected_count > 0 else (len(files) > 0),
        "missing_output_scenes": missing_out[:25],
        "extra_output_scenes": extra_out[:25],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Report-only Day input & output verifier (Protocol 2 Verify Gate)")
    parser.add_argument("--file", default="", help="Path to raw Day input .txt file")
    parser.add_argument("--verified", default="", help="Optional day_XX_verified.json path")
    parser.add_argument("--job", default="", help="Path to workspace/jobs/<job_id>/job.json")
    parser.add_argument("--day", type=int, default=1, help="Day number when using --job")
    parser.add_argument("--compare-output", action="store_true", help="Compare input scenes against output scene_*.json")
    parser.add_argument("--json", action="store_true", help="Print JSON output only")
    args = parser.parse_args()

    in_path: Path | None = None
    verified_path: Path | None = None
    staging_dir: Path | None = None
    locked_expected = 0

    if args.job:
        jp = Path(args.job)
        if not jp.is_absolute():
            jp = STUDIO_ROOT / jp
        if not jp.is_file():
            print(f"ERROR: Job file not found: {jp}")
            sys.exit(1)
        job = json.loads(jp.read_text(encoding="utf-8"))
        d_entry = next((d for d in job.get("days", []) if int(d["day_number"]) == args.day), None)
        if not d_entry:
            print(f"ERROR: Day {args.day} not found in {jp}")
            sys.exit(1)
        in_path = Path(d_entry["input_file"])
        if not in_path.is_absolute():
            in_path = STUDIO_ROOT / in_path
        if d_entry.get("verified_file"):
            vp = Path(d_entry["verified_file"])
            verified_path = vp if vp.is_absolute() else (STUDIO_ROOT / vp)
        else:
            cand = jp.parent / "inbox_scripts" / f"day_{args.day:02d}_verified.json"
            if cand.is_file():
                verified_path = cand
        st_p = Path(d_entry["staging_scenes_dir"])
        staging_dir = st_p if st_p.is_absolute() else (STUDIO_ROOT / st_p)
        locked_expected = int(d_entry.get("scenes_detected", 0) or 0)
    elif args.file:
        in_path = Path(args.file)
        if not in_path.is_absolute():
            in_path = STUDIO_ROOT / in_path
        if args.verified:
            vp = Path(args.verified)
            verified_path = vp if vp.is_absolute() else (STUDIO_ROOT / vp)
    else:
        print("ERROR: Provide --file or --job")
        sys.exit(1)

    if not in_path or not in_path.is_file():
        print(f"ERROR: Input file not found: {in_path}")
        sys.exit(1)

    text = in_path.read_text(encoding="utf-8", errors="replace")
    report = analyze_day_text(text)
    report["file_path"] = str(in_path)
    report["day_number"] = args.day

    verified_data = None
    if verified_path and verified_path.is_file():
        try:
            verified_data = json.loads(verified_path.read_text(encoding="utf-8"))
            report["verified_json"] = {
                "path": str(verified_path),
                "real_scene_count": verified_data.get("real_scene_count", 0),
                "stories_count": verified_data.get("stories_count", 0),
                "model": verified_data.get("model", ""),
                "sha256_match": verified_data.get("hash", "") == report["sha256"] if verified_data.get("hash") else None,
            }
        except Exception:
            verified_data = None

    if args.compare_output and staging_dir:
        exp = (verified_data or {}).get("real_scene_count") or locked_expected or report["total_scene_headers"]
        report["output_comparison"] = compare_with_output(staging_dir, int(exp))

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return

    gaps_txt = ", ".join(str(g["missing_scene"]) for g in report["gaps"][:15]) if report["gaps"] else "none"
    dupes_txt = ", ".join(f"{d['scene']} (lines {d['lines']})" for d in report["duplicates"][:10]) if report["duplicates"] else "none"

    print(f"=== PROTOCOL 2 VERIFY GATE — DAY {args.day:02d} ===")
    print(f"File: {in_path} ({report['bytes']:,} bytes | SHA-256: {report['sha256'][:12]}...)")
    if report["total_scene_headers"] > 0:
        print(
            f"Day {args.day}: {report['total_scene_headers']} scenes padhe "
            f"({report['stories_detected']} stories, mode={report['numbering_mode']}). "
            f"Scene {report['first_scene']} (line {report['first_line']}) se "
            f"Scene {report['last_scene']} (line {report['last_line']})."
        )
    else:
        print(f"Day {args.day}: 0 scene headers mile!")
    print(f"Gaps: {gaps_txt} | Duplicates: {dupes_txt}")

    if verified_data:
        v_cnt = int(verified_data.get("real_scene_count", 0) or 0)
        match_lbl = "MATCH" if v_cnt == report["total_scene_headers"] else f"MISMATCH (Saved={v_cnt}, Local={report['total_scene_headers']})"
        print(f"Saved Breakdown Lock: {v_cnt} scenes, {verified_data.get('stories_count', 0)} stories -> {match_lbl}")

    if "output_comparison" in report:
        oc = report["output_comparison"]
        status_lbl = "EXACT MATCH" if oc["exact_match"] else "MISMATCH"
        print(f"Output Compare: Input mein {oc['expected_count']} scenes, output mein {oc['output_count']} scenes JSON -> {status_lbl}")
        if oc["missing_output_scenes"]:
            print(f"Missing output scenes: {oc['missing_output_scenes']}")
        if oc["extra_output_scenes"]:
            print(f"Extra output scenes: {oc['extra_output_scenes']}")

    if report["gaps"] or report["duplicates"]:
        sys.exit(2)


if __name__ == "__main__":
    main()
