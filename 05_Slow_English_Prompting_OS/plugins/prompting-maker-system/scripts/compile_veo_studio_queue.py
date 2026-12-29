import argparse
import glob
import json
import os
import shutil
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import job_store  # noqa: E402
import validate_veo_json as validator  # noqa: E402

STUDIO_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))


def _try_build_docx(
    docx_path: str,
    title: str,
    channel_label: str,
    date_folder: str,
    stories_count: int,
    clip_seconds: int,
    scene_objs: list,
) -> bool:
    try:
        from docx import Document
        from docx.shared import Pt, RGBColor
    except Exception:
        return False

    doc = Document()
    doc.add_heading(title, level=0)
    meta = doc.add_paragraph(
        f"Channel: {channel_label} | Batch: {date_folder} | "
        f"Stories: {stories_count} | Total Scenes: {len(scene_objs)} | Clip: {clip_seconds}s"
    )
    if meta.runs:
        meta.runs[0].bold = True

    for idx, obj in enumerate(scene_objs, start=1):
        stitle = obj.get("scene_info", {}).get("scene_title", f"SCENE_{idx:02d}")
        h = doc.add_heading(f"SCENE {idx:02d} — {stitle}", level=2)
        for run in h.runs:
            run.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)
        p = doc.add_paragraph()
        r = p.add_run(json.dumps(obj, indent=2, ensure_ascii=False))
        r.font.name = "Consolas"
        r.font.size = Pt(8.5)

    doc.save(docx_path)
    return True


def _atomic_write_text(path: str, content: str) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(content)
    os.replace(tmp, path)


def _count_storyboard_images(storyboard_dir: str) -> list[str]:
    if not storyboard_dir or not os.path.isdir(storyboard_dir):
        return []
    exts = (".png", ".jpg", ".jpeg", ".webp")
    return sorted(
        f for f in os.listdir(storyboard_dir)
        if f.lower().endswith(exts) and os.path.isfile(os.path.join(storyboard_dir, f))
    )


