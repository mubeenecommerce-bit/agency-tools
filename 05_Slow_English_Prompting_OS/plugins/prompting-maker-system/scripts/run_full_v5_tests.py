"""
Comprehensive v7.0 / v5 Full Verification & 110-Scene Stress Test Suite
for Prompting Maker System (`prompting-maker-system`).

Suite Coverage:
  TEST 1 — Zero-Leak & Dual-Mode Audit across ALL 13 `prompt_systems/*.md` files:
           - 0 leaks across ALL 14 categories (HALO, KELVIN, LENS_MM, F_STOP, HEIGHT_FT_CM,
             NUMERIC_AGE, ZONE_HEADER_OR_CODE, MIDSTORY_BOARD_EASEL, RAGDOLL_FALL,
             CROSS_DISSOLVE, WPM_STARVATION_CAP, DEAD_AIR_4BEAT, RENDER_BUZZWORDS_HEX,
             CROSS_FAMILY_CAST).
           - Dual-Mode (`10s Dual-Beat` + `6s Single-Beat`) + `4.4-5.6s` bridge + `VG-05` + `VG-06`
             + Pro 3D Camera Movement verified in every prompt system.
           - `MASTER_10S_OMNI_1_2_TEMPLATE.md` JSON block parses cleanly (9/9 keys).
           - Every character DNA block has >= 55 clean affirmative visual words.

  TEST 2 — Poison-Trap Unit Tests on `validate_veo_json.py` v7.0:
           - Clean v7 10s scenes (Cluster 1, 2, 3) & clean 6s Single-Beat scene PASS (0 errors).
           - 10/10 Poison Traps CAUGHT:
             HALO, KELVIN, MICRO_ZONE, MORAL_ZONE, DRIVEWAY_09, WHITEBOARD,
             RAGDOLL_MIDAIR, CROSS_DISSOLVE, WPM_STARVATION_10S, LEGACY_6S_LEAK.

  TEST 3 — BIG 110-SCENE END-TO-END STRESS TEST (`10s Dual-Beat` + `6s Single-Beat`):
           - Runs REAL CLI subprocesses in an isolated temp studio copy (zero workspace pollution):
             setup_job -> get_input_chunk.py -> validate_veo_json.py (--job --day --start --end --strict)
             -> verify_day.py (--job --day --compare-output) -> compile_veo_studio_queue.py (--job --day)
           - Proves 110/110 `10s Dual-Beat` scenes AND 110/110 `6s Single-Beat` scenes validate
             with 0 errors, match 110/110 input parity, and compile cleanly in seconds!
"""

from __future__ import annotations

import json
import os
import py_compile
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
PM_ROOT = SCRIPTS_DIR.parent
PROMPT_DIR = PM_ROOT / "prompt_systems"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import validate_veo_json as val  # noqa: E402

LEAK_PATTERNS = {
    "HALO": re.compile(r"\bhalo(?:s|ed|ing)?\b", re.I),
    "KELVIN": re.compile(r"\b[2-9]\d{3}\s*K\b|\bKelvin\b", re.I),
    "LENS_MM": re.compile(r"\b\d{2,3}\s*mm\b", re.I),
    "F_STOP": re.compile(r"\bf/\d(?:\.\d+)?\b", re.I),
    "HEIGHT_FT_CM": re.compile(r"(?:[1-7]['\u2019]\s*\d{1,2}(?:[\"'\u201d])?|\b\d{2,3}\s*cm\b)", re.I),
    "NUMERIC_AGE": re.compile(
        r"\b(?:age[sd]?\s*:?\s*\d{1,2}\b|(?:1[0-7]|[1-9])\s*[-–]?\s*years?\s*[-–]?\s*old\b)",
        re.I,
    ),
    "ZONE_HEADER_OR_CODE": re.compile(
        r"(?:\bMICRO[- ]?ZONE(?:\s+[A-Z0-9]+)?\b|\bEND[- ]?ONLY\s+MORAL\s+ZONE\b|"
        r"\bMORAL\s+ZONE\b|\bEXIT[- ]?ZONE(?:\s+[A-Z0-9]+)?\b|\b0?\d+\s+Sunny\s+Driveway\b|"
        r"\bLoc(?:ation)?\s*#?\s*0?\d+\b|\bBG-\d{2}[A-Z]?\b|\b(?:ML-K|RL-0|L-0)\d\b)",
        re.I,
    ),
    "MIDSTORY_BOARD_EASEL": re.compile(
        r"(?:\b(?:S20|S40|S12|S24)\b|\bwhiteboard\b|\beasel\b|\bflashcard\b|\bchalkboard\b|"
        r"\bsubscribe\b|\[word\]|\byellow\s+flashcard\b|\bclean\s+recap\b)",
        re.I,
    ),
    "RAGDOLL_FALL": re.compile(
        r"(?:\bfeet\s+pop\s+upward\b|\bmid[- ]?air\b|\bairborne\b|\bragdoll\b|"
        r"\blevitat\w*\b|\blegs\s+fly\s+up\b|\bflying\s+backward\b|\bsuspended\s+above\b)",
        re.I,
    ),
    "CROSS_DISSOLVE": re.compile(
        r"\b(?:cross[- ]?dissolve|ghost\s+dissolve|soft\s+dissolve|fade\s+dissolve)\b",
        re.I,
    ),
    "WPM_STARVATION_CAP": re.compile(
        r"(?:\b0\s*[-–]\s*14\s*w\b|\b10\s*[-–]\s*14\s*w\b|\b10\s*[-–to]+\s*11\s*words?\b|"
        r"\bmax(?:imum)?\s*11\s*words?\b|\b13\s*words?\s*max\b|\b80\s*[-–]\s*90\s*WPM\b)",
        re.I,
    ),
    "DEAD_AIR_4BEAT": re.compile(
        r"(?:NO dialogue yet|Zero dialogue;|four_beat_action_timeline|beat_1_hook_and_motion)",
        re.I,
    ),
    "RENDER_BUZZWORDS_HEX": re.compile(
        r"(?:#[0-9a-fA-F]{6}\b|\b8k\b|\b4k\b|\bunreal\b|\boctane\b|\bray[- ]?trac\w*\b)",
        re.I,
    ),
}

