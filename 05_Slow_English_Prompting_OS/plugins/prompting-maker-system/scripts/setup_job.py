import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import analyze_breakdowns as analyzer  # noqa: E402
import job_store  # noqa: E402
import verify_day  # noqa: E402


def slugify(text: str, fallback: str = "Custom_Channel") -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "_", (text or "").strip()).strip("_")
    return cleaned or fallback


def _resolve_slot_config(
    channel_key: str,
    custom_channel_name: str,
    prompt_file: str,
    custom_prompt_text: str,
    clip_seconds: int,
    duration_mode: str,
    stories_per_day: int,
    script_text: str,
    root_dir: str,
) -> dict:
    eff_key = channel_key
    if eff_key == "auto":
        det_key, _, _ = analyzer.detect_channel(script_text, custom_channel_name)
        eff_key = det_key

    if eff_key in analyzer.CHANNELS_CONFIG and eff_key != "custom":
        cfg = dict(analyzer.CHANNELS_CONFIG[eff_key])
    else:
        cname = (custom_channel_name or "Custom Channel").strip()
        cfg = {
            "label": f"{cname} (Custom · {clip_seconds}s)",
            "folder_name": slugify(cname, "Custom_Channel"),
            "prompt_file": "prompt_systems/CUSTOM_CHANNEL_TEMPLATE.md",
            "scenes_per_day": 120,
            "stories_per_day": stories_per_day or 2,
            "scenes_per_story": 60,
            "clip_seconds": int(clip_seconds or 10),
            "engine_note": f"Custom Channel ({clip_seconds}s clips)",
        }

    if custom_channel_name and custom_channel_name.strip() and eff_key == "custom":
        cfg["folder_name"] = slugify(custom_channel_name, cfg["folder_name"])
        cfg["label"] = f"{custom_channel_name.strip()} ({int(clip_seconds or cfg['clip_seconds'])}s)"

    dmode = str(duration_mode or "auto").strip().lower()
    if dmode in ("6", "8", "9", "10"):
        cfg["clip_seconds"] = int(dmode)
    else:
        hint_sec = analyzer.detect_duration_hint(script_text + "\n" + (custom_prompt_text or ""))
        if hint_sec in (6, 8, 9, 10):
            cfg["clip_seconds"] = hint_sec
        elif clip_seconds in (6, 8, 9, 10) and eff_key == "custom":
            cfg["clip_seconds"] = int(clip_seconds)

    resolved_sec = int(cfg["clip_seconds"])
    cfg["scenes_per_day"] = 240 if resolved_sec == 6 else 120
    if not stories_per_day:
        cfg["stories_per_day"] = 4 if resolved_sec == 6 else 2

    if resolved_sec == 10:
        template_mode = "master_10s_omni"
        template_file = "prompt_systems/MASTER_10S_OMNI_1_2_TEMPLATE.md"
    elif resolved_sec in (8, 9):
        template_mode = "omni_8_9s"
        template_file = "prompt_systems/MASTER_10S_OMNI_1_2_TEMPLATE.md"
    else:
        template_mode = "classic_6s_flow"
        template_file = ""

    selected_prompt_file = prompt_file or cfg["prompt_file"]
    if eff_key != "custom" and eff_key in analyzer.CHANNELS_CONFIG and not prompt_file:
        selected_prompt_file = analyzer.CHANNELS_CONFIG[eff_key]["prompt_file"]

    # Never overwrite a preset channel's .md with Custom Channel boilerplate
    if eff_key == "custom" and custom_prompt_text and custom_prompt_text.strip():
        trimmed_custom = custom_prompt_text.strip()
        is_boilerplate = trimmed_custom.startswith("# CUSTOM CHANNEL — VEO 3 & GOOGLE OMNI CANON") and "[Name]" in trimmed_custom
        base_prompt_abs = os.path.join(root_dir, selected_prompt_file)
        same_as_preset = False
        if os.path.exists(base_prompt_abs):
            try:
                with open(base_prompt_abs, "r", encoding="utf-8", errors="ignore") as bf:
                    same_as_preset = bf.read().strip() == trimmed_custom
            except Exception:
                same_as_preset = False

        if not same_as_preset and not is_boilerplate:
            prompt_slug = slugify(custom_channel_name or cfg["folder_name"], "custom_channel").lower()
            rel_prompt = f"prompt_systems/custom_{prompt_slug}.md"
            abs_prompt = os.path.join(root_dir, rel_prompt)
            os.makedirs(os.path.dirname(abs_prompt), exist_ok=True)
            with open(abs_prompt, "w", encoding="utf-8") as pf:
                pf.write(trimmed_custom + "\n")
            selected_prompt_file = rel_prompt

    return {
        "channel_key": eff_key,
        "cfg": cfg,
        "resolved_sec": resolved_sec,
        "template_mode": template_mode,
        "template_file": template_file,
        "prompt_system_file": selected_prompt_file,
    }


_NON_CHAR_HEADINGS = {
    "main character 1",
    "main character 2",
    "main character 3",
    "main",
    "character 1",
    "character 2",
    "character",
    "primary setting",
    "negative constraints",
    "environment",
    "universal production",
    "story closet",
    "wardrobe",
}

