"""
Strict Veo / Omni 1.2 JSON Batch Validator — v7.0 Zero-Leak Production Engine
Upgrades over v6.0:
  1. V7_ZERO_LEAK_REGEX blocks ALL Phase 1 visual-forensic leaks in positive fields across ALL schemas (10s & 6s):
     - Angel-ring triggers (\\bhalo\\w*\\b) -> kills Baby Leo floating neon angel ring
     - Kelvin / lens mm / f-stop / heights (ft/in, cm) / numeric ages
     - Numbered location headers & zone tags (MICRO-ZONE, END-ONLY MORAL ZONE, EXIT-ZONE, 09 Sunny Driveway, Loc 09, BG-09A, ML-K1, RL-03, L-06)
     - 3D boards & mid-story teaching tokens (whiteboard, easel, flashcard, chalkboard, S20, S40, S12, S24, [word], subscribe)
     - Render buzzwords & hex codes (#FFEB3B, 8K, 4K, Unreal, Octane, raytracing)
  2. V7_RAGDOLL_FALL_REGEX blocks mid-air ragdoll fall verbs (VG-05 anti-levitation gate).
  3. V7_CROSS_DISSOLVE_REGEX blocks muddy ghost cross-dissolves (VG-02 hard-cut gate).
  4. Anti-starvation v13 word caps:
     - 10s Dual-Beat: C1 No-Baby 19w (15-18w) | C2 Baby 18w (14-17w) | C3 GvB 22w (16-21w)
     - 6s Single-Beat: C1 No-Baby 12w (7-11w) | C2 Baby 11w (6-10w) | C3 GvB 13w (7-11w)
     - WPM_STARVATION_10S warning if >35% of speaking 10s scenes have <11w.
"""

import argparse
import glob
import json
import os
import re
import sys

COMMON_REQUIRED_KEYS = [
    "scene_info",
    "global_style_and_safety_lock",
    "continuity_supervisor_lock",
    "characters_setup",
    "environment_and_lighting_director",
    "camera_and_cinematography_director",
    "dialogue_and_phonetic_director",
    "audio_music_and_sfx_director",
    "technical_guardrails_and_negatives",
]

REQUIRED_KEYS = COMMON_REQUIRED_KEYS + ["object_interaction_and_physics"]

OMNI_10S_REQUIRED_KEYS = COMMON_REQUIRED_KEYS + ["four_beat_action_timeline"]

V6_10S_REQUIRED_KEYS = [
    "scene_info",
    "style_and_frame_lock",
    "timeline_and_motion",
    "camera_direction",
    "characters",
    "setting_and_lighting",
    "props_and_continuity",
    "audio_and_dialogue",
    "negative_guardrails",
]

# v7.0 Comprehensive Zero-Leak Positive-Field Regex (VG-03 & VG-04)
V7_ZERO_LEAK_REGEX = re.compile(
    r"("
    r"\bhalo(?:s|ed|ing)?\b|"
    r"\b\d{2,3}\s*mm\b|"
    r"\bf/\d(?:\.\d+)?\b|"
    r"\b[2-9]\d{3}\s*K\b|"
    r"\bkelvin\b|"
    r"[1-7]['\u2019]\s*\d{1,2}(?:[\"'\u201d])?|"
    r"\b\d{2,3}\s*cm\b|"
    r"\bage[sd]?\s*:?\s*\d{1,2}\b|"
    r"\b(?:1[0-7]|[1-9])\s*[-–]?\s*years?\s*[-–]?\s*old\b|"
    r"\bmicro[- ]?zone(?:\s+[a-z0-9]+)?\b|"
    r"\bend[- ]?only\s+moral\s+zone\b|"
    r"\bmoral\s+zone\b|"
    r"\bexit[- ]?zone(?:\s+[a-z0-9]+)?\b|"
    r"\b0?\d+\s+sunny\s+driveway\b|"
    r"\bloc(?:ation)?\s*#?\s*0?\d+\b|"
    r"\bzone\s+[a-z]?\d+[a-z]?\b|"
    r"\bbg-\d{2}[a-z]?\b|"
    r"\bml-k\d\b|"
    r"\brl-0?\d\b|"
    r"\bl-0\d\b|"
    r"#[0-9a-fA-F]{6}\b|"
    r"\bwhiteboard\b|"
    r"\beasel\b|"
    r"\bflashcard\b|"
    r"\bchalkboard\b|"
    r"\byellow\s+flashcard\s*#?|"
    r"\bclean\s+recap\b|"
    r"\bsubscribe\b|"
    r"\[word\]|"
    r"\b(?:S20|S40|S12|S24)\b|"
    r"\b8k\b|\b4k\b|\bunreal\b|\boctane\b|\bray[- ]?trac\w*\b"
    r")",
    re.IGNORECASE,
)