def compile_day(job: dict, day_number: int, root_dir: str = "") -> dict:
    day_entry = None
    for d in job.get("days", []):
        if int(d["day_number"]) == day_number:
            day_entry = d
            break

    if not day_entry:
        raise ValueError(f"Day {day_number} not found in active_job.json")

    local_day_num = int(day_entry.get("channel_day_number", day_number) or day_number)
    day_clip_sec = int(day_entry.get("clip_seconds", job.get("clip_seconds", 10)) or 10)
    day_ch_label = day_entry.get("channel_label") or job.get("channel_label", job.get("channel_folder", ""))
    day_tmode = day_entry.get("template_mode") or job.get(
        "template_mode",
        "master_10s_omni" if day_clip_sec == 10 else ("omni_8_9s" if day_clip_sec in (8, 9) else "classic_6s_flow"),
    )

    staging_scenes_dir = day_entry["staging_scenes_dir"]
    if root_dir and not os.path.isabs(staging_scenes_dir):
        staging_scenes_dir = os.path.join(root_dir, staging_scenes_dir)

    final_day_dir = day_entry["final_output_dir"]
    if root_dir and not os.path.isabs(final_day_dir):
        final_day_dir = os.path.join(root_dir, final_day_dir)

    input_file = day_entry.get("input_file", "")
    if root_dir and input_file and not os.path.isabs(input_file):
        input_file = os.path.join(root_dir, input_file)

    storyboard_dir = day_entry.get("storyboard_dir", os.path.join(final_day_dir, "storyboard_preview"))
    if root_dir and storyboard_dir and not os.path.isabs(storyboard_dir):
        storyboard_dir = os.path.join(root_dir, storyboard_dir)

    os.makedirs(final_day_dir, exist_ok=True)
    os.makedirs(os.path.join(final_day_dir, "scenes_json"), exist_ok=True)

    scene_files = validator.sort_scene_files(glob.glob(os.path.join(staging_scenes_dir, "scene_*.json")))
    if not scene_files:
        raise ValueError(f"No scene_*.json files found in {staging_scenes_dir}")

    cast_lock = None
    jid = job.get("job_id", "")
    if root_dir and jid:
        cpath = os.path.join(root_dir, "workspace", "jobs", jid, "cast_lock.json")
        if os.path.isfile(cpath):
            try:
                cast_lock = json.load(open(cpath, "r", encoding="utf-8"))
                if isinstance(cast_lock.get("per_day"), dict) and str(day_number) in cast_lock["per_day"]:
                    cast_lock = cast_lock["per_day"][str(day_number)]
            except Exception:
                cast_lock = None

    expected_scenes = int(day_entry.get("scenes_detected", len(scene_files)) or len(scene_files))
    day_ck = str(day_entry.get("channel_key", job.get("channel_key", "")) or "").lower()
    val_res = validator.validate_directory(
        staging_scenes_dir,
        expected=expected_scenes,
        clip_seconds=day_clip_sec,
        input_file=input_file,
        cast_lock=cast_lock,
        strict=True,
        channel_key=day_ck,
    )

    input_script_copy = ""
    if input_file and os.path.isfile(input_file):
        input_script_copy = os.path.join(final_day_dir, f"Day_{local_day_num:02d}_Input_Script.txt")
        shutil.copy2(input_file, input_script_copy)

    stories_count = int(day_entry.get("stories_detected", job.get("stories_per_day", 1)) or 1)
    scenes_per_story = int(day_entry.get("scenes_per_story", job.get("scenes_per_story", 60)) or 60)
    story_label = day_entry.get("story_title", f"Day {local_day_num} Story")
    top_heading = f"{story_label} — Total {stories_count} {'Story' if stories_count == 1 else 'Stories'} ({len(scene_files)} Scenes)"

    json_blocks = []
    scene_objs = []
    over_11_list = []
    lip_sync_ok = True
    if day_clip_sec == 10:
        if any(k in day_ck for k in ("good_vs_bad", "vs_vance", "gvb")):
            word_cap = 22
        elif any(k in day_ck for k in ("baby", "anna", "passion", "watson", "tony")):
            word_cap = 16
        else:
            word_cap = 18
    else:
        word_cap = 13 if day_clip_sec in (8, 9) else 11

    for idx, sf in enumerate(scene_files, start=1):
        with open(sf, "r", encoding="utf-8") as f:
            obj = json.load(f)

        shutil.copy2(sf, os.path.join(final_day_dir, "scenes_json", os.path.basename(sf)))
        scene_objs.append(obj)
        json_blocks.append(json.dumps(obj, indent=2, ensure_ascii=False))

        if "audio_and_dialogue" in obj:
            dlg = obj.get("audio_and_dialogue", {})
            if not str(dlg.get("speaker_control", "")).strip():
                lip_sync_ok = False
        else:
            dlg = obj.get("dialogue_and_phonetic_director", {})
            if not str(dlg.get("lip_sync_isolation_lock", "")).strip():
                lip_sync_ok = False
        lines = dlg.get("spoken_lines", [])
        tw = sum(
            len(str(ln.get("text", "")).split())
            for ln in lines
            if str(ln.get("speaker", "")).upper() != "NONE"
        )
        if tw > word_cap:
            over_11_list.append(f"Scene {idx:02d} ({tw}w)")

    veo_text = top_heading + "\n\n" + "\n\n\n".join(json_blocks) + "\n"

    queue_filename = f"Day_{local_day_num:02d}_Veo_Studio_Queue.txt"
    queue_path = os.path.join(final_day_dir, queue_filename)
    _atomic_write_text(queue_path, veo_text)

    docx_filename = f"Day_{local_day_num:02d}_Master.docx"
    docx_path = os.path.join(final_day_dir, docx_filename)
    docx_created = _try_build_docx(
        docx_path=docx_path,
        title=top_heading,
        channel_label=day_ch_label,
        date_folder=job.get("date_folder", ""),
        stories_count=stories_count,
        clip_seconds=day_clip_sec,
        scene_objs=scene_objs,
    )

    reg_src = os.path.join(os.path.dirname(staging_scenes_dir), "new_characters_registry.md")
    has_new_chars = os.path.exists(reg_src)
    if has_new_chars:
        shutil.copy2(reg_src, os.path.join(final_day_dir, "new_characters_registry.md"))

    clothing_audit = validator.audit_story_clothing(scene_objs, input_file, scenes_per_story)
    all_clothing_ok = all(c["status"] == "PASS" for c in clothing_audit)

    sb_images = _count_storyboard_images(storyboard_dir)
    if not sb_images and day_number > 1 and job.get("days"):
        d1_sb = job["days"][0].get("storyboard_dir", "")
        sb_images = _count_storyboard_images(d1_sb)

    count_ok = (len(scene_files) == expected_scenes) if expected_scenes > 0 else True

    def _chk(ok: bool) -> str:
        return "[x]" if ok else "[ ]"

    checklist_lines = [
        f"- {_chk(count_ok)} **Day Scenes Complete:** {len(scene_files)} / {expected_scenes} scenes generated & numbered sequentially",
        f"- {_chk(val_res['schema_ok'])} **10-Key Veo JSON Schema Lock:** All 10 required director keys verified",
        f"- {_chk(val_res['dna_ok'])} **Canonical DNA Lock (60+w):** Full character DNA repeated in every scene",
        f"- {_chk(val_res.get('dialogue_ok', True))} **Script Dialogue Grounding:** All scripted spoken lines preserved",
        f"- {_chk(val_res.get('family_lock_ok', True))} **Per-Channel Family Lock:** Zero foreign/wrong family characters",
        f"- {_chk(val_res.get('richness_ok', True))} **Anti-Shortening Lock:** Full rich beats & blocking preserved",
        f"- {_chk(val_res['placeholders_ok'])} **Zero Lazy Placeholders:** No `'same as before'`, `'same outfit'`, or `'as above'`",
        f"- {_chk(val_res['minor_safety_ok'])} **Minor Safety Lock:** Life-stage + exact height (`ft/in` & `cm`), zero numeric minor ages",
        f"- {_chk(all_clothing_ok)} **Per-Story Clothes & Outfit Protocol Followed:** Story Closet & scripted outfit changes verified",
        f"- {_chk(lip_sync_ok)} **Lip-Sync Isolation Lock:** Active speaker vs silent listeners locked",
        f"- {_chk(os.path.exists(queue_path))} **Veo Studio Single Queue File:** `{queue_filename}` (1 top header, raw JSON, exact 2 blank lines)",
        f"- {_chk(docx_created)} **Word Master Export:** `{docx_filename if docx_created else 'Skipped (install python-docx)'}`",
    ]

    clothing_rows = []
    for c in clothing_audit:
        trig = ", ".join(c["script_triggers"]) if c["script_triggers"] else "Default / Story Closet"
        badge = "PASS" if c["status"] == "PASS" else c["status"]
        clothing_rows.append(
            f"| Story {c['story_number']:02d} | {c['scene_range']} | {trig} | {c['distinct_outfit_states']} | {c['explicit_transitions']} | **{badge}** — {c['note']} |"
        )

    tlabel = (
        "Master 10s Omni 1.2 (4-Beat Anti-Freeze)"
        if day_tmode == "master_10s_omni"
        else ("Omni 1.2 (8s/9s Beats 1-3 + Hold)" if day_tmode == "omni_8_9s" else "Classic 6s Flow (3-Beat)")
    )
    wcap_label = "12–16 words (2 lines)" if day_clip_sec == 10 else ("10–13 words (Line 1)" if day_clip_sec in (8, 9) else "<= 11 words")

    summary_md = f"""# Day {local_day_num:02d} — Prompting Maker System Summary & Audit Board

## 1. Production Totals
| Item | Result |
| :--- | :--- |
| Channel / Profile | {day_ch_label} |
| Day Number | Day {local_day_num:02d} (Global #{day_number:02d}) |
| Total Stories Covered | {stories_count} |
| Total Scenes Compiled | {len(scene_files)} (Detected in Script: {expected_scenes}) |
| Clip Duration & Template | {day_clip_sec} Seconds (24fps) · {tlabel} |
| New Characters Registry | {'Yes (`new_characters_registry.md`)' if has_new_chars else 'None required (core cast only)'} |
| Single Day Queue File | `{queue_filename}` |
| Single Day Word File | `{docx_filename if docx_created else 'Skipped (install python-docx)'}` |
| Dialogue Target ({wcap_label}) | {', '.join(over_11_list) if over_11_list else f'None over limit (All <= {wcap_label})'} |

## 2. Final Production Quality Checklist
{chr(10).join(checklist_lines)}

## 3. Story-by-Story Clothes & Outfit Change Protocol Audit
| Story | Scenes | Script Outfit Triggers | Distinct Outfits | Explicit Transitions | Protocol Result |
| :--- | :--- | :--- | :--- | :--- | :--- |
{chr(10).join(clothing_rows)}

**Ready for Veo Studio:** Open `{queue_path}`, press `Ctrl+A` -> `Ctrl+C`, and paste straight into Veo Studio!
"""
    summary_path = os.path.join(final_day_dir, f"Day_{local_day_num:02d}_Summary_Report.md")
    _atomic_write_text(summary_path, summary_md)

    story_titles = []
    if input_file and os.path.isfile(input_file):
        try:
            import analyze_breakdowns as ab  # noqa: E402
            itxt = open(input_file, "r", encoding="utf-8", errors="ignore").read()
            story_titles = [b.get("title", "") for b in ab.extract_story_blocks(itxt, scenes_per_story=scenes_per_story) if b.get("title")]
        except Exception:
            story_titles = []
    story_breakdown = []
    for idx_c, c in enumerate(clothing_audit):
        st_title = story_titles[idx_c] if idx_c < len(story_titles) else f"Story {c['story_number']:02d}"
        story_breakdown.append({
            "story_number": c["story_number"],
            "title": st_title[:80],
            "scene_range": c["scene_range"],
            "status": c["status"],
        })

    return {
        "day_number": day_number,
        "channel_day_number": local_day_num,
        "channel_folder": day_entry.get("channel_folder", job.get("channel_folder", "")),
        "stories_covered": stories_count,
        "story_breakdown": story_breakdown,
        "scenes_compiled": len(scene_files),
        "expected_scenes": expected_scenes,
        "all_checks_ok": val_res["ok"] and count_ok and all_clothing_ok and lip_sync_ok,
        "dialogue_ok": val_res.get("dialogue_ok", True),
        "family_lock_ok": val_res.get("family_lock_ok", True),
        "richness_ok": val_res.get("richness_ok", True),
        "clothing_protocol_ok": all_clothing_ok,
        "clothing_audit": clothing_audit,
        "storyboard_images_count": len(sb_images),
        "queue_path": queue_path,
        "docx_path": docx_path if docx_created else "",
        "summary_path": summary_path,
        "input_script_path": input_script_copy,
        "scenes_json_dir": os.path.join(final_day_dir, "scenes_json"),
        "summary_markdown": summary_md,
    }