_NON_CHAR_KEYWORDS = {
    "miller baby",
    "miller good vs bad",
    "good vs bad",
    "good vs. bad",
    "miller vs. vance",
    "miller vs vance",
    "millerfamilyenglishtv",
    "@millerfamilyenglishtv",
    "bad choice",
    "good choice",
    "bad twin",
    "good twin",
    "grand palm",
    "starlight academy",
    "tony baby",
    "robert family",
    "watson family",
    "passion watson",
    "passion / watson",
    "anna chen",
    "anna / chen",
    "chen family",
    "jack family",
    "carter family",
    "husky police",
    "fox onesie",
    "yayaya",
    "tortoiseshell",
    "manhattan",
    "penthouse",
    "central park",
    "polynesian",
    "miami",
    "yacht",
    "patrol",
    "siren",
    "police car",
    "rescue pup",
    "miami mansion",
    "manhattan penthouse",
}


def _is_valid_cast_name(name: str) -> bool:
    s = re.sub(r"\s+", " ", (name or "").strip())
    if not s or len(s) < 2 or len(s) > 40:
        return False
    low = s.lower()
    if low.startswith("@") or low in _NON_CHAR_HEADINGS or low in _NON_CHAR_KEYWORDS:
        return False
    if any(low.startswith(p) for p in ("main character", "character ", "step ", "tier ", "story ", "video ", "scene ")):
        return False
    return True


def _extract_cast_lock(
    channel_key: str,
    prompt_file: str,
    root_dir: str,
    combined_input: str = "",
    verified_chars: list[str] | None = None,
    verified_outfits: list[str] | None = None,
) -> dict:
    """Build strict Per-Channel Family Lock using Gemini-verified cast + real .md cast (never template placeholders)."""
    allowed_names: list[str] = []

    # 1. Priority #1: Gemini-verified characters from day_XX_verified.json
    for vc in (verified_chars or []):
        clean_vc = re.sub(r"\([^)]*\)", "", str(vc)).strip()
        if _is_valid_cast_name(clean_vc):
            allowed_names.append(clean_vc)

    # 2. Priority #2: Real character headings & Family Lock line from locked prompt .md
    if prompt_file:
        p_abs = os.path.join(root_dir, prompt_file)
        if os.path.isfile(p_abs):
            try:
                ptxt = open(p_abs, "r", encoding="utf-8", errors="ignore").read()
                for m in re.finditer(r"(?m)^###\s+([A-Z][A-Za-z0-9\s().'-]+?)(?:\s*\(|$)", ptxt):
                    raw_n = re.sub(r"\([^)]*\)", "", m.group(1)).strip()
                    if _is_valid_cast_name(raw_n):
                        allowed_names.append(raw_n)
                fl_m = re.search(r"(?im)^\s*-\s*\*\*Family Lock:\*\*\s*(.+)$", ptxt)
                if fl_m:
                    for part in re.split(r"[,|]", fl_m.group(1)):
                        cleaned = re.sub(r"\([^)]*\)", "", part).strip()
                        if _is_valid_cast_name(cleaned):
                            allowed_names.append(cleaned)
            except Exception:
                pass

    cfg = analyzer.CHANNELS_CONFIG.get(channel_key, {})
    allowed_set_low = {a.lower() for a in allowed_names}
    input_low = (combined_input or "").lower()

    # Signature foreign characters from OTHER channels (only forbid if not in this channel/input)
    foreign_signatures = {
        "miller_baby": ["Baby Henry", "Mr. Waffles", "Olivia Miller", "Daniel Miller"],
        "miller_good_vs_bad": ["Victor Vance", "Ruby Vance", "Zoe Vance", "Max Vance", "Clara Miller", "Maya Miller", "David Miller", "Leo Miller"],
        "miller_vs_vance": ["Victor Vance", "Ruby Vance", "Zoe Vance", "Max Vance", "Clara Miller", "Maya Miller", "David Miller", "Leo Miller"],
        "tony_baby": ["Baby Leo", "Scarlet Tony", "Tony Baby"],
        "robert": ["Scarlett Robert", "Steve Robert", "Bruno"],
        "passion_watson": ["Watson", "Charlie", "Lilly"],
        "anna_chen": ["Anna Chen", "Leo Chen", "Daisy Chen", "Sophie Chen"],
        "jack": ["Jack Jackson", "Emma Jack", "Lily Jack", "Noah Jack"],
        "carter": ["Michael Carter", "Isabella Carter", "Grace Carter", "Noah Carter"],
        "husky_police": ["Officer Husky", "Husky Police"],
    }
    shared_miller_adult = {"miller_vs_vance", "miller_good_vs_bad"}
    forbidden: list[str] = []
    for k, names in foreign_signatures.items():
        if k == channel_key or (k in shared_miller_adult and channel_key in shared_miller_adult):
            continue
        for nm in names:
            if nm.lower() not in allowed_set_low and nm.lower() not in input_low:
                forbidden.append(nm)

    # Deduplicate preserving order
    seen_a: set[str] = set()
    uniq_allowed = []
    for x in allowed_names:
        xl = x.lower()
        if xl not in seen_a:
            seen_a.add(xl)
            uniq_allowed.append(x)

    return {
        "channel_key": channel_key,
        "channel_folder": cfg.get("folder_name", channel_key),
        "allowed_core_cast": uniq_allowed,
        "verified_outfits": list(verified_outfits or []),
        "forbidden_foreign_cast": sorted(set(forbidden)),
    }


def _default_safe_output_root(root_dir: str) -> str:
    docs = os.path.join(os.path.expanduser("~"), "Documents")
    if os.path.isdir(docs):
        return os.path.join(docs, "Prompting_Maker_Output")
    return os.path.join(root_dir, "default_output")


