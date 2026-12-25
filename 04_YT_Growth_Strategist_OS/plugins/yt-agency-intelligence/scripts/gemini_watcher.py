"""Tier-2 Cached Gemini Video Watcher (Our Videos + Competitors) & Tier-3 Deep Agency Playbook."""

from __future__ import annotations

import json
import re
import time
from datetime import datetime
from pathlib import Path
from typing import Any

from google import genai
from google.genai import types

from env_loader import DATA_DIR, IMAGES_DIR, VIDEO_CACHE_DIR, ensure_dirs, load_env

VIDEO_WATCH_PROMPT = """Analyze this YouTube video carefully (visual frames + audio) for a {niche} channel ({ownership_role}).
Return ONLY valid JSON matching this exact schema (no markdown fences, no extra text):
{{
  "video_id": "{video_id}",
  "ownership": "{ownership_role}",
  "hook_0_30s": "exact visual + verbal events in first 30 seconds",
  "hook_type": "question|shock|mistake|conflict|curiosity|story",
  "bad_vs_good_split": {{"bad_pct": 0, "good_pct": 0, "neutral_pct": 0, "karma_timestamp": "0:00", "alternation_pattern": ""}},
  "structure": [{{"time": "0:00", "part": "hook"}}],
  "scene_pacing": {{"avg_scene_sec": 0, "cuts_per_min": 0, "static_talking_pct": 0, "visual_beauty_1_to_10": 0}},
  "visual_style": {{"style": "", "characters": [], "camera_moves": [], "colors": ""}},
  "audio": {{"music": "", "voice": "AI|human", "sfx": "", "language_level": ""}},
  "teaching": {{"level_stated": "", "subtitles": false, "vocab_popups": 0, "quiz": false, "shadowing_pauses": 0, "recap": false}},
  "narration": {{"words_per_minute_est": 0, "pause_between_sentences_sec_est": 0.0}},
  "story": {{"topic": "", "conflict": "", "moral": "", "format": ""}},
  "cta": {{"time": "", "type": ""}},
  "ending_loop": "",
  "repeat_elements": [],
  "template_similarity_hint": "high|medium|low",
  "prompt_or_template_leaks": ["mid-video fake outros, height labels on screen, spoken scene counters, or TTS glitches if any"],
  "policy_flags": {{"child_directed_signals": [], "scary_or_violent": [], "repetitive": false}},
  "boredom_or_drop_points": [{{"time": "0:45", "issue": "why viewers might drop off here"}}],
  "elements_to_learn": ["actionable visual/audio/teaching elements"],
  "avoid": ["weaknesses, repetition, or YPP/COPPA risks"],
  "key_moments": [{{"time": "0:05", "note": ""}}],
  "confidence": "high|medium|low"
}}"""


def get_cached_video(video_id: str) -> dict[str, Any] | None:
    p = VIDEO_CACHE_DIR / f"{video_id}.json"
    if not p.is_file():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return None


def estimate_watch_cost(videos: list[dict[str, Any]]) -> dict[str, Any]:
    ensure_dirs()
    uncached, cached = [], []
    est_tokens = 0
    for v in videos:
        vid = v.get("video_id", "")
        if not vid:
            continue
        if get_cached_video(vid):
            cached.append(vid)
            continue
        dur = min(600, max(60, int(v.get("duration_sec") or 480)))
        hook_sec = min(30, dur)
        rem_sec = max(0, dur - hook_sec)
        tok = hook_sec * 520 + rem_sec * 100 + 900
        est_tokens += tok
        uncached.append({
            "video_id": vid,
            "title": v.get("title", ""),
            "duration_sec": int(v.get("duration_sec") or 480),
            "est_tokens": tok,
            "ownership": v.get("ownership", "competitor"),
        })
    return {
        "cached_count": len(cached),
        "uncached_count": len(uncached),
        "estimated_tokens": est_tokens,
        "uncached_videos": uncached,
    }