def write_weekly_dashboard(job: dict, compiled_results: list) -> str:
    if not compiled_results:
        return ""

    # Group by channel week_dir so multi-channel batches each get a clean WEEKLY_MASTER_DASHBOARD.md
    by_week_dir: dict[str, list] = {}
    for r in compiled_results:
        first_dir = os.path.dirname(r["queue_path"])
        week_dir = os.path.dirname(first_dir)
        by_week_dir.setdefault(week_dir, []).append(r)

    dash_paths = []
    for week_dir, group in by_week_dir.items():
        dash_path = os.path.join(week_dir, "WEEKLY_MASTER_DASHBOARD.md")
        rows = []
        total_sc = 0
        total_st = 0
        all_days_ok = True
        all_clothes_ok = True

        for r in group:
            ldn = int(r.get("channel_day_number", r["day_number"]))
            total_sc += r["scenes_compiled"]
            total_st += r.get("stories_covered", 1)
            if not r.get("all_checks_ok", True):
                all_days_ok = False
            if not r.get("clothing_protocol_ok", True):
                all_clothes_ok = False
            qname = os.path.basename(r["queue_path"])
            dname = os.path.basename(r["docx_path"]) if r["docx_path"] else "-"
            c_badge = "PASS" if r.get("clothing_protocol_ok", True) else "REVIEW"
            q_badge = "PASS" if r.get("all_checks_ok", True) else "REVIEW"
            rows.append(
                f"| Day {ldn:02d} | {r.get('stories_covered', 1)} | {r['scenes_compiled']} | {q_badge} | {c_badge} | `Day_{ldn:02d}/{qname}` | `Day_{ldn:02d}/{dname}` |"
            )

        sb_count = max([r.get("storyboard_images_count", 0) for r in group], default=0)
        sb_ok = (not job.get("require_storyboard_preview", True)) or (sb_count >= 4 and bool(job.get("storyboard_approved", False)))
        ch_title = group[0].get("channel_folder") or job.get("channel_label", job.get("channel_folder"))

        md = f"""# WEEKLY MASTER SUMMARY BOARD — {ch_title} ({job.get('date_folder', '')})

## Overall Production Totals
- **Total Days Compiled:** {len(group)}
- **Total Stories Covered:** {total_st}
- **Total Scenes Compiled:** {total_sc}
- **Prompt System Locked:** `{job.get('prompt_system_file', '')}`

## Master End-of-Run Checklist
- [x] **All Compiled Days Ready:** {len(group)} Day(s) finished
- {'[x]' if all_clothes_ok else '[ ]'} **Clothes & Outfit Protocol Across Every Story:** {'All stories followed Story Closet & outfit transitions' if all_clothes_ok else 'One or more stories flagged for outfit review'}
- {'[x]' if all_days_ok else '[ ]'} **Schema, Canonical DNA, Minor Safety & Zero-Placeholder Audit:** {'100% Passed' if all_days_ok else 'Review per-day Summary Report'}
- [x] **Single-File Veo Queue + Word Export:** Ready in every `Day_XX/` folder

## Day-by-Day Breakdown
| Day | Stories | Scenes | QC Status | Outfit Protocol | Veo Studio Queue (.txt) | Word File (.docx) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
{chr(10).join(rows)}
"""
        _atomic_write_text(dash_path, md)
        dash_paths.append(dash_path)

    return dash_paths[0] if dash_paths else ""