def _build_prompt_receipt(job: dict, cast_lock: dict, root_dir: str) -> dict:
    job_id = job["job_id"]
    job_file_rel = job["job_file"]
    job_abs_path = os.path.join(root_dir, job_file_rel)
    out_root = job.get("output_root", "")
    days_spec = job.get("days", [])
    require_family_image = bool(job.get("require_family_image", True))
    verification_manifest = job.get("verification_manifest", [])

    per_day_summary = "; ".join(
        f"Day {d['day_number']:02d}={d['channel_folder']} Day{d['channel_day_number']} ({d['scenes_detected']}sc/{d['clip_seconds']}s)"
        for d in days_spec
    )
    prompt_files_used = sorted({d["prompt_system_file"] for d in days_spec if d.get("prompt_system_file")})
    tpl_files_used = sorted({d["template_file"] for d in days_spec if d.get("template_file")})
    tpl_part = f" + {', '.join(tpl_files_used)}" if tpl_files_used else ""

    family_gate_note = (
        "PRE-PRODUCTION FAMILY STANDING CHECK (MANDATORY BEFORE SCENE 1): "
        "Before generating any scene JSON, read cast_lock.json + the locked prompt .md + Day 1 input, register any new non-family characters, "
        "and generate ONE Family Standing Reference Image using `image-generator` (all main family characters standing together side-by-side at exact relative heights in their Story Closet outfits, Pixar-Disney 3D CGI; if 429 quota hits, run `python scripts/generate_free_storyboard.py --job " + job_file_rel + "` for 0-quota fallback). "
        "Show that 1 image + exact Cast/Height/Outfit list in chat and WAIT for the user to confirm it is OK before generating scenes! "
        if require_family_image
        else "Start scene generation immediately (no image pre-check required). "
    )

    def _build_prompt_for_days(day_nums: list[int], single_day_label: str = "") -> str:
        scope_note = (
            f"ONLY {single_day_label or f'Day {day_nums[0]}'}"
            if len(day_nums) == 1
            else f"ALL {len(day_nums)} Day(s) in order (Day 1 -> Day {len(day_nums)})"
        )
        return (
            f"[JOB {job_id}] Use the prompting-maker-os skill (Zero-API 2-GUI Mode — NO swarm). "
            f"CHAT IDENTITY: Start your very first line with `[JOB {job_id}]`. "
            f"ZERO GEMINI API RULE: Never call any external Gemini API; read, verify, and generate ALL Veo JSON prompts 100% locally inside this Antigravity Chat! "
            f"LOCKED JOB ID: {job_id} | LOCKED JOB FILE: {job_file_rel} | OUTPUT ROOT: {out_root}. "
            f"CRITICAL ISOLATION RULE: Read and write ONLY {job_file_rel}, its cast_lock.json, and its own per-day input_file / staging_scenes_dir (`staging_scenes/day_XX/scenes_json`). "
            f"NEVER read workspace/active_job.json or any other job's folder. NEVER re-count, split, or merge Days. "
            f"TARGET SCOPE: {scope_note} [{per_day_summary}]. "
            f"Locked Prompt(s): {', '.join(prompt_files_used)}{tpl_part}. "
            f"STEP 1 — MANDATORY DAYS BREAKDOWN GUI & CONFIRMATION GATE (STOP BEFORE SCENE 1): "
            f"1) Immediately call `open_days_breakdown(job_file=\"{job_file_rel}\")` so the Scene & Days Breakdown GUI opens inline below in chat showing exact Channel match, Prompt file, Stories count, Scene Breakdown count, Missing/Duplicate scenes, and Cast/Outfit triggers for every Day. "
            f"2) Also verify `cast_lock.json` and the locked prompt `.md` (and run `python scripts/verify_day.py --job {job_file_rel} --day <dn>` if needed). "
            f"3) Summarize the exact findings briefly in friendly Roman Urdu below the GUI (channel match, total stories, per-day scenes, any missing/repeat scenes) and explicitly ASK the user & WAIT for confirmation (`\"Kya main ab iski prompting start kar doon?\"`) BEFORE writing Scene 1! "
            f"4) MINOR GAP / TYPO AUTO-FIX RULE: If 1–10 scenes are missing or a scene number repeated by typo (e.g. Scene 39 twice instead of 39 & 40), report it in the Breakdown GUI and after user says OK / asks to resolve, automatically renumber sequentially or auto-create the missing continuity scenes so the Day finishes complete. "
            f"STEP 2 — AFTER USER SAYS OK / START PROMPTING: "
            f"{family_gate_note}"
            f"1) Read ONLY 10 scenes at a time using `python scripts/get_input_chunk.py --job {job_file_rel} --day <dn> --start <s1> --end <s2>` (never guess from memory and never exceed the verified scene count). "
            f"2) Write EVERY scene in full richness into `staging_scenes/day_XX/scenes_json/scene_XXX.json`: verbatim 60+ word canonical_identity_dna, full outfit_dna, exact scripted dialogue in spoken_lines (NEVER drop dialogue!), exact Story Closet outfits, and ONLY cast from cast_lock.json/input (NEVER insert another channel's family!). "
            f"3) Every 10 scenes run `python scripts/validate_veo_json.py --job {job_file_rel} --day <dn> --start <s1> --end <s2> --strict` AND ALWAYS call `update_job_progress(job_file=\"{job_file_rel}\", status=\"running\", phase=\"Day <dn>: Scenes <s1>-<s2>\", current_day=<dn>)` so Progress Report updates live! "
            f"4) When the Day finishes all scenes, run `python scripts/verify_day.py --job {job_file_rel} --day <dn> --compare-output`, `python scripts/validate_veo_json.py --job {job_file_rel} --day <dn> --strict`, and compile with `python scripts/compile_veo_studio_queue.py --job {job_file_rel} --day <dn>`. "
            f"5) At the end, report Input vs Output JSON count in Roman Urdu, run `python scripts/compile_veo_studio_queue.py --job {job_file_rel} --all`, call `open_progress_report` so Progress Report GUI opens automatically with every Day/Story/File, and reply in friendly Roman Urdu."
        )

    cmd_std = _build_prompt_for_days([int(d["day_number"]) for d in days_spec])
    day_commands = [
        {
            "day_number": int(d["day_number"]),
            "label": f"{d['channel_folder']} Day {d['channel_day_number']} ({d['scenes_detected']} scenes)",
            "command": _build_prompt_for_days([int(d["day_number"])], f"{d['channel_folder']} Day {d['channel_day_number']}"),
        }
        for d in days_spec
    ]

    return {
        "job_id": job_id,
        "job_file": job_file_rel,
        "job_path": job_abs_path,
        "job": job,
        "cast_lock": cast_lock,
        "verification_manifest": verification_manifest,
        "command_standard": cmd_std,
        "command_storyboard": cmd_std,
        "day_commands": day_commands,
    }