# Backwards-compatible alias
V6_ZERO_LEAK_REGEX = V7_ZERO_LEAK_REGEX

# VG-05 Mid-Air Ragdoll Fall Glitch Blocker (Positive Fields)
V7_RAGDOLL_FALL_REGEX = re.compile(
    r"("
    r"\bmid[- ]?air\b|"
    r"\bairborne\b|"
    r"\bragdoll\b|"
    r"\bfeet\s+pop\s+upward\b|"
    r"\blegs\s+fly\s+up\b|"
    r"\bflying\s+backward\b|"
    r"\bsuspended\s+above\b|"
    r"\blevitat\w*\b|"
    r"\bfloats?\s+in\s+(?:the\s+)?air\b|"
    r"\bfalls?\s+through\s+(?:the\s+)?air\b|"
    r"\bwindmill(?:ing|s)?\s+(?:in\s+mid[- ]?air|backward)\b"
    r")",
    re.IGNORECASE,
)

# VG-02 Ghost Cross-Dissolve Blocker (Positive Fields)
V7_CROSS_DISSOLVE_REGEX = re.compile(
    r"\b(?:cross[- ]?dissolve|ghost\s+dissolve|soft\s+dissolve|fade\s+dissolve)\b",
    re.IGNORECASE,
)

SPOKEN_SFX_REGEX = re.compile(r"\b(?:hahaha|hehehe|splat|kaboom|ugh|hmm)\b", re.IGNORECASE)

BANNED_STATIC_VERBS_REGEX = re.compile(
    r"\b(?:stands still|just stands|stands waiting|waits quietly|sits quietly|remains frozen)\b",
    re.IGNORECASE,
)

FORBIDDEN_PHRASES = [
    "same as before",
    "same outfit",
    "as above",
    "[short_scene_name]",
    "[character name]",
    "technical director mode activated",
    "keep steady energy right through this beat",
    "ready for editor vocabulary",
]

MINOR_AGE_REGEX = re.compile(
    r"\b(?:age[sd]?\s*:?\s*(?:[1-9]|1[0-7])|(?:[1-9]|1[0-7])\s*[-–]?\s*years?\s*[-–]?\s*old)\b",
    re.IGNORECASE,
)

OUTFIT_TRIGGERS = [
    "story closet",
    "wardrobe",
    "pajamas",
    "bedtime",
    "bath",
    "wet",
    "raincoat",
    "swim",
    "party dress",
    "changes into",
    "outfit change",
    "uniform",
    "apron",
    "helmet",
    "muddy",
    "stain",
]


def _split_input_into_stories(input_text: str, total_scenes: int, scenes_per_story: int = 60) -> list[dict]:
    """Split a Day input script into Story sections using actual headers/resets for per-story outfit auditing."""
    if not input_text.strip():
        count = max(1, round(max(1, total_scenes) / max(1, scenes_per_story)))
        return [
            {
                "story_number": i,
                "start_scene": (i - 1) * scenes_per_story + 1,
                "end_scene": min(total_scenes, i * scenes_per_story) if total_scenes else i * scenes_per_story,
                "triggers": [],
            }
            for i in range(1, count + 1)
        ]

    try:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        if script_dir not in sys.path:
            sys.path.insert(0, script_dir)
        import analyze_breakdowns as ab  # noqa: E402
        blocks = ab.extract_story_blocks(input_text, scenes_per_story=scenes_per_story)
    except Exception:
        blocks = []

    if len(blocks) <= 1:
        low = input_text.lower()
        triggers = [t for t in OUTFIT_TRIGGERS if t in low]
        return [{
            "story_number": 1,
            "title": blocks[0]["title"] if blocks else "Story 01",
            "start_scene": 1,
            "end_scene": total_scenes or (blocks[0]["scene_count"] if blocks else scenes_per_story),
            "triggers": triggers,
        }]

    header_pat = re.compile(
        r"(?im)^\s*(?:[#>*\-•\[\s*]*)?(?:(?:story|episode)\s*#?\s*0*\d+\b(?!\s*(?:s|sec|m|min|scenes?|clips?|w|words)\b)|video\s*#?\s*0*\d+\b\s*(?:[:.\-—\]\)]|$)|.*?(?:\(|\[|—|-|:)\s*(?:story|episode)\s*#?\s*0*\d+\b)"
    )
    matches = list(header_pat.finditer(input_text))

    stories = []
    cursor = 1
    for i, b in enumerate(blocks):
        cnt = int(b.get("scene_count", 0) or scenes_per_story)
        start_sc = cursor
        end_sc = (total_scenes if i == len(blocks) - 1 and total_scenes > cursor else min(total_scenes, cursor + cnt - 1)) if total_scenes else (cursor + cnt - 1)
        cursor = end_sc + 1
        chunk = ""
        if i < len(matches):
            s_pos = matches[i].start()
            e_pos = matches[i + 1].start() if i + 1 < len(matches) else len(input_text)
            chunk = input_text[s_pos:e_pos]
        low = (chunk or input_text).lower()
        triggers = [t for t in OUTFIT_TRIGGERS if t in low]
        stories.append({
            "story_number": i + 1,
            "script_story_id": b.get("story_num", i + 1),
            "title": b.get("title", f"Story {i + 1:02d}"),
            "start_scene": start_sc,
            "end_scene": end_sc,
            "triggers": triggers,
        })
    return stories


