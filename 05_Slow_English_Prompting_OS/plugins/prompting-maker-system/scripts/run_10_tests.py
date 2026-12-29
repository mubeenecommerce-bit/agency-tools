"""10-Point Senior Agency Verification Suite for Prompting Maker System v2.1 + Progress Report."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
PM_ROOT = SCRIPTS_DIR.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import analyze_breakdowns as ab  # noqa: E402
import compile_veo_studio_queue as comp  # noqa: E402
import error_hub  # noqa: E402
import get_input_chunk as gic  # noqa: E402
import job_store as js  # noqa: E402
import mcp_server as pm_mcp  # noqa: E402
import setup_job as sj  # noqa: E402
import validate_veo_json as val  # noqa: E402
import verify_day  # noqa: E402


def _make_valid_scene(num: int, char_name: str = "Robert", dialogue_text: str = "Good morning! Let us check our plan today.") -> dict:
    dna = (
        "Pixar-Disney 3D animated character with warm detailed facial features, smooth matte clay-like skin, "
        "bright expressive eye catch-lights, natural posture, consistent body height 5ft 10in 178cm, "
        "clean hair volume, realistic fabric folds, soft rim lighting, balanced facial symmetry, "
        "gentle confident smile, warm subsurface skin shading, expressive eyebrows, clean Pixar proportions, "
        "soft rounded cheeks, natural shoulder alignment, crisp studio feature-film 3D CGI textures, "
        "consistent hand anatomy with five fingers, and bright clean studio lighting across every angle."
    )
    assert len(dna.split()) >= 60
    spoken = [{"speaker": char_name, "text": dialogue_text}] if dialogue_text else []
    return {
        "scene_info": {"scene_number": str(num), "scene_title": f"TEST_SCENE_{num:03d}"},
        "global_style_and_safety_lock": {"style": "Pixar 3D feature-film animated CGI, bright warm lighting"},
        "continuity_supervisor_lock": {"active_prop_state": f"{char_name} holds a blue notebook firmly on the table"},
        "characters_setup": {
            "character_list": {
                char_name: {
                    "name": char_name,
                    "canonical_identity_dna": dna,
                    "outfit_dna": "Navy crewneck sweater, crisp white collar, and tailored khaki pants",
                    "full_body_acting_and_blocking": f"Phase 1: {char_name} walks briskly across the sunlit room and opens the notebook with expressive eyes. Phase 2: gestures cheerfully toward the kitchen counter.",
                }
            }
        },
        "four_beat_action_timeline": {
            "beat_1_hook_and_motion": f"{char_name} steps briskly into the bright room holding the notebook",
            "beat_2_slow_english_line_1": f"{char_name} smiles warmly and speaks the first clear line",
            "beat_3_physical_comedy_reset": f"Bruno trots playfully around {char_name}'s knees in excitement",
            "beat_4_payoff_and_line_2": f"{char_name} laughs softly and gives a cheerful thumbs-up pose",
        },
        "environment_and_lighting_director": {"setting": "Bright sunlit suburban kitchen with warm morning light"},
        "camera_and_cinematography_director": {"shot": "35mm medium shot pushing smoothly to 50mm close-up at eye level"},
        "dialogue_and_phonetic_director": {
            "lip_sync_isolation_lock": f"ACTIVE SPEAKER: {char_name} ONLY | SILENT LISTENER: Bruno",
            "spoken_lines": spoken,
        },
        "audio_music_and_sfx_director": {"sfx": "gentle footsteps on wood floor, soft paper flip"},
        "technical_guardrails_and_negatives": {
            "negative_constraints": "standing still, static pose, frozen characters, slow motion drift, photorealistic human"
        },
    }


def run_all() -> None:
    tmp = tempfile.mkdtemp(prefix="pm_10tests_")
    try:
        os.makedirs(os.path.join(tmp, "prompt_systems"), exist_ok=True)
        for pf in os.listdir(PM_ROOT / "prompt_systems"):
            if pf.endswith(".md"):
                shutil.copy2(PM_ROOT / "prompt_systems" / pf, os.path.join(tmp, "prompt_systems", pf))

        # TEST 1: 400 scenes/day x 7 days = 2,800 scenes scale & <50KB UI metadata
        big_day = "\n".join(
            f"Scene {i} — Robert and Scarlett feed Bruno in the garden ({i})\nDialogue: Robert: \"Hello friend {i}!\""
            for i in range(1, 401)
        )
        for d_idx in range(7):
            js.save_draft_day(tmp, 0, d_idx, f"Story {d_idx + 1}: Garden Fun Day {d_idx + 1}\n{big_day}")
        js.save_ui_draft(tmp, {
            "slots": [{
                "channel_key": "robert",
                "days": [
                    {"name": f"Day_{d_idx+1:02d}.txt", "bytes": len(big_day), "scenes": 400, "stories": 2}
                    for d_idx in range(7)
                ],
            }]
        })
        assert len(json.dumps(js.load_ui_draft(tmp))) < 50_000
        big_job = sj.lock_job(
            channel_slots=[{
                "channel_key": "robert",
                "duration_mode": "10",
                "days": [{"name": f"Day_{i+1:02d}.txt", "draft_ref": [0, i]} for i in range(7)],
            }],
            output_root=os.path.join(tmp, "out_400"),
            root_dir=tmp,
        )
        assert big_job["job"]["total_days"] == 7
        assert big_job["job"]["total_scenes_detected"] == 2800
        assert len(big_job["day_commands"]) == 7
        parsed_400 = gic.parse_input_scenes(open(os.path.join(tmp, big_job["job"]["days"][0]["input_file"]), encoding="utf-8").read())
        assert len(parsed_400) == 400 and parsed_400[399]["has_dialogue"] is True
        print("[PASS] Test 01: 400 scenes/day x 7 days (2,800 scenes), chunk parser, & <50KB UI metadata")

        # TEST 2: Day 1 + Day 2 Persistence
        js.save_draft_day(tmp, 0, 0, "DAY_1_ORIGINAL_CONTENT")
        js.save_draft_day(tmp, 0, 1, "DAY_2_NEW_CONTENT")
        assert js.load_draft_day(tmp, 0, 0) == "DAY_1_ORIGINAL_CONTENT"
        assert js.load_draft_day(tmp, 0, 1) == "DAY_2_NEW_CONTENT"
        print("[PASS] Test 02: Day 1 preserved cleanly when Day 2 added")

        # TEST 3: Scene Counting Accuracy
        txt_mix = (
            "Scenes 1-60 Summary\n- Bullet 1\n- Bullet 2\n"
            + "\n".join(f"### **Scene {i}**\nAnna and Daisy cook" for i in range(1, 16))
        )
        assert ab.count_scenes_in_text(txt_mix) == 15
        txt_tbl = "\n".join(f"| {i:03d} | Anna cooks |" for i in range(1, 26))
        assert ab.count_scenes_in_text(txt_tbl) == 25
        print("[PASS] Test 03: Scene counting accurate across markdown headers & tables")

        # TEST 4: Story / Video Counting Accuracy (Resets + STEP 0 STORY headers + Anti-False-Positive)
        txt_resets = "\n".join(f"Scene {i} — Robert talks" for i in range(1, 12)) + "\n" + "\n".join(
            f"Scene {i} — Scarlett talks" for i in range(1, 12)
        )
        assert ab.count_stories_in_text(txt_resets, 22, 60) == 2
        txt_step0 = "\n".join(
            f"STEP 0 — STORY WARDROBE & PROP MASTER LOCK (STORY {st}: SCENES {(st-1)*60+1}-{st*60})\n"
            f"Video 6s clip note\n"
            + "\n".join(f"Scene {sc} — Baby Henry laughs" for sc in range((st - 1) * 60 + 1, st * 60 + 1))
            for st in range(1, 5)
        )
        assert ab.count_scenes_in_text(txt_step0) == 240
        assert ab.count_stories_in_text(txt_step0, 240, 60) == 4, f"Got {ab.count_stories_in_text(txt_step0, 240, 60)}"
        print("[PASS] Test 04: Story counting accurate on Scene 1 resets, STEP 0 headers & Video 6s anti-false-positive")

        # TEST 5: Channel Auto-Detection Disambiguation
        samples = {
            "robert": "Robert and Scarlett feed Bruno the dog while Steve smiles",
            "anna_chen": "Anna Chen, Daisy, Sophie and Leo Chen bake muffins",
            "miller_baby": "Baby Henry hugs Mr. Waffles with Olivia and Daniel",
            "miller_vs_vance": "Victor Vance and Zoe Vance challenge Maya Miller at Starlight Academy",
            "miller_good_vs_bad": "Good choice vs bad choice in this Miller Good vs Bad episode",
            "tony_baby": "Baby Leo in a fox onesie says yayaya with Tony and Scarlet",
            "passion_watson": "Watson family Charlie and Lilly play with Ben and Amy",
            "jack": "Jack Jackson looks out from the Manhattan penthouse near Central Park",
            "carter": "Michael Carter and Isabella sail their Miami yacht",
            "husky_police": "Officer Husky drives the police patrol car with siren flashing",
        }
        for expected_key, text in samples.items():
            det, _, _ = ab.detect_channel(f"Scene 1: {text}")
            assert det == expected_key, f"Expected {expected_key}, got {det}"
        assert ab.detect_channel("Scene 1: Astronaut Zara explores Mars crater")[0] == "custom"
        print("[PASS] Test 05: All 10 preset channels + custom fallback disambiguated cleanly")

        # TEST 6: Isolated Parallel Chats + Cast Lock + Prompt Snapshots
        custom_out_r = os.path.join(tmp, "Custom_Robert_Out")
        custom_out_a = os.path.join(tmp, "Custom_Anna_Out")
        j_rob = sj.lock_job(
            channel_slots=[{"channel_key": "robert", "duration_mode": "10", "days": [
                {"name": "D1.txt", "content": 'Story 1: Morning Help\nScene 1 — Robert\nDialogue: Robert: "Good morning Bruno!"\nScene 2 — Bruno\nDialogue: Robert: "Let us go!"'},
                {"name": "D2.txt", "content": 'Story 1: Park Day\nScene 1 — Scarlett\nDialogue: Scarlett: "Look at the flowers!"\nScene 2 — Steve'},
            ]}],
            output_root=custom_out_r,
            root_dir=tmp,
        )
        j_ann = sj.lock_job(
            channel_slots=[{"channel_key": "anna_chen", "duration_mode": "8", "days": [
                {"name": "D1.txt", "content": "Story 1\nScene 1 — Anna Chen\nScene 2 — Daisy"},
                {"name": "D2.txt", "content": "Story 1\nScene 1 — Sophie\nScene 2 — Leo Chen"},
            ]}],
            output_root=custom_out_a,
            root_dir=tmp,
        )
        assert j_rob["job_id"] != j_ann["job_id"]
        assert os.path.isfile(os.path.join(tmp, "workspace", "jobs", j_rob["job_id"], "cast_lock.json"))
        assert os.path.isfile(os.path.join(tmp, "workspace", "jobs", j_rob["job_id"], "locked_prompts", "robert_family_10s_120.md"))
        assert "Zoe Vance" in j_rob["cast_lock"]["forbidden_foreign_cast"]
        assert custom_out_r in j_rob["command_standard"]
        print("[PASS] Test 06: Isolated Robert vs Anna parallel jobs, cast_lock.json & prompt snapshots")

        # TEST 7: Strict Grounding Validator (Blocks Missing Dialogue, Wrong Family, Short DNA, Short Stub)
        bad_dir = os.path.join(tmp, j_rob["job"]["days"][1]["staging_scenes_dir"])
        rob_in_d1 = os.path.join(tmp, j_rob["job"]["days"][0]["input_file"])
        # 7a) Missing dialogue must FAIL
        no_dlg = _make_valid_scene(1, "Robert", dialogue_text="")
        with open(os.path.join(bad_dir, "scene_001.json"), "w", encoding="utf-8") as f:
            json.dump(no_dlg, f)
        v_nodlg = val.validate_directory(bad_dir, clip_seconds=10, input_file=rob_in_d1, cast_lock=j_rob["cast_lock"])
        assert not v_nodlg["ok"] and not v_nodlg["dialogue_ok"], v_nodlg
        # 7b) Wrong family ('Zoe Vance' inside Robert job) must FAIL
        wrong_fam = _make_valid_scene(1, "Zoe Vance", dialogue_text="Hello there!")
        with open(os.path.join(bad_dir, "scene_001.json"), "w", encoding="utf-8") as f:
            json.dump(wrong_fam, f)
        v_wf = val.validate_directory(bad_dir, clip_seconds=10, input_file=rob_in_d1, cast_lock=j_rob["cast_lock"])
        assert not v_wf["ok"] and not v_wf["family_lock_ok"], v_wf
        # 7c) Shortened 25-word DNA must FAIL even in 10s Omni!
        short_dna = _make_valid_scene(1, "Robert", dialogue_text="Hello there!")
        short_dna["characters_setup"]["character_list"]["Robert"]["canonical_identity_dna"] = " ".join(["word"] * 25)
        with open(os.path.join(bad_dir, "scene_001.json"), "w", encoding="utf-8") as f:
            json.dump(short_dna, f)
        v_sd = val.validate_directory(bad_dir, clip_seconds=10)
        assert not v_sd["ok"] and not v_sd["dna_ok"], v_sd
        print("[PASS] Test 07: Strict validator blocks missing dialogue, wrong family, and shortened DNA")

        # TEST 8: Atomic Compile + Per-Story Receipt + Input Script Copy
        st_rob = os.path.join(tmp, j_rob["job"]["days"][0]["staging_scenes_dir"])
        for n in (1, 2):
            with open(os.path.join(st_rob, f"scene_{n:03d}.json"), "w", encoding="utf-8") as f:
                json.dump(_make_valid_scene(n, "Robert", "Good morning Bruno!"), f)
        v_ok = val.validate_directory(st_rob, expected=2, clip_seconds=10, input_file=rob_in_d1, cast_lock=j_rob["cast_lock"])
        assert v_ok["ok"], v_ok
        c_res = comp.compile_day(j_rob["job"], 1, root_dir=tmp)
        assert os.path.isfile(c_res["queue_path"])
        assert os.path.isfile(c_res["summary_path"])
        assert os.path.isfile(c_res["input_script_path"])
        assert len(c_res["story_breakdown"]) >= 1
        rec = js.record_completed_day(tmp, j_rob["job"], c_res)
        assert rec["dialogue_ok"] and rec["family_lock_ok"] and os.path.isfile(rec["input_script_path"])
        print("[PASS] Test 08: Atomic compile, Day_XX_Input_Script.txt copy & per-story history receipt verified")

        # TEST 9: Numeric Sorting (99 < 100 < 400 < 1000) & Error Hub Classification
        sort_dir = os.path.join(tmp, "sort_test")
        os.makedirs(sort_dir, exist_ok=True)
        for n in (1000, 400, 100, 99, 1):
            open(os.path.join(sort_dir, f"scene_{n:03d}.json"), "w", encoding="utf-8").write("{}")
        ordered = [os.path.basename(p) for p in val.sort_scene_files(
            [os.path.join(sort_dir, f) for f in os.listdir(sort_dir)]
        )]
        assert ordered == ["scene_001.json", "scene_099.json", "scene_100.json", "scene_400.json", "scene_1000.json"]
        assert error_hub.classify_error("DNA only 25 words") == "VALIDATION_DNA_SHORT"
        print("[PASS] Test 09: Numeric scene sorting (1..1000) & error classification verified")

        # TEST 10: Both MCP Servers Live Contract
        pm_tools = {t.name for t in pm_mcp.mcp._tool_manager.list_tools()}
        assert {"open_prompting_maker", "save_draft_day", "load_draft_day", "inspect_locked_job", "setup_veo_job"}.issubset(pm_tools)
        assert "familyImageCheck" in pm_mcp.app_html()
        pr_root = Path.home() / ".gemini" / "config" / "plugins" / "progress-report"
        spec = importlib.util.spec_from_file_location("pr_mcp_mod", str(pr_root / "scripts" / "mcp_server.py"))
        pr_mcp = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(pr_mcp)
        assert "input_script_path" in pr_mcp.app_html()
        assert len(json.dumps(pm_mcp.open_prompting_maker().structured_content)) < 500_000
        assert len(json.dumps(pr_mcp.open_progress_report().structured_content)) < 500_000
        print("[PASS] Test 10: Both MCP servers (PM & PR) & rich GUI contracts verified")

        # TEST 11: Chunked Draft Key Save, Error Deduplication & Multi-Channel Per-Day Cast Lock
        dk = "dk_test_chunk"
        js.save_draft_day(tmp, 0, 0, "Story 1: Test\nScene 1 — Robert\n", append=False, draft_key=dk)
        js.save_draft_day(tmp, 0, 0, "Scene 2 — Scarlett\n", append=True, draft_key=dk)
        assert "Scene 2" in js.load_draft_day(tmp, 0, 0, draft_key=dk)
        multi = sj.lock_job(
            channel_slots=[
                {"channel_key": "robert", "duration_mode": "10", "days": [{"name": "D1.txt", "draft_key": dk}]},
                {"channel_key": "miller_baby", "duration_mode": "6", "days": [{"name": "D1.txt", "content": "Scene 1 — Baby Henry hugs Mr. Waffles"}]},
            ],
            output_root=os.path.join(tmp, "out_multi"),
            root_dir=tmp,
        )
        assert "Baby Henry" in multi["cast_lock"]["per_day"]["1"]["forbidden_foreign_cast"]
        assert "Zoe Vance" in multi["cast_lock"]["per_day"]["2"]["forbidden_foreign_cast"]
        error_hub.log_error(tmp, "Scene breakdown content khali hai.", source="setup_veo_job")
        error_hub.log_error(tmp, "Scene breakdown content khali hai.", source="launch")
        errs = error_hub.read_errors(tmp)
        assert len(errs) == 1 and errs[0]["occurrences"] == 2
        error_hub.resolve_error(tmp, errs[0]["id"], code="EMPTY_BREAKDOWN", raw_message="Scene breakdown content khali hai.")
        assert len(error_hub.read_errors(tmp)) == 0
        print("[PASS] Test 11: Chunked draft_key save, per-day cast lock & error deduplication verified")

        # TEST 12: 26-Point Pre-Delivery Audit Block MUST NOT Inflate 240 Scenes to 293/296
        scenes_240_with_audit = (
            "Story 5 — Morning Routine\n"
            + "\n".join(
                f"Scene {i} — Baby Henry plays with Mr. Waffles\nDialogue: Olivia: \"Good job Henry {i}!\""
                for i in range(1, 241)
            )
            + "\n============================================\n"
            + "[SCENES 1 TO 240] — 26-POINT PRE-DELIVERY AUDIT — COMPLETE VIDEO 8\n"
            + "(SCENES 1 TO 240)\n"
            + "[x] Dialogue Cap & Grammar: Every speaking scene across Scenes 1-240 is 6 to 11 words\n"
            + "[x] Cold-Open & 4-Beat Danger Physics: All four stories open at Scene 1/61/121/181\n"
            + "\n".join(f"{k}. Audit verification item {k} checked for Scenes 1-240." for k in range(1, 27))
            + "\nScene 240 Whiteboard Finale summary note checked.\n"
        )
        rep_audit = verify_day.analyze_day_text(scenes_240_with_audit)
        assert rep_audit["total_scene_headers"] == 240, f"Expected 240, got {rep_audit['total_scene_headers']}"
        assert not rep_audit["gaps"] and not rep_audit["duplicates"], rep_audit
        assert ab.count_scenes_in_text(scenes_240_with_audit) == 240
        parsed_240 = gic.parse_input_scenes(scenes_240_with_audit)
        assert len(parsed_240) == 240, f"Expected 240 parsed scenes, got {len(parsed_240)}"
        assert "26-POINT PRE-DELIVERY AUDIT" not in parsed_240[239]["text"]
        print("[PASS] Test 12: 26-Point Pre-Delivery Audit ignored cleanly (exact 240 scenes, zero 296 inflation)")

        # TEST 13: Per-Story Reset (4x60 = 240) + Gap & Duplicate Line Detection
        reset_240 = "\n".join(
            f"Story {st} — Fun Day\n" + "\n".join(f"Scene {sc} — Baby Henry smiles" for sc in range(1, 61))
            for st in range(1, 5)
        )
        rep_reset = verify_day.analyze_day_text(reset_240)
        assert rep_reset["total_scene_headers"] == 240
        assert rep_reset["numbering_mode"] == "per_story_reset"
        assert not rep_reset["gaps"] and not rep_reset["duplicates"], rep_reset

        gappy_txt = "Scene 1 — Robert\nScene 2 — Scarlett\nScene 4 — Bruno\nScene 4 — Steve\n"
        rep_gap = verify_day.analyze_day_text(gappy_txt)
        assert [g["missing_scene"] for g in rep_gap["gaps"]] == [3]
        assert rep_gap["duplicates"][0]["scene"] == 4 and rep_gap["duplicates"][0]["lines"] == [3, 4]
        print("[PASS] Test 13: Per-story Scene 1..60 resets & exact line-number gap/duplicate detection verified")

        # TEST 14: No Auto Day-Split + Duplicate Day Guard + Verified Lock + v3.0 MCP Tools & HTML DOM
        big_single_day = "\n".join(f"Scene {i} — Robert talks to Bruno" for i in range(1, 241))
        no_split_job = sj.lock_job(
            channel_slots=[{"channel_key": "robert", "duration_mode": "10", "script_text": big_single_day}],
            output_root=os.path.join(tmp, "out_nosplit"),
            root_dir=tmp,
        )
        assert no_split_job["job"]["total_days"] == 1, f"Must NOT auto-split Day 1! Got {no_split_job['job']['total_days']}"
        assert no_split_job["job"]["total_scenes_detected"] == 240
        assert "verify_day.py" in no_split_job["command_standard"]

        # Duplicate Day 1 == Day 2 must be blocked
        dup_err_raised = False
        try:
            sj.lock_job(
                channel_slots=[{
                    "channel_key": "robert",
                    "duration_mode": "10",
                    "days": [
                        {"name": "D1.txt", "content": "Scene 1 — Robert\nScene 2 — Scarlett\n"},
                        {"name": "D2.txt", "content": "Scene 1 — Robert\nScene 2 — Scarlett\n"},
                    ],
                }],
                output_root=os.path.join(tmp, "out_dup"),
                root_dir=tmp,
            )
        except ValueError as ve:
            dup_err_raised = "Duplicate script detected" in str(ve)
        assert dup_err_raised, "Duplicate Day script must raise ValueError"

        # Zero-API Studio settings & 2-GUI tools check
        st_saved = js.save_studio_settings(tmp, output_root=os.path.join(tmp, "out_set"), require_family_image=False, allow_custom_count=True)
        assert st_saved["require_family_image"] is False and "model" not in st_saved

        assert {
            "save_studio_settings",
            "save_raw_day",
            "reset_studio_draft",
            "scan_job_progress",
            "launch_job_in_chat",
            "open_days_breakdown",
            "get_days_breakdown_state",
        }.issubset(pm_tools)
        assert "test_gemini_api" not in pm_tools and "verify_day_gemini" not in pm_tools

        html_v4 = pm_mcp.app_html()
        for dom_id in ("launch", "reset", "saveSettingsBtn", "familyImageCheck", "chatFallbackBox", "refreshProgBtn", "runThisChatBtn", "runNewChatBtn"):
            assert dom_id in html_v4, f"Missing DOM id {dom_id} in chat_studio.html"
        assert "apiSetupBanner" not in html_v4 and "verify_day_gemini" not in html_v4

        html_bd = pm_mcp.app_breakdown_html()
        for dom_id in ("kDays", "kStories", "kScenes", "kIssues", "daysList", "startBtn", "fixStartBtn"):
            assert dom_id in html_bd, f"Missing DOM id {dom_id} in days_breakdown.html"

        # Test Days Breakdown report on real locked job (including channel mismatch + missing scene check)
        orig_root = pm_mcp.STUDIO_ROOT
        try:
            pm_mcp.STUDIO_ROOT = Path(tmp)
            bd_rep = pm_mcp._build_days_breakdown_report(j_rob["job_file"])
            assert bd_rep["total_days"] == 2 and bd_rep["total_scenes"] == 4, bd_rep
            assert bd_rep["days"][0]["channel_match_ok"] is True
            assert "open_days_breakdown" in no_split_job["command_standard"]

            # Test channel mismatch + missing scene detection in GUI 2 report
            mismatch_job = sj.lock_job(
                channel_slots=[{
                    "channel_key": "robert",
                    "duration_mode": "10",
                    "days": [{"name": "D1.txt", "content": "Story 1\nScene 1 — Baby Henry hugs Mr. Waffles with Olivia and Daniel\nScene 3 — Baby Henry laughs"}],
                }],
                output_root=os.path.join(tmp, "out_mis"),
                root_dir=tmp,
            )
            bd_mis = pm_mcp._build_days_breakdown_report(mismatch_job["job_file"])
            assert bd_mis["channel_all_match"] is False and bd_mis["total_missing"] == 1, bd_mis
        finally:
            pm_mcp.STUDIO_ROOT = orig_root
        print("[PASS] Test 14: Zero auto-split, SHA-256 guard, Zero-API 2-GUI tools & Days Breakdown verified")

        # TEST 15: Clean Cast Lock (from verified JSON), Preset Prompt Guard, Idempotent Lock, & Progress Report Stall/Resume
        mgb_day = "Story 1 — Community Debate\n" + "\n".join(f"Scene {i} — Maya Miller and Zoe Vance debate" for i in range(1, 121))
        mgb_verified = {
            "stories_count": 2,
            "real_scene_count": 120,
            "characters": ["Maya Miller", "Clara Miller", "Zoe Vance", "Ruby Vance", "David Miller", "Leo Miller", "Victor Vance", "Max Vance"],
            "outfits": ["Maya Miller: Signature Everyday"],
            "hash": hashlib.sha256(mgb_day.encode("utf-8")).hexdigest(),
        }
        j1 = sj.lock_job(
            channel_slots=[{
                "channel_key": "miller_good_vs_bad",
                "duration_mode": "10",
                "days": [{"name": "Day_01.txt", "content": mgb_day, "verified": mgb_verified}],
            }],
            custom_prompt_text="# CUSTOM CHANNEL — VEO 3 & GOOGLE OMNI CANON\n### MAIN CHARACTER 1\n[Name]",
            output_root=os.path.join(tmp, "out_mgb"),
            root_dir=tmp,
        )
        assert j1["job"]["prompt_system_file"] == "prompt_systems/miller_good_vs_bad_10s_120.md", j1["job"]["prompt_system_file"]
        assert j1["job"]["clip_seconds"] == 10
        core_cast = j1["cast_lock"]["allowed_core_cast"]
        assert "Maya Miller" in core_cast and "Victor Vance" in core_cast
        assert "MAIN CHARACTER 1" not in core_cast and "@Millerfamilyenglishtv" not in core_cast
        assert j1["command_standard"].startswith(f"[JOB {j1['job_id']}]")
        assert "update_job_progress" in j1["command_standard"]

        # Re-locking identical Day/Channel/Clip/Root MUST reuse existing active job (1 Lock = 1 Job)
        j2 = sj.lock_job(
            channel_slots=[{
                "channel_key": "miller_good_vs_bad",
                "duration_mode": "10",
                "days": [{"name": "Day_01.txt", "content": mgb_day, "verified": mgb_verified}],
            }],
            output_root=os.path.join(tmp, "out_mgb"),
            root_dir=tmp,
        )
        assert j2["reused"] is True and j2["job_id"] == j1["job_id"], "Duplicate lock must reuse existing active job!"

        # Progress Report contract: launch_resume_chat, syncBadge, stalled warning
        pr_tools = {t.name for t in pr_mcp.mcp._tool_manager.list_tools()}
        assert "launch_resume_chat" in pr_tools
        pr_html = pr_mcp.app_html()
        assert "syncBadge" in pr_html and "resume-chat" in pr_html
        print("[PASS] Test 15: Clean Cast Lock, Preset Prompt Guard, 1-Lock=1-Job, [JOB] Prefix & Progress Report v2 verified")

        # TEST 16: v6.0 Universal 10s Body (3 Clusters + Zero-Leak + Anti-Repeat Acoustic Fill)
        def _make_v6_scene(num: int, char1: str, char2: str, line1: str, line2: str, mode: str) -> dict:
            vdna = (
                "Pixar-Disney 3D animated character with smooth matte clay-like skin, warm subsurface glow, "
                "bright expressive eyes with dual catch-lights, soft rounded cheeks, neat signature hair, "
                "natural posture, and clean proportions with five fingers per hand."
            )
            outfit = (
                "Solid bright cobalt-blue cotton crewneck t-shirt, crisp dark-indigo shorts, "
                "clean white crew socks, and red slip-on canvas sneakers. [STATE: Clean]"
            )
            spoken = []
            if line1:
                spoken.append({"speaker": char1, "placement": "Early in first half", "acoustic_voice_tag": "Warm clear expressive voice, relaxed pace", "text": line1})
            if line2:
                spoken.append({"speaker": char2, "placement": "Right after midpoint cut", "acoustic_voice_tag": "Warm calm friendly voice, relaxed pace", "text": line2})
            return {
                "scene_info": {"scene_number": f"Scene {num:02d}", "scene_title": f"V6_TEST_{num:02d}"},
                "style_and_frame_lock": "Stylized Pixar-Disney 3D animation, smooth matte skin, bright eyes, single full-bleed widescreen frame.",
                "timeline_and_motion": {
                    "duration": "10 seconds continuous animated scene",
                    "pacing_mode": mode,
                    "half_1_action": f"{char1} strides briskly toward the kitchen table carrying a bright blue bowl.",
                    "mid_clip_shift": f"Clean angle cut at midpoint as {char2} steps forward reacting to the wobbling bowl.",
                    "half_2_payoff": f"{char2} catches the bowl safely with both hands and smiles warmly toward {char1}.",
                },
                "camera_direction": {
                    "shot_plan": "Medium three-quarter tracking shot in first half, cutting cleanly at midpoint to reverse over-the-shoulder close-up.",
                    "eye_line_and_grounding": f"{char1} looks screen-right at {char2}; feet planted solidly on floor.",
                },
                "characters": {
                    "count_and_relative_scale": f"2 foreground characters; {char1} and {char2} balanced in frame.",
                    "cast": [
                        {"name": char1, "role": "PRIMARY_ACTIVE", "visual_dna": vdna, "outfit_and_state": outfit, "acting_and_blocking": "Strides in briskly, gestures toward bowl, and raises eyebrows."},
                        {"name": char2, "role": "SUPPORTING_ACTIVE", "visual_dna": vdna, "outfit_and_state": outfit, "acting_and_blocking": "Reacts with wide eyes, closed-mouth smile while listening, then steps forward."},
                    ],
                },
                "setting_and_lighting": {
                    "environment": "Bright sunny suburban family kitchen with clean wooden table and softly blurred window garden.",
                    "lighting_and_mood": "Bright warm morning daylight with soft golden rim highlight on hero.",
                },
                "props_and_continuity": {
                    "entry_continuity": "Continues smoothly from previous hallway step into the kitchen.",
                    "hero_prop_physics": "Exactly ONE glossy blue ceramic mixing bowl resting on a plain blank wooden table.",
                },
                "audio_and_dialogue": {
                    "speaker_control": f"First half {char1} speaks while {char2} keeps lips closed; second half {char2} replies.",
                    "spoken_lines": spoken,
                    "non_speech_acoustic_fill": "Crisp sneaker steps on wood, ceramic bowl wobble clatter at midpoint, playful giggle and soft sigh.",
                    "music_and_ambience": "Light playful acoustic score ducking gently under speech with subtle morning birdsong.",
                },
                "negative_guardrails": "standing still, static pose, frozen characters, slow-motion drift, repeating dialogue, audio loop, duplicate props, on-screen text, subtitles",
            }

        v6_dir = os.path.join(tmp, "v6_test_scenes")
        os.makedirs(v6_dir, exist_ok=True)
        # 1) Good vs Bad (18w <= 22w cap)
        gvb_s = _make_v6_scene(1, "Zoe Vance", "Maya Miller", "Stop talking and carry all my heavy bags right now!", "I am a trainee here, not your personal servant.", "PING_PONG_CLASH")
        with open(os.path.join(v6_dir, "scene_001.json"), "w", encoding="utf-8") as f:
            json.dump(gvb_s, f)
        res_gvb = val.validate_directory(v6_dir, expected=1, clip_seconds=10, channel_key="miller_good_vs_bad")
        assert res_gvb["ok"] and not res_gvb["over_11"], res_gvb

        # 2) Leak & Silence blocker check
        bad_v6 = _make_v6_scene(1, "Robert", "Scarlett", "HAHAHA look at my scarf!", "Let us fix it fast.", "DUAL_BURST")
        bad_v6["setting_and_lighting"]["environment"] = "Bright Micro-Zone 2C kitchen with 50mm f/2.8 and 4800K lighting."
        bad_v6["audio_and_dialogue"]["non_speech_acoustic_fill"] = "Zero dialogue in this gap."
        with open(os.path.join(v6_dir, "scene_001.json"), "w", encoding="utf-8") as f:
            json.dump(bad_v6, f)
        res_bad_v6 = val.validate_directory(v6_dir, expected=1, clip_seconds=10, channel_key="robert")
        assert not res_bad_v6["ok"] and len(res_bad_v6["errors"]) >= 3, res_bad_v6
        print("[PASS] Test 16: v6.0 10s Universal Body, cluster caps, Zero-Leak & non_speech_acoustic_fill verified")

        print("\nALL 16 SENIOR AGENCY VERIFICATION TESTS PASSED 100%!")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    run_all()