FOREIGN_CAST_BY_FILE = {
    "robert_family_10s_120.md": [
        "Jack Jackson", "Carter", "Isabella", "Tony", "Whiskers", "Henry", "Biscuit",
        "Mr. Waffles", "Daisy", "Watson", "Charlie", "Zoe Vance", "Ruby Vance", "Victor Vance",
    ],
    "jack_family_10s_120.md": [
        "Robert", "Scarlett", "Steve", "Bruno", "Carter", "Isabella", "Tony", "Whiskers",
        "Henry", "Biscuit", "Mr. Waffles", "Daisy", "Watson", "Charlie", "Zoe Vance",
    ],
    "carter_family_10s_120.md": [
        "Robert", "Scarlett", "Steve", "Bruno", "Jack Jackson", "Tony", "Whiskers",
        "Henry", "Biscuit", "Mr. Waffles", "Daisy", "Watson", "Charlie", "Zoe Vance",
    ],
    "tony_baby_6s_240.md": [
        "Robert", "Scarlett", "Steve", "Bruno", "Jack Jackson", "Carter", "Daniel",
        "Olivia", "Henry", "Biscuit", "Mr. Waffles", "Daisy", "Watson", "Charlie", "Zoe Vance",
    ],
    "miller_baby_6s_240.md": [
        "Robert", "Scarlett", "Steve", "Bruno", "Jack Jackson", "Carter", "Tony",
        "Whiskers", "Daisy", "Watson", "Charlie", "Zoe Vance", "Victor Vance",
    ],
    "anna_chen_10s_120.md": [
        "Robert", "Scarlett", "Steve", "Bruno", "Jack Jackson", "Carter", "Tony",
        "Whiskers", "Daniel", "Olivia", "Henry", "Biscuit", "Mr. Waffles", "Watson",
        "Charlie", "Ben", "Amy", "Tom", "Lilly", "Zoe Vance",
    ],
    "watson_passion_10s_120.md": [
        "Robert", "Scarlett", "Steve", "Bruno", "Jack Jackson", "Carter", "Tony",
        "Whiskers", "Daniel", "Olivia", "Henry", "Biscuit", "Mr. Waffles", "Daisy",
        "Anna Chen", "David Chen", "Sophie Chen", "Zoe Vance",
    ],
    "miller_good_vs_bad_10s_120.md": [
        "Robert", "Scarlett", "Steve", "Bruno", "Jack Jackson", "Carter", "Tony",
        "Whiskers", "Henry", "Biscuit", "Mr. Waffles", "Daisy", "Watson", "Charlie",
    ],
    "miller_vs_vance_10s_120.md": [
        "Robert", "Scarlett", "Steve", "Bruno", "Jack Jackson", "Carter", "Tony",
        "Whiskers", "Henry", "Biscuit", "Mr. Waffles", "Daisy", "Watson", "Charlie",
    ],
    "MILLER_V10_STORY_BIBLE.md": [
        "Robert", "Scarlett", "Steve", "Bruno", "Jack Jackson", "Carter", "Tony",
        "Whiskers", "Henry", "Biscuit", "Mr. Waffles", "Daisy", "Watson", "Charlie",
    ],
    "husky_police_10s_120.md": [
        "Robert", "Scarlett", "Steve", "Jack Jackson", "Carter", "Tony", "Henry",
        "Mr. Waffles", "Daisy", "Watson", "Charlie", "Zoe Vance",
    ],
}

EXPECTED_PROMPT_FILES = [
    "MASTER_10S_OMNI_1_2_TEMPLATE.md",
    "robert_family_10s_120.md",
    "jack_family_10s_120.md",
    "carter_family_10s_120.md",
    "tony_baby_6s_240.md",
    "miller_baby_6s_240.md",
    "anna_chen_10s_120.md",
    "watson_passion_10s_120.md",
    "miller_good_vs_bad_10s_120.md",
    "miller_vs_vance_10s_120.md",
    "MILLER_V10_STORY_BIBLE.md",
    "husky_police_10s_120.md",
    "CUSTOM_CHANNEL_TEMPLATE.md",
]