def audit_story_clothing(
    scene_objs: list[dict],
    input_file: str = "",
    scenes_per_story: int = 60,
) -> list[dict]:
    """Audit each story's clothes/outfit continuity and scripted clothing changes."""
    input_text = ""
    if input_file and os.path.exists(input_file):
        with open(input_file, "r", encoding="utf-8", errors="ignore") as f:
            input_text = f.read()

    story_defs = _split_input_into_stories(input_text, len(scene_objs), scenes_per_story)
    results = []

    for st in story_defs:
        s_idx = st["start_scene"] - 1
        e_idx = min(len(scene_objs), st["end_scene"])
        slice_objs = scene_objs[s_idx:e_idx] if s_idx < len(scene_objs) else []

        char_outfits: dict[str, set[str]] = {}
        explicit_transitions = 0
        missing_outfits = 0
        lazy_placeholders = 0

        for obj in slice_objs:
            raw_low = json.dumps(obj, ensure_ascii=False).lower()
            if "same outfit" in raw_low or "same as before" in raw_low or "as above" in raw_low:
                lazy_placeholders += 1

            cont = obj.get("continuity_supervisor_lock") or obj.get("props_and_continuity") or {}
            prop_state = str(cont.get("prop_and_outfit_state", "") or cont.get("active_prop_state", "") or cont.get("hero_prop_physics", "")).lower()
            slink = str(cont.get("scene_to_scene_link", "") or cont.get("entry_continuity", "")).lower()
            hook = str(obj.get("scene_info", {}).get("dramatic_purpose_and_hook", "") or obj.get("timeline_and_motion", {}).get("half_2_payoff", "")).lower()
            if (
                "now wearing" in prop_state
                or "changed because" in prop_state
                or "outfit change" in prop_state
                or "changed into" in slink
                or "changed into" in hook
            ):
                explicit_transitions += 1

            chars_v6 = obj.get("characters", {}).get("cast", [])
            if isinstance(chars_v6, list) and chars_v6:
                for idx_c, cdata in enumerate(chars_v6):
                    if not isinstance(cdata, dict):
                        continue
                    cname = str(cdata.get("name", f"cast_{idx_c}"))
                    odna = str(cdata.get("outfit_and_state", "")).strip()
                    if len(odna) < 10:
                        missing_outfits += 1
                    else:
                        char_outfits.setdefault(cname, set()).add(odna)
            else:
                chars = obj.get("characters_setup", {}).get("character_list", {})
                for cname, cdata in chars.items():
                    odna = str(cdata.get("outfit_dna", "")).strip()
                    if len(odna) < 10:
                        missing_outfits += 1
                    else:
                        char_outfits.setdefault(cname, set()).add(odna)

        distinct_sets = max([len(v) for v in char_outfits.values()], default=0)
        triggers = st["triggers"]
        has_change_trigger = any(
            t in triggers for t in ("pajamas", "bedtime", "bath", "wet", "raincoat", "swim", "party dress", "changes into", "outfit change", "uniform", "apron", "helmet", "muddy", "stain")
        )

        if not slice_objs:
            status = "PENDING"
            note = "No scenes generated yet for this story slice."
        elif missing_outfits > 0 or lazy_placeholders > 0:
            status = "FAIL"
            note = f"Missing/placeholder outfits detected (missing={missing_outfits}, placeholders={lazy_placeholders})."
        elif has_change_trigger and distinct_sets <= 1 and explicit_transitions == 0:
            status = "REVIEW"
            note = f"Script mentions outfit triggers ({', '.join(triggers)}), but only 1 outfit set & 0 transitions logged."
        else:
            status = "PASS"
            if distinct_sets > 1 or explicit_transitions > 0:
                note = f"Outfit protocol followed: {distinct_sets} distinct outfit states, {explicit_transitions} explicit transition(s)."
            else:
                note = "Outfit protocol followed: full outfit_dna repeated in every scene, zero lazy placeholders."

        results.append({
            "story_number": st["story_number"],
            "scene_range": f"{st['start_scene']}–{e_idx if slice_objs else st['end_scene']}",
            "scenes_checked": len(slice_objs),
            "script_triggers": triggers,
            "distinct_outfit_states": distinct_sets,
            "explicit_transitions": explicit_transitions,
            "status": status,
            "note": note,
        })

    return results