def lock_job(
    items: list | None = None,
    channel_slots: list | None = None,
    channel_key: str = "custom",
    custom_channel_name: str = "",
    prompt_file: str = "",
    custom_prompt_text: str = "",
    clip_seconds: int = 10,
    duration_mode: str = "auto",
    stories_per_day: int = 0,
    output_root: str = "",
    date_tag: str = "",
    chat_target: str = "new",
    require_family_image: bool = True,
    require_storyboard_preview: bool = False,
    storyboard_mode: str = "skip",
    root_dir: str = ROOT_DIR,
) -> dict:
    items = items or []
    channel_slots = channel_slots or []

    if not items and not channel_slots:
        raise ValueError("Kam az kam 1 Channel aur 1 Day ka Scene Breakdown dena zaroori hai.")

    out_root = os.path.normpath((output_root or "").strip() or _default_safe_output_root(root_dir))
    known_folders = {v["folder_name"].lower() for v in analyzer.CHANNELS_CONFIG.values()} | {"custom_channel"}
    if os.path.basename(out_root).lower() in known_folders:
        out_root = os.path.dirname(out_root)
    dt_tag = slugify(date_tag or datetime.now().strftime("%b-%d_%a"), datetime.now().strftime("%b-%d_%a"))

    # Determine primary label for isolated job_id
    first_slot_name = ""
    if channel_slots:
        s0 = channel_slots[0]
        k0 = s0.get("channel_key", "custom")
        if k0 == "auto":
            d0 = " ".join((d.get("content", "") for d in (s0.get("days") or []))) or s0.get("script_text", "")
            k0, _, _ = analyzer.detect_channel(d0, s0.get("channel_name", ""))
        first_slot_name = s0.get("channel_name") or (
            analyzer.CHANNELS_CONFIG[k0]["folder_name"] if k0 in analyzer.CHANNELS_CONFIG else "Channel"
        )
    else:
        first_slot_name = custom_channel_name or (
            analyzer.CHANNELS_CONFIG[channel_key]["folder_name"] if channel_key in analyzer.CHANNELS_CONFIG else "Job"
        )

    job_id = job_store.create_job_id(first_slot_name, root_dir)
    job_rel_root = f"workspace/jobs/{job_id}"
    job_file_rel = f"{job_rel_root}/job.json"
    inbox_dir = os.path.join(root_dir, job_rel_root, "inbox_scripts")
    staging_root = os.path.join(root_dir, job_rel_root, "staging_scenes")
    os.makedirs(inbox_dir, exist_ok=True)
    os.makedirs(staging_root, exist_ok=True)

    days_spec = []
    slots_summary = []
    verification_manifest = []
    total_scenes = 0
    total_stories = 0
    global_day_counter = 0

    seen_hashes: dict[str, int] = {}

    if channel_slots:
        for s_idx, slot in enumerate(channel_slots, start=1):
            explicit_days = []
            for d in (slot.get("days") or []):
                d_txt_raw = d.get("content") or ""
                d_key = str(d.get("draft_key", "") or "")
                if not d_txt_raw.strip() and d_key:
                    d_txt_raw = job_store.load_draft_day(root_dir, 0, 0, draft_key=d_key)
                if not d_txt_raw.strip() and isinstance(d.get("draft_ref"), (list, tuple)) and len(d["draft_ref"]) == 2:
                    d_txt_raw = job_store.load_draft_day(root_dir, int(d["draft_ref"][0]), int(d["draft_ref"][1]), draft_key=d_key)
                if d_txt_raw.strip():
                    explicit_days.append({**d, "content": d_txt_raw})
            scontent = slot.get("script_text") or ""
            if not explicit_days and not scontent.strip():
                continue

            combined_slot_text = "\n\n".join(d["content"] for d in explicit_days) if explicit_days else scontent
            s_ckey = slot.get("channel_key", "auto") or "auto"
            s_cname = (slot.get("channel_name") or "").strip()
            s_pfile = slot.get("prompt_file", "") or ""
            s_cprompt = slot.get("custom_prompt_text", "") or custom_prompt_text
            s_dmode = str(slot.get("duration_mode", "auto") or "auto")
            s_csec = int(slot.get("clip_seconds", clip_seconds) or clip_seconds or 10)
            s_spd = int(slot.get("stories_per_day", stories_per_day) or 0)

            resolved = _resolve_slot_config(
                channel_key=s_ckey,
                custom_channel_name=s_cname,
                prompt_file=s_pfile,
                custom_prompt_text=s_cprompt,
                clip_seconds=s_csec,
                duration_mode=s_dmode,
                stories_per_day=s_spd,
                script_text=combined_slot_text,
                root_dir=root_dir,
            )
            cfg = resolved["cfg"]
            scenes_per_story = int(cfg.get("scenes_per_story", 60) or 60)

            # ZERO AUTO-SPLITTING: 1 Day Box / paste = 1 locked Day file (never split Day 1 into Day 2/3)
            raw_day_items = explicit_days if explicit_days else [{"name": "Day_01.txt", "content": scontent}]
            day_chunks = []
            for idx_d, d_obj in enumerate(raw_day_items, start=1):
                d_raw = d_obj["content"]
                d_hash = hashlib.sha256(d_raw.encode("utf-8")).hexdigest()
                v_obj = d_obj.get("verified") if isinstance(d_obj.get("verified"), dict) else None
                if not v_obj:
                    cand_v = job_store.load_draft_verified(root_dir, idx_d)
                    if cand_v and cand_v.get("hash") == d_hash:
                        v_obj = cand_v

                if v_obj and int(v_obj.get("real_scene_count", 0) or 0) > 0:
                    sc_d = int(v_obj["real_scene_count"])
                    st_d = s_spd if s_spd > 0 else int(v_obj.get("stories_count") or analyzer.count_stories_in_text(d_raw, sc_d, scenes_per_story))
                else:
                    local_rep = verify_day.analyze_day_text(d_raw)
                    sc_d = int(local_rep["total_scene_headers"])
                    st_d = s_spd if s_spd > 0 else (int(local_rep["stories_detected"]) or analyzer.count_stories_in_text(d_raw, sc_d, scenes_per_story))

                day_chunks.append({
                    "day_number": idx_d,
                    "source_name": d_obj.get("name") or f"Day_{idx_d:02d}.txt",
                    "scenes_detected": sc_d,
                    "stories_detected": st_d,
                    "content": d_raw,
                    "sha256": d_hash,
                    "verified": v_obj,
                })

            slot_days_nums = []
            slot_scenes = 0
            slot_stories = 0

            for local_d_idx, dchunk in enumerate(day_chunks, start=1):
                global_day_counter += 1
                d_hash = dchunk["sha256"]
                if d_hash in seen_hashes:
                    prev_d = seen_hashes[d_hash]
                    raise ValueError(
                        f"Duplicate script detected: Day {global_day_counter} ka text bilkul Day {prev_d} jaisa hai (SHA-256 match). Alag script paste karein."
                    )
                seen_hashes[d_hash] = global_day_counter

                in_rel = f"{job_rel_root}/inbox_scripts/day_{global_day_counter:02d}_input.txt"
                raw_rel = f"{job_rel_root}/inbox_scripts/day_{global_day_counter:02d}_raw.txt"
                in_path = os.path.join(root_dir, in_rel)
                raw_path = os.path.join(root_dir, raw_rel)
                # Byte-for-byte write (no modification or stripping)
                with open(in_path, "w", encoding="utf-8", newline="") as f:
                    f.write(dchunk["content"])
                with open(raw_path, "w", encoding="utf-8", newline="") as f:
                    f.write(dchunk["content"])
                bytes_written = os.path.getsize(in_path)

                ver_rel = ""
                v_obj = dchunk.get("verified")
                if isinstance(v_obj, dict):
                    ver_rel = f"{job_rel_root}/inbox_scripts/day_{global_day_counter:02d}_verified.json"
                    job_store._atomic_write_json(job_store.Path(os.path.join(root_dir, ver_rel)), v_obj)

                sc = int(dchunk["scenes_detected"])
                st = s_spd if s_spd > 0 else int(dchunk["stories_detected"])
                total_scenes += sc
                total_stories += st
                slot_scenes += sc
                slot_stories += st
                slot_days_nums.append(global_day_counter)

                stage_rel = f"{job_rel_root}/staging_scenes/day_{global_day_counter:02d}/scenes_json"
                os.makedirs(os.path.join(root_dir, stage_rel), exist_ok=True)

                final_day_dir = os.path.join(out_root, cfg["folder_name"], dt_tag, f"Day_{local_d_idx:02d}")
                os.makedirs(final_day_dir, exist_ok=True)
                queue_file = os.path.join(final_day_dir, f"Day_{local_d_idx:02d}_Veo_Studio_Queue.txt")

                days_spec.append({
                    "day_number": global_day_counter,
                    "channel_day_number": local_d_idx,
                    "slot_index": s_idx,
                    "channel_key": resolved["channel_key"],
                    "channel_label": cfg["label"],
                    "channel_folder": cfg["folder_name"],
                    "prompt_system_file": resolved["prompt_system_file"],
                    "clip_seconds": resolved["resolved_sec"],
                    "template_mode": resolved["template_mode"],
                    "template_file": resolved["template_file"],
                    "scenes_per_story": scenes_per_story,
                    "story_title": f"{cfg['folder_name']} Day {local_d_idx}",
                    "source_filename": dchunk.get("source_name") or f"{cfg['folder_name']}_Day_{local_d_idx:02d}.txt",
                    "input_file": in_rel,
                    "raw_file": raw_rel,
                    "verified_file": ver_rel,
                    "sha256": d_hash,
                    "verified_by": v_obj.get("model", "") if isinstance(v_obj, dict) else "local_verify_day",
                    "input_bytes": bytes_written,
                    "staging_scenes_dir": stage_rel,
                    "final_output_dir": final_day_dir,
                    "single_queue_file": queue_file,
                    "scenes_detected": sc,
                    "stories_detected": st,
                })
                verification_manifest.append({
                    "slot": s_idx,
                    "channel": cfg["folder_name"].replace("_", " "),
                    "day_label": f"Day {local_d_idx:02d}",
                    "global_day": global_day_counter,
                    "scenes": sc,
                    "stories": st,
                    "clip_seconds": resolved["resolved_sec"],
                    "input_file": in_rel,
                    "bytes": bytes_written,
                    "output_file": queue_file,
                })

            slots_summary.append({
                "slot_index": s_idx,
                "channel_key": resolved["channel_key"],
                "channel_name": cfg["folder_name"].replace("_", " "),
                "channel_folder": cfg["folder_name"],
                "prompt_system_file": resolved["prompt_system_file"],
                "clip_seconds": resolved["resolved_sec"],
                "template_file": resolved["template_file"],
                "total_days": len(day_chunks),
                "total_videos": slot_stories,
                "total_scenes": slot_scenes,
                "day_numbers": slot_days_nums,
            })

        if not slots_summary:
            raise ValueError("Kam az kam ek Channel slot mein Day breakdown paste karein.")

        primary_resolved = {
            "channel_key": slots_summary[0]["channel_key"],
            "cfg": analyzer.CHANNELS_CONFIG.get(slots_summary[0]["channel_key"], {}) or {
                "label": f"{slots_summary[0]['channel_name']} ({slots_summary[0]['clip_seconds']}s)",
                "folder_name": slots_summary[0]["channel_folder"],
                "scenes_per_day": 240 if slots_summary[0]["clip_seconds"] == 6 else 120,
                "stories_per_day": 4 if slots_summary[0]["clip_seconds"] == 6 else 2,
                "scenes_per_story": 60,
            },
            "resolved_sec": slots_summary[0]["clip_seconds"],
            "template_mode": days_spec[0]["template_mode"],
            "template_file": slots_summary[0]["template_file"],
            "prompt_system_file": slots_summary[0]["prompt_system_file"],
        }
    else:
        combined_script = "\n\n".join((it.get("content") or "") for it in items)
        primary_resolved = _resolve_slot_config(
            channel_key=channel_key,
            custom_channel_name=custom_channel_name,
            prompt_file=prompt_file,
            custom_prompt_text=custom_prompt_text,
            clip_seconds=clip_seconds,
            duration_mode=duration_mode,
            stories_per_day=stories_per_day,
            script_text=combined_script,
            root_dir=root_dir,
        )
        cfg = primary_resolved["cfg"]
        scenes_per_story = int(cfg.get("scenes_per_story", 60) or 60)

        for idx, it in enumerate(items, start=1):
            raw_content = it.get("content") or ""
            if not raw_content.strip():
                continue
            d_hash = hashlib.sha256(raw_content.encode("utf-8")).hexdigest()
            if d_hash in seen_hashes:
                prev_d = seen_hashes[d_hash]
                raise ValueError(
                    f"Duplicate script detected: Day {idx} ka text bilkul Day {prev_d} jaisa hai (SHA-256 match). Alag script paste karein."
                )
            seen_hashes[d_hash] = idx

            in_rel = f"{job_rel_root}/inbox_scripts/day_{idx:02d}_input.txt"
            raw_rel = f"{job_rel_root}/inbox_scripts/day_{idx:02d}_raw.txt"
            in_path = os.path.join(root_dir, in_rel)
            raw_path = os.path.join(root_dir, raw_rel)
            with open(in_path, "w", encoding="utf-8", newline="") as f:
                f.write(raw_content)
            with open(raw_path, "w", encoding="utf-8", newline="") as f:
                f.write(raw_content)
            bytes_written = os.path.getsize(in_path)

            local_rep = verify_day.analyze_day_text(raw_content)
            sc = int(local_rep["total_scene_headers"])
            st = stories_per_day if stories_per_day > 0 else (int(local_rep["stories_detected"]) or analyzer.count_stories_in_text(raw_content, sc, scenes_per_story))
            total_scenes += sc
            total_stories += st

            stage_rel = f"{job_rel_root}/staging_scenes/day_{idx:02d}/scenes_json"
            os.makedirs(os.path.join(root_dir, stage_rel), exist_ok=True)
            final_day_dir = os.path.join(out_root, cfg["folder_name"], dt_tag, f"Day_{idx:02d}")
            os.makedirs(final_day_dir, exist_ok=True)
            queue_file = os.path.join(final_day_dir, f"Day_{idx:02d}_Veo_Studio_Queue.txt")

            days_spec.append({
                "day_number": idx,
                "channel_day_number": idx,
                "slot_index": 1,
                "channel_key": primary_resolved["channel_key"],
                "channel_label": cfg["label"],
                "channel_folder": cfg["folder_name"],
                "prompt_system_file": primary_resolved["prompt_system_file"],
                "clip_seconds": primary_resolved["resolved_sec"],
                "template_mode": primary_resolved["template_mode"],
                "template_file": primary_resolved["template_file"],
                "scenes_per_story": scenes_per_story,
                "story_title": f"{cfg['folder_name']} Day {idx}",
                "source_filename": it.get("name", f"Day_{idx:02d}.txt"),
                "input_file": in_rel,
                "raw_file": raw_rel,
                "sha256": d_hash,
                "verified_by": "local_verify_day",
                "input_bytes": bytes_written,
                "staging_scenes_dir": stage_rel,
                "final_output_dir": final_day_dir,
                "single_queue_file": queue_file,
                "scenes_detected": sc,
                "stories_detected": st,
            })
            verification_manifest.append({
                "slot": 1,
                "channel": cfg["folder_name"].replace("_", " "),
                "day_label": f"Day {idx:02d}",
                "global_day": idx,
                "scenes": sc,
                "stories": st,
                "clip_seconds": primary_resolved["resolved_sec"],
                "input_file": in_rel,
                "bytes": bytes_written,
                "output_file": queue_file,
            })

    if not days_spec:
        raise ValueError("Scene breakdown content khali hai.")

    # Compute idempotent lock_signature: 1 Lock = 1 Job (re-clicking Lock with identical Days/Channel/Clip/Root reuses existing active job!)
    sig_payload = {
        "output_root": out_root,
        "days": [
            {
                "channel_key": d["channel_key"],
                "clip_seconds": d["clip_seconds"],
                "sha256": d["sha256"],
            }
            for d in days_spec
        ],
    }
    lock_signature = hashlib.sha256(json.dumps(sig_payload, sort_keys=True).encode("utf-8")).hexdigest()[:20]

    for reg_item in job_store.read_jobs_registry(root_dir):
        if reg_item.get("status") not in ("queued", "running"):
            continue
        rj_rel = reg_item.get("job_file") or f"workspace/jobs/{reg_item.get('job_id', '')}/job.json"
        rj_abs = os.path.join(root_dir, rj_rel)
        if not os.path.isfile(rj_abs):
            continue
        try:
            existing_job = json.loads(open(rj_abs, "r", encoding="utf-8").read())
            if existing_job.get("lock_signature") == lock_signature:
                # Cleanup newly created empty job dir before returning existing job
                new_dir_abs = os.path.join(root_dir, job_rel_root)
                if os.path.isdir(new_dir_abs) and existing_job.get("job_id") != job_id:
                    import shutil
                    shutil.rmtree(new_dir_abs, ignore_errors=True)
                cl_abs = os.path.join(os.path.dirname(rj_abs), "cast_lock.json")
                existing_cast = json.loads(open(cl_abs, "r", encoding="utf-8").read()) if os.path.isfile(cl_abs) else {}
                job_store._atomic_write_json(job_store.Path(os.path.join(root_dir, "workspace", "active_job.json")), existing_job)
                receipt = _build_prompt_receipt(existing_job, existing_cast, root_dir)
                receipt["reused"] = True
                return receipt
        except Exception:
            continue

    cfg0 = primary_resolved["cfg"]
    resolved_sec = int(primary_resolved["resolved_sec"])
    selected_prompt_file = primary_resolved["prompt_system_file"]
    channel_title = (
        ", ".join(s["channel_name"] for s in slots_summary)
        if slots_summary
        else cfg0.get("folder_name", "Custom_Channel").replace("_", " ")
    )

    job = {
        "job_id": job_id,
        "job_file": job_file_rel,
        "lock_signature": lock_signature,
        "status": "queued",
        "chat_target": chat_target or "new",
        "system_name": "Prompting Maker System",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "execution_engine": "gemini_4_hydrogen_low_token",
        "channel_key": primary_resolved["channel_key"],
        "channel_label": channel_title if len(slots_summary) > 1 else cfg0.get("label", channel_title),
        "channel_folder": cfg0.get("folder_name", "Custom_Channel"),
        "prompt_system_file": selected_prompt_file,
        "duration_mode": str(duration_mode or "auto"),
        "clip_seconds": resolved_sec,
        "template_mode": primary_resolved["template_mode"],
        "template_file": primary_resolved["template_file"],
        "scenes_per_day": cfg0.get("scenes_per_day", total_scenes),
        "stories_per_day": stories_per_day or cfg0.get("stories_per_day", 1),
        "scenes_per_story": int(cfg0.get("scenes_per_story", 60) or 60),
        "output_root": out_root,
        "date_folder": dt_tag,
        "require_family_image": bool(require_family_image),
        "family_image_approved": False if require_family_image else True,
        "require_storyboard_preview": False,
        "storyboard_mode": "skip",
        "storyboard_approved": True,
        "total_channels": max(1, len(slots_summary)),
        "total_days": len(days_spec),
        "total_stories_detected": total_stories,
        "total_scenes_detected": total_scenes,
        "channel_slots": slots_summary,
        "days": days_spec,
        "verification_manifest": verification_manifest,
    }

    # Snapshot locked prompt files inside the isolated job folder so edits never affect running jobs
    locked_prompts_dir = os.path.join(root_dir, job_rel_root, "locked_prompts")
    os.makedirs(locked_prompts_dir, exist_ok=True)
    snap_candidates = {d.get("prompt_system_file", "") for d in days_spec} | {d.get("template_file", "") for d in days_spec}
    for rel_p in sorted(x for x in snap_candidates if x):
        src_p = os.path.join(root_dir, rel_p)
        if os.path.isfile(src_p):
            dst_p = os.path.join(locked_prompts_dir, os.path.basename(rel_p))
            with open(src_p, "r", encoding="utf-8", errors="ignore") as sf_in, open(dst_p, "w", encoding="utf-8") as sf_out:
                sf_out.write(sf_in.read())

    # Build strict Cast Lock per job AND per day using Gemini-verified characters/outfits + real .md cast
    day_inputs_map: dict[int, str] = {}
    day_verified_chars: dict[int, list[str]] = {}
    day_verified_outfits: dict[int, list[str]] = {}
    all_inputs_text = ""
    for d in days_spec:
        dn = int(d["day_number"])
        ip = os.path.join(root_dir, d["input_file"])
        d_in = ""
        if os.path.isfile(ip):
            d_in = open(ip, "r", encoding="utf-8", errors="ignore").read()
        day_inputs_map[dn] = d_in
        all_inputs_text += "\n" + d_in
        vp = os.path.join(root_dir, d["verified_file"]) if d.get("verified_file") else ""
        if vp and os.path.isfile(vp):
            try:
                vdata = json.loads(open(vp, "r", encoding="utf-8").read())
                day_verified_chars[dn] = list(vdata.get("characters") or [])
                day_verified_outfits[dn] = list(vdata.get("outfits") or [])
            except Exception:
                pass
    first_dn = int(days_spec[0]["day_number"])
    first_day_text = day_inputs_map.get(first_dn, all_inputs_text)
    all_v_chars: list[str] = []
    all_v_outfits: list[str] = []
    for d in days_spec:
        dn = int(d["day_number"])
        all_v_chars.extend(day_verified_chars.get(dn, []))
        all_v_outfits.extend(day_verified_outfits.get(dn, []))

    cast_lock = _extract_cast_lock(
        primary_resolved["channel_key"],
        selected_prompt_file,
        root_dir,
        first_day_text,
        verified_chars=all_v_chars,
        verified_outfits=all_v_outfits,
    )
    cast_lock["per_day"] = {
        str(d["day_number"]): _extract_cast_lock(
            d["channel_key"],
            d["prompt_system_file"],
            root_dir,
            day_inputs_map.get(int(d["day_number"]), ""),
            verified_chars=day_verified_chars.get(int(d["day_number"]), []),
            verified_outfits=day_verified_outfits.get(int(d["day_number"]), []),
        )
        for d in days_spec
    }
    job_store._atomic_write_json(job_store.Path(os.path.join(root_dir, job_rel_root, "cast_lock.json")), cast_lock)

    job_abs_path = os.path.join(root_dir, job_file_rel)
    job_store._atomic_write_json(job_store.Path(job_abs_path), job)

    # Also update active_job.json as convenience pointer to latest locked job
    active_abs_path = os.path.join(root_dir, "workspace", "active_job.json")
    job_store._atomic_write_json(job_store.Path(active_abs_path), job)

    job_store.upsert_job_registry(
        root_dir,
        job,
        status="queued",
        phase=f"Locked {len(days_spec)} Day(s) ({total_scenes} scenes) on disk",
    )

    receipt = _build_prompt_receipt(job, cast_lock, root_dir)
    receipt["reused"] = False
    return receipt