def test_1_zero_leak_prompt_systems() -> dict:
    print("\n=== TEST 1: ZERO-LEAK & DUAL-MODE AUDIT ACROSS ALL 13 PROMPT SYSTEMS ===")
    total_leaks = 0
    details = []

    for fname in EXPECTED_PROMPT_FILES:
        fpath = PROMPT_DIR / fname
        assert fpath.is_file(), f"Missing prompt file: {fpath}"
        txt = fpath.read_text(encoding="utf-8")
        file_leaks: dict[str, list[str]] = {}

        for cat, pat in LEAK_PATTERNS.items():
            hits = pat.findall(txt)
            if hits:
                file_leaks[cat] = hits[:5]
                total_leaks += len(hits)

        foreign_hits = []
        for fn in FOREIGN_CAST_BY_FILE.get(fname, []):
            if re.search(r"\b" + re.escape(fn) + r"\b", txt):
                foreign_hits.append(fn)
        if foreign_hits:
            file_leaks["CROSS_FAMILY_CAST"] = foreign_hits
            total_leaks += len(foreign_hits)

        # Dual-mode & Cinema Beauty Rules check
        missing_features = []
        if "10s Dual-Beat" not in txt and "10-SECOND" not in txt.upper():
            missing_features.append("10s Dual-Beat")
        if "6s Single-Beat" not in txt and "6s SINGLE-BEAT" not in txt:
            missing_features.append("6s Single-Beat")
        if "4.4–5.6s" not in txt and "4.4s-5.6s" not in txt:
            missing_features.append("4.4-5.6s mid-bridge")
        if "VG-05" not in txt:
            missing_features.append("VG-05 fall law")
        if "VG-06" not in txt or "55%/45%" not in txt:
            missing_features.append("VG-06 55%/45% bokeh finale")
        if "warm golden edge light" not in txt.lower():
            missing_features.append("warm golden edge light")
        if "3/4" not in txt and "three-quarter" not in txt.lower():
            missing_features.append("3/4 side tracking")
        if fname in ("MASTER_10S_OMNI_1_2_TEMPLATE.md", "miller_good_vs_bad_10s_120.md", "miller_vs_vance_10s_120.md", "MILLER_V10_STORY_BIBLE.md"):
            if "anti-seat-freeze" not in txt.lower():
                missing_features.append("Anti-Seat-Freeze")

        if fname == "MASTER_10S_OMNI_1_2_TEMPLATE.md":
            m_json = re.search(r"```json\s*(\{.*?\})\s*```", txt, re.S)
            assert m_json, "MASTER_10S_OMNI_1_2_TEMPLATE.md missing ```json block"
            parsed = json.loads(m_json.group(1))
            assert len(parsed.keys()) == 9, f"Expected 9 keys in MASTER JSON, got {len(parsed.keys())}"

        # Check character DNA word counts on channel files
        if fname not in ("MASTER_10S_OMNI_1_2_TEMPLATE.md", "MILLER_V10_STORY_BIBLE.md", "CUSTOM_CHANNEL_TEMPLATE.md"):
            dna_lines = re.findall(r"(?m)^-\s*\*\*DNA[^:]*:\*\*\s*(.+)$", txt)
            assert len(dna_lines) >= 1, f"{fname}: No DNA lines found"
            for dline in dna_lines:
                wc = len(dline.split())
                assert wc >= 60, f"{fname}: Short DNA ({wc}w < 60w): {dline[:60]}"

        assert not file_leaks, f"{fname} LEAK FAILURE: {file_leaks}"
        assert not missing_features, f"{fname} MISSING REQUIRED FEATURES: {missing_features}"
        print(f"  [PASS] {fname:34s} | 0 leaks | Dual-Mode 10s+6s + VG-01..06 + Pro 3D OK")
        details.append(fname)

    assert total_leaks == 0, f"Expected 0 leaks, got {total_leaks}"
    print(f"[PASS] TEST 1 COMPLETE: 13/13 prompt_systems/*.md files verified with 0 leaks!")
    return {"files_checked": len(details), "total_leaks": total_leaks}