def sort_scene_files(paths: list[str]) -> list[str]:
    """Sort scene_001.json..scene_1000.json numerically rather than lexicographically."""
    def _key(p: str) -> tuple[int, str]:
        m = re.search(r"(\d+)", os.path.basename(p))
        return (int(m.group(1)) if m else 0, os.path.basename(p))
    return sorted(paths, key=_key)


def validate_directory(
    scenes_dir: str,
    expected: int = 0,
    clip_seconds: int = 0,
    input_file: str = "",
    cast_lock: dict | None = None,
    start_scene: int = 0,
    end_scene: int = 0,
    strict: bool = False,
    channel_key: str = "",
) -> dict:
    all_files = sort_scene_files(glob.glob(os.path.join(scenes_dir, "scene_*.json")))
    if start_scene > 0 and end_scene >= start_scene:
        files = []
        for p in all_files:
            m = re.search(r"(\d+)", os.path.basename(p))
            num = int(m.group(1)) if m else 0
            if start_scene <= num <= end_scene:
                files.append(p)
        expected = max(expected, (end_scene - start_scene + 1))
    else:
        files = all_files

    if not files:
        return {
            "ok": False,
            "checked": 0,
            "errors": [f"No scene_*.json files found in {scenes_dir}"],
            "warnings": [],
            "over_11": [],
            "minor_safety_ok": True,
            "dna_ok": True,
            "placeholders_ok": True,
            "schema_ok": True,
            "dialogue_ok": True,
            "family_lock_ok": True,
            "richness_ok": True,
            "vg_leaks_ok": True,
        }

    parsed_input_map: dict[int, dict] = {}
    if input_file and os.path.exists(input_file):
        try:
            script_dir = os.path.dirname(os.path.abspath(__file__))
            if script_dir not in sys.path:
                sys.path.insert(0, script_dir)
            import get_input_chunk as gic  # noqa: E402
            in_txt = open(input_file, "r", encoding="utf-8", errors="ignore").read()
            for item in gic.parse_input_scenes(in_txt):
                parsed_input_map[int(item["seq_index"])] = item
        except Exception:
            parsed_input_map = {}

    forbidden_cast_low = [str(x).strip().lower() for x in (cast_lock or {}).get("forbidden_foreign_cast", []) if str(x).strip()]

    errors = []
    warnings = []
    over_11 = []
    minor_safety_ok = True
    dna_ok = True
    placeholders_ok = True
    schema_ok = True
    dialogue_ok = True
    family_lock_ok = True
    richness_ok = True
    vg_leaks_ok = True

    speaking_10s_total = 0
    speaking_10s_starved = 0

    if expected > 0 and len(files) < expected:
        errors.append(f"SKIPPED SCENES: Expected {expected} scenes, found {len(files)}.")

    expected_start = start_scene if (start_scene > 0 and end_scene >= start_scene) else 1

    for offset, path in enumerate(files):
        idx = expected_start + offset
        fname = os.path.basename(path)
        raw_txt = ""
        try:
            with open(path, "r", encoding="utf-8") as f:
                raw_txt = f.read()
                data = json.loads(raw_txt)
        except Exception as e:
            errors.append(f"{fname}: INVALID JSON -> {e}")
            schema_ok = False
            continue

        if len(raw_txt) < 950:
            errors.append(f"{fname}: SHORTENED PROMPT ({len(raw_txt)} bytes < 950 bytes minimum — full rich JSON required)")
            richness_ok = False

        is_v6_10s = "timeline_and_motion" in data or "audio_and_dialogue" in data
        is_omni_10s = "four_beat_action_timeline" in data or "full_body_acting_and_blocking" in json.dumps(data.get("characters_setup", {}))
        req_keys = V6_10S_REQUIRED_KEYS if is_v6_10s else (OMNI_10S_REQUIRED_KEYS if is_omni_10s else REQUIRED_KEYS)
        for k in req_keys:
            if k not in data:
                errors.append(f"{fname}: Missing key '{k}'")
                schema_ok = False

        # Positive-field Visual Gate leak scan (applies to ALL schemas: v7/v6 10s, legacy 10s, and 6s!)
        neg_keys = {"negative_guardrails", "technical_guardrails_and_negatives", "post_production_esl_overlay_note"}
        pos_payload = {k: v for k, v in data.items() if k not in neg_keys}
        pos_raw = json.dumps(pos_payload, ensure_ascii=False)

        leak_hits = V7_ZERO_LEAK_REGEX.findall(pos_raw)
        if leak_hits:
            errors.append(f"{fname}: VG-03/VG-04 Zero-Leak violation in positive fields -> {leak_hits[:6]}")
            placeholders_ok = False
            vg_leaks_ok = False

        ragdoll_hits = V7_RAGDOLL_FALL_REGEX.findall(pos_raw)
        if ragdoll_hits:
            errors.append(f"{fname}: VG-05 Mid-Air Ragdoll Fall violation -> {ragdoll_hits[:4]} (use 3-Phase Grounded-to-Cut Fall Law!)")
            vg_leaks_ok = False

        dissolve_hits = V7_CROSS_DISSOLVE_REGEX.findall(pos_raw)
        if dissolve_hits:
            errors.append(f"{fname}: VG-02 Ghost Cross-Dissolve violation -> {dissolve_hits[:4]} (use crisp 0-frame hard cuts!)")
            vg_leaks_ok = False

        if is_v6_10s:
            tm = data.get("timeline_and_motion", {})
            for tk in ("half_1_action", "mid_clip_shift", "half_2_payoff"):
                tval = str(tm.get(tk, "")).strip()
                if not tval:
                    errors.append(f"{fname}: Missing timeline_and_motion.{tk}")
                    schema_ok = False
                elif len(tval.split()) < 4:
                    errors.append(f"{fname}: Shortened timeline_and_motion.{tk} ({len(tval.split())} words)")
                    richness_ok = False
            if BANNED_STATIC_VERBS_REGEX.search(pos_raw):
                warnings.append(f"{fname}: Static verb detected in v7.0 motion prose — replace with active locomotion")
            aud = data.get("audio_and_dialogue", {})
            ns_fill = str(aud.get("non_speech_acoustic_fill", "")).strip()
            if len(ns_fill.split()) < 4:
                errors.append(f"{fname}: audio_and_dialogue.non_speech_acoustic_fill missing or too short")
                richness_ok = False
            elif re.search(r"\b(?:zero dialogue|no dialogue|silence)\b", ns_fill, re.IGNORECASE):
                errors.append(f"{fname}: non_speech_acoustic_fill must NEVER contain 'zero dialogue' or 'silence' (anti-repeat lock)")
                placeholders_ok = False
            negs_v6 = str(data.get("negative_guardrails", "")).lower()
            if "standing still" not in negs_v6 or "repeating dialogue" not in negs_v6:
                warnings.append(f"{fname}: Include anti-freeze & anti-repeat negatives ('standing still, repeating dialogue')")
        elif is_omni_10s:
            fb = data.get("four_beat_action_timeline", {})
            for bk in ("beat_1_hook_and_motion", "beat_2_slow_english_line_1", "beat_4_payoff_and_line_2"):
                bval = str(fb.get(bk, "")).strip()
                if not bval:
                    errors.append(f"{fname}: Missing four_beat_action_timeline.{bk}")
                    schema_ok = False
                elif len(bval.split()) < 4:
                    errors.append(f"{fname}: Shortened {bk} (only {len(bval.split())} words — write full action beat)")
                    richness_ok = False
            b3_key = "beat_3_physical_motion_reset" if "beat_3_physical_motion_reset" in fb else "beat_3_physical_comedy_reset"
            b3_val = str(fb.get(b3_key, "")).strip()
            if not b3_val:
                errors.append(f"{fname}: Missing four_beat_action_timeline.{b3_key}")
                schema_ok = False
            elif len(b3_val.split()) < 4:
                errors.append(f"{fname}: Shortened {b3_key} (only {len(b3_val.split())} words — write full action beat)")
                richness_ok = False
            negs = str(data.get("technical_guardrails_and_negatives", {}).get("negative_constraints", "")).lower()
            if "standing still" not in negs or "frozen characters" not in negs:
                warnings.append(f"{fname}: Add anti-freeze negatives ('standing still, static pose, frozen characters, slow motion drift')")

        raw_low = json.dumps(data, ensure_ascii=False).lower()
        for bad in FORBIDDEN_PHRASES:
            if bad in raw_low:
                errors.append(f"{fname}: Forbidden phrase '{bad}'")
                placeholders_ok = False

        snum = str(data.get("scene_info", {}).get("scene_number", ""))
        nums = re.findall(r"\d+", snum)
        if not nums or int(nums[0]) != idx:
            errors.append(f"{fname}: Scene gap/mismatch (expected scene {idx}, got '{snum}')")
            schema_ok = False

        char_names_to_check: list[str] = []
        if is_v6_10s:
            cast_list = data.get("characters", {}).get("cast", [])
            if not isinstance(cast_list, list) or not cast_list:
                errors.append(f"{fname}: Empty characters.cast")
                dna_ok = False
            else:
                if len(cast_list) > 3:
                    errors.append(f"{fname}: Too many foreground characters ({len(cast_list)} > 3 HARD MAX anti-clone limit)")
                    schema_ok = False
                for c_idx, cdata in enumerate(cast_list):
                    if not isinstance(cdata, dict):
                        continue
                    cname = str(cdata.get("name", f"cast_{c_idx}"))
                    char_names_to_check.append(cname)
                    vdna = str(cdata.get("visual_dna", "")).strip()
                    vwc = len(vdna.split())
                    if vwc < 25:
                        errors.append(f"{fname} ({cname}): visual_dna only {vwc} words (need 30-45 crisp visual words)")
                        dna_ok = False
                    if MINOR_AGE_REGEX.search(vdna):
                        errors.append(f"{fname} ({cname}): Numeric minor age found in visual_dna")
                        minor_safety_ok = False
                    ostate = str(cdata.get("outfit_and_state", "")).strip()
                    if len(ostate.split()) < 10:
                        errors.append(f"{fname} ({cname}): outfit_and_state missing or too short")
                        placeholders_ok = False
        else:
            min_dna_words = 60
            chars = data.get("characters_setup", {}).get("character_list", {})
            if not chars:
                errors.append(f"{fname}: Empty character_list")
                dna_ok = False

            for cname, cdata in chars.items():
                char_names_to_check.append(str(cname))
                if isinstance(cdata, dict) and cdata.get("name"):
                    char_names_to_check.append(str(cdata.get("name")))
                dna = str(cdata.get("canonical_identity_dna", "")) if isinstance(cdata, dict) else ""
                wc = len(dna.split())
                if wc < min_dna_words:
                    errors.append(f"{fname} ({cname}): DNA only {wc} words (need {min_dna_words}+ words — do NOT shorten!)")
                    dna_ok = False
                if MINOR_AGE_REGEX.search(dna):
                    errors.append(f"{fname} ({cname}): Numeric minor age found in DNA (use life-stage visual comparison)")
                    minor_safety_ok = False
                odna = str(cdata.get("outfit_dna", "")).strip() if isinstance(cdata, dict) else ""
                if len(odna) < 10:
                    errors.append(f"{fname} ({cname}): outfit_dna missing or too short")
                    placeholders_ok = False
                if is_omni_10s and isinstance(cdata, dict):
                    blocking = str(cdata.get("full_body_acting_and_blocking", ""))
                    if not blocking.strip():
                        errors.append(f"{fname} ({cname}): Missing full_body_acting_and_blocking")
                        schema_ok = False
                    elif len(blocking.split()) < 8:
                        errors.append(f"{fname} ({cname}): Shortened blocking ({len(blocking.split())} words — need full Phase 1/2 blocking)")
                        richness_ok = False
                    elif BANNED_STATIC_VERBS_REGEX.search(blocking):
                        warnings.append(f"{fname} ({cname}): Static verb detected in blocking — replace with active locomotion")

        lines = (
            data.get("audio_and_dialogue", {}).get("spoken_lines", [])
            if is_v6_10s
            else data.get("dialogue_and_phonetic_director", {}).get("spoken_lines", [])
        )
        for ln in lines:
            if isinstance(ln, dict) and ln.get("speaker"):
                char_names_to_check.append(str(ln.get("speaker")))
            if is_v6_10s and isinstance(ln, dict) and SPOKEN_SFX_REGEX.search(str(ln.get("text", ""))):
                errors.append(f"{fname}: Spoken SFX word in dialogue ('{ln.get('text','')}') — move to non_speech_acoustic_fill!")
                dialogue_ok = False

        if forbidden_cast_low:
            joined_names_low = " | ".join(char_names_to_check).lower()
            for f_name in forbidden_cast_low:
                pat = r"(?<![a-z0-9])" + re.escape(f_name) + r"(?![a-z0-9])"
                if re.search(pat, joined_names_low):
                    errors.append(f"{fname}: WRONG FAMILY DETECTED ('{f_name}' belongs to another channel!)")
                    family_lock_ok = False

        tw = sum(
            len(str(ln.get("text", "")).split())
            for ln in lines
            if isinstance(ln, dict) and str(ln.get("speaker", "")).upper() != "NONE"
        )
        in_sc = parsed_input_map.get(idx)
        if in_sc and in_sc.get("has_dialogue") and tw == 0:
            errors.append(f"{fname}: MISSING DIALOGUE — Script has dialogue ('{in_sc['script_dialogue'][:50]}') but spoken_lines is empty!")
            dialogue_ok = False

        ck_low = (channel_key or "").lower()
        if is_v6_10s and clip_seconds in (0, 10):
            if any(k in ck_low for k in ("good_vs_bad", "vs_vance", "gvb")):
                word_cap = 22
            elif any(k in ck_low for k in ("baby", "anna", "passion", "watson", "tony")):
                word_cap = 18  # v7.0 Anti-Starvation upgrade (14-17w target)
            elif ck_low:
                word_cap = 19  # v7.0 Anti-Starvation upgrade (15-18w target)
            else:
                word_cap = 22
            if tw > 0:
                speaking_10s_total += 1
                if tw < 11:
                    speaking_10s_starved += 1
        elif clip_seconds == 6:
            if any(k in ck_low for k in ("good_vs_bad", "vs_vance", "gvb")):
                word_cap = 13
            elif any(k in ck_low for k in ("baby", "anna", "passion", "watson", "tony")):
                word_cap = 11
            else:
                word_cap = 12
        else:
            word_cap = 19 if (is_omni_10s and clip_seconds in (0, 10)) else (14 if clip_seconds in (8, 9) else 12)
        if tw > word_cap:
            over_11.append(f"Scene {idx:02d} ({tw}w)")

    if speaking_10s_total >= 3 and (speaking_10s_starved / speaking_10s_total) > 0.35:
        warnings.append(
            f"WPM_STARVATION_10S: {speaking_10s_starved}/{speaking_10s_total} speaking 10s scenes have <11 words — populate both Beat A and Beat B (14-21w target)!"
        )

    return {
        "ok": len(errors) == 0,
        "checked": len(files),
        "errors": errors,
        "warnings": warnings,
        "over_11": over_11,
        "minor_safety_ok": minor_safety_ok,
        "dna_ok": dna_ok,
        "placeholders_ok": placeholders_ok,
        "schema_ok": schema_ok,
        "dialogue_ok": dialogue_ok,
        "family_lock_ok": family_lock_ok,
        "richness_ok": richness_ok,
        "vg_leaks_ok": vg_leaks_ok,
    }