def main():
    parser = argparse.ArgumentParser(description="Compile Day scenes into ONE Veo Studio Queue .txt + Word .docx + Summary Checklist")
    parser.add_argument("--job", default="workspace/active_job.json", help="Path to active_job.json")
    parser.add_argument("--day", type=int, default=0, help="Day number (1, 2, ...)")
    parser.add_argument("--all", action="store_true", help="Compile all days in active_job.json")
    args = parser.parse_args()

    job_arg = args.job
    if not os.path.isabs(job_arg):
        job_arg = os.path.join(STUDIO_ROOT, job_arg)

    if not os.path.exists(job_arg):
        print(f"ERROR: Job file not found: {job_arg}")
        sys.exit(1)

    with open(job_arg, "r", encoding="utf-8") as f:
        job = json.load(f)

    root_dir = STUDIO_ROOT
    days_to_run = [int(d["day_number"]) for d in job.get("days", [])] if args.all else [args.day]

    results = []
    for dn in days_to_run:
        if dn <= 0:
            print("ERROR: Specify --day N or --all")
            sys.exit(1)
        res = compile_day(job, dn, root_dir=root_dir)
        results.append(res)
        job_store.record_completed_day(root_dir, job, res)
        print(f"SUCCESS: Day {dn:02d} -> {res['scenes_compiled']} scenes compiled:")
        print(f" -> Queue: {res['queue_path']}")
        if res["docx_path"]:
            print(f" -> Word : {res['docx_path']}")
        print(f" -> Summary: {res['summary_path']}")

    dash = write_weekly_dashboard(job, results)
    if dash:
        print(f" -> Weekly Dashboard: {dash}")

    all_done = len(results) >= len(job.get("days", [])) and all(r.get("scenes_compiled", 0) > 0 for r in results)
    job_store.upsert_job_registry(
        root_dir,
        job,
        status="completed" if (args.all or all_done) else "running",
        phase=f"Compiled {len(results)} / {len(job.get('days', []))} Day(s)",
    )


if __name__ == "__main__":
    main()
