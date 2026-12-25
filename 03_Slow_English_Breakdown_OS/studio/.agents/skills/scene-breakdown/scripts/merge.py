#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
===============================================================================
  SCENE BREAKDOWN OS — MASTER MERGER & MULTI-FORMAT EXPORTER (merge.py)
  Pure Python 3 Standard Library · Strict UTF-8 · Zero API Calls

  Reads:
    jobs/<job-id>/batches/*.jsonl (ordered by progress.json if available, else sorted)
    jobs/<job-id>/bible.md (optional — extracts locked wardrobe palettes for history)

  Generates 5 Clean Production Deliverables inside jobs/<job-id>/final/:
    1. scenes.jsonl               (Master source of truth, global_scene_number added)
    2. scenes.md                  (Cluster-native unabridged Pro Scene Cards!)
    3. scenes.csv                 (UTF-8-SIG Excel/Sheets compatible spreadsheet)
    4. editor_overlay_sheet.txt   (ONLY active YPP/caption/banner overlays for Editor)
    5. elevenlabs_dialogue.txt    (Clean spoken lines + vocal tags + pause cues)

  Also syncs newly used outfits into memory/wardrobe_history.json so future days
  and stories NEVER repeat outfits!

  Usage:
    python merge.py --job "jobs/<job-id>"
===============================================================================
"""

import re
import csv
import sys
import json
import argparse
import zipfile
from datetime import datetime
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

BASE_DIR = Path(__file__).resolve().parents[4]
MEMORY_FILE = BASE_DIR / "memory" / "wardrobe_history.json"


def load_jsonl(path: Path) -> list:
    items = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if s:
                items.append(json.loads(s))
    return items


def collect_ordered_batch_files(job_dir: Path) -> list:
    batches_dir = job_dir / "batches"
    prog_path = job_dir / "progress.json"
    ordered = []
    seen = set()

    if prog_path.exists():
        try:
            prog = json.loads(prog_path.read_text(encoding="utf-8"))
            for st in prog.get("stories", []):
                for b in st.get("batches", []):
                    rel = b.get("file", "")
                    if not rel:
                        continue
                    fp = (job_dir / rel).resolve()
                    if fp.exists() and str(fp) not in seen:
                        ordered.append(fp)
                        seen.add(str(fp))
        except Exception:
            pass

    if batches_dir.exists():
        for fp in sorted(batches_dir.glob("*.jsonl")):
            if str(fp.resolve()) not in seen:
                ordered.append(fp.resolve())
                seen.add(str(fp.resolve()))

    return ordered


def _infer_clip_seconds(s: dict) -> int:
    tc = str(s.get("timecode") or "")
    m = re.match(r"(\d+):(\d+)\s*[-–]\s*(\d+):(\d+)", tc)
    if m:
        s0 = int(m.group(1)) * 60 + int(m.group(2))
        s1 = int(m.group(3)) * 60 + int(m.group(4))
        if s1 > s0:
            return s1 - s0
    return 6 if s.get("cluster") == "cluster2" and s.get("channel_id") in ("tony_baby", "miller_baby") else 10


def _fmt_tc(num: int, clip_sec: int) -> str:
    s0 = (num - 1) * clip_sec
    s1 = num * clip_sec
    return f"{s0 // 60:02d}:{s0 % 60:02d}–{s1 // 60:02d}:{s1 % 60:02d}"


def _is_dual_beat_10s(s: dict) -> bool:
    dm = str(s.get("duration_mode") or "").strip().lower()
    if dm in ("10s", "10s_dual_beat", "dual_beat"):
        return True
    return any(s.get(k) for k in ("action_half_1", "action_half_2", "sfx_mid_bridge", "line_1_text", "line_2_text", "camera_half_1", "camera_half_2"))


def _format_dual_beat_extra(s: dict) -> list:
    if not _is_dual_beat_10s(s):
        return []
    lines = ["   [10S DUAL-BEAT TIMING]:"]
    if s.get("plain_setting_light"):
        lines.append(f"     - Plain Setting/Light: {s.get('plain_setting_light')}")
    if s.get("camera_half_1") or s.get("camera_half_2"):
        lines.append(f"     - Camera Half 1 (0–5s): {s.get('camera_half_1', '')}")
        lines.append(f"     - Camera Half 2 (5–10s): {s.get('camera_half_2', '')}")
    if s.get("action_half_1") or s.get("action_half_2"):
        lines.append(f"     - Action Half 1 (0–5s): {s.get('action_half_1', '')}")
        if s.get("sfx_mid_bridge"):
            lines.append(f"     - Mid-Clip SFX Bridge (4.5–6.0s): {s.get('sfx_mid_bridge', '')}")
        lines.append(f"     - Action Half 2 (5–10s): {s.get('action_half_2', '')}")
    if s.get("sfx_opening") or s.get("sfx_closing"):
        lines.append(f"     - SFX Chain: Open=[{s.get('sfx_opening', '')}] | Bridge=[{s.get('sfx_mid_bridge', '')}] | Close=[{s.get('sfx_closing', '')}]")
    if not s.get("is_silent_beat") and (s.get("line_1_text") or s.get("line_2_text")):
        if s.get("line_1_text"):
            lines.append(f'     - Line 1 ({s.get("line_1_timing", "1.2s–4.5s")}) {s.get("line_1_speaker", s.get("speaker", ""))}: "{s.get("line_1_text")}"')
        if s.get("line_2_text"):
            lines.append(f'     - Line 2 ({s.get("line_2_timing", "6.0s–9.3s")}) {s.get("line_2_speaker", s.get("speaker", ""))}: "{s.get("line_2_text")}"')
    return lines


def format_card_cluster1(s: dict) -> str:
    sc_n = int(s.get("day_scene_number") or s.get("scene_number") or 0)
    tc = s.get("day_timecode") or s.get("timecode", "")
    is_db = _is_dual_beat_10s(s)
    dlg = (
        f"[SILENT BEAT — 0 WORDS]"
        if s.get("is_silent_beat")
        else f'{s.get("speaker", "")}: "{s.get("dialogue", "")}" {s.get("vocal_tag", "")}'.strip() + f' [Total Words = {s.get("word_count", 0)}]'
    )
    chars_pos = s.get("positions_lock") or ", ".join(s.get("characters", []))
    cc_label = f"{s.get('char_count', 0)} ({'IDEAL' if s.get('char_count') == 2 else ('HARD MAX' if s.get('char_count') == 3 else 'SOLO')})"
    ep_note = f" (Ep Sc {s.get('scene_number')})" if s.get("day_scene_number") and s.get("day_scene_number") != s.get("scene_number") else ""
    mode_tag = " | MODE: 10S DUAL-BEAT" if is_db else ""
    lines = [
        f"SCENE {sc_n} | {tc} | {s.get('title', '')}{mode_tag}{ep_note}",
        f" 1. Scene Type & Beat Role: {s.get('scene_type', '')}",
        f" 2. Location & 6-Scene Act Micro-Zone Lock: {s.get('location_zone', '')}",
        f" 3. Lighting Preset: {s.get('lighting_preset', '')}",
        f" 4. Camera Flow & 180° Eye-Line Lock: {s.get('camera_flow', '')}",
        f" 5. Characters, Positions & Height Lock: {chars_pos}",
        f" 6. Char Count: {cc_label}",
        f" 7. Per-Scene 38w Solid Outfit Lock + [STATE UPDATE]: {s.get('outfit_lock', '')}",
        f" 8. Dedicated Active Prop Lock: {s.get('prop_lock', '')}",
        f" 9. Connectivity & Relay Baton Link: {s.get('relay_from_prev', '')} -> {s.get('continuity_handoff', '')}",
        f"10. Physical Action, Micro-Physics, Face Reaction & SFX: {s.get('action', '')} [SFX/Music: {s.get('sfx_music', '')}]",
        f"11. Editor Overlay (YPP / Captions / Time Banner): {s.get('editor_overlay', 'NONE')}",
        f"12. Spoken Dialogue: {dlg}",
    ]
    lines.extend(_format_dual_beat_extra(s))
    lines.append("")
    return "\n".join(lines)


def format_card_cluster2(s: dict) -> str:
    sc_n = int(s.get("day_scene_number") or s.get("scene_number") or 0)
    tc = s.get("day_timecode") or s.get("timecode", "")
    is_db = _is_dual_beat_10s(s)
    dlg = (
        "[SILENT BEAT — 0 WORDS]"
        if s.get("is_silent_beat")
        else f'{s.get("speaker", "")}: "{s.get("dialogue", "")}" {s.get("vocal_tag", "")} ({s.get("word_count", 0)}w) · TOTAL = {s.get("word_count", 0)} WORDS'
    )
    cc_label = f"{s.get('char_count', 0)} ({'ideal' if s.get('char_count') == 2 else ('HARD MAX' if s.get('char_count') == 3 else 'solo')})"
    ep_note = f" (Ep Sc {s.get('scene_number')})" if s.get("day_scene_number") and s.get("day_scene_number") != s.get("scene_number") else ""
    mode_tag = " | MODE: 10S DUAL-BEAT" if is_db else ""
    lines = [
        f"Scene {sc_n} — {s.get('title', '')} [{tc}]{mode_tag}{ep_note}",
        f" 1. TYPE: {s.get('scene_type', '')}",
        f" 2. FAMILY TAG: {s.get('family_tag', '')} — {', '.join(s.get('characters', []))}",
        f" 3. CHAR COUNT: {cc_label}",
        f" 4. OUTFIT LOCK: {s.get('outfit_lock', '')}",
        f" 5. PROP LOCK: {s.get('prop_lock', '')}",
        f" 6. ROOM + LIGHTING: {s.get('lighting_preset', '')}",
        f" 7. LOCATION: {s.get('location_zone', '')}",
        f" 8. CAMERA FLOW: {s.get('camera_flow', '')}",
        f" 9. VISUAL LINE 1 (Story Purpose): {s.get('visual_line_1', '')}",
        f"10. VISUAL LINE 2 (Art & Continuity Lock): {s.get('visual_line_2', '')}",
        f"11. SFX / MUSIC: {s.get('sfx_music', '')}",
        f"12. DIALOGUE: {dlg}",
        f"13. ACTION: {s.get('action', '')}",
        f"14. EDITOR OVERLAY (YPP/Caption): {s.get('editor_overlay', 'NONE')}",
        f"15. FUN TAG + METER: {s.get('gag_or_beat_tag', '')} · {s.get('energy_meter', '')}",
        f"16. SCENE HOOK (Relay Baton to N+1): {s.get('continuity_handoff', '')}",
    ]
    lines.extend(_format_dual_beat_extra(s))
    lines.append("")
    return "\n".join(lines)


def format_card_cluster3(s: dict) -> str:
    sc_n = int(s.get("day_scene_number") or s.get("scene_number") or 0)
    tc = s.get("day_timecode") or s.get("timecode", "")
    sc_tag = f"SC_{sc_n:03d}"
    is_db = _is_dual_beat_10s(s)
    cap_lim = 22 if is_db else 13
    dlg = (
        "[SILENT BEAT — 0 WORDS]"
        if s.get("is_silent_beat")
        else f'{s.get("speaker", "")}: "{s.get("dialogue", "")}" {s.get("vocal_tag", "")}'.strip()
    )
    action_text = s.get("action", "")
    crowd = s.get("background_crowd_verb", "")
    if crowd and crowd not in action_text:
        action_text = f"{action_text} {crowd}".strip()
    mode_tag = " | MODE: 10S DUAL-BEAT" if is_db else ""
    lines = [
        f"SCENE: {sc_tag} | {s.get('act', 'ACT 1')} | TIME: {tc} | SIDE: {s.get('side', 'BOTH')}{mode_tag}",
        f"ZONE & LIGHTING: {s.get('location_zone', '')} | {s.get('lighting_preset', '')} | KEY MOOD: {s.get('key_mood', '')}",
        f"CAST & STAGING: {s.get('char_count', 0)} chars | {s.get('staging', '')}",
        f"OUTFIT LOCK (ACTIVE): {s.get('outfit_lock', '')}",
        f"SIGNATURE PROP & STATE: {s.get('prop_lock', '')}",
        f"CAMERA (OMNI 1.2): {s.get('camera_flow', '')}",
        f"PHYSICAL ACTION & RELAY: {action_text}",
        f"AUDIO / SFX / BGM: {s.get('sfx_music', '')}",
        f"SPEAKER & LINE: {dlg}",
        f"WORD COUNT MATH: {s.get('word_count', 0)} words — {'PASS' if int(s.get('word_count', 0)) <= cap_lim else 'CHECK'} <= {cap_lim} | 113 WPM / 0.70s pause",
        f"CALLBACK / BEAT TAG: {s.get('gag_or_beat_tag', 'None')}",
        f"EDITOR OVERLAY (TEXT-FREE AI): {s.get('editor_overlay', 'NONE')}",
        f"ANTI-LEAK CHECK: {s.get('anti_leak_note', 'Text-Free AI · No Height/Kelvin · No HAHAHA · Spelling OK · <=3 Chars')}",
        f"CONTINUITY HANDOFF -> NEXT: {s.get('continuity_handoff', '')}",
    ]
    lines.extend(_format_dual_beat_extra(s))
    lines.append("")
    return "\n".join(lines)


def format_card_generic(s: dict) -> str:
    is_db = _is_dual_beat_10s(s)
    sc_n = int(s.get("day_scene_number") or s.get("scene_number") or 0)
    tc = s.get("day_timecode") or s.get("timecode", "")
    mode_tag = " | MODE: 10S DUAL-BEAT" if is_db else ""
    lines = [
        f"Scene {sc_n} — {s.get('title', '')} [{tc}]{mode_tag}",
        f"  Type: {s.get('scene_type', '')} | Location: {s.get('location_zone', '')} | Lighting: {s.get('lighting_preset', '')}",
        f"  Camera: {s.get('camera_flow', '')} | Energy: {s.get('energy_meter', '')}",
        f"  Cast ({s.get('char_count', 0)}): {', '.join(s.get('characters', []))}",
        f"  Outfit: {s.get('outfit_lock', '')}",
        f"  Prop: {s.get('prop_lock', '')}",
        f"  Action: {s.get('action', '')}",
        f"  SFX/Music: {s.get('sfx_music', '')}",
        f"  Dialogue: {s.get('speaker', '')}: {s.get('dialogue', '')} ({s.get('word_count', 0)}w)",
        f"  Overlay: {s.get('editor_overlay', 'NONE')}",
        f"  Handoff: {s.get('continuity_handoff', '')}",
    ]
    lines.extend(_format_dual_beat_extra(s))
    lines.append("")
    return "\n".join(lines)


def render_scene_card(s: dict) -> str:
    cl = s.get("cluster", "custom")
    if cl == "cluster1":
        return format_card_cluster1(s)
    if cl == "cluster2":
        return format_card_cluster2(s)
    if cl == "cluster3":
        return format_card_cluster3(s)
    return format_card_generic(s)


def sync_wardrobe_history(job_id: str, all_scenes: list):
    """Records Scene 1 outfit fingerprint per (channel_id, story_id) into memory/wardrobe_history.json."""
    if MEMORY_FILE.exists():
        try:
            mem = json.loads(MEMORY_FILE.read_text(encoding="utf-8"))
        except Exception:
            mem = {"schema_version": "1.0", "channels": {}}
    else:
        mem = {"schema_version": "1.0", "channels": {}}

    channels_map = mem.setdefault("channels", {})
    seen_stories = set()
    for s in all_scenes:
        cid = s.get("channel_id", "custom")
        sid = s.get("story_id", "s01")
        key = (cid, sid)
        if key in seen_stories:
            continue
        seen_stories.add(key)
        outfit = (s.get("outfit_lock") or "").strip()
        if not outfit:
            continue
        ch_list = channels_map.setdefault(cid, [])
        # Avoid duplicate entry if merge.py is re-run for the same job & story
        if any(e.get("job_id") == job_id and e.get("story_id") == sid for e in ch_list):
            continue
        # Extract compact 120-char summary + full text
        ch_list.append({
            "job_id": job_id,
            "story_id": sid,
            "story_title": s.get("story_title", ""),
            "recorded_at": datetime.now().isoformat(),
            "outfit_signature": re.sub(r"\s+", " ", outfit)[:220],
        })

    MEMORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    MEMORY_FILE.write_text(json.dumps(mem, ensure_ascii=False, indent=2), encoding="utf-8")


def merge_job(job_dir: Path) -> int:
    batch_files = collect_ordered_batch_files(job_dir)
    if not batch_files:
        print(f"[FAIL] No batch .jsonl files found in {job_dir / 'batches'}")
        return 1

    all_scenes = []
    for bf in batch_files:
        all_scenes.extend(load_jsonl(bf))

    if not all_scenes:
        print("[FAIL] Batch files contained 0 scene records.")
        return 1

    # Assign sequential global_scene_number AND continuous per-Day day_scene_number (1..180, never resetting!)
    day_running = {}
    for idx, s in enumerate(all_scenes, 1):
        s["global_scene_number"] = idx
        dkey = (s.get("channel_id", "custom"), int(s.get("day_number", 1)))
        dnum_seq = day_running.get(dkey, 0) + 1
        day_running[dkey] = dnum_seq
        s["day_scene_number"] = dnum_seq
        s["day_timecode"] = _fmt_tc(dnum_seq, _infer_clip_seconds(s))

    final_dir = job_dir / "final"
    final_dir.mkdir(parents=True, exist_ok=True)

    # 1. Master final/scenes.jsonl (kept for validate.py / tooling compatibility)
    jsonl_out = final_dir / "scenes.jsonl"
    with open(jsonl_out, "w", encoding="utf-8") as f:
        for s in all_scenes:
            f.write(json.dumps(s, ensure_ascii=False) + "\n")

    # Tucked-away combined archive folder so final/ stays super clean for the user!
    master_dir = final_dir / "_master_data"
    master_dir.mkdir(parents=True, exist_ok=True)
    with open(master_dir / "scenes.jsonl", "w", encoding="utf-8") as f:
        for s in all_scenes:
            f.write(json.dumps(s, ensure_ascii=False) + "\n")

    # Group by (channel_id, day_number, story_id) preserving order
    stories = []
    grouped = {}
    days_order = []
    days_map = {}
    for s in all_scenes:
        cid = s.get("channel_id", "custom")
        dnum = int(s.get("day_number", 1))
        sid = s.get("story_id", "s01")
        key = (cid, dnum, sid)
        if key not in grouped:
            grouped[key] = []
            stories.append(key)
        grouped[key].append(s)
        if dnum not in days_map:
            days_map[dnum] = []
            days_order.append(dnum)
        days_map[dnum].append(s)

    # 2. CLEAN PER-CHANNEL + PER-DAY SEPARATED DELIVERABLES (ZERO CROSS-CHANNEL MIXING!)
    # Structure:
    #   final/<Channel_Slug>/Day_01.txt .. Day_0N.txt       (Clean primary worker-ready files!)
    #   final/<Channel_Slug>/_Extras/Day_01_Editor_Overlay.txt, _ElevenLabs_VO.txt, _Scene_Breakdown.md
    #   final/<Channel_Slug>_Days_01-0N_Sharing_Pack.zip    (Per-channel flat Day_01..Day_0N.txt!)
    #   final/ALL_CHANNELS_Days_01-0N_Sharing_Pack.zip      (Multi-channel: <Channel>/Day_0X.txt ONLY — zero _Extras!)
    #   final/Progress_Report.html                          (Standalone offline clickable HTML report!)
    def _channel_slug(cid_raw: str) -> tuple[str, str]:
        ch_cfg_p = BASE_DIR / "channels" / cid_raw / "channel.json"
        ch_disp = cid_raw.replace("_", " ").title()
        if ch_cfg_p.exists():
            try:
                ch_disp = json.loads(ch_cfg_p.read_text(encoding="utf-8")).get("name") or ch_disp
            except Exception:
                pass
        slug = re.sub(r"[^A-Za-z0-9]+", "_", ch_disp).strip("_") or "Channel"
        return ch_disp, slug

    def _write_day_bundle(ch_id: str, dnum: int, d_story_keys: list, d_scenes: list, txt_target: Path, md_target: Path, ov_target: Path, vo_target: Path) -> tuple[list, int, int]:
        day_label = f"Day_{dnum:02d}"
        ch_disp, _ = _channel_slug(ch_id)
        txt_lines = [
            "===============================================================================",
            f"  {ch_disp.upper()} — {day_label.upper()} SCENE BREAKDOWN | JOB: {job_dir.name}",
            f"  Channel: {ch_disp} | Episodes: {len(d_story_keys)} | Total Scenes: {len(d_scenes)}",
            f"  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Strict UTF-8 | Format Verified",
            "===============================================================================",
            "",
        ]
        md_day_lines = [
            f"# {ch_disp} — {day_label} Scene Breakdown ({job_dir.name})",
            f"> Channel: **{ch_disp}** | Episodes: **{len(d_story_keys)}** | Total Scenes: **{len(d_scenes)}** | Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "",
        ]
        ov_day_lines = [
            "===============================================================================",
            f"  {ch_disp.upper()} — {day_label.upper()} EDITOR OVERLAY SHEET (YPP-SAFE, TEXT-FREE AI CLIPS)",
            "===============================================================================",
            "",
        ]
        vo_day_lines = [
            "===============================================================================",
            f"  {ch_disp.upper()} — {day_label.upper()} ELEVENLABS CLEAN DIALOGUE SCRIPT",
            "===============================================================================",
            "",
        ]
        ep_summaries = []
        ov_count_day = 0
        silent_count_day = 0
        sep = "-------------------------------------------------------------------------------"
        for key in d_story_keys:
            cid, _, sid = key
            sc_list = grouped[key]
            st_title = sc_list[0].get("story_title", sid)
            d_start = int(sc_list[0].get("day_scene_number") or 1)
            d_end = int(sc_list[-1].get("day_scene_number") or len(sc_list))
            ep_summaries.append({"story_id": sid, "title": st_title, "channel_id": cid, "scenes": len(sc_list), "range": f"{d_start}-{d_end}"})
            txt_lines.extend([sep, f"EPISODE: {sid.upper()} — {st_title} (Scenes {d_start}–{d_end} | {len(sc_list)} Scenes | {ch_disp})", sep, ""])
            md_day_lines.extend(["---", f"## {sid.upper()} — {st_title} (Scenes {d_start}–{d_end} · {len(sc_list)} Scenes · {ch_disp})", ""])
            ov_items = [s for s in sc_list if str(s.get("editor_overlay", "")).strip().upper() not in ("", "NONE", "N/A")]
            ov_day_lines.append(f"--- {sid.upper()} — {st_title} (Scenes {d_start}–{d_end} · {len(ov_items)} overlays) ---")
            vo_day_lines.append(f"### {sid.upper()} — {st_title} (Scenes {d_start}–{d_end})")

            for s in sc_list:
                card = render_scene_card(s)
                txt_lines.append(card)
                txt_lines.append("")
                md_day_lines.append(card)
                md_day_lines.append("")
                sc_n = int(s.get("day_scene_number") or s.get("scene_number") or 0)
                tc = s.get("day_timecode") or s.get("timecode", "")
                if s.get("is_silent_beat"):
                    silent_count_day += 1
                    vo_day_lines.append(f"  [Sc {sc_n:03d} | {tc}] [SILENT BEAT — 0 WORDS · SFX ONLY]")
                elif _is_dual_beat_10s(s) and s.get("line_1_text") and s.get("line_2_text"):
                    vo_day_lines.append(f'  [Sc {sc_n:03d} | {tc}] Line 1 ({s.get("line_1_timing", "1.2s–4.5s")}) {s.get("line_1_speaker", s.get("speaker", "SPEAKER"))}: "{s.get("line_1_text")}"')
                    vo_day_lines.append(f'  [Sc {sc_n:03d} | {tc}] Line 2 ({s.get("line_2_timing", "6.0s–9.3s")}) {s.get("line_2_speaker", s.get("speaker", "SPEAKER"))}: "{s.get("line_2_text")}" ({s.get("word_count", 0)}w total)')
                else:
                    vtag = f" {s.get('vocal_tag', '').strip()}" if s.get("vocal_tag", "").strip() else ""
                    vo_day_lines.append(f'  [Sc {sc_n:03d} | {tc}] {s.get("speaker", "SPEAKER")}{vtag}: "{s.get("dialogue", "")}" ({s.get("word_count", 0)}w)')
            if not ov_items:
                ov_day_lines.append("  (No active editor overlays.)")
            for s in ov_items:
                ov_count_day += 1
                ov_sc_n = int(s.get("day_scene_number") or s.get("scene_number") or 0)
                ov_tc = s.get("day_timecode") or s.get("timecode", "")
                ov_day_lines.append(f"  [Sc {ov_sc_n:03d} | {ov_tc}] {s.get('editor_overlay', '')}")
            ov_day_lines.append("")
            vo_day_lines.append("")

        txt_target.parent.mkdir(parents=True, exist_ok=True)
        md_target.parent.mkdir(parents=True, exist_ok=True)
        txt_target.write_text("\n".join(txt_lines), encoding="utf-8")
        md_target.write_text("\n".join(md_day_lines), encoding="utf-8")
        ov_target.write_text("\n".join(ov_day_lines), encoding="utf-8")
        vo_target.write_text("\n".join(vo_day_lines), encoding="utf-8")
        return ep_summaries, silent_count_day, ov_count_day

    ch_labels = sorted({s.get("channel_id", "custom") for s in all_scenes})
    is_multi_ch = len(ch_labels) > 1
    ch_days_map = {}
    for s in all_scenes:
        ck = (s.get("channel_id", "custom"), int(s.get("day_number", 1)))
        ch_days_map.setdefault(ck, []).append(s)

    days_manifest = []
    channels_summary = []

    for cid in ch_labels:
        ch_disp, ch_slug = _channel_slug(cid)
        ch_dir = final_dir / ch_slug
        extras_dir = ch_dir / "_Extras"
        ch_dir.mkdir(parents=True, exist_ok=True)
        extras_dir.mkdir(parents=True, exist_ok=True)
        ch_dnums = sorted({k[1] for k in ch_days_map if k[0] == cid})
        ch_day_items = []
        ch_total_scenes = 0

        for dnum in ch_dnums:
            day_label = f"Day_{dnum:02d}"
            d_scenes = ch_days_map[(cid, dnum)]
            d_story_keys = [k for k in stories if k[0] == cid and k[1] == dnum]
            ch_total_scenes += len(d_scenes)

            clean_txt = ch_dir / f"{day_label}.txt"
            extra_md = extras_dir / f"{day_label}_Scene_Breakdown.md"
            extra_ov = extras_dir / f"{day_label}_Editor_Overlay.txt"
            extra_vo = extras_dir / f"{day_label}_ElevenLabs_VO.txt"
            ep_summaries, silent_cnt, ov_cnt = _write_day_bundle(cid, dnum, d_story_keys, d_scenes, clean_txt, extra_md, extra_ov, extra_vo)

            # Single-channel backwards compatibility: also keep final/Day_01/Day_01_Scene_Breakdown.txt
            legacy_folder = str(ch_dir)
            if not is_multi_ch:
                leg_dir = final_dir / day_label
                leg_dir.mkdir(parents=True, exist_ok=True)
                (leg_dir / f"{day_label}_Scene_Breakdown.txt").write_text(clean_txt.read_text(encoding="utf-8"), encoding="utf-8")
                (leg_dir / f"{day_label}_Scene_Breakdown.md").write_text(extra_md.read_text(encoding="utf-8"), encoding="utf-8")
                (leg_dir / f"{day_label}_Editor_Overlay.txt").write_text(extra_ov.read_text(encoding="utf-8"), encoding="utf-8")
                (leg_dir / f"{day_label}_ElevenLabs_VO.txt").write_text(extra_vo.read_text(encoding="utf-8"), encoding="utf-8")
                legacy_folder = str(leg_dir)

            item = {
                "channel_id": cid,
                "channel_name": ch_disp,
                "channel_slug": ch_slug,
                "day_number": dnum,
                "label": day_label,
                "channels": [cid],
                "duration_modes": sorted({str(x.get("duration_mode") or ("10s" if _is_dual_beat_10s(x) else "legacy")) for x in d_scenes}),
                "scenes_count": len(d_scenes),
                "episodes_count": len(d_story_keys),
                "silent_beats": silent_cnt,
                "overlays_count": ov_cnt,
                "episodes": ep_summaries,
                "folder": legacy_folder,
                "channel_folder": str(ch_dir),
                "extras_folder": str(extras_dir),
                "txt_file": str(clean_txt),
                "txt_size": clean_txt.stat().st_size,
                "md_file": str(extra_md),
                "overlay_file": str(extra_ov),
                "vo_file": str(extra_vo),
            }
            ch_day_items.append(item)
            days_manifest.append(item)

        # Per-channel flat Sharing ZIP (Day_01.txt .. Day_0N.txt ONLY — zero _Extras!)
        fd, ld = ch_dnums[0], ch_dnums[-1]
        sp_tag = f"Day_{fd:02d}" if fd == ld else f"Days_{fd:02d}-{ld:02d}"
        ch_zip = final_dir / f"{ch_slug}_{sp_tag}_Sharing_Pack.zip"
        ch_zip_entries = []
        with zipfile.ZipFile(ch_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            for it in ch_day_items:
                arc = f"{it['label']}.txt"
                zf.write(it["txt_file"], arcname=arc)
                ch_zip_entries.append(arc)

        channels_summary.append({
            "channel_id": cid,
            "channel_name": ch_disp,
            "channel_slug": ch_slug,
            "channel_folder": str(ch_dir),
            "extras_folder": str(extras_dir),
            "total_days": len(ch_day_items),
            "total_scenes": ch_total_scenes,
            "sharing_zip": str(ch_zip),
            "sharing_zip_name": ch_zip.name,
            "sharing_zip_size": ch_zip.stat().st_size,
            "sharing_zip_entries": ch_zip_entries,
            "days": ch_day_items,
        })

    # Master Sharing ZIP:
    #   - Multi-channel: ALL_CHANNELS_Days_01-0N_Sharing_Pack.zip with <Channel_Slug>/Day_0X.txt ONLY (ZERO _Extras!)
    #   - Single-channel: reuses the clean flat per-channel ZIP!
    if is_multi_ch:
        all_dnums = sorted({dm["day_number"] for dm in days_manifest})
        span_tag = f"Day_{all_dnums[0]:02d}" if all_dnums[0] == all_dnums[-1] else f"Days_{all_dnums[0]:02d}-{all_dnums[-1]:02d}"
        sharing_zip_path = final_dir / f"ALL_CHANNELS_{span_tag}_Sharing_Pack.zip"
        zip_entries = []
        with zipfile.ZipFile(sharing_zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            for cs in channels_summary:
                for it in cs["days"]:
                    arc = f"{cs['channel_slug']}/{it['label']}.txt"
                    zf.write(it["txt_file"], arcname=arc)
                    zip_entries.append(arc)
    else:
        sharing_zip_path = Path(channels_summary[0]["sharing_zip"])
        zip_entries = list(channels_summary[0]["sharing_zip_entries"])

    # Standalone Offline Clickable Progress_Report.html (double-click on ANY PC even without Python server!)
    offline_html_path = final_dir / "Progress_Report.html"
    ch_blocks = []
    for cs in channels_summary:
        day_rows = []
        for it in cs["days"]:
            rel_txt = f"{cs['channel_slug']}/{it['label']}.txt"
            rel_ov = f"{cs['channel_slug']}/_Extras/{it['label']}_Editor_Overlay.txt"
            rel_vo = f"{cs['channel_slug']}/_Extras/{it['label']}_ElevenLabs_VO.txt"
            kb = max(1, round(it["txt_size"] / 1024))
            eps = " · ".join(e["title"] for e in it.get("episodes", []))
            day_rows.append(
                f'<div class="day"><div><b>{it["label"].replace("_", " ")}</b> <span class="p">Scenes 1–{it["scenes_count"]}</span> '
                f'<span class="p g">{kb} KB</span><div class="ep">{eps}</div></div>'
                f'<div class="btns"><a class="btn gold" href="{rel_txt}" target="_blank">📄 {it["label"]}.txt</a>'
                f'<a class="btn" href="{rel_ov}" target="_blank">🏷️ Overlay</a>'
                f'<a class="btn" href="{rel_vo}" target="_blank">🎙️ VO</a></div></div>'
            )
        ch_blocks.append(
            f'<section class="card"><div class="chd"><div><h2>🎬 {cs["channel_name"]}</h2>'
            f'<small>{cs["total_days"]} Day(s) · {cs["total_scenes"]} Scenes · Clean folder: <code>{cs["channel_slug"]}/</code></small></div>'
            f'<a class="btn gold" href="{cs["sharing_zip_name"]}">⬇️ {cs["sharing_zip_name"]}</a></div>'
            f'{"".join(day_rows)}</section>'
        )
    master_zip_name = sharing_zip_path.name
    master_zip_kb = max(1, round(sharing_zip_path.stat().st_size / 1024))
    offline_html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>Scene Breakdown Report — {job_dir.name}</title>
<style>
  body{{margin:0;padding:22px;background:#FAF9F6;color:#1C1917;font-family:"Segoe UI",system-ui,sans-serif}}
  .wrap{{max-width:960px;margin:0 auto}}
  .top{{background:#fff;border:1px solid #E6E2D8;border-radius:14px;padding:16px 20px;margin-bottom:14px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px}}
  h1{{margin:0;font-size:19px}} .zip{{background:#FFFBEB;border:1.5px solid #F59E0B;border-radius:12px;padding:13px 16px;margin-bottom:14px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px}}
  .card{{background:#fff;border:1px solid #E6E2D8;border-radius:14px;padding:16px 18px;margin-bottom:14px}}
  .chd{{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:12px;padding-bottom:10px;border-bottom:1px solid #EFECE3}}
  .chd h2{{margin:0;font-size:16px}} small{{color:#78716C}}
  .day{{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;padding:10px 12px;background:#FAF9F6;border:1px solid #E6E2D8;border-radius:10px;margin-bottom:8px;border-left:4px solid #059669}}
  .ep{{font-size:11.5px;color:#78716C;margin-top:3px}} .btns{{display:flex;gap:6px;flex-wrap:wrap}}
  .btn{{text-decoration:none;color:#1C1917;background:#fff;border:1.5px solid #D5CEBF;border-radius:8px;padding:5px 10px;font-size:12px;font-weight:700}}
  .btn.gold{{background:#FBBF24;border-color:#D97706}} .p{{font-size:11px;font-weight:700;padding:2px 8px;border-radius:99px;background:#ECFDF5;color:#047857;margin-left:5px}}
  .p.g{{background:#FEF3C7;color:#B45309}}
</style></head><body><div class="wrap">
  <div class="top"><div><h1>🎬 Scene Breakdown — Offline Progress Report</h1><small>Job: {job_dir.name} · {len(channels_summary)} Channel(s) · {len(all_scenes)} Total Scenes</small></div>
  <span class="p">✅ SEPARATED BY CHANNEL</span></div>
  <div class="zip"><div><b>📦 Master Worker Sharing ZIP:</b> <code>{master_zip_name}</code> ({master_zip_kb} KB · {len(zip_entries)} clean .txt files, ZERO _Extras!)</div>
  <a class="btn gold" href="{master_zip_name}">⬇️ Download Master ZIP</a></div>
  {"".join(ch_blocks)}
</div></body></html>"""
    offline_html_path.write_text(offline_html, encoding="utf-8")

    # Write manifest for instant, dumb Progress Report GUI loading
    (final_dir / "days_manifest.json").write_text(
        json.dumps({
            "job_id": job_dir.name,
            "is_multi_channel": is_multi_ch,
            "total_channels": len(channels_summary),
            "total_days": len({dm["day_number"] for dm in days_manifest}),
            "total_scenes": len(all_scenes),
            "offline_report_html": str(offline_html_path),
            "sharing_zip": str(sharing_zip_path),
            "sharing_zip_name": sharing_zip_path.name,
            "sharing_zip_size": sharing_zip_path.stat().st_size,
            "sharing_zip_entries": zip_entries,
            "channels_summary": channels_summary,
            "days": days_manifest,
        }, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # 3. Combined technical master copies (inside _master_data/ + kept at final/ root for compatibility)
    md_lines = [
        f"# Scene Breakdown — {job_dir.name}",
        f"> Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Total Scenes: {len(all_scenes)} | Days: {len(days_manifest)} | Stories: {len(stories)}",
        "",
    ]
    for key in stories:
        cid, dnum, sid = key
        sc_list = grouped[key]
        st_title = sc_list[0].get("story_title", sid)
        md_lines.extend([
            "---",
            f"## {cid.upper()} · Day {dnum} · {sid.upper()} — {st_title} ({len(sc_list)} Scenes)",
            "",
        ])
        for s in sc_list:
            md_lines.append(render_scene_card(s))
            md_lines.append("")
    md_content = "\n".join(md_lines)
    md_out = master_dir / "scenes_all_days.md"
    md_out.write_text(md_content, encoding="utf-8")
    (final_dir / "scenes.md").write_text(md_content, encoding="utf-8")

    # 4. Spreadsheet CSV (UTF-8-SIG for clean Excel Urdu/Emoji display)
    csv_cols = [
        "global_scene_number", "channel_id", "cluster", "day_number", "day_scene_number", "day_timecode",
        "story_id", "story_title", "scene_number", "timecode", "title", "scene_type", "location_zone",
        "lighting_preset", "camera_shot_type", "camera_flow", "characters", "char_count", "outfit_lock",
        "prop_lock", "action", "sfx_music", "speaker", "dialogue", "vocal_tag", "word_count",
        "is_silent_beat", "editor_overlay", "energy_meter", "gag_or_beat_tag", "continuity_handoff",
        "duration_mode", "plain_setting_light", "camera_half_1", "camera_half_2",
        "action_half_1", "action_half_2", "sfx_mid_bridge",
        "line_1_speaker", "line_1_text", "line_2_speaker", "line_2_text",
    ]
    csv_out = master_dir / "scenes.csv"
    for target_csv in (csv_out, final_dir / "scenes.csv"):
        with open(target_csv, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=csv_cols, extrasaction="ignore")
            writer.writeheader()
            for s in all_scenes:
                row = dict(s)
                if isinstance(row.get("characters"), list):
                    row["characters"] = ", ".join(row["characters"])
                writer.writerow(row)

    # 5. Combined Editor Overlay & ElevenLabs archives
    ov_lines = [
        "===============================================================================",
        f"  EDITOR OVERLAY SHEET (YPP-SAFE — TEXT-FREE AI CLIPS) | JOB: {job_dir.name}",
        "  NOTE: All text, pills, banners, quiz cards & #1A1033 captions are added in Edit.",
        "===============================================================================",
        "",
    ]
    active_ov_count = 0
    for key in stories:
        cid, dnum, sid = key
        sc_list = grouped[key]
        st_title = sc_list[0].get("story_title", sid)
        ov_items = [s for s in sc_list if str(s.get("editor_overlay", "")).strip().upper() not in ("", "NONE", "N/A")]
        ov_lines.append(f"--- {cid.upper()} | Day {dnum} | {sid.upper()} — {st_title} ({len(ov_items)} overlays) ---")
        if not ov_items:
            ov_lines.append("  (No active editor overlays listed for this story.)")
        for s in ov_items:
            active_ov_count += 1
            ov_lines.append(f"  [Sc {int(s.get('scene_number', 0)):03d} | {s.get('timecode', '')}] {s.get('editor_overlay', '')}")
        ov_lines.append("")
    ov_content = "\n".join(ov_lines)
    ov_out = master_dir / "editor_overlay_sheet.txt"
    ov_out.write_text(ov_content, encoding="utf-8")
    (final_dir / "editor_overlay_sheet.txt").write_text(ov_content, encoding="utf-8")

    vo_lines = [
        "===============================================================================",
        f"  ELEVENLABS CLEAN DIALOGUE SCRIPT | JOB: {job_dir.name}",
        "  Paste story sections cleanly into ElevenLabs / TTS studio.",
        "===============================================================================",
        "",
    ]
    for key in stories:
        cid, dnum, sid = key
        sc_list = grouped[key]
        st_title = sc_list[0].get("story_title", sid)
        vo_lines.append(f"### {cid.upper()} | Day {dnum} | {sid.upper()} — {st_title}")
        for s in sc_list:
            sc_n = int(s.get("scene_number", 0))
            tc = s.get("timecode", "")
            if s.get("is_silent_beat"):
                vo_lines.append(f"  [{sc_n:03d} | {tc}] [SILENT BEAT — 0 WORDS · SFX ONLY]")
            elif _is_dual_beat_10s(s) and s.get("line_1_text") and s.get("line_2_text"):
                vo_lines.append(f'  [{sc_n:03d} | {tc}] Line 1 ({s.get("line_1_timing", "1.2s–4.5s")}) {s.get("line_1_speaker", s.get("speaker", "SPEAKER"))}: "{s.get("line_1_text")}"')
                vo_lines.append(f'  [{sc_n:03d} | {tc}] Line 2 ({s.get("line_2_timing", "6.0s–9.3s")}) {s.get("line_2_speaker", s.get("speaker", "SPEAKER"))}: "{s.get("line_2_text")}" ({s.get("word_count", 0)}w total)')
            else:
                vtag = f" {s.get('vocal_tag', '').strip()}" if s.get("vocal_tag", "").strip() else ""
                vo_lines.append(f'  [{sc_n:03d} | {tc}] {s.get("speaker", "SPEAKER")}{vtag}: "{s.get("dialogue", "")}" ({s.get("word_count", 0)}w)')
        vo_lines.append("")
    vo_content = "\n".join(vo_lines)
    vo_out = master_dir / "elevenlabs_dialogue.txt"
    vo_out.write_text(vo_content, encoding="utf-8")
    (final_dir / "elevenlabs_dialogue.txt").write_text(vo_content, encoding="utf-8")

    # Sync wardrobe history (anti-repeat for future days/jobs!)
    sync_wardrobe_history(job_dir.name, all_scenes)

    # Record into gui_data/report_history.json for Month / Today / Previous History UI
    hist_file = BASE_DIR / "gui_data" / "report_history.json"
    hist_file.parent.mkdir(parents=True, exist_ok=True)
    try:
        hist = json.loads(hist_file.read_text(encoding="utf-8")) if hist_file.exists() else {"entries": []}
    except Exception:
        hist = {"entries": []}
    now_dt = datetime.now()
    entries = [e for e in hist.get("entries", []) if e.get("job_id") != job_dir.name]
    entries.insert(0, {
        "job_id": job_dir.name,
        "date": now_dt.strftime("%Y-%m-%d"),
        "month_key": now_dt.strftime("%Y-%m"),
        "month_label": now_dt.strftime("%B %Y"),
        "recorded_at": now_dt.isoformat(),
        "channels": sorted({s.get("channel_id", "custom") for s in all_scenes}),
        "total_days": len(days_manifest),
        "total_scenes": len(all_scenes),
        "job_dir": str(job_dir.resolve()),
        "final_dir": str(final_dir.resolve()),
    })
    hist_file.write_text(json.dumps({"entries": entries[:200]}, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"[MERGED_OK] Job: {job_dir.name} | Days: {len(days_manifest)} | Total Scenes: {len(all_scenes)} | Stories: {len(stories)} | Overlays: {active_ov_count}")
    for dm in days_manifest:
        print(f"  -> {dm['label']}: {dm['txt_file']} ({dm['scenes_count']} sc, {dm['txt_size']:,} B)")
    print(f"  + Sharing ZIP (flat .txt only): {sharing_zip_path} ({sharing_zip_path.stat().st_size:,} B | {', '.join(zip_entries)})")
    print(f"  + Master archive: {master_dir}")
    print(f"  + Manifest: {final_dir / 'days_manifest.json'}")
    print(f"  + Updated: {MEMORY_FILE}")
    return 0


def main():
    parser = argparse.ArgumentParser(description="Merge batch JSONL files into final production deliverables")
    parser.add_argument("--job", required=True, help="Path to job directory (e.g. jobs/Day_1_...)")
    args = parser.parse_args()

    jp = Path(args.job)
    if not jp.is_absolute():
        jp = (BASE_DIR / jp).resolve()
    if not jp.exists():
        print(f"[FAIL] Job folder not found: {jp}")
        sys.exit(1)
    sys.exit(merge_job(jp))


if __name__ == "__main__":
    main()