def main():
    parser = argparse.ArgumentParser(description="Lock Prompting Maker job into an isolated workspace/jobs/<job_id>/ folder")
    parser.add_argument("--channel", default="custom", help="Channel key or custom")
    parser.add_argument("--custom-name", default="", help="Custom channel name")
    parser.add_argument("--prompt-file", default="", help="Relative path inside prompt_systems/")
    parser.add_argument("--clip-seconds", type=int, default=10, help="6, 8, 9, or 10")
    parser.add_argument("--duration-mode", default="auto", help="auto, 6, 8, 9, or 10")
    parser.add_argument("--stories-per-day", type=int, default=0, help="0 = auto")
    parser.add_argument("--output-root", default="", help="Root PC folder (C:/D:/default_output)")
    parser.add_argument("--date-tag", default="", help="Date subfolder name")
    parser.add_argument("--inputs", nargs="+", required=True, help="Ordered Day breakdown files")
    args = parser.parse_args()

    loaded_items = []
    for p in args.inputs:
        with open(p, "r", encoding="utf-8", errors="ignore") as f:
            loaded_items.append({"name": os.path.basename(p), "content": f.read()})

    res = lock_job(
        items=loaded_items,
        channel_key=args.channel,
        custom_channel_name=args.custom_name,
        prompt_file=args.prompt_file,
        clip_seconds=args.clip_seconds,
        duration_mode=args.duration_mode,
        stories_per_day=args.stories_per_day,
        output_root=args.output_root,
        date_tag=args.date_tag,
    )
    print(f"LOCKED JOB: {res['job_id']} ({res['job_file']})")
    print(f"Days: {res['job']['total_days']} | Scenes: {res['job']['total_scenes_detected']}")


if __name__ == "__main__":
    main()