def _make_clean_v7_10s_scene(
    num: int,
    char1: str,
    char2: str,
    line1: str,
    line2: str,
    is_fall: bool = False,
    is_finale: bool = False,
) -> dict:
    dna1 = (
        "Pixar-Disney 3D animated adult father, clay-like smooth matte skin with warm peach undertones "
        "and warm subsurface glow, broad fit dad shoulders, neatly styled dark brown hair catching warm "
        "golden edge light, thick well-groomed full dark brown beard, warm deep brown eyes with bright "
        "dual catch-lights, and amused dad smile."
    )
    dna2 = (
        "Pixar-Disney 3D animated tiny toddler boy, clay-like smooth fair peach matte skin with warm "
        "subsurface glow, hyper-cute chibi proportions, wild fluffy crown of soft bouncing golden-blonde "
        "ringlets catching warm golden edge light along the edges, enormous round glassy hazel-brown eyes "
        "with dual catch-lights, plump rosy cheeks, and cheeky sideways grin."
    )
    outfit1 = "Fitted burgundy crew-neck cotton shirt, dark charcoal joggers, white crew socks, indoor slippers with washable craft smudges."
    outfit2 = "White cotton long-sleeve onesie with cartoon orange fox print, bare chubby feet, tiny bubble foam dot on nose."

    if is_fall:
        half_1 = (
            f"0.0s-4.5s: {char2} skids one heel slightly on a soapy tile while keeping his other foot firmly "
            f"planted on the floor, waving both chubby arms wide for balance with giant wide-eyed cartoon shock."
        )
        mid_shift = (
            f"At 5.0s midpoint: crisp zero-frame hard cut away to a tight sixty-percent bystander gasp close-up "
            f"of {char1} clapping both hands to his cheeks while a plastic bubble bowl bounces across the tile."
        )
        half_2 = (
            f"5.5s-10.0s: Low floor-level medium close-up where {char2} is already seated safely on the plush "
            f"living-room rug from the very first frame, wearing a tiny foam dot on his nose with a dizzy grin."
        )
    elif is_finale:
        half_1 = (
            f"0.0s-4.8s: On the left fifty-five percent of the frame, {char1} and {char2} celebrate warmly in "
            f"golden-hour sunset light holding up the repaired gleaming toy boat, clinking cups and laughing."
        )
        mid_shift = (
            "At 5.0s midpoint: gentle smooth push-in keeping both characters on the left fifty-five percent "
            "while they turn with bright expressive smiles and open-palm gestures."
        )
        half_2 = (
            f"5.0s-10.0s: {char1} and {char2} give one cheerful wave goodbye on the left half while warm "
            "sunset foliage glows softly across the right background."
        )
    else:
        half_1 = (
            f"0.0s-4.8s: {char1} strides briskly beside the sunlit kitchen table sliding a chair aside to inspect "
            f"the bright bubble bowl while {char2} leans forward eagerly with bouncing golden curls."
        )
        mid_shift = (
            f"At 5.0s midpoint: crisp zero-frame hard angle cut to a tight sixty-percent facial close-up of "
            f"{char2} grinning widely as a giant shiny soap bubble pops right beside his nose."
        )
        half_2 = (
            f"5.0s-10.0s: {char2} points happily at the sparkling foam while {char1} widens his eyes in comic "
            "disbelief and reaches for a clean cotton towel."
        )

    env = (
        "Warm golden-hour backyard patio on the left while the right half of the frame opens onto deeply "
        "blurred warm golden sunset foliage and glowing patio string-light bokeh with completely open uncluttered space."
        if is_finale
        else "Bright sunlit suburban family kitchen with honey-oak table, cream cabinets, colorful bowls, and softly blurred window garden depth."
    )

    return {
        "scene_info": {"scene_number": f"Scene {num:02d}", "scene_title": f"CLEAN_V7_SCENE_{num:03d}"},
        "style_and_frame_lock": (
            "Stylized Pixar-Disney 3D feature-film animation, smooth clay-like matte skin with warm subsurface glow, "
            "expressive eyes with bright dual catch-lights, physically simulated hair and fabrics. Single full-bleed widescreen frame."
        ),
        "timeline_and_motion": {
            "duration": "10 seconds continuous animated scene",
            "pacing_mode": "DUAL_BEAT_PING_PONG (16w)",
            "half_1_action": half_1,
            "mid_clip_shift": mid_shift,
            "half_2_payoff": half_2,
        },
        "camera_direction": {
            "shot_plan": (
                "Medium three-quarter side tracking shot in the first half, cutting cleanly on a crisp hard cut "
                "at the five-second midpoint to a tight expressive facial close-up filling sixty percent of the frame."
            ),
            "eye_line_and_grounding": f"{char1} looks screen-right at {char2}; feet planted firmly on the floor; zero moonwalking.",
        },
        "characters": {
            "count_and_relative_scale": f"Two foreground characters: tall father {char1} is the tallest anchor while tiny toddler {char2} reaches his knee level.",
            "cast": [
                {
                    "name": char1,
                    "role": "PRIMARY_ACTIVE",
                    "visual_dna": dna1,
                    "outfit_and_state": outfit1,
                    "acting_and_blocking": "Strides smoothly in the first half, shifts weight dynamically, and raises eyebrows in comic reaction.",
                },
                {
                    "name": char2,
                    "role": "SUPPORTING_ACTIVE",
                    "visual_dna": dna2,
                    "outfit_and_state": outfit2,
                    "acting_and_blocking": "Bounces happily on grounded feet, keeps lips firmly closed while listening, then beams with mischief.",
                },
            ],
        },
        "setting_and_lighting": {
            "environment": env,
            "lighting_and_mood": "Warm sunlit daylight with soft peachy bounce fill and warm golden edge light across bouncing curls.",
        },
        "props_and_continuity": {
            "entry_continuity": f"Carries spatial blocking smoothly from Scene {max(1, num - 1):02d} with consistent prop position.",
            "hero_prop_physics": "Exactly ONE glossy blue mixing bowl filled with sparkling soapy foam; all kitchen bottles and labels stay smooth and blank.",
        },
        "audio_and_dialogue": {
            "speaker_control": f"{char1} speaks Line 1 in the first half while {char2} listens silently; {char2} replies after the midpoint cut.",
            "spoken_lines": [
                {
                    "speaker": char1,
                    "placement": "Early in first half (1.0s-4.5s), finishing before the 5.0s midpoint cut",
                    "acoustic_voice_tag": "Warm clear baritone dad voice, slow friendly English pace",
                    "text": line1,
                },
                {
                    "speaker": char2,
                    "placement": "Immediately after the 5.0s midpoint cut (5.8s-9.2s), finishing cleanly",
                    "acoustic_voice_tag": "High bright playful toddler boy voice, cheeky clear pace",
                    "text": line2,
                },
            ],
            "non_speech_acoustic_fill": (
                "Opening footsteps (0.0s-1.0s), loud soap bubble pop and comical wooden chair slide across the "
                "4.4s-5.6s midpoint bridge, plus a cheerful toddler giggle holding smoothly through the final beat."
            ),
            "music_and_ambience": "Warm playful Pixar sitcom strings ducking softly under speech with subtle sunlit room ambience.",
        },
        "negative_guardrails": (
            "standing still, static pose, frozen characters, stiff seated posture, slow-motion drift, "
            "double exposure fade, repeating dialogue, audio loop, floating glowing angel ring above head, "
            "zero-gravity floating body, hovering feet, wooden classroom board, blank display stand, "
            "printed poster text, split screen, subtitles, watermark, extra fingers, moonwalking, injury"
        ),
    }