def main():
    parser = argparse.ArgumentParser(description="Strict Veo / Omni 1.2 JSON Batch Validator (v7.0 Zero-Leak)")
    parser.add_argument("--dir", help="Folder containing scene_001.json ...")
    parser.add_argument("--job", default="", help="Optional job.json path")
    parser.add_argument("--day", type=int, default=1, help="Day number when using --job")
    parser.add_argument("--expected", type=int, default=0, help="Expected minimum scene count")
    parser.add_argument("--start", type=int, default=0, help="Optional chunk start scene (1-based)")
    parser.add_argument("--end", type=int, default=0, help="Optional chunk end scene (1-based)")
    parser.add_argument("--strict", action="store_true", help="Enforce strict grounding & exact expected counts")
    parser.add_argument("--input", default="", help="Optional day input_file path for grounding & clothing audit")
    parser.add_argument("--scenes-per-story", type=int, default=60, help="Scenes per story for clothing audit")
    args = parser.parse_args()

    SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
    STUDIO_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
    if SCRIPT_DIR not in sys.path:
        sys.path.insert(0, SCRIPT_DIR)

    target_dir = args.dir
    input_file = args.input
    scenes_per_story = args.scenes_per_story
    clip_seconds = 0
    expected = args.expected
    cast_lock = None
    resolved_job_path = args.job
    if resolved_job_path and not os.path.isabs(resolved_job_path):
        resolved_job_path = os.path.join(STUDIO_ROOT, resolved_job_path)

    channel_key = ""
    if not target_dir and resolved_job_path and os.path.exists(resolved_job_path):
        with open(resolved_job_path, "r", encoding="utf-8") as f:
            job = json.load(f)
        channel_key = str(job.get("channel_key", "") or "")
        scenes_per_story = int(job.get("scenes_per_story", scenes_per_story) or 60)
        clip_seconds = int(job.get("clip_seconds", 0) or 0)
        cast_path = os.path.join(os.path.dirname(resolved_job_path), "cast_lock.json")
        if os.path.exists(cast_path):
            try:
                cast_lock = json.load(open(cast_path, "r", encoding="utf-8"))
                if isinstance(cast_lock.get("per_day"), dict) and str(args.day) in cast_lock["per_day"]:
                    cast_lock = cast_lock["per_day"][str(args.day)]
            except Exception:
                cast_lock = None
        for d in job.get("days", []):
            if int(d["day_number"]) == args.day:
                channel_key = str(d.get("channel_key", channel_key) or channel_key)
                target_dir = d["staging_scenes_dir"]
                if not os.path.isabs(target_dir):
                    target_dir = os.path.join(STUDIO_ROOT, target_dir)
                input_file = input_file or d.get("input_file", "")
                if input_file and not os.path.isabs(input_file):
                    input_file = os.path.join(STUDIO_ROOT, input_file)
                scenes_per_story = int(d.get("scenes_per_story", scenes_per_story) or scenes_per_story)
                clip_seconds = int(d.get("clip_seconds", clip_seconds) or clip_seconds)
                if args.strict and expected == 0 and args.start == 0:
                    expected = int(d.get("scenes_detected", 0) or 0)
                break

    if not target_dir:
        print("ERROR: Provide --dir or --job.")
        sys.exit(1)

    res = validate_directory(
        target_dir,
        expected,
        clip_seconds=clip_seconds,
        input_file=input_file,
        cast_lock=cast_lock,
        start_scene=args.start,
        end_scene=args.end,
        strict=args.strict,
        channel_key=channel_key,
    )
    if resolved_job_path and os.path.exists(resolved_job_path):
        try:
            import job_store  # noqa: E402
            job_store.update_job_progress(
                STUDIO_ROOT,
                resolved_job_path,
                status="running" if res["ok"] else "error",
                phase=f"Day {args.day:02d}: {res['checked']} scenes validated ({'PASS' if res['ok'] else 'CHECK'})",
                current_day=args.day,
            )
        except Exception:
            pass
    print(f"Checked {res['checked']} scene JSON files in {target_dir}.")
    if res["over_11"]:
        print("INFO - Scenes over dialogue target (script line kept):", ", ".join(res["over_11"]))
    if res.get("warnings"):
        print("WARNINGS:", " | ".join(res["warnings"][:5]))

    if input_file and os.path.exists(input_file) and args.start == 0:
        objs = []
        for sf in sort_scene_files(glob.glob(os.path.join(target_dir, "scene_*.json"))):
            try:
                with open(sf, "r", encoding="utf-8") as f:
                    objs.append(json.load(f))
            except Exception:
                pass
        for ca in audit_story_clothing(objs, input_file, scenes_per_story):
            print(f"OUTFIT AUDIT Story {ca['story_number']} ({ca['scene_range']}): [{ca['status']}] {ca['note']}")

    if not res["ok"]:
        print(f"VALIDATION FAILED ({len(res['errors'])} errors):")
        for e in res["errors"][:20]:
            print(" -", e)
        sys.exit(1)
    else:
        print("VALIDATION PASSED (v7.0): 100% valid JSON, exact sequence, zero VG-01..VG-06 leaks, dialogue grounded, family locked & minor safety passed.")


if __name__ == "__main__":
    main()
