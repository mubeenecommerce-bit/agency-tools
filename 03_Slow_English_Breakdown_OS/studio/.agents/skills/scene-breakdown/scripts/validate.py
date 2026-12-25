#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
===============================================================================
  SCENE BREAKDOWN OS — 0-TOKEN DETERMINISTIC FORENSIC VALIDATOR (validate.py)
  Pure Python 3 Standard Library · Strict UTF-8 · Zero API Calls

  Usage:
    Single batch check:
      python validate.py --batch "jobs/<id>/batches/s01_b01.jsonl" --channel tony_baby --expected-start 1 --expected-end 30
    Full job check + report.json:
      python validate.py --job "jobs/<id>" --write-report
    Integrity check only (Supreme Rule #0 SHA-256):
      python validate.py --check-integrity

  Checks Performed:
    1. Supreme Rule #0 master .md SHA-256 integrity vs integrity_manifest.json
    2. Exact scene count & sequential 1..N numbering (zero gaps/duplicates/grouped)
    3. Every required common + cluster-native field populated (12 / 16 / 14 rules)
    4. Exact recounted dialogue word limit (<=12w Cluster 1&2, <=13w Cluster 3)
    5. Character count cap (1..3 hard max) & char_count == len(characters)
    6. Valid lighting preset code (RL-01..06 / L-01..06 / ML-K1..K6)
    7. Full outfit block anti-shortcut check (>=25w unless silent/custom override)
    8. Zero lazy shortcut & placeholder bans ("same outfit", "etc.", "TBD", "...")
    9. Zero-leak scrub gate (Kelvin, heights, render engines, HAHAHA, meta leaks,
       AI-rendered text instructions, fake mid-video outros, "Dear Parents" PSAs)
   10. Duplicate & near-duplicate scene detection (Jaccard word similarity)
   11. Filmmaker Mind Rhythm Heatmap (3x same camera shot, 3x AM1, 2x silent,
       3+ consecutive Danger/Karma scenes, ECU %, Silent Beats, Bad Ratio %)
===============================================================================
"""

import re
import sys
import json
import hashlib
import argparse
from datetime import datetime
from pathlib import Path
from collections import Counter

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

BASE_DIR = Path(__file__).resolve().parents[4]
CHANNELS_DIR = BASE_DIR / "channels"
MANIFEST_PATH = CHANNELS_DIR / "_master_systems" / "integrity_manifest.json"

COMMON_REQUIRED = [
    "channel_id", "cluster", "story_id", "scene_number", "timecode",
    "title", "scene_type", "location_zone", "lighting_preset",
    "camera_shot_type", "camera_flow", "characters", "char_count",
    "outfit_lock", "prop_lock", "action", "sfx_music",
    "speaker", "dialogue", "word_count", "is_silent_beat",
    "editor_overlay", "energy_meter", "continuity_handoff",
]

CLUSTER_REQUIRED = {
    "cluster1": ["positions_lock"],
    "cluster2": ["family_tag", "visual_line_1", "visual_line_2"],
    "cluster3": ["act", "side", "key_mood", "staging", "background_crowd_verb"],
}

VALID_LIGHTING = {
    "cluster1": {f"RL-0{i}" for i in range(1, 7)},
    "cluster2": {f"L-0{i}" for i in range(1, 7)},
    "cluster3": {f"ML-K{i}" for i in range(1, 7)},
}

WORD_CAPS = {
    "cluster1": 12,
    "cluster2": 12,
    "cluster3": 13,
}

WORD_CAPS_6S = {
    "cluster1": 12,
    "cluster2": 11,
    "cluster3": 13,
    "custom": 12,
}

WORD_CAPS_10S = {
    "cluster1": 18,
    "cluster2": 16,
    "cluster3": 22,
    "custom": 18,
}

# Expanded Zero-Leak Visual Sanitizer (enforced strictly in explicit 10s/6s mode!)
ZERO_LEAK_PROSE_PATTERNS = [
    (r"\b(?:24|28|35|50|70|85|100|135|200|450)\s*mm\b", "Lens mm leak in visual prose (use plain-English shot size!)"),
    (r"\b\d+(?:\.\d+)?\s*m\b(?!\s*(?:in|ins|inute|inutes|sec))", "Distance meter leak (e.g. 1.2m) in visual prose"),
    (r"\bage\s+\d{1,2}\b", "Numeric age leak (e.g. Age 19) in visual prose"),
    (r"\bmicro[- ]zone\b", "Internal Micro-Zone code leak in visual prose"),
    (r"\bzone\s+[a-f]\d?\b", "Internal Zone code leak (e.g. Zone A3) in visual prose"),
    (r"\bBG-\d+[A-Z]?\b", "Internal background code leak (e.g. BG-09A)"),
    (r"\b(?:RL|ML-K|L)-0?[1-6]\b", "Internal lighting code leak inside visual prose (header only!)"),
    (r"\b[TR]-0\d\b", "Internal room/prop code leak (e.g. R-03 / T-01) in visual prose"),
    (r"#[0-9A-Fa-f]{6}\b", "Hex color code leak (e.g. #FFEB3B) in visual prose"),
    (r"\byellow\s+flashcard\b|\bflashcard\s*#\d+\b|\bclean\s+recap\b", "Internal card/flashcard label leak in visual prose"),
    (r"\bscene\s+\d{1,4}\b", "Scene ID reference leak inside visual prose"),
]

# Spoken SFX words banned inside dialogue / line_1_text / line_2_text
SPOKEN_SFX_PATTERNS = [
    (r"\bsplat\b", "Spoken SFX leak 'Splat' in dialogue (move to SFX/Action!)"),
    (r"\bkaboom\b", "Spoken SFX leak 'Kaboom' in dialogue (move to SFX/Action!)"),
    (r"\bhmm+\b", "Non-speech filler 'Hmm' in dialogue (move to SFX/Action!)"),
    (r"\bugh+\b", "Non-speech filler 'Ugh' in dialogue (move to SFX/Action!)"),
]

# Static verbs warned in 10s Dual-Beat mode (allow 'stands up', 'stands back', etc.)
STATIC_VERB_REGEX = re.compile(
    r"\b(?:stands(?!\s+(?:up|back|tall|firm))|waits(?!\s+for\s+no)|sits\s+quietly|looks\s+at|talks\s+to)\b",
    re.IGNORECASE,
)

DUAL_BEAT_HINT_KEYS = ("action_half_1", "action_half_2", "sfx_mid_bridge", "line_1_text", "line_2_text", "camera_half_1", "camera_half_2")

# Lazy shortcuts / placeholders (case-insensitive substring or regex)
PLACEHOLDER_PATTERNS = [
    (r"\bsame outfit\b", "Banned shortcut: 'same outfit'"),
    (r"\bsame clothes\b", "Banned shortcut: 'same clothes'"),
    (r"\bsame as above\b", "Banned shortcut: 'same as above'"),
    (r"\bsame as before\b", "Banned shortcut: 'same as before'"),
    (r"\bsame as scene\b", "Banned shortcut: 'same as scene'"),
    (r"\bsee previous\b", "Banned shortcut: 'see previous'"),
    (r"\bas above\b", "Banned shortcut: 'as above'"),
    (r"\bcontinue similarly\b", "Banned shortcut: 'continue similarly'"),
    (r"\bsimilarly for\b", "Banned shortcut: 'similarly for'"),
    (r"\brest of scenes\b", "Banned shortcut: 'rest of scenes'"),
    (r"\bremaining scenes\b", "Banned shortcut: 'remaining scenes'"),
    (r"\bTBD\b", "Banned placeholder: TBD"),
    (r"\bTODO\b", "Banned placeholder: TODO"),
    (r"\bFIXME\b", "Banned placeholder: FIXME"),
    (r"\bplaceholder\b", "Banned placeholder text"),
    (r"\blorem ipsum\b", "Banned placeholder: lorem ipsum"),
    (r"\bSC_\d+\s*[-–]\s*\d+", "Banned grouped scene card (e.g. SC_024-028)"),
    (r"\bScenes?\s+\d+\s*[-–]\s*\d+", "Banned grouped scene range inside card"),
]

# Technical / meta / bleed leaks
LEAK_PATTERNS = [
    (r"\b\d{4}K\b", "Kelvin leak (e.g. 4500K)"),
    (r"\bkelvin\b", "Kelvin leak"),
    (r"\b(?:[1-7]'\s*\d{0,2}\"?|\d{3}\")", "Numeric height/inch leak (e.g. 5'11\", 3'9\", 2'7\", 471\")"),
    (r"\b\d{2,3}\s*cm\b", "Numeric cm measurement leak"),
    (r"\bunreal engine\b", "Render engine leak: Unreal Engine"),
    (r"\boctane\b", "Render engine leak: Octane"),
    (r"\bredshift\b", "Render engine leak: Redshift"),
    (r"\bv-ray\b", "Render engine leak: V-Ray"),
    (r"\bphotorealistic\b", "Render buzzword leak: photorealistic"),
    (r"\bhyperrealistic\b", "Render buzzword leak: hyperrealistic"),
    (r"\bray tracing\b", "Render buzzword leak: ray tracing"),
    (r"\bf/\d\.\d\b", "Camera aperture leak (f/1.8)"),
    (r"\b[48]k\b", "Resolution buzzword leak (4k/8k)"),
    (r"\bHAHAHA\b", "Script bleed leak: HAHAHA"),
    (r"\bHEHEHE\b", "Script bleed leak: HEHEHE"),
    (r"\bCLOHÉ\b", "Known typo leak: CLOHÉ"),
    (r"\bHER ARE\b", "Known typo leak: HER ARE"),
    (r"\bClara-B\b", "Known cast bleed leak: Clara-B"),
    (r"\bdear parents\b", "Banned 'Dear Parents' PSA"),
]

VISUAL_META_LEAKS = [
    (r"\bOutfit Lock\s*:", "Meta label leak 'Outfit Lock:' inside prose"),
    (r"\bPrompt\s*:", "Meta label leak 'Prompt:' inside prose"),
    (r"\bDNA\s*:", "Meta label leak 'DNA:' inside prose"),
    (r"\bSC_\d{2,4}\b", "Scene ID code leak inside visual/dialogue prose"),
]

AI_TEXT_PATTERNS = [
    (r"\btext reading\s+[\"']", "AI-rendered text directive (keep AI clip text-free!)"),
    (r"\bsign says\s+[\"']", "AI-rendered sign text directive (move to editor_overlay!)"),
    (r"\bwhiteboard reads\s+[\"']", "AI-rendered whiteboard text (move to editor_overlay!)"),
    (r"\bflashcard says\s+[\"']", "AI-rendered flashcard text (move to editor_overlay!)"),
]

DARK_STORY_WARNINGS = [
    (r"\bhospital bed\b", "Bright Story 70/30 warning: hospital bed"),
    (r"\bpolice arrest\b", "Bright Story 70/30 warning: police arrest"),
    (r"\bhandcuffs\b", "Bright Story 70/30 warning: handcuffs"),
    (r"\btoxic basement\b", "Bright Story 70/30 warning: toxic basement"),
    (r"\bpitch[- ]black\b", "Bright Story 70/30 warning: pitch-black shadow"),
]

ECU_TOKENS = {"ECU", "FACE_ZOOM", "INSERT", "CLOSE_UP", "CLOSEUP"}
DANGER_REGEX = re.compile(r"\b(danger beat|karma beat|karma peak|spill impact|crash peak)\b", re.IGNORECASE)
MID_OUTRO_REGEX = re.compile(r"\b(thanks for watching|thank you for watching|see you next time|subscribe now)\b", re.IGNORECASE)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def check_master_integrity() -> dict:
    if not MANIFEST_PATH.exists():
        return {"status": "MISSING_MANIFEST", "ok": False, "details": ["integrity_manifest.json not found"]}
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    details = []
    ok = True
    for fname, meta in manifest.items():
        fpath = CHANNELS_DIR / "_master_systems" / fname
        if not fpath.exists():
            ok = False
            details.append(f"MISSING master file: {fname}")
            continue
        actual = sha256_file(fpath)
        if actual != meta["sha256"]:
            ok = False
            details.append(f"TAMPERED master file: {fname} (expected {meta['sha256'][:12]}, got {actual[:12]})")
    return {"status": "VERIFIED" if ok else "TAMPERED", "ok": ok, "details": details}


def load_channel_config(channel_id: str) -> dict:
    cfg_path = CHANNELS_DIR / channel_id / "channel.json"
    if cfg_path.exists():
        return json.loads(cfg_path.read_text(encoding="utf-8"))
    return {"id": channel_id, "cluster": "custom", "word_cap": 12, "max_chars_per_frame": 3}


def count_words(text: str) -> int:
    if not text or not text.strip():
        return 0
    # Remove vocal tags like [gasping] or [0.8s Pause] if accidentally placed inside dialogue
    cleaned = re.sub(r"\[[^\]]*\]", " ", text)
    # Extract alphanumeric word tokens (preserve contractions like don't / it's as 1 word)
    tokens = re.findall(r"[A-Za-z0-9]+(?:['’][A-Za-z0-9]+)?", cleaned)
    return len(tokens)


def normalize_words_set(text: str) -> set:
    if not text:
        return set()
    stop = {"the", "a", "an", "and", "or", "to", "of", "in", "on", "with", "at", "by", "is", "are", "for", "from"}
    words = re.findall(r"[a-z]{3,}", text.lower())
    return {w for w in words if w not in stop}


def jaccard(a: set, b: set) -> float:
    if not a or not b:
        return 0.0
    inter = len(a & b)
    union = len(a | b)
    return inter / union if union else 0.0


def load_jsonl(path: Path):
    records = []
    parse_errors = []
    with open(path, "r", encoding="utf-8") as f:
        for idx, line in enumerate(f, 1):
            raw = line.strip()
            if not raw:
                continue
            try:
                records.append(json.loads(raw))
            except Exception as e:
                parse_errors.append({"line": idx, "message": f"Invalid JSON line: {e}"})
    return records, parse_errors


def _resolve_duration_mode(scenes: list, channel_cfg: dict, override_mode: str = "auto") -> str:
    ov = str(override_mode or "auto").strip().lower()
    if ov in ("10s", "6s"):
        return ov
    for s in scenes:
        dm = str(s.get("duration_mode") or "").strip().lower()
        if dm in ("10s", "10s_dual_beat", "dual_beat"):
            return "10s"
        if dm in ("6s", "6s_single_beat", "single_beat"):
            return "6s"
    if any(any(s.get(k) for k in DUAL_BEAT_HINT_KEYS) for s in scenes):
        return "10s"
    return "legacy"


def _resolve_word_cap(channel_cfg: dict, cluster: str, mode: str) -> int:
    if mode == "10s":
        m10 = channel_cfg.get("mode_10s") or {}
        return int(channel_cfg.get("word_cap_10s") or m10.get("word_cap") or WORD_CAPS_10S.get(cluster, 18))
    if mode == "6s":
        m6 = channel_cfg.get("mode_6s") or {}
        return int(m6.get("word_cap") or WORD_CAPS_6S.get(cluster, 12))
    return int(channel_cfg.get("word_cap") or WORD_CAPS.get(cluster, 12))


def validate_scene_list(
    scenes: list,
    channel_cfg: dict,
    expected_start: int = None,
    expected_end: int = None,
    is_full_story: bool = False,
    duration_mode: str = "auto",
) -> dict:
    errors = []
    warnings = []

    cluster = channel_cfg.get("cluster", "custom")
    eff_mode = _resolve_duration_mode(scenes, channel_cfg, duration_mode)
    word_cap = _resolve_word_cap(channel_cfg, cluster, eff_mode)
    max_chars = int(channel_cfg.get("max_chars_per_frame") or 3)
    valid_lights = VALID_LIGHTING.get(cluster)
    req_fields = list(COMMON_REQUIRED) + list(CLUSTER_REQUIRED.get(cluster, []))
    dual_beat_complete = 0
    danger_limit = 2 if eff_mode == "10s" else 3  # Error when streak >= danger_limit

    def add_err(sc_num, code, msg):
        errors.append({"scene": sc_num, "code": code, "message": msg})

    def add_warn(sc_num, code, msg):
        warnings.append({"scene": sc_num, "code": code, "message": msg})

    # 1. Exact count & sequential numbering
    nums = []
    for i, s in enumerate(scenes, 1):
        n = s.get("scene_number")
        if not isinstance(n, int):
            add_err(n or f"row#{i}", "BAD_SCENE_NUM", f"scene_number must be integer, got {n!r}")
        else:
            nums.append(n)

    if expected_start is not None and expected_end is not None:
        expected_seq = list(range(expected_start, expected_end + 1))
        expected_count = len(expected_seq)
        if len(scenes) != expected_count:
            add_err("BATCH", "COUNT_MISMATCH", f"Expected {expected_count} scenes ({expected_start}..{expected_end}), got {len(scenes)}")
        actual_counts = Counter(nums)
        dups = sorted([k for k, v in actual_counts.items() if v > 1])
        if dups:
            add_err("BATCH", "DUPLICATE_NUM", f"Duplicate scene numbers: {dups}")
        missing = sorted(set(expected_seq) - set(nums))
        if missing:
            add_err("BATCH", "MISSING_NUM", f"Missing scene numbers: {missing[:20]}")
        extra = sorted(set(nums) - set(expected_seq))
        if extra:
            add_err("BATCH", "EXTRA_NUM", f"Unexpected scene numbers outside {expected_start}..{expected_end}: {extra[:20]}")
    else:
        actual_counts = Counter(nums)
        dups = sorted([k for k, v in actual_counts.items() if v > 1])
        if dups:
            add_err("BATCH", "DUPLICATE_NUM", f"Duplicate scene numbers: {dups}")

    # Metrics counters
    ecu_count = 0
    silent_count = 0
    max_chars_seen = 0
    word_pass_count = 0
    bad_side_count = 0
    shot_types = []
    energy_meters = []
    silent_flags = []
    danger_flags = []
    action_sets = []

    total_scenes = len(scenes)

    for idx, s in enumerate(scenes):
        sc_num = s.get("scene_number", idx + 1)

        # 1b. Strict Channel <-> Cluster Isolation Guard (prevents e.g. non-baby system used on Tony Baby!)
        sc_cluster = str(s.get("cluster", "")).strip()
        if cluster != "custom" and sc_cluster and sc_cluster != cluster:
            add_err(sc_num, "CLUSTER_MISMATCH", f"Channel '{channel_cfg.get('id')}' requires '{cluster}', got '{sc_cluster}' (DO NOT mix master systems!)")
        expected_ftag = str(channel_cfg.get("family_tag", "")).upper().strip()
        if cluster == "cluster2" and expected_ftag:
            actual_ftag = str(s.get("family_tag", "")).upper().strip()
            if actual_ftag and actual_ftag != expected_ftag:
                add_err(sc_num, "FAMILY_MISMATCH", f"Channel '{channel_cfg.get('id')}' requires family_tag='{expected_ftag}', got '{actual_ftag}' (1 family per story!)")

        # 2. Required fields populated
        for field in req_fields:
            if field not in s:
                add_err(sc_num, "MISSING_FIELD", f"Required field missing: '{field}'")
                continue
            val = s[field]
            if val is None:
                add_err(sc_num, "EMPTY_FIELD", f"Required field is null: '{field}'")
            elif field == "dialogue":
                if not s.get("is_silent_beat") and not str(val).strip():
                    add_err(sc_num, "EMPTY_DIALOGUE", "dialogue is empty while is_silent_beat is false")
            elif isinstance(val, str) and not val.strip():
                add_err(sc_num, "EMPTY_FIELD", f"Required string field is empty: '{field}'")
            elif isinstance(val, list) and len(val) == 0:
                add_err(sc_num, "EMPTY_LIST", f"Required list field is empty: '{field}'")

        # 3. Character count cap
        chars = s.get("characters") or []
        if isinstance(chars, list):
            c_len = len(chars)
            max_chars_seen = max(max_chars_seen, c_len)
            if c_len > max_chars:
                add_err(sc_num, "CHAR_CAP", f"Too many characters in frame ({c_len} > hard max {max_chars}): {chars}")
            if s.get("char_count") != c_len:
                add_err(sc_num, "CHAR_COUNT_MISMATCH", f"char_count={s.get('char_count')} != len(characters)={c_len}")
        else:
            add_err(sc_num, "CHAR_TYPE", "characters must be a list of strings")

        # 4. Lighting preset validity (strict boundary — prevents 'RL-01' matching 'L-01'!)
        lit = str(s.get("lighting_preset", "")).strip()
        if valid_lights and lit:
            matched_code = any(
                re.search(rf"(?<![A-Za-z0-9]){re.escape(code)}(?![A-Za-z0-9])", lit)
                for code in valid_lights
            )
            if not matched_code:
                add_err(sc_num, "BAD_LIGHTING", f"Invalid lighting_preset '{lit}' for {cluster} (expected {sorted(valid_lights)})")

        # 5. Dialogue word count recount
        dlg = str(s.get("dialogue", "") or "")
        actual_wc = count_words(dlg)
        declared_wc = s.get("word_count")
        is_silent = bool(s.get("is_silent_beat", False))

        if is_silent:
            silent_count += 1
            if actual_wc != 0:
                add_err(sc_num, "SILENT_HAS_WORDS", f"is_silent_beat=true but dialogue has {actual_wc} words: '{dlg}'")
            word_pass_count += 1
        else:
            if actual_wc <= word_cap:
                word_pass_count += 1
            else:
                add_err(sc_num, "WORD_CAP", f"Dialogue has {actual_wc} words (hard max {word_cap}w): '{dlg}'")
            if isinstance(declared_wc, int) and declared_wc != actual_wc:
                add_warn(sc_num, "WORD_COUNT_DRIFT", f"Declared word_count={declared_wc} != recounted={actual_wc} for '{dlg}'")

        # 6. Anti-shortcut outfit word length check
        outfit = str(s.get("outfit_lock", "") or "")
        outfit_words = count_words(outfit)
        if cluster in ("cluster1", "cluster2", "cluster3") and outfit_words < 25:
            add_err(sc_num, "SHORT_OUTFIT", f"outfit_lock too short ({outfit_words}w < 25w minimum — paste full 35-42w clothes-only block!)")

        # 7. Placeholders & leaks scan
        prose_fields = {
            "outfit_lock": outfit,
            "prop_lock": str(s.get("prop_lock", "") or ""),
            "action": str(s.get("action", "") or ""),
            "dialogue": dlg,
            "camera_flow": str(s.get("camera_flow", "") or ""),
            "location_zone": str(s.get("location_zone", "") or ""),
            "continuity_handoff": str(s.get("continuity_handoff", "") or ""),
            "visual_line_1": str(s.get("visual_line_1", "") or ""),
            "visual_line_2": str(s.get("visual_line_2", "") or ""),
            "plain_setting_light": str(s.get("plain_setting_light", "") or ""),
            "camera_half_1": str(s.get("camera_half_1", "") or ""),
            "camera_half_2": str(s.get("camera_half_2", "") or ""),
            "action_half_1": str(s.get("action_half_1", "") or ""),
            "action_half_2": str(s.get("action_half_2", "") or ""),
            "line_1_text": str(s.get("line_1_text", "") or ""),
            "line_2_text": str(s.get("line_2_text", "") or ""),
        }

        for fname, fval in prose_fields.items():
            if not fval:
                continue
            for pat, desc in PLACEHOLDER_PATTERNS:
                if re.search(pat, fval, re.IGNORECASE):
                    add_err(sc_num, "PLACEHOLDER", f"{desc} in '{fname}'")
            # Standalone "..." placeholder inside non-dialogue fields
            if fname not in ("dialogue", "line_1_text", "line_2_text") and re.search(r"(?:^|\s)\.\.\.(?:\s|$)", fval):
                add_err(sc_num, "ELLIPSIS_PLACEHOLDER", f"Standalone '...' placeholder in '{fname}'")
            for pat, desc in LEAK_PATTERNS:
                if re.search(pat, fval, re.IGNORECASE):
                    add_err(sc_num, "LEAK", f"{desc} in '{fname}'")
            if fname in ("action", "action_half_1", "action_half_2", "dialogue", "line_1_text", "line_2_text", "visual_line_1", "visual_line_2"):
                for pat, desc in VISUAL_META_LEAKS:
                    if re.search(pat, fval, re.IGNORECASE):
                        add_err(sc_num, "META_LEAK", f"{desc} in '{fname}'")
            if fname in ("action", "action_half_1", "action_half_2", "prop_lock", "visual_line_2"):
                for pat, desc in AI_TEXT_PATTERNS:
                    if re.search(pat, fval, re.IGNORECASE):
                        add_err(sc_num, "AI_TEXT", f"{desc} in '{fname}'")
            # Expanded Zero-Leak Visual Sanitizer (strict in explicit 10s / 6s modes; keeps header fields clean!)
            if eff_mode in ("10s", "6s") and fname != "location_zone":
                for pat, desc in ZERO_LEAK_PROSE_PATTERNS:
                    if re.search(pat, fval, re.IGNORECASE):
                        add_err(sc_num, "ZERO_LEAK_10S", f"{desc} in '{fname}'")
            if eff_mode in ("10s", "6s") and fname in ("dialogue", "line_1_text", "line_2_text"):
                for pat, desc in SPOKEN_SFX_PATTERNS:
                    if re.search(pat, fval, re.IGNORECASE):
                        add_err(sc_num, "SPOKEN_SFX", f"{desc} in '{fname}'")
            if cluster in ("cluster1", "cluster2"):
                for pat, desc in DARK_STORY_WARNINGS:
                    if re.search(pat, fval, re.IGNORECASE):
                        add_warn(sc_num, "BRIGHT_STORY", f"{desc} in '{fname}'")

        # 7b. MODE 10S DUAL-BEAT Anti-Repeat & Anti-Freeze Checks
        if eff_mode == "10s":
            has_any_db = any(s.get(k) for k in DUAL_BEAT_HINT_KEYS)
            h1 = str(s.get("action_half_1", "") or "").strip()
            h2 = str(s.get("action_half_2", "") or "").strip()
            bridge = str(s.get("sfx_mid_bridge", "") or "").strip()
            l1 = str(s.get("line_1_text", "") or "").strip()
            l2 = str(s.get("line_2_text", "") or "").strip()

            if has_any_db:
                if not bridge:
                    add_err(sc_num, "MISSING_SFX_BRIDGE", "10s Dual-Beat requires non-empty 'sfx_mid_bridge' (4.5-6.0s loud SFX — zero dead silence!)")
                if not h1 or not h2:
                    add_err(sc_num, "MISSING_DUAL_ACTION", "10s Dual-Beat requires both 'action_half_1' (0-5s) and 'action_half_2' (5-10s)!")
                if not is_silent:
                    if not l1 or not l2:
                        add_warn(sc_num, "SINGLE_LINE_10S", "10s Dual-Beat recommends 2 complete independent thoughts ('line_1_text' + 'line_2_text') to prevent repeat!")
                    elif l1.endswith(("...", ",", "—", "-")):
                        add_warn(sc_num, "SPLIT_SENTENCE_10S", f"line_1_text looks split/incomplete: '{l1}' — write 2 complete short thoughts!")
                if h1 and h2 and bridge:
                    dual_beat_complete += 1
            else:
                add_warn(sc_num, "SINGLE_BEAT_IN_10S", "10s scene missing Dual-Beat fields (action_half_1/2, sfx_mid_bridge, line_1/2_text) — upgrade to Template B!")

            # Static verb anti-freeze check
            for af in ("action", "action_half_1", "action_half_2"):
                aval = prose_fields.get(af, "")
                if aval:
                    m_st = STATIC_VERB_REGEX.search(aval)
                    if m_st:
                        add_warn(sc_num, "STATIC_VERB_10S", f"Possible static verb '{m_st.group(0)}' in '{af}' — use active locomotion/prop movement!")

            # 10s spoken dialogue word-count consistency with line_1 + line_2
            if not is_silent and l1 and l2:
                combined_wc = count_words(f"{l1} {l2}")
                if combined_wc > word_cap:
                    add_err(sc_num, "WORD_CAP_10S_LINES", f"line_1 + line_2 total {combined_wc}w exceeds 10s hard max {word_cap}w!")

        # Fake mid-video outro check (forbidden before last 3 scenes of a full story)
        if dlg and MID_OUTRO_REGEX.search(dlg):
            if is_full_story and total_scenes >= 10 and idx < total_scenes - 3:
                add_err(sc_num, "MID_OUTRO", f"Fake mid-video outro inside dialogue: '{dlg}'")

        # Track rhythm metrics
        shot_tag = str(s.get("camera_shot_type", "")).upper().strip()
        shot_types.append((sc_num, shot_tag))
        if shot_tag in ECU_TOKENS or "ECU" in shot_tag or "FACE_ZOOM" in shot_tag:
            ecu_count += 1
        energy_meters.append((sc_num, str(s.get("energy_meter", "")).upper().strip()))
        silent_flags.append((sc_num, is_silent))
        danger_text = f"{s.get('scene_type', '')} {s.get('gag_or_beat_tag', '')}"
        danger_flags.append((sc_num, bool(DANGER_REGEX.search(danger_text))))
        if cluster == "cluster3" and str(s.get("side", "")).upper().strip() == "BAD":
            bad_side_count += 1
        action_sets.append((sc_num, normalize_words_set(prose_fields["action"])))

    # 8. Rhythm checks
    # 8a. 3 identical camera_shot_type in a row
    for i in range(2, len(shot_types)):
        a, b, c = shot_types[i - 2][1], shot_types[i - 1][1], shot_types[i][1]
        if a and a == b == c:
            add_warn(
                shot_types[i - 1][0],
                "FLAT_CAMERA_RHYTHM",
                f"3 consecutive '{a}' shots (Scenes {shot_types[i-2][0]}-{shot_types[i][0]}) — vary middle shot to ECU/FACE_ZOOM/OTS!",
            )

    # 8b. 3 consecutive AM1 energy scenes
    for i in range(2, len(energy_meters)):
        a, b, c = energy_meters[i - 2][1], energy_meters[i - 1][1], energy_meters[i][1]
        if a == "AM1" and b == "AM1" and c == "AM1":
            add_warn(
                energy_meters[i - 1][0],
                "FLAT_ENERGY_AM1",
                f"3 consecutive AM1 low-energy scenes (Scenes {energy_meters[i-2][0]}-{energy_meters[i][0]}) — add energy reset!",
            )

    # 8c. 2 consecutive silent beats
    for i in range(1, len(silent_flags)):
        if silent_flags[i - 1][1] and silent_flags[i][1]:
            add_warn(
                silent_flags[i][0],
                "BACK_TO_BACK_SILENT",
                f"2 consecutive Silent Beats (Scenes {silent_flags[i-1][0]} and {silent_flags[i][0]}) — space them apart!",
            )

    # 8d. Danger/Karma Cap (6s: max 2 consecutive [error at 3+] | 10s: 1 single scene [error at 2+])
    streak = 0
    for sc_num, is_d in danger_flags:
        streak = streak + 1 if is_d else 0
        if streak >= danger_limit:
            rule_lbl = "10s Single-Scene Danger/Karma Law" if eff_mode == "10s" else "Max-2-Scene Danger/Karma Law"
            add_err(sc_num, "DANGER_DRAG", f"{rule_lbl} violated ({streak} consecutive beats ending Scene {sc_num})!")

    # 9. Near-duplicate action detection
    for i in range(len(action_sets)):
        n1, w1 = action_sets[i]
        if len(w1) < 8:
            continue
        for j in range(i + 1, len(action_sets)):
            n2, w2 = action_sets[j]
            if len(w2) < 8:
                continue
            sim = jaccard(w1, w2)
            if sim >= 0.85:
                add_warn(n2, "NEAR_DUPLICATE", f"Scene {n2} action is {round(sim*100)}% similar to Scene {n1} — check for copy-paste!")

    ecu_pct = f"{round((ecu_count / total_scenes) * 100, 1)}%" if total_scenes else "0%"
    word_pct = f"{round((word_pass_count / total_scenes) * 100, 1)}%" if total_scenes else "0%"
    bad_ratio = round((bad_side_count / total_scenes) * 100, 1) if (cluster == "cluster3" and total_scenes) else None

    if cluster == "cluster3" and is_full_story and total_scenes >= 20:
        if not (40.0 <= bad_ratio <= 52.0):
            add_warn("STORY", "BAD_RATIO_DRIFT", f"Cluster 3 Bad-Lead ratio is {bad_ratio}% (ideal target 45-46%)")

    status = "PASS" if len(errors) == 0 else "FAIL"
    return {
        "status": status,
        "actual_scenes": total_scenes,
        "expected_scenes": (expected_end - expected_start + 1) if (expected_start is not None and expected_end is not None) else total_scenes,
        "errors": len(errors),
        "warnings": len(warnings),
        "error_details": errors,
        "warning_details": warnings,
        "metrics": {
            "duration_mode": eff_mode,
            "dual_beat_complete": dual_beat_complete,
            "ecu_count": ecu_count,
            "ecu_percent": ecu_pct,
            "silent_beats": silent_count,
            "max_chars_per_frame": max_chars_seen,
            "word_cap_limit": word_cap,
            "word_cap_pass_percent": word_pct,
            "bad_ratio_percent": bad_ratio,
        },
        "duration_mode": eff_mode,
        "bad_ratio_percent": bad_ratio,
    }


def print_result_summary(label: str, res: dict):
    icon = "PASS" if res["status"] == "PASS" else "FAIL"
    m = res["metrics"]
    print(f"[{icon}] {label} | Scenes: {res['actual_scenes']}/{res['expected_scenes']} | Errors: {res['errors']} | Warnings: {res['warnings']} | ECU: {m['ecu_percent']} | Silent: {m['silent_beats']} | MaxChars: {m['max_chars_per_frame']} | WordPass: {m['word_cap_pass_percent']}")
    for e in res["error_details"][:25]:
        print(f"  ERROR [Sc {e['scene']}] ({e['code']}): {e['message']}")
    if len(res["error_details"]) > 25:
        print(f"  ... (+{len(res['error_details']) - 25} more errors)")
    for w in res["warning_details"][:15]:
        print(f"  WARN  [Sc {w['scene']}] ({w['code']}): {w['message']}")
    if len(res["warning_details"]) > 15:
        print(f"  ... (+{len(res['warning_details']) - 15} more warnings)")


def validate_job(job_dir: Path, write_report: bool = False, duration_mode: str = "auto") -> int:
    integrity = check_master_integrity()
    scenes_path = job_dir / "final" / "scenes.jsonl"
    if not scenes_path.exists():
        print(f"[FAIL] Missing merged file: {scenes_path}. Run merge.py first!")
        return 1

    records, parse_errors = load_jsonl(scenes_path)
    progress = {}
    prog_path = job_dir / "progress.json"
    if prog_path.exists():
        progress = json.loads(prog_path.read_text(encoding="utf-8"))
    target_map = {s["story_id"]: s for s in progress.get("stories", []) if s.get("story_id")}

    # Group by story_id preserving order
    grouped = {}
    for r in records:
        sid = r.get("story_id", "s01")
        grouped.setdefault(sid, []).append(r)

    story_reports = []
    total_errors = len(parse_errors) + (0 if integrity["ok"] else 1)
    total_warnings = 0
    total_ecu = 0
    total_silent = 0
    global_max_chars = 0
    total_scenes = len(records)
    total_word_pass = 0

    for sid, sc_list in grouped.items():
        ch_id = sc_list[0].get("channel_id", "custom")
        ch_cfg = load_channel_config(ch_id)
        st_meta = target_map.get(sid, {})
        exp_n = st_meta.get("target_scenes")
        res = validate_scene_list(
            sc_list,
            ch_cfg,
            expected_start=1 if exp_n else None,
            expected_end=int(exp_n) if exp_n else None,
            is_full_story=True,
            duration_mode=duration_mode,
        )
        m = res["metrics"]
        total_errors += res["errors"]
        total_warnings += res["warnings"]
        total_ecu += m["ecu_count"]
        total_silent += m["silent_beats"]
        global_max_chars = max(global_max_chars, m["max_chars_per_frame"])
        if res["actual_scenes"]:
            # Derive exact passed count from word_cap_pass_percent
            total_word_pass += round((float(m["word_cap_pass_percent"].rstrip("%")) / 100.0) * res["actual_scenes"])

        story_reports.append({
            "story_id": sid,
            "story_title": sc_list[0].get("story_title", st_meta.get("title", sid)),
            "channel_id": ch_id,
            **res,
        })
        print_result_summary(f"{sid} ({ch_id})", res)

    # Build clean Day-wise summary (directly matches final/Day_XX/ folders!)
    days_manifest_path = job_dir / "final" / "days_manifest.json"
    manifest_by_day = {}
    if days_manifest_path.exists():
        try:
            dm = json.loads(days_manifest_path.read_text(encoding="utf-8"))
            manifest_by_day = {int(d["day_number"]): d for d in dm.get("days", [])}
        except Exception:
            pass
    day_buckets = {}
    for st_rep in story_reports:
        sc_first = grouped.get(st_rep["story_id"], [{}])[0]
        dnum = int(sc_first.get("day_number", 1))
        day_buckets.setdefault(dnum, []).append(st_rep)
    day_reports = []
    for dnum in sorted(day_buckets.keys()):
        st_items = day_buckets[dnum]
        dm_entry = manifest_by_day.get(dnum, {})
        d_errs = sum(x["errors"] for x in st_items)
        d_warns = sum(x["warnings"] for x in st_items)
        d_actual = sum(x["actual_scenes"] for x in st_items)
        d_exp = sum(x["expected_scenes"] for x in st_items)
        day_reports.append({
            "day_number": dnum,
            "label": dm_entry.get("label") or f"Day_{dnum:02d}",
            "status": "PASS" if d_errs == 0 else "FAIL",
            "actual_scenes": d_actual,
            "expected_scenes": d_exp,
            "errors": d_errs,
            "warnings": d_warns,
            "episodes_count": len(st_items),
            "episodes": [{"story_id": x["story_id"], "title": x["story_title"], "scenes": x["actual_scenes"], "status": x["status"]} for x in st_items],
            "folder": dm_entry.get("folder", ""),
            "txt_file": dm_entry.get("txt_file", ""),
            "md_file": dm_entry.get("md_file", ""),
            "overlay_file": dm_entry.get("overlay_file", ""),
            "vo_file": dm_entry.get("vo_file", ""),
            "txt_size": dm_entry.get("txt_size", 0),
        })

    overall_status = "PASS" if total_errors == 0 and total_scenes > 0 else "FAIL"
    report = {
        "job_id": job_dir.name,
        "validated_at": datetime.now().isoformat(),
        "status": overall_status,
        "master_integrity_status": integrity["status"],
        "master_integrity_details": integrity["details"],
        "total_days": len(day_reports),
        "total_scenes": total_scenes,
        "error_count": total_errors,
        "warning_count": total_warnings,
        "parse_errors": parse_errors,
        "ecu_percent": f"{round((total_ecu / total_scenes) * 100, 1)}%" if total_scenes else "0%",
        "silent_beats": total_silent,
        "max_chars_per_frame": global_max_chars,
        "metrics": {
            "ecu_count": total_ecu,
            "ecu_percent": f"{round((total_ecu / total_scenes) * 100, 1)}%" if total_scenes else "0%",
            "silent_beats": total_silent,
            "max_chars_per_frame": global_max_chars,
            "word_cap_pass_percent": f"{round((total_word_pass / total_scenes) * 100, 1)}%" if total_scenes else "0%",
        },
        "days": day_reports,
        "stories": story_reports,
    }

    if write_report:
        rep_path = job_dir / "report.json"
        rep_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\n[REPORT_SAVED] {rep_path}")

    print(f"\n=== OVERALL JOB STATUS: {overall_status} | Master Rule #0: {integrity['status']} | Total Scenes: {total_scenes} | Errors: {total_errors} | Warnings: {total_warnings} ===")
    return 0 if overall_status == "PASS" else 1


def main():
    parser = argparse.ArgumentParser(description="0-Token Deterministic Scene Breakdown Validator")
    parser.add_argument("--batch", help="Path to a single batch JSONL file")
    parser.add_argument("--channel", default="custom", help="Channel ID (for --batch mode)")
    parser.add_argument("--expected-start", type=int, default=None, help="Expected start scene number")
    parser.add_argument("--expected-end", type=int, default=None, help="Expected end scene number")
    parser.add_argument("--job", help="Path to job folder (validates final/scenes.jsonl)")
    parser.add_argument("--write-report", action="store_true", help="Write report.json in job folder")
    parser.add_argument("--check-integrity", action="store_true", help="Verify Supreme Rule #0 master file SHA-256 hashes")
    parser.add_argument("--duration-mode", default="auto", choices=["auto", "6s", "10s"], help="Force 6s Single-Beat or 10s Dual-Beat rules (default: auto-detect)")
    args = parser.parse_args()

    if args.check_integrity:
        ig = check_master_integrity()
        print(f"[MASTER_INTEGRITY] {ig['status']}")
        for d in ig["details"]:
            print("  -", d)
        sys.exit(0 if ig["ok"] else 1)

    if args.batch:
        bp = Path(args.batch)
        if not bp.exists():
            print(f"[FAIL] Batch file not found: {bp}")
            sys.exit(1)
        ig = check_master_integrity()
        records, parse_errors = load_jsonl(bp)
        ch_cfg = load_channel_config(args.channel)
        res = validate_scene_list(records, ch_cfg, args.expected_start, args.expected_end, is_full_story=False, duration_mode=args.duration_mode)
        if parse_errors:
            res["errors"] += len(parse_errors)
            # Prepend JSON_PARSE errors so they are ALWAYS visible first (never buried past [:25]!)
            parse_items = [{"scene": p["line"], "code": "JSON_PARSE", "message": p["message"]} for p in parse_errors]
            res["error_details"] = parse_items + res["error_details"]
            res["status"] = "FAIL"
        if not ig["ok"]:
            res["errors"] += 1
            res["error_details"].append({"scene": "MASTER", "code": "RULE0_TAMPER", "message": "; ".join(ig["details"])})
            res["status"] = "FAIL"
        print_result_summary(bp.name, res)
        sys.exit(0 if res["status"] == "PASS" else 1)

    if args.job:
        jp = Path(args.job)
        if not jp.is_absolute():
            jp = (BASE_DIR / jp).resolve()
        sys.exit(validate_job(jp, write_report=args.write_report, duration_mode=args.duration_mode))

    parser.print_help()
    sys.exit(1)


if __name__ == "__main__":
    main()