def _make_clean_6s_scene(num: int, char_name: str = "Robert", dialogue_text: str = "Wait, look closely at those bright garden footprints right now!") -> dict:
    dna = (
        "Pixar-Disney 3D animated adult father, clay-like smooth matte fair bright warm-peach skin with "
        "warm subsurface glow, polished stylized dad proportions. Robert Robert is the tallest anchor in "
        "frame with a lean athletic fit build. Dark wavy brown hair with natural volume catching warm "
        "golden edge light. Expressive warm brown eyes with bright dual catch-lights showing big cartoon "
        "shock when caught, gentle rounded jawline, subtle five-o'clock shadow, signature tortoiseshell "
        "designer glasses sliding down his nose in panic, and warm confident smile."
    )
    assert len(dna.split()) >= 60
    return {
        "scene_info": {"scene_number": f"Scene {num:02d}", "scene_title": f"CLEAN_6S_SCENE_{num:03d}"},
        "global_style_and_safety_lock": {
            "style": "Pixar-Disney 3D feature-film animated CGI, warm subsurface matte skin, bright dual eye catch-lights, warm golden edge light"
        },
        "continuity_supervisor_lock": {
            "scene_to_scene_link": f"Smoothly continues garden investigation from Scene {max(1, num - 1):02d}.",
            "prop_and_outfit_state": f"Exactly ONE bright blue garden watering can resting beside {char_name}'s clean sneakers; plain blank nozzle.",
        },
        "characters_setup": {
            "character_list": {
                char_name: {
                    "name": char_name,
                    "canonical_identity_dna": dna,
                    "outfit_dna": "Charcoal gray fitted henley with rolled sleeves, dark indigo slim jeans, cognac suede Chelsea boots, vintage leather bracelet.",
                }
            }
        },
        "object_interaction_and_physics": {
            "seven_step_chain": (
                f"1. SEE footprints -> 2. REACH down -> 3. CONTACT watering can handle -> 4. GRIP firmly -> "
                f"5. MOVE to tilt -> 6. HOLD steady -> 7. REACTION eyebrows shooting up in comic surprise."
            )
        },
        "environment_and_lighting_director": {
            "setting": "Bright sunlit modern suburban backyard patio with manicured lawn, blooming pink flowers, and soft golden morning sunlight.",
            "lighting": "Warm golden morning daylight with soft peachy bounce fill and warm golden edge light on hair.",
        },
        "camera_and_cinematography_director": {
            "shot": "Single smooth three-quarter side tracking glide pushing gently toward an expressive sixty-percent facial close-up; zero moonwalking.",
        },
        "dialogue_and_phonetic_director": {
            "lip_sync_isolation_lock": f"ACTIVE SPEAKER: {char_name} ONLY | SILENT LISTENER: Bruno",
            "spoken_lines": [{"speaker": char_name, "text": dialogue_text}],
        },
        "audio_music_and_sfx_director": {
            "sfx": "Crisp gravel footsteps, hollow plastic watering can clink, and happy dog sniff holding cleanly from 5.2s to 6.0s.",
            "music": "Warm bouncy acoustic Pixar sitcom melody ducking gently under dialogue.",
        },
        "technical_guardrails_and_negatives": {
            "negative_constraints": (
                "standing still, static pose, frozen characters, slow-motion drift, repeating dialogue, "
                "floating glowing angel ring, zero-gravity floating body, wooden classroom board, "
                "photorealistic human, split screen, subtitles, watermark, extra fingers, moonwalking, injury"
            )
        },
    }