def _extract_json_obj(text: str) -> dict[str, Any]:
    raw = (text or "").strip()
    raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.I | re.S).strip()
    try:
        return json.loads(raw)
    except Exception:
        m = re.search(r"\{.*\}", raw, re.S)
        if m:
            return json.loads(m.group(0))
        raise


def watch_video_gemini(
    video_url: str,
    video_id: str,
    duration_sec: int = 480,
    niche: str = "slow_english",
    ownership_role: str = "competitor",
) -> dict[str, Any]:
    ensure_dirs()
    cached = get_cached_video(video_id)
    if cached:
        return cached

    env = load_env()
    api_key = env.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY .env mein missing hai.")
    primary = env.get("GEMINI_MODEL", "gemini-flash-latest").strip() or "gemini-flash-latest"
    fallback_models = list(dict.fromkeys([primary, "gemini-flash-lite-latest", "gemini-2.5-flash", "gemini-3-flash-preview"]))

    client = genai.Client(api_key=api_key, http_options={"api_version": "v1beta"})
    prompt = VIDEO_WATCH_PROMPT.format(video_id=video_id, niche=niche, ownership_role=ownership_role)

    parts: list[Any] = []
    if duration_sec and duration_sec > 35:
        parts.append(
            types.Part(
                file_data=types.FileData(file_uri=video_url),
                video_metadata=types.VideoMetadata(start_offset="0s", end_offset="30s", fps=2),
            )
        )
        end_s = min(duration_sec, 600)
        parts.append(
            types.Part(
                file_data=types.FileData(file_uri=video_url),
                video_metadata=types.VideoMetadata(start_offset="30s", end_offset=f"{end_s}s", fps=1),
            )
        )
    else:
        parts.append(
            types.Part(
                file_data=types.FileData(file_uri=video_url),
                video_metadata=types.VideoMetadata(fps=2),
            )
        )
    parts.append(prompt)

    cfg = types.GenerateContentConfig(
        response_mime_type="application/json",
        media_resolution=types.MediaResolution.MEDIA_RESOLUTION_LOW,
    )
    resp = None
    used_model = primary
    last_err: Exception | None = None
    for m in fallback_models:
        for attempt in range(2):
            try:
                resp = client.models.generate_content(model=m, contents=parts, config=cfg)
                used_model = m
                break
            except Exception as e:
                last_err = e
                time.sleep(3 * (attempt + 1))
                continue
        if resp is not None:
            break
    if resp is None:
        raise last_err or RuntimeError("All Gemini models failed.")
    parsed = _extract_json_obj(resp.text or "{}")
    parsed["video_id"] = video_id
    parsed["ownership"] = ownership_role
    parsed["watched_at"] = datetime.now().isoformat(timespec="seconds")
    parsed["model"] = used_model
    (VIDEO_CACHE_DIR / f"{video_id}.json").write_text(
        json.dumps(parsed, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return parsed


def audit_local_input(file_path: str, niche: str = "slow_english") -> dict[str, Any]:
    """Audit a local script (.txt/.md/.json) or local rendered .mp4 video from our studios."""
    ensure_dirs()
    p = Path(file_path)
    if not p.is_file():
        return {"path": file_path, "error": "File not found"}
    cache_id = f"local_{re.sub(r'[^a-zA-Z0-9]+', '_', p.stem)[:32]}"
    cached = get_cached_video(cache_id)
    if cached:
        return cached

    env = load_env()
    api_key = env.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return {"path": file_path, "error": "GEMINI_API_KEY missing"}
    model = env.get("GEMINI_MODEL", "gemini-flash-latest").strip() or "gemini-flash-latest"
    client = genai.Client(api_key=api_key, http_options={"api_version": "v1beta"})

    prompt = (
        f"You are brutally auditing OUR OWN {niche} video/script ({p.name}) for YouTube growth & YPP monetization.\n"
        "Return ONLY valid JSON:\n"
        '{"video_id": "' + cache_id + '", "ownership": "ours_local", "mistakes_found": ["..."], '
        '"boredom_or_drop_points": [{"time": "0:00", "issue": "..."}], '
        '"repetition_risk": "high|medium|low", "coppa_made_for_kids_risk": "high|medium|low", '
        '"ypp_verdict": "LIKELY_APPROVED|AT_RISK|LIKELY_REJECTED", "exact_fixes": ["..."]}'
    )
    if p.suffix.lower() in {".mp4", ".mov", ".mkv", ".webm"} and p.stat().st_size < 180 * 1024 * 1024:
        uploaded = client.files.upload(file=str(p))
        resp = client.models.generate_content(
            model=model,
            contents=[uploaded, prompt],
            config=types.GenerateContentConfig(response_mime_type="application/json"),
        )
    else:
        txt = p.read_text(encoding="utf-8", errors="ignore")[:24000]
        resp = client.models.generate_content(
            model=model,
            contents=f"{prompt}\n\nCONTENT:\n{txt}",
            config=types.GenerateContentConfig(response_mime_type="application/json"),
        )
    parsed = _extract_json_obj(resp.text or "{}")
    parsed["video_id"] = cache_id
    parsed["source_path"] = str(p)
    parsed["watched_at"] = datetime.now().isoformat(timespec="seconds")
    (VIDEO_CACHE_DIR / f"{cache_id}.json").write_text(json.dumps(parsed, indent=2, ensure_ascii=False), encoding="utf-8")
    return parsed


def _run_json_prompt(client: Any, models: list[str], contents: Any, low_res: bool = False) -> tuple[dict[str, Any], str]:
    last_err: Exception | None = None
    cfg_kw: dict[str, Any] = {"response_mime_type": "application/json"}
    if low_res:
        cfg_kw["media_resolution"] = types.MediaResolution.MEDIA_RESOLUTION_LOW
    cfg = types.GenerateContentConfig(**cfg_kw)
    for m in models:
        for attempt in range(2):
            try:
                resp = client.models.generate_content(model=m, contents=contents, config=cfg)
                return _extract_json_obj(resp.text or "{}"), m
            except Exception as e:
                last_err = e
                time.sleep(3 * (attempt + 1))
                continue
    if last_err:
        raise last_err
    return {}, models[0]


def get_cached_teaching_props(group_key: str) -> dict[str, Any] | None:
    p = DATA_DIR / f"teaching_props_{group_key}.json"
    if not p.is_file():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return None


def analyze_teaching_props_and_images(
    group_key: str,
    samples: list[dict[str, Any]],
    progress_cb: Any = None,
) -> dict[str, Any]:
    """Deep Gemini Visual + Video Audit of Teaching Props & ESL Images (Grace Daily English + Group Comps + Ours)."""
    ensure_dirs()
    env = load_env()
    api_key = env.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY .env mein missing hai.")
    primary = env.get("GEMINI_MODEL", "gemini-flash-latest").strip() or "gemini-flash-latest"
    fallback_models = list(dict.fromkeys([primary, "gemini-flash-lite-latest", "gemini-2.5-flash", "gemini-3-flash-preview"]))
    client = genai.Client(api_key=api_key, http_options={"api_version": "v1beta"})

    from yt_fetcher import cache_video_images

    contents: list[Any] = []
    manifest: list[dict[str, Any]] = []
    tot = max(1, len(samples))
    for i, s in enumerate(samples, 1):
        vid = s["video_id"]
        if progress_cb:
            progress_cb(i - 1, tot + 1, f"Loading frames & video: {s.get('channel_name', vid)}")
        cache_video_images(vid)
        img_files = [IMAGES_DIR / f"{vid}_hq.jpg"] + [IMAGES_DIR / f"{vid}_f{n}.jpg" for n in (1, 2, 3)]
        attached_imgs = 0
        for imgp in img_files:
            if imgp.is_file() and imgp.stat().st_size > 1500:
                contents.append(types.Part.from_bytes(data=imgp.read_bytes(), mime_type="image/jpeg"))
                attached_imgs += 1

        # Sample first 5 min (0-300s) at fps=1 so Gemini sees actual teaching props, whiteboards, & cutaways
        dur = min(300, max(60, int(s.get("duration_sec") or 300)))
        contents.append(
            types.Part(
                file_data=types.FileData(file_uri=f"https://www.youtube.com/watch?v={vid}"),
                video_metadata=types.VideoMetadata(start_offset="0s", end_offset=f"{dur}s", fps=1),
            )
        )
        manifest.append({
            "video_id": vid,
            "channel_name": s.get("channel_name", ""),
            "role": s.get("role", "competitor"),
            "title": s.get("title", ""),
            "views": s.get("views", 0),
            "frames_attached": attached_imgs,
        })

    if progress_cb:
        progress_cb(tot, tot + 1, "Gemini analyzing Teaching Props, Whiteboards & ESL Image Elements...")

    prompt = (
        "You are a Senior ESL Video Creative Director & YPP Monetization Specialist.\n"
        "Inspect ALL attached video samples AND thumbnail/keyframe images above (especially **Grace Daily English** + top competitors vs OUR channels).\n"
        "Focus specifically on **TEACHING PROPS & VISUAL ESL IMAGE ELEMENTS**:\n"
        "- What physical or 2D/3D teaching props do they use (whiteboards, mom/teacher host cutaways, eating/kitchen props, flashcards, speech bubbles, corner vocab pills, 'A2 LEVEL' badges, highlighted words, countdown timers, split-screen comparisons, quiz cards)?\n"
        "- At WHICH exact timestamps/scenes do these teaching props appear?\n"
        "- What **TYPE OF IMAGES** (clean isolated vocab flashcards, whiteboard close-ups, 2D host overlays, real-world object popups) make YouTube classify the channel as High-Value Education for YPP Monetization?\n"
        "- What are OUR channels currently using vs missing?\n"
        "Write all explanations in clear, practical **Roman Urdu** (keep English UI/prop names).\n"
        "Return ONLY valid JSON:\n"
        "{\n"
        '  "channels_analyzed": [\n'
        '    {\n'
        '      "channel_name": "...",\n'
        '      "role": "grace_benchmark|competitor|ours",\n'
        '      "video_id": "...",\n'
        '      "teaching_props_used": ["exact prop 1", "exact prop 2"],\n'
        '      "image_types_and_visual_style": "What exact images/overlays/whiteboards/cutaways they show",\n'
        '      "exact_scenes_and_timestamps": ["01:15 — Mom/2D host whiteboard cutaway...", "02:52 — ..."],\n'
        '      "pause_and_wpm_style": "e.g. 88-110 WPM, 1.2s pause, repeat-after-me"\n'
        '    }\n'
        '  ],\n'
        '  "grace_daily_secrets_roman_urdu": "Deep Roman Urdu breakdown of Grace Daily English (whiteboard/host cutaways, eating/daily props, A2 badge, pacing) and why it works for 158K subs & YPP",\n'
        '  "our_teaching_props_gaps_roman_urdu": "Brutal Roman Urdu diagnosis of what our channels use vs what is missing or leaking",\n'
        '  "recommended_images_and_props_roman_urdu": "Exact guide in Roman Urdu: kis tarah ki Teaching Prop Images aur Scene Props hamein apni videos mein use karne chahiye",\n'
        '  "separate_teaching_elements": [\n'
        '    {\n'
        '      "element_name": "e.g. In-Scene Kitchen/Eating Whiteboard Card",\n'
        '      "image_type_to_create": "Exact image description (e.g. clean 2D/3D whiteboard card with icon + 1 verb)",\n'
        '      "where_in_story": "Exact scene placement & duration (e.g. 3.5s corner pill OR 6s Mom cutaway at min 2 & 5)",\n'
        '      "prompt_snippet": "Ready-to-use visual/prompt instruction",\n'
        '      "ypp_benefit": "Why this boosts YPP Educational classification & retention"\n'
        '    }\n'
        '  ]\n'
        "}\n\n"
        f"ANALYZED_MANIFEST:\n{json.dumps(manifest, ensure_ascii=False)}"
    )
    contents.append(prompt)
    parsed, used_model = _run_json_prompt(client, fallback_models, contents, low_res=True)
    parsed["group_key"] = group_key
    parsed["analyzed_at"] = datetime.now().isoformat(timespec="seconds")
    parsed["model_used"] = used_model
    parsed["manifest"] = manifest
    out_p = DATA_DIR / f"teaching_props_{group_key}.json"
    out_p.write_text(json.dumps(parsed, indent=2, ensure_ascii=False), encoding="utf-8")
    if progress_cb:
        progress_cb(tot + 1, tot + 1, "Teaching Props & Image Lab Ready!")
    return parsed


def synthesize_deep_agency_playbook(compact_payload: dict[str, Any], progress_cb: Any = None) -> dict[str, Any]:
    """2-Pass Sequential Medium-Token Roman Urdu Self-Audit, YPP Verdict & Actionable Playbook."""
    env = load_env()
    api_key = env.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return {}
    primary = env.get("GEMINI_STRATEGY_MODEL", "").strip() or env.get("GEMINI_MODEL", "gemini-flash-latest").strip() or "gemini-flash-latest"
    fallback_models = list(dict.fromkeys([primary, "gemini-2.5-flash", "gemini-flash-lite-latest", "gemini-3-flash-preview"]))
    client = genai.Client(api_key=api_key, http_options={"api_version": "v1beta"})
    payload_str = json.dumps(compact_payload, ensure_ascii=False)[:36000]

    # PASS 1: Brutal Data-Backed Diagnosis + YPP Verdict (Zero generic tips!)
    pass1_prompt = (
        "You are a Brutally Honest Senior YouTube Agency Director & YPP Monetization Compliance Officer.\n"
        "RULES: NEVER write generic advice like 'make good thumbnails' or 'add hooks'. "
        "EVERY single point MUST cite exact channel names, exact video titles, exact view numbers, Bad-vs-Good %, or exact timestamps from the DATA below. "
        "Write in clear, sharp **Roman Urdu** (keep technical English terms: CTR, Retention, V/S Ratio, Outlier, VPH, YPP, COPPA, Hook, WPM, A2).\n"
        "Return ONLY valid JSON:\n"
        "{\n"
        '  "nichor_strong_5": ["5 specific data-backed strengths citing exact channels/videos/numbers"],\n'
        '  "nichor_faults_5": ["5 brutal specific faults in our channels/videos with exact titles/timestamps/metrics"],\n'
        '  "weekly_tasks_3": ["3 high-impact concrete tasks for this week"],\n'
        '  "ypp_monetization_verdict": {\n'
        '    "status": "SAFE_TO_MONETIZE | AT_RISK_NEEDS_CHANGES | HIGH_REJECTION_RISK",\n'
        '    "will_we_monetize_roman_urdu": "Honest deep verdict citing subs, watch hours, ad signals, repetition, and COPPA risks",\n'
        '    "repetition_analysis": "Specific repetitive phrases, mid-video outros, or template patterns detected",\n'
        '    "coppa_made_for_kids_warning": "Exact child/toddler signals found and how to shift to Adult/Young-Adult A2 ESL safely",\n'
        '    "exact_ypp_fixes": ["fix 1", "fix 2", "fix 3", "fix 4"]\n'
        '  },\n'
        '  "our_videos_diagnosis": [\n'
        '    {"video_or_channel": "Exact channel + video title", "what_went_wrong": "Exact flaw with numbers/timestamps", "boredom_points": "Exact timestamps or fake outros", "exact_fix": "Step-by-step fix"}\n'
        '  ],\n'
        '  "where_going_and_failing_roman_urdu": "Deep honest trajectory compass comparing our channels vs booming monetized competitors",\n'
        '  "teaching_props_verdict_roman_urdu": "Compare Grace Daily English & top competitors Teaching Props (whiteboards, mom/2D host cutaways, eating/daily vocab props, A2 badge, pause speed) vs what OUR channels currently use or miss"\n'
        "}\n\n"
        f"DATA:\n{payload_str}"
    )
    pass1, used_m1 = _run_json_prompt(client, fallback_models, pass1_prompt)

    if progress_cb:
        progress_cb(3, 5, "Pass 2: Playbook, Teaching Props Blueprint & 3 Video Briefs (Gemini)...")

    # PASS 2: Deep Actionable Strategy + Production Bridge (grounded in Pass 1 + Data)
    pass2_prompt = (
        "You are a Master YouTube Showrunner & Growth Strategist building an actionable Production Playbook.\n"
        "Use the channel DATA and Pass-1 DIAGNOSIS below. Be ultra-specific in **Roman Urdu** (NO generic fluff, NO 1-line summaries). "
        "Include exact minute counts, Bad-vs-Good % ratios, WPM, pause durations, camera rules, Grace Daily style teaching props & images, and 3 concrete ready-to-produce video concepts.\n"
        "Return ONLY valid JSON:\n"
        "{\n"
        '  "length_strategy_roman_urdu": "Exact video length recommendation (e.g. 10-12m 120-scene unbroken arc vs 18-22m K4U mirror) with competitor proof",\n'
        '  "scriptwriting_guide_roman_urdu": "Deep scriptwriting blueprint: Cold open 0-45s, Bad vs Good %, deadpan comebacks, emotional confession, WPM & pauses, zero fake mid-outros",\n'
        '  "visual_changes_guide_roman_urdu": "Exact visual upgrades: adult proportions, 4-phase lighting shifts, camera angle mix, slapstick micro-bridges, zero height labels",\n'
        '  "retention_blueprint_roman_urdu": "0-15s crash/conflict hook, 3-minute continuous Bad block, in-scene corner vocab pills, 2.5s shadowing beats, 25s end-only quiz",\n'
        '  "teaching_props_integration_roman_urdu": "Step-by-step Roman Urdu guide on what Teaching Prop Images & Whiteboard/Eating/Action Elements we must build and place in scenes to pass YPP Education review",\n'
        '  "future_channel_plan_roman_urdu": "Channel-by-channel positioning plan for our channels in this group so they do not cannibalize each other",\n'
        '  "weekly_roadmap_roman_urdu": {\n'
        '    "week_1": "Exact Week 1 actions + QA scrub fixes",\n'
        '    "week_2": "Exact Week 2 CTR/thumbnail & cold-open hook tests",\n'
        '    "week_3": "Exact Week 3 retention & length optimization",\n'
        '    "week_4": "Exact Week 4 KPI review & YPP monetization push"\n'
        '  },\n'
        '  "strategy_30_60_90": {"day_30": "...", "day_60": "...", "day_90": "..."},\n'
        '  "next_3_video_briefs": [\n'
        '    {"title": "High-CTR viral title | Slow English (A2)", "recommended_length": "10-12 min (120 scenes)", "thumbnail_visual": "Exact adult climax/split thumbnail", "cold_open_5_scenes": "Exact 5-scene crash + deadpan hook", "vocab_5_words": ["word1", "word2", "word3", "word4", "word5"], "moral_twist": "Slapstick karma + sunset confession", "wardrobe_setting": "Unique venue + adult outfits", "editor_checklist": "WPM, SFX, 0.7s pauses, zero leaks"}\n'
        '  ]\n'
        "}\n\n"
        f"PASS_1_DIAGNOSIS:\n{json.dumps(pass1, ensure_ascii=False)[:10000]}\n\n"
        f"DATA:\n{payload_str[:24000]}"
    )
    pass2, used_m2 = _run_json_prompt(client, fallback_models, pass2_prompt)

    merged = {**pass1, **pass2}
    merged["_engine_meta"] = {
        "pipeline": "Sequential 2-Pass Medium-Token Synthesis (0 /swarm waste)",
        "models_used": list(dict.fromkeys([used_m1, used_m2])),
    }
    return merged