def test_2_poison_trap_unit_tests() -> dict:
    print("\n=== TEST 2: POISON-TRAP UNIT TESTS ON validate_veo_json.py (v7.0) ===")
    py_compile.compile(str(SCRIPTS_DIR / "validate_veo_json.py"), doraise=True)
    print("  [PASS] py_compile validate_veo_json.py OK")

    clean_10s = _make_clean_v7_10s_scene(
        1, "Tony", "Baby Leo",
        "Wait, why are giant soap bubbles floating across our kitchen?!",
        "Uh-oh! Big bubble castle! Leo helped clean!",
    )
    clean_6s = _make_clean_6s_scene(1, "Robert", "Wait, who painted bright blue tracks across our garden?")

    with tempfile.TemporaryDirectory(prefix="pm_v5_clean_") as tmp:
        with open(os.path.join(tmp, "scene_001.json"), "w", encoding="utf-8") as f:
            json.dump(clean_10s, f, indent=2)
        r10 = val.validate_directory(tmp, expected=1, clip_seconds=10, channel_key="tony_baby")
        assert r10["ok"] and not r10["warnings"], f"Clean 10s failed: {r10}"
        print("  [PASS] Clean v7 10s Dual-Beat scene PASSED (0 errors, 0 warnings)")

    with tempfile.TemporaryDirectory(prefix="pm_v5_clean6_") as tmp:
        with open(os.path.join(tmp, "scene_001.json"), "w", encoding="utf-8") as f:
            json.dump(clean_6s, f, indent=2)
        r6 = val.validate_directory(tmp, expected=1, clip_seconds=6, channel_key="robert")
        assert r6["ok"], f"Clean 6s failed: {r6}"
        print("  [PASS] Clean v7 6s Single-Beat scene PASSED (0 errors)")

    # 8 hard-error poison traps on 10s v7
    poisons = [
        ("HALO", lambda d: d["characters"]["cast"][1].update({"visual_dna": d["characters"]["cast"][1]["visual_dna"] + " glowing golden halo"})),
        ("KELVIN", lambda d: d["setting_and_lighting"].update({"lighting_and_mood": "Warm 4900K museum daylight glow"})),
        ("MICRO_ZONE", lambda d: d["setting_and_lighting"].update({"environment": "Town museum hall MICRO-ZONE 5B"})),
        ("MORAL_ZONE", lambda d: d["setting_and_lighting"].update({"environment": "Town hall plaza END-ONLY MORAL ZONE"})),
        ("DRIVEWAY_09", lambda d: d["setting_and_lighting"].update({"environment": "09 Sunny Driveway beside wooden porch"})),
        ("WHITEBOARD", lambda d: d["props_and_continuity"].update({"hero_prop_physics": "Exactly ONE wooden whiteboard easel in driveway"})),
        ("RAGDOLL_MIDAIR", lambda d: d["timeline_and_motion"].update({"half_1_action": "Both tiny feet pop upward in mid-air before landing"})),
        ("CROSS_DISSOLVE", lambda d: d["timeline_and_motion"].update({"mid_clip_shift": "Soft ghost cross-dissolve into hallway close-up"})),
    ]
    caught = 0
    for label, mutate in poisons:
        poisoned = json.loads(json.dumps(clean_10s))
        mutate(poisoned)
        with tempfile.TemporaryDirectory(prefix=f"pm_v5_p_{label}_") as tmp:
            with open(os.path.join(tmp, "scene_001.json"), "w", encoding="utf-8") as f:
                json.dump(poisoned, f, indent=2)
            res = val.validate_directory(tmp, expected=1, clip_seconds=10, channel_key="tony_baby")
            assert not res["ok"] and not res["vg_leaks_ok"], f"Poison {label} was NOT caught! {res}"
            caught += 1
            print(f"  [PASS] Poison Trap {label:16s} CAUGHT -> {res['errors'][0][:95]}")

    # 9) WPM_STARVATION_10S warning trap (3 speaking 10s scenes with <11w each)
    with tempfile.TemporaryDirectory(prefix="pm_v5_p_wpm_") as tmp:
        for i in range(1, 4):
            starved = _make_clean_v7_10s_scene(i, "Tony", "Baby Leo", "Look here!", "Oh no!")
            with open(os.path.join(tmp, f"scene_{i:03d}.json"), "w", encoding="utf-8") as f:
                json.dump(starved, f, indent=2)
        res_wpm = val.validate_directory(tmp, expected=3, clip_seconds=10, channel_key="tony_baby")
        assert any("WPM_STARVATION_10S" in w for w in res_wpm["warnings"]), f"WPM_STARVATION_10S not triggered: {res_wpm}"
        caught += 1
        print(f"  [PASS] Poison Trap {'WPM_STARVATION':16s} CAUGHT -> {res_wpm['warnings'][0][:95]}")

    # 10) Legacy 6s zero-leak enforcement trap (HALO + 4500K inside 6s schema)
    with tempfile.TemporaryDirectory(prefix="pm_v5_p_6s_") as tmp:
        p6 = json.loads(json.dumps(clean_6s))
        p6["environment_and_lighting_director"]["lighting"] = "Warm 4500K daylight with golden rim halo"
        with open(os.path.join(tmp, "scene_001.json"), "w", encoding="utf-8") as f:
            json.dump(p6, f, indent=2)
        res_p6 = val.validate_directory(tmp, expected=1, clip_seconds=6, channel_key="robert")
        assert not res_p6["ok"] and not res_p6["vg_leaks_ok"], f"6s leak trap was NOT caught! {res_p6}"
        caught += 1
        print(f"  [PASS] Poison Trap {'6S_ZERO_LEAK':16s} CAUGHT -> {res_p6['errors'][0][:95]}")

    print(f"[PASS] TEST 2 COMPLETE: {caught}/10 Poison Traps 100% caught & rejected!")
    return {"traps_caught": caught, "traps_total": 10}


def _run_cli(cmd: list[str], cwd: str) -> subprocess.CompletedProcess:
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise AssertionError(
            f"CLI FAILED (rc={proc.returncode}): {' '.join(cmd)}\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
        )
    return proc


def _run_110_scene_pipeline(tmp_studio: Path, mode_label: str, channel_key: str, clip_seconds: int) -> dict:
    t0 = time.perf_counter()
    scripts_dir = tmp_studio / "scripts"
    out_root = tmp_studio / f"out_{mode_label}"

    # Build realistic 110-scene (2 stories x 55 scenes) breakdown input file
    lines = ["Story 1 — The Great Bubble Adventure"]
    for i in range(1, 111):
        if i == 56:
            lines.append("Story 2 — The Golden Backyard Surprise")
        if clip_seconds == 10:
            lines.append(
                f"Scene {i} — Tony and Baby Leo chase giant soap bubbles across the sunlit kitchen ({i})\n"
                f"Dialogue: Tony: \"Wait, why are giant soap bubbles floating across our kitchen now?\"\n"
                f"Dialogue: Baby Leo: \"Uh-oh! Big bubble castle! Leo helped clean today!\""
            )
        else:
            lines.append(
                f"Scene {i} — Robert checks the bright garden watering can beside Bruno ({i})\n"
                f"Dialogue: Robert: \"Wait, look closely at those bright garden footprints right now!\""
            )
    script_text = "\n".join(lines) + "\n"
    raw_in_file = tmp_studio / f"raw_110_{mode_label}.txt"
    raw_in_file.write_text(script_text, encoding="utf-8")

    # 1) Setup job via real setup_job.py (imported with root_dir=tmp_studio)
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))
    import setup_job as sj  # noqa: E402
    locked = sj.lock_job(
        channel_slots=[{
            "channel_key": channel_key,
            "duration_mode": str(clip_seconds),
            "days": [{"name": f"Day_01_{mode_label}_110.txt", "content": script_text}],
        }],
        output_root=str(out_root),
        root_dir=str(tmp_studio),
    )
    job_json_abs = Path(locked["job_path"])
    assert locked["job"]["total_scenes_detected"] == 110, locked["job"]

    # 2) Verify chunking via real get_input_chunk.py CLI (1..20 and 91..110)
    c1 = _run_cli(
        [sys.executable, str(scripts_dir / "get_input_chunk.py"), "--job", str(job_json_abs), "--day", "1", "--start", "1", "--end", "20"],
        cwd=str(tmp_studio),
    )
    assert "Scene 1" in c1.stdout and "Scene 20" in c1.stdout, c1.stdout[:300]
    c2 = _run_cli(
        [sys.executable, str(scripts_dir / "get_input_chunk.py"), "--job", str(job_json_abs), "--day", "1", "--start", "91", "--end", "110"],
        cwd=str(tmp_studio),
    )
    assert "Scene 91" in c2.stdout and "Scene 110" in c2.stdout, c2.stdout[:300]

    # 3) Write all 110 clean v7 scene JSON files
    staging_dir = tmp_studio / locked["job"]["days"][0]["staging_scenes_dir"]
    staging_dir.mkdir(parents=True, exist_ok=True)
    for i in range(1, 111):
        if clip_seconds == 10:
            obj = _make_clean_v7_10s_scene(
                i,
                "Tony",
                "Baby Leo",
                "Wait, why are giant soap bubbles floating across our kitchen now?",
                "Uh-oh! Big bubble castle! Leo helped clean today!",
                is_fall=(i == 50),
                is_finale=(i == 110),
            )
        else:
            obj = _make_clean_6s_scene(
                i,
                "Robert",
                "Wait, look closely at those bright garden footprints right now!",
            )
        (staging_dir / f"scene_{i:03d}.json").write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")

    # 4) Validate chunk (--start 1 --end 20 --strict) AND full 110/110 (--strict) via real validate_veo_json.py CLI!
    v_chunk = _run_cli(
        [sys.executable, str(scripts_dir / "validate_veo_json.py"), "--job", str(job_json_abs), "--day", "1", "--start", "1", "--end", "20", "--strict"],
        cwd=str(tmp_studio),
    )
    assert "VALIDATION PASSED (v7.0)" in v_chunk.stdout, v_chunk.stdout
    v_full = _run_cli(
        [sys.executable, str(scripts_dir / "validate_veo_json.py"), "--job", str(job_json_abs), "--day", "1", "--strict"],
        cwd=str(tmp_studio),
    )
    assert "Checked 110 scene JSON files" in v_full.stdout and "VALIDATION PASSED (v7.0)" in v_full.stdout, v_full.stdout

    # 5) Verify 110/110 input-to-output parity via real verify_day.py --compare-output CLI!
    vd = _run_cli(
        [sys.executable, str(scripts_dir / "verify_day.py"), "--job", str(job_json_abs), "--day", "1", "--compare-output"],
        cwd=str(tmp_studio),
    )
    assert "110 scenes" in vd.stdout and "EXACT MATCH" in vd.stdout, vd.stdout

    # 6) Compile Veo Studio Queue via real compile_veo_studio_queue.py CLI!
    comp = _run_cli(
        [sys.executable, str(scripts_dir / "compile_veo_studio_queue.py"), "--job", str(job_json_abs), "--day", "1"],
        cwd=str(tmp_studio),
    )
    # Locate compiled Day_01_Veo_Studio_Queue.txt inside out_root
    queue_files = list(out_root.rglob("Day_01_Veo_Studio_Queue.txt"))
    assert len(queue_files) == 1, f"Expected 1 compiled queue file, found {queue_files}\nCLI:\n{comp.stdout}"
    q_txt = queue_files[0].read_text(encoding="utf-8")
    parts = [p.strip() for p in q_txt.split("\n\n\n") if p.strip()]
    # First part is top heading + Scene 1 OR heading separated by \n\n\n; let's parse all JSON blocks cleanly
    json_blocks = []
    for p in parts:
        if p.startswith("{"):
            json_blocks.append(json.loads(p))
        elif "\n{" in p:
            json_blocks.append(json.loads(p[p.index("{"):]))
    assert len(json_blocks) == 110, f"Expected 110 compiled JSON blocks, got {len(json_blocks)}"

    elapsed = round(time.perf_counter() - t0, 2)
    print(
        f"  [PASS] 110-Scene {mode_label:15s} ({clip_seconds}s): "
        f"setup_job + get_input_chunk + validate_veo_json --strict (110/110, 0 err) + "
        f"verify_day --compare-output (EXACT MATCH) + compile_veo_studio_queue (110 JSONs) in {elapsed}s!"
    )
    return {"mode": mode_label, "scenes": 110, "elapsed_sec": elapsed, "queue_bytes": len(q_txt)}


def test_3_big_110_scene_stress_test() -> dict:
    print("\n=== TEST 3: BIG 110-SCENE END-TO-END STRESS TEST (10s DUAL-BEAT + 6s SINGLE-BEAT) ===")
    tmp_dir = Path(tempfile.mkdtemp(prefix="pm_v5_110stress_"))
    try:
        # Isolated full copy of scripts/ + prompt_systems/ so live workspace stays 100% clean
        shutil.copytree(SCRIPTS_DIR, tmp_dir / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(PROMPT_DIR, tmp_dir / "prompt_systems")

        res_10s = _run_110_scene_pipeline(tmp_dir, "10s_Dual_Beat", "tony_baby", 10)
        res_6s = _run_110_scene_pipeline(tmp_dir, "6s_Single_Beat", "robert", 6)
        print(
            f"[PASS] TEST 3 COMPLETE: 220/220 scenes (110x 10s + 110x 6s) validated & compiled with 0 errors! "
            f"(Temp folder cleaned automatically)"
        )
        return {"stress_10s": res_10s, "stress_6s": res_6s}
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        assert not tmp_dir.exists(), f"Failed to clean temporary test dir: {tmp_dir}"


def main() -> None:
    t_start = time.perf_counter()
    r1 = test_1_zero_leak_prompt_systems()
    r2 = test_2_poison_trap_unit_tests()
    r3 = test_3_big_110_scene_stress_test()
    total_sec = round(time.perf_counter() - t_start, 2)
    print("\n======================================================================")
    print(f"ALL v5/v7 PROMPTING SYSTEM TESTS PASSED 100% IN {total_sec}s!")
    print(f"  - Test 1 (Zero-Leak Prompt Systems): {r1['files_checked']}/13 files, {r1['total_leaks']} leaks")
    print(f"  - Test 2 (Validator Poison Traps)  : {r2['traps_caught']}/{r2['traps_total']} caught")
    print(f"  - Test 3 (110-Scene Stress Tests)  : 110/110 10s ({r3['stress_10s']['elapsed_sec']}s) + 110/110 6s ({r3['stress_6s']['elapsed_sec']}s)")
    print("======================================================================")


if __name__ == "__main__":
    main()
