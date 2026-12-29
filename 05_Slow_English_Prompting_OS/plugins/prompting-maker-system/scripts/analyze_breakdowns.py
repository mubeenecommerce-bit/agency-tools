import json
import math
import os
import re
from datetime import datetime

CHANNELS_CONFIG = {
    "miller_baby": {
        "label": "Miller Baby (20m · 240 clips · 6 sec · 4 Stories/Day)",
        "folder_name": "Miller_Baby",
        "prompt_file": "prompt_systems/miller_baby_6s_240.md",
        "scenes_per_day": 240,
        "stories_per_day": 4,
        "scenes_per_story": 60,
        "clip_seconds": 6,
        "engine_note": "Google Flow Credits (6s clips)",
        "strong_keywords": ["mr. waffles", "mr waffles", "baby henry", "henry miller", "miller baby"],
        "medium_keywords": ["henry", "olivia", "daniel"],
        "weak_keywords": ["miller"],
        "combo": ["henry", "olivia"],
    },
    "miller_good_vs_bad": {
        "label": "Miller Good vs Bad — V10.0 Adult ESL 19-36 (120/216 clips · 6s/10s)",
        "folder_name": "Miller_Good_vs_Bad",
        "prompt_file": "prompt_systems/miller_good_vs_bad_10s_120.md",
        "scenes_per_day": 120,
        "stories_per_day": 2,
        "scenes_per_story": 60,
        "clip_seconds": 10,
        "engine_note": "Gemini / Veo 3 & Omni 1.2 (6s/10s clips)",
        "strong_keywords": ["miller good vs bad", "good vs bad", "good vs. bad", "millerfamilyenglishtv", "@millerfamilyenglishtv"],
        "medium_keywords": ["bad choice", "good choice", "bad twin", "good twin", "valet sam", "bellboy tyler", "chef marco", "staff jake", "grand palm"],
        "weak_keywords": ["miller"],
        "combo": ["good choice", "bad choice"],
    },
    "miller_vs_vance": {
        "label": "Miller vs. Vance Rivalry — V4.0 Adult ESL 19-36 (120/216 clips · 6s/10s)",
        "folder_name": "Miller_vs_Vance",
        "prompt_file": "prompt_systems/miller_vs_vance_10s_120.md",
        "scenes_per_day": 120,
        "stories_per_day": 2,
        "scenes_per_story": 60,
        "clip_seconds": 10,
        "engine_note": "Gemini / Veo 3 & Omni 1.2 (6s/10s clips)",
        "strong_keywords": ["miller vs. vance", "miller vs vance", "victor vance", "ruby vance", "zoe vance", "max vance", "starlight academy", "team maya", "team zoe"],
        "medium_keywords": ["vance", "clara miller", "maya miller", "david miller", "leo miller", "trainee: tyler", "valet sam"],
        "weak_keywords": ["maya", "zoe"],
        "combo": ["vance", "maya"],
    },
    "tony_baby": {
        "label": "Tony Baby (20m · 240 clips · 6 sec · 4 Stories/Day)",
        "folder_name": "Tony_Baby",
        "prompt_file": "prompt_systems/tony_baby_6s_240.md",
        "scenes_per_day": 240,
        "stories_per_day": 4,
        "scenes_per_story": 60,
        "clip_seconds": 6,
        "engine_note": "Google Flow Credits (6s clips)",
        "strong_keywords": ["tony baby", "baby leo", "fox onesie", "yayaya"],
        "medium_keywords": ["tony", "scarlet"],
        "weak_keywords": ["max", "leo"],
        "combo": ["tony", "baby leo"],
    },
    "robert": {
        "label": "Robert Family (20m · 120 clips · 10 sec · 2 Stories/Day)",
        "folder_name": "Robert",
        "prompt_file": "prompt_systems/robert_family_10s_120.md",
        "scenes_per_day": 120,
        "stories_per_day": 2,
        "scenes_per_story": 60,
        "clip_seconds": 10,
        "engine_note": "Gemini / Veo (10s clips)",
        "strong_keywords": ["robert family", "tortoiseshell", "uncle bruno", "dog bruno"],
        "medium_keywords": ["robert", "scarlett", "bruno", "steve"],
        "weak_keywords": ["grace"],
        "combo": ["robert", "scarlett"],
    },
    "passion_watson": {
        "label": "Passion / Watson Family (20m · 120 clips · 10 sec · 2 Stories/Day)",
        "folder_name": "Passion",
        "prompt_file": "prompt_systems/watson_passion_10s_120.md",
        "scenes_per_day": 120,
        "stories_per_day": 2,
        "scenes_per_story": 60,
        "clip_seconds": 10,
        "engine_note": "Gemini / Veo (10s clips)",
        "strong_keywords": ["watson family", "passion watson", "passion / watson"],
        "medium_keywords": ["watson", "charlie", "lilly", "amy", "ben"],
        "weak_keywords": ["passion", "tom"],
        "combo": ["charlie", "lilly"],
    },
    "anna_chen": {
        "label": "Anna / Chen Family (20m · 120 clips · 10 sec · 2 Stories/Day)",
        "folder_name": "Anna",
        "prompt_file": "prompt_systems/anna_chen_10s_120.md",
        "scenes_per_day": 120,
        "stories_per_day": 2,
        "scenes_per_story": 60,
        "clip_seconds": 10,
        "engine_note": "Gemini / Veo (10s clips)",
        "strong_keywords": ["anna chen", "anna / chen", "chen family", "leo chen"],
        "medium_keywords": ["anna", "daisy", "sophie", "chen"],
        "weak_keywords": ["david"],
        "combo": ["anna", "daisy"],
    },
    "jack": {
        "label": "Jack Family — Manhattan Penthouse (120 clips · 10 sec)",
        "folder_name": "Jack_Family",
        "prompt_file": "prompt_systems/jack_family_10s_120.md",
        "scenes_per_day": 120,
        "stories_per_day": 2,
        "scenes_per_story": 60,
        "clip_seconds": 10,
        "engine_note": "Gemini / Veo (10s clips)",
        "strong_keywords": ["jack family", "jack jackson", "manhattan penthouse", "emma jack", "lily jack", "noah jack"],
        "medium_keywords": ["manhattan", "penthouse", "central park"],
        "weak_keywords": ["jack", "emma", "noah"],
        "combo": ["jack", "penthouse"],
    },
    "carter": {
        "label": "Carter Family — Miami Mansion (120 clips · 10 sec)",
        "folder_name": "Carter_Family",
        "prompt_file": "prompt_systems/carter_family_10s_120.md",
        "scenes_per_day": 120,
        "stories_per_day": 2,
        "scenes_per_story": 60,
        "clip_seconds": 10,
        "engine_note": "Gemini / Veo (10s clips)",
        "strong_keywords": ["carter family", "michael carter", "grace carter", "noah carter", "miami mansion"],
        "medium_keywords": ["carter", "isabella", "polynesian", "miami", "yacht"],
        "weak_keywords": ["grace"],
        "combo": ["carter", "isabella"],
    },
    "husky_police": {
        "label": "Husky Police (20m · 120 clips · 10 sec)",
        "folder_name": "Husky_Police",
        "prompt_file": "prompt_systems/husky_police_10s_120.md",
        "scenes_per_day": 120,
        "stories_per_day": 2,
        "scenes_per_story": 60,
        "clip_seconds": 10,
        "engine_note": "Gemini / Veo (10s clips)",
        "strong_keywords": ["husky police", "officer husky", "rescue pup"],
        "medium_keywords": ["husky", "patrol", "siren", "police car"],
        "weak_keywords": ["police"],
        "combo": ["husky", "police"],
    },
}

_STRIP_MD_RE = re.compile(r"^(?:[#>*\-•\[\s]|\*{1,2})+")
_RANGE_LINE_RE = re.compile(r"(?i)^\s*(?:\[x\]|\[\s*\]|[-•*])?\s*scenes?\s*\d+\s*[-–/to]+\s*\d+\b")
_SCENE_HEADER_RE = re.compile(
    r"(?i)^(?:scene|scn|sc)[_\s#-]*0*(\d+)\b(?:\s*[:.\-—\]*]|$|\s+)"
)
_TABLE_SCENE_RE = re.compile(r"(?i)^\|\s*(?:(?:scene|scn|sc)[_\s#-]*)?0*(\d{1,3})\s*\|")
_CLIP_HEADER_RE = re.compile(r"(?i)^(?:clip|shot)[_\s#-]*0*(\d+)\b(?:\s*[:.\-—\]]|\s+)")
_NUM_LINE_RE = re.compile(r"^(\d{1,3})\s*[\.\)]\s+(.+)$")

_PLANNING_START_RE = re.compile(
    r"(?i)(?:pre-production\s+planning\s+sheet|master\s+pre-production|cold-open\s+prologue\s+map|"
    r"4-beat\s+(?:danger|micro-physics)|failed\s+attempt\b|parent\s+twist\s*&?\s*visual\s+demo|"
    r"silent\s+visual\s+(?:scenes|&?\s*sfx\s+beats)|strict\s+3\s+ypp\s+teaching|ypp\s+teaching\s+flashcard|"
    r"3-stage\s+prop\s+lock|6-scene\s+act\s+micro-zone|split-screen\s+&\s+diagonal|"
    r"quick\s+audit\s+summary|pre-delivery\s+audit|post-delivery\s+audit|\d+-point\s+(?:pre-delivery\s+)?audit|"
    r"post-script\s+production|end-of-batch\s+progress)"
)
_REAL_SCENE_BODY_START_RE = re.compile(
    r"(?i)(?:plain\s+text\s+production\s+breakdown|full\s+10-field\s+pro\s+scene\s+cards|"
    r"---\s*batch\s+\d+|^batch\s+\d+\s*[:—\-]|"
    r"^story\s+0*\d+\s*[—\-:]\s*scenes?\b)"
)
_FULL_SCENE_HEADER_RE = re.compile(
    r"(?i)^(?:scene|scn|sc)[_\s#-]*0*(\d+)\s*(?:[—–|]|\bbreakdown\b)"
)
_PLANNING_BULLET_SCENE_RE = re.compile(
    r"(?i)^(?:scene|scn|sc)[_\s#-]*0*\d+\s*(?:\[|\([^)]*\)\s*(?::|,|$)|:)"
)
_AUDIT_CHECKBOX_RE = re.compile(r"^\s*\[[xX ]\]")


def _update_planning_state(ln: str, cleaned: str, in_planning: bool) -> bool:
    """Track whether parser cursor is inside a pre-production planning or post-script audit block."""
    if _AUDIT_CHECKBOX_RE.match(ln):
        return True
    if _PLANNING_START_RE.search(cleaned):
        return True
    if _REAL_SCENE_BODY_START_RE.search(cleaned) or _FULL_SCENE_HEADER_RE.match(cleaned):
        if "audit" not in cleaned.lower():
            return False
    if not in_planning:
        return False
    if _SCENE_HEADER_RE.match(cleaned) and not _PLANNING_BULLET_SCENE_RE.match(cleaned):
        # Markdown/standalone scene headers like '### Scene 1' or 'Scene 1 - Title' exit planning
        if re.match(r"^(?:#{1,4}|\*{2})", ln) or not cleaned.endswith(":"):
            low = cleaned.lower()
            if all(w not in low for w in ("beat", "silent", "6 sec", "10 sec", "audit", "checklist", "whiteboard finale")):
                return False
    return in_planning


def _extract_scene_numbers(text: str) -> list[int]:
    """Extract ordered scene numbers from clean line headers without false planning/prose hits."""
    if not text or not text.strip():
        return []

    primary_nums: list[int] = []
    table_nums: list[int] = []
    clip_nums: list[int] = []
    num_lines: list[int] = []
    in_planning = False

    for raw_ln in text.splitlines():
        ln = raw_ln.strip()
        if not ln:
            continue
        cleaned = _STRIP_MD_RE.sub("", ln).strip()
        in_planning = _update_planning_state(ln, cleaned, in_planning)
        if _RANGE_LINE_RE.match(cleaned):
            continue
        if in_planning:
            continue

        m = _SCENE_HEADER_RE.match(cleaned)
        if m:
            primary_nums.append(int(m.group(1)))
            continue

        mt = _TABLE_SCENE_RE.match(ln)
        if mt:
            table_nums.append(int(mt.group(1)))
            continue

        mc = _CLIP_HEADER_RE.match(cleaned)
        if mc:
            clip_nums.append(int(mc.group(1)))
            continue

        mn = _NUM_LINE_RE.match(cleaned)
        if mn and len(mn.group(2).split()) >= 4:
            num_lines.append(int(mn.group(1)))

    if primary_nums:
        return primary_nums
    if table_nums:
        return table_nums
    if clip_nums:
        return clip_nums
    return num_lines if len(num_lines) >= 3 else []


def count_scenes_in_text(text: str) -> int:
    return len(_extract_scene_numbers(text))


_LINE_STORY_RE = re.compile(
    r"(?im)^\s*(?:[#>*\-•\[\s*]*)?(?:(story|episode)\s*#?\s*0*(\d+)\b(?!\s*(?:s|sec|secs|second|seconds|m|min|mins|scenes?|clips?|w|words)\b)(?:\s*[:.\-—\]\)\*]|$|\s+)|video\s*#?\s*0*(\d+)\b\s*(?:[:.\-—\]\)]|$))"
)
_EMBEDDED_STORY_RE = re.compile(
    r"(?im)(?:^|[\(\[\—\-:]\s*)(?:story|episode)\s*#?\s*0*(\d+)\b(?:\s*[:.\-—\]\)]|\s+(?:scenes?|clips?)\b)"
)


def extract_story_blocks(text: str, scenes_per_story: int = 60) -> list[dict]:
    """Detect ordered story blocks accurately across STEP 0 headers, Story/Episode headers, and Scene 1 resets."""
    if not text or not text.strip():
        return []

    blocks: list[dict] = []
    seen_scene_since_header = True
    prev_scene_num = 0
    cur_block_scenes = 0
    in_planning = False

    for raw_ln in text.splitlines():
        ln = raw_ln.strip()
        if not ln:
            continue
        cleaned = _STRIP_MD_RE.sub("", ln).strip()
        in_planning = _update_planning_state(ln, cleaned, in_planning)

        # Check explicit story/episode/video header or embedded (STORY N: SCENES ...)
        st_num: int | None = None
        m_line = _LINE_STORY_RE.match(ln)
        if m_line:
            st_num = int(m_line.group(2) or m_line.group(3))
        else:
            m_emb = _EMBEDDED_STORY_RE.search(ln)
            if m_emb and not _PLANNING_BULLET_SCENE_RE.match(cleaned):
                st_num = int(m_emb.group(1))

        if st_num is not None and not _PLANNING_BULLET_SCENE_RE.match(cleaned):
            if not blocks or seen_scene_since_header or blocks[-1]["story_num"] != st_num:
                blocks.append({
                    "story_index": len(blocks) + 1,
                    "story_num": st_num,
                    "title": ln.lstrip("#*>- ").strip()[:100],
                    "scene_count": 0,
                })
                seen_scene_since_header = False
                cur_block_scenes = 0
            continue

        if in_planning:
            continue

        # Check if this line is a scene header (not a range summary like 'Scenes 1-60')
        if not _RANGE_LINE_RE.match(cleaned):
            ms = _SCENE_HEADER_RE.match(cleaned) or _TABLE_SCENE_RE.match(ln) or _CLIP_HEADER_RE.match(cleaned)
            if not ms:
                mn = _NUM_LINE_RE.match(cleaned)
                if mn and len(mn.group(2).split()) >= 4:
                    ms = mn
            if ms:
                sc_num = int(ms.group(1))
                # Detect implicit story boundary when scene numbering resets back to 1 (or drops sharply)
                if prev_scene_num >= 5 and (sc_num == 1 or (sc_num <= 2 and sc_num < prev_scene_num - 3)):
                    if seen_scene_since_header or not blocks:
                        blocks.append({
                            "story_index": len(blocks) + 1,
                            "story_num": len(blocks) + 1,
                            "title": f"Story {len(blocks) + 1:02d}",
                            "scene_count": 0,
                        })
                        cur_block_scenes = 0
                elif not blocks:
                    blocks.append({
                        "story_index": 1,
                        "story_num": 1,
                        "title": "Story 01",
                        "scene_count": 0,
                    })
                blocks[-1]["scene_count"] += 1
                cur_block_scenes += 1
                seen_scene_since_header = True
                prev_scene_num = sc_num

    # Filter out empty trailing header-only ghosts if another block has scenes, unless all have 0
    non_empty = [b for b in blocks if b["scene_count"] > 0]
    if non_empty:
        blocks = non_empty
        for i, b in enumerate(blocks, start=1):
            b["story_index"] = i

    if len(blocks) <= 1:
        total_sc = count_scenes_in_text(text)
        if total_sc > 0 and scenes_per_story > 0 and total_sc > scenes_per_story * 1.35:
            # Continuous scene numbering 1..240 without headers/resets: estimate by scenes_per_story
            est = max(1, round(total_sc / scenes_per_story))
            if est > 1:
                out = []
                rem = total_sc
                for i in range(1, est + 1):
                    cnt = min(scenes_per_story, rem) if i < est else rem
                    rem -= cnt
                    out.append({
                        "story_index": i,
                        "story_num": i,
                        "title": f"Story {i:02d}",
                        "scene_count": max(0, cnt),
                    })
                return out

    return blocks


def count_stories_in_text(text: str, scene_count: int, scenes_per_story: int = 60) -> int:
    if not text or not text.strip():
        return 0
    blocks = extract_story_blocks(text, scenes_per_story=scenes_per_story)
    if blocks:
        return len(blocks)
    if scene_count <= 0:
        return 1
    return max(1, round(scene_count / max(1, scenes_per_story)))


def _word_hits(haystack: str, kw: str) -> int:
    pat = r"(?<![a-z0-9])" + re.escape(kw.lower()) + r"(?![a-z0-9])"
    return len(re.findall(pat, haystack))


def detect_channel(combined_text: str, filenames_joined: str = "") -> tuple:
    haystack = (filenames_joined + "\n" + combined_text).lower()
    scores: dict[str, int] = {}
    clues_map: dict[str, list[str]] = {}

    for key, cfg in CHANNELS_CONFIG.items():
        score = 0
        clues: list[str] = []

        for kw in cfg.get("strong_keywords", []):
            hits = _word_hits(haystack, kw)
            if hits > 0:
                score += 26 + min(hits - 1, 5) * 4
                clues.append(kw)

        for kw in cfg.get("medium_keywords", []):
            hits = _word_hits(haystack, kw)
            if hits > 0:
                score += 9 + min(hits - 1, 6) * 2
                clues.append(kw)

        for kw in cfg.get("weak_keywords", []):
            hits = _word_hits(haystack, kw)
            if hits > 0:
                score += 2
                clues.append(kw)

        combo = cfg.get("combo", [])
        if combo and all(_word_hits(haystack, ck) > 0 for ck in combo):
            score += 24

        scores[key] = score
        clues_map[key] = clues[:5]

    best_key = max(scores, key=lambda k: scores[k])
    best_score = scores[best_key]
    sorted_scores = sorted(scores.values(), reverse=True)
    second_score = sorted_scores[1] if len(sorted_scores) > 1 else 0
    margin = best_score - second_score

    if best_score < 10:
        best_key = "custom"
        confidence = "Custom / Unknown (Channel dropdown se confirm karein)"
    elif best_score >= 35 and margin >= 12:
        confidence = f"High ({', '.join(clues_map[best_key][:3])})"
    elif best_score >= 18:
        confidence = f"Medium ({', '.join(clues_map[best_key][:3])})"
    else:
        confidence = f"Low ({', '.join(clues_map[best_key][:2]) or 'Check Channel'})"

    return best_key, confidence, scores


def detect_clothing_changes(text: str) -> list:
    triggers = [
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
    ]
    low = text.lower()
    return [t for t in triggers if t in low]


def detect_duration_hint(text: str) -> int | None:
    low = (text or "").lower()
    if not low.strip():
        return None

    sec_scores = {6: 0, 8: 0, 9: 0, 10: 0}
    patterns = {
        6: [
            r"\b6(?:\.0)?\s*(?:-|\s)?(?:s|sec|secs|second|seconds)\b",
            r"\bflow\s*credits?\b",
            r"\bgoogle\s*flow\b",
            r"\b240\s*(?:clips|scenes)\b",
            r"\b3-beat\b",
            r"\bthree_beat_action_timeline\b",
            r"\bobject_interaction_and_physics\b",
            r"(?:<=|max|under)\s*11\s*(?:w|words)\b",
        ],
        8: [r"\b8(?:\.0)?\s*(?:-|\s)?(?:s|sec|secs|second|seconds)\b"],
        9: [r"\b9(?:\.0)?\s*(?:-|\s)?(?:s|sec|secs|second|seconds)\b"],
        10: [
            r"\b10(?:\.0)?\s*(?:-|\s)?(?:s|sec|secs|second|seconds)\b",
            r"\bomni\s*1\.2\b",
            r"\b4-beat\b",
            r"\bfour_beat_action_timeline\b",
            r"\b12\s*[–-]\s*16\s*(?:w|words)\b",
        ],
    }

    for sec, plist in patterns.items():
        for pat in plist:
            sec_scores[sec] += len(re.findall(pat, low)) * 3

    best_sec = max(sec_scores, key=lambda s: sec_scores[s])
    return best_sec if sec_scores[best_sec] > 0 else None


def list_prompt_files(root_dir: str) -> list:
    pdir = os.path.join(root_dir, "prompt_systems")
    if not os.path.isdir(pdir):
        return []
    return sorted([f"prompt_systems/{f}" for f in os.listdir(pdir) if f.endswith(".md")])


def analyze_single_day_text(text: str, name: str = "Day_01.txt", selected_channel_key: str = "auto") -> dict:
    """Fast, accurate single-day analysis for live GUI feedback."""
    clean = (text or "").strip()
    if not clean:
        return {
            "name": name,
            "scenes_detected": 0,
            "stories_detected": 0,
            "detected_channel_key": selected_channel_key if selected_channel_key != "auto" else "custom",
            "confidence": "Empty",
            "clip_seconds": 10,
            "clothing_triggers": [],
        }

    det_key, conf, _ = detect_channel(clean, name)
    eff_key = det_key if selected_channel_key in ("", "auto") else selected_channel_key
    cfg = CHANNELS_CONFIG.get(eff_key, {})
    hint_sec = detect_duration_hint(clean)
    clip_sec = hint_sec or int(cfg.get("clip_seconds", 10) or 10)
    scenes_per_story = int(cfg.get("scenes_per_story", 60) or 60)

    sc = count_scenes_in_text(clean)
    st = count_stories_in_text(clean, sc, scenes_per_story)
    return {
        "name": name,
        "scenes_detected": sc,
        "stories_detected": st,
        "detected_channel_key": det_key,
        "detected_channel_name": CHANNELS_CONFIG[det_key]["folder_name"].replace("_", " ") if det_key in CHANNELS_CONFIG else "Custom Channel",
        "confidence": conf,
        "clip_seconds": clip_sec,
        "clothing_triggers": detect_clothing_changes(clean),
    }


def _split_mega_text_into_chunks(text: str) -> list[str]:
    if not text or not text.strip():
        return []

    lines = text.splitlines(keepends=True)
    boundary_re = re.compile(
        r"(?i)^\s*(?:"
        r"={3,}|-{4,}|"
        r"(?:[^\w\n]*\s*)?(?:channel|ch)\s*#?\s*\d+\b|"
        r"(?:[^\w\n]*\s*)?day\s*#?\s*0*\d+\b"
        r")"
    )
    chunks: list[str] = []
    cur: list[str] = []

    for ln in lines:
        is_boundary = bool(boundary_re.match(ln)) and sum(len(x.strip()) for x in cur) > 20
        if is_boundary and cur:
            chunk_str = "".join(cur).strip()
            if chunk_str:
                chunks.append(chunk_str)
            cur = [ln]
        else:
            cur.append(ln)

    if cur:
        chunk_str = "".join(cur).strip()
        if chunk_str:
            chunks.append(chunk_str)

    return chunks if chunks else [text.strip()]


def _split_slot_text_into_days(text: str, scenes_per_day: int) -> list[dict]:
    scenes_total = count_scenes_in_text(text)
    if scenes_total <= scenes_per_day:
        st = count_stories_in_text(text, scenes_total, 60)
        return [{"day_number": 1, "scenes_detected": scenes_total, "stories_detected": st, "content": text}]

    day_splits = re.split(
        r"(?im)(?=^\s*(?:[#>*\-•\[\s*]*)?day\s*#?\s*0*\d+\b(?:\s*[:.\-—\]\)]|\s*$|\s+(?:story|scene|break|part|—|-)))",
        text,
    )
    day_splits = [d.strip() for d in day_splits if d.strip() and count_scenes_in_text(d) > 0]
    if len(day_splits) > 1:
        out = []
        for idx, dtxt in enumerate(day_splits, start=1):
            sc = count_scenes_in_text(dtxt)
            st = count_stories_in_text(dtxt, sc, 60)
            out.append({"day_number": idx, "scenes_detected": sc, "stories_detected": st, "content": dtxt})
        return out

    scene_header_re = re.compile(r"(?im)^\s*(?:[#>*\-•\[]*\s*)?(?:scene|scn|sc)[_\s#-]*0*\d+\b")
    matches = list(scene_header_re.finditer(text))
    if len(matches) > scenes_per_day:
        out = []
        total_days = math.ceil(len(matches) / scenes_per_day)
        for d_idx in range(total_days):
            start_m = matches[d_idx * scenes_per_day]
            start_pos = 0 if d_idx == 0 else start_m.start()
            end_pos = (
                matches[(d_idx + 1) * scenes_per_day].start()
                if (d_idx + 1) * scenes_per_day < len(matches)
                else len(text)
            )
            chunk = text[start_pos:end_pos].strip()
            sc = count_scenes_in_text(chunk)
            st = count_stories_in_text(chunk, sc, 60)
            out.append({"day_number": d_idx + 1, "scenes_detected": sc, "stories_detected": st, "content": chunk})
        return out

    st = count_stories_in_text(text, scenes_total, 60)
    return [{"day_number": 1, "scenes_detected": scenes_total, "stories_detected": st, "content": text}]


def smart_categorize_mix(items: list, extra_prompt_text: str = "") -> dict:
    """Smart Mix Auto-Categorizer: splits mixed pastes into Channel Slots with Day arrays."""
    raw_segments: list[dict] = []
    for it in items:
        name = it.get("name", "Pasted.txt")
        content = (it.get("content") or "").strip()
        if not content:
            continue
        chunks = _split_mega_text_into_chunks(content)
        for ch_txt in chunks:
            sc = count_scenes_in_text(ch_txt)
            ch_key, conf, scores = detect_channel(ch_txt, name if len(chunks) == 1 else "")
            hint_sec = detect_duration_hint(ch_txt)
            raw_segments.append({
                "source_name": name,
                "content": ch_txt,
                "channel_key": ch_key,
                "confidence": conf,
                "scenes": sc,
                "hint_sec": hint_sec,
                "best_score": scores.get(ch_key, 0) if ch_key != "custom" else 0,
            })

    if not raw_segments:
        return {
            "slots": [],
            "total_channels": 0,
            "total_scenes": 0,
            "total_videos": 0,
            "total_days": 0,
            "roman_urdu_summary": "Koi scene breakdown text nahi mila. Pehle text paste ya file load karein.",
        }

    merged_segments: list[dict] = []
    carry_prefix = ""
    carry_key = "custom"
    for seg in raw_segments:
        if seg["scenes"] == 0 and len(seg["content"]) < 600:
            carry_prefix = (carry_prefix + "\n\n" + seg["content"]).strip()
            if seg["channel_key"] != "custom":
                carry_key = seg["channel_key"]
            continue
        if carry_prefix:
            seg["content"] = carry_prefix + "\n\n" + seg["content"]
            seg["scenes"] = count_scenes_in_text(seg["content"])
            if seg["channel_key"] == "custom" and carry_key != "custom":
                seg["channel_key"] = carry_key
            carry_prefix = ""
            carry_key = "custom"
        merged_segments.append(seg)
    if carry_prefix:
        if merged_segments:
            merged_segments[-1]["content"] += "\n\n" + carry_prefix
        else:
            merged_segments.append(raw_segments[0])

    grouped: dict[str, dict] = {}
    order: list[str] = []
    custom_idx = 0
    for seg in merged_segments:
        ckey = seg["channel_key"]
        if ckey == "custom":
            custom_idx += 1
            group_id = f"custom_{custom_idx}"
        else:
            group_id = ckey
        if group_id not in grouped:
            grouped[group_id] = {
                "group_id": group_id,
                "channel_key": ckey,
                "texts": [],
                "hint_secs": [],
                "confidences": [],
                "source_names": [],
            }
            order.append(group_id)
        grouped[group_id]["texts"].append(seg["content"])
        if seg["hint_sec"]:
            grouped[group_id]["hint_secs"].append(seg["hint_sec"])
        grouped[group_id]["confidences"].append(seg["confidence"])
        if seg["source_name"] not in grouped[group_id]["source_names"]:
            grouped[group_id]["source_names"].append(seg["source_name"])

    slots: list[dict] = []
    grand_scenes = 0
    grand_videos = 0
    grand_days = 0

    for idx, gid in enumerate(order, start=1):
        g = grouped[gid]
        ckey = g["channel_key"]
        combined_slot_txt = "\n\n".join(g["texts"]).strip()
        sc = count_scenes_in_text(combined_slot_txt)
        hint_sec = g["hint_secs"][0] if g["hint_secs"] else detect_duration_hint(extra_prompt_text + "\n" + combined_slot_txt)

        if ckey in CHANNELS_CONFIG:
            cfg = dict(CHANNELS_CONFIG[ckey])
            ch_name = cfg["folder_name"].replace("_", " ")
            folder_name = cfg["folder_name"]
            prompt_file = cfg["prompt_file"]
            clip_seconds = hint_sec or cfg["clip_seconds"]
        else:
            ch_name = f"Custom Channel {idx}"
            folder_name = f"Custom_Channel_{idx}"
            prompt_file = "prompt_systems/CUSTOM_CHANNEL_TEMPLATE.md"
            clip_seconds = hint_sec or (6 if sc >= 180 else 10)

        scenes_per_day = 240 if clip_seconds == 6 else 120
        stories_per_day = 4 if clip_seconds == 6 else 2
        day_items = _split_slot_text_into_days(combined_slot_txt, scenes_per_day)
        total_days = len(day_items)
        detected_stories = sum(d["stories_detected"] for d in day_items)
        approx_videos = max(detected_stories, 1)
        clothing_flags = detect_clothing_changes(combined_slot_txt)

        week_summary = (
            f"{total_days} Days (Week Pack)" if total_days >= 7 else (f"{total_days} Days" if total_days > 1 else f"1 Day ({sc} scenes)")
        )

        grand_scenes += sc
        grand_videos += approx_videos
        grand_days += total_days

        slots.append({
            "slot_index": idx,
            "channel_key": ckey,
            "channel_name": ch_name,
            "folder_name": folder_name,
            "prompt_file": prompt_file,
            "clip_seconds": clip_seconds,
            "duration_mode": str(clip_seconds) if hint_sec else "auto",
            "scenes_per_day": scenes_per_day,
            "stories_per_day": stories_per_day,
            "total_scenes": sc,
            "total_videos": approx_videos,
            "total_days": total_days,
            "week_summary": week_summary,
            "days": [
                {
                    "name": f"Day_{d['day_number']:02d}.txt",
                    "content": d["content"],
                    "scenes_detected": d["scenes_detected"],
                    "stories_detected": d["stories_detected"],
                }
                for d in day_items
            ],
            "clothing_triggers": clothing_flags,
            "confidence": g["confidences"][0],
            "script_text": combined_slot_txt,
        })

    slot_preview_lines = [
        f"• Channel {s['slot_index']}: {s['channel_name']} ({s['clip_seconds']}s · {s['total_days']} Day(s) · {s['total_videos']} Videos · {s['total_scenes']} Scenes)"
        for s in slots
    ]
    summary = (
        f"Auto-Scan Complete: {len(slots)} Channel(s) | {grand_days} Day(s) | {grand_videos} Videos | {grand_scenes} Scenes:\n"
        + "\n".join(slot_preview_lines)
    )

    return {
        "slots": slots,
        "total_channels": len(slots),
        "total_scenes": grand_scenes,
        "total_videos": grand_videos,
        "total_days": grand_days,
        "date_folder_tag": datetime.now().strftime("%b-%d_%a"),
        "roman_urdu_summary": summary,
    }


def analyze_files_payload(items: list, extra_prompt_text: str = "") -> dict:
    combined = "\n\n".join(it.get("content", "") for it in items)
    fnames = " ".join(it.get("name", "") for it in items)
    channel_key, confidence, scores = detect_channel(combined, fnames)

    hint_source = (extra_prompt_text + "\n" + combined + "\n" + fnames).strip()
    detected_hint_sec = detect_duration_hint(hint_source)

    days_breakdown = []
    total_scenes = 0
    total_stories = 0
    approx_total_scenes = sum(count_scenes_in_text(it.get("content", "")) for it in items)

    if channel_key == "custom":
        rec_sec = detected_hint_sec or (6 if approx_total_scenes >= 180 else 10)
        cfg = {
            "label": "Custom / New Channel",
            "folder_name": "Custom_Channel",
            "prompt_file": "prompt_systems/CUSTOM_CHANNEL_TEMPLATE.md",
            "scenes_per_day": 120 if rec_sec >= 8 else 240,
            "stories_per_day": 2 if rec_sec >= 8 else 4,
            "scenes_per_story": 60,
            "clip_seconds": rec_sec,
            "engine_note": "Master 10s Omni 1.2" if rec_sec >= 8 else "Google Flow Credits (6s)",
        }
    else:
        cfg = dict(CHANNELS_CONFIG[channel_key])
        if detected_hint_sec:
            cfg["clip_seconds"] = detected_hint_sec
            cfg["scenes_per_day"] = 240 if detected_hint_sec == 6 else 120
            cfg["stories_per_day"] = 4 if detected_hint_sec == 6 else 2

    template_mode = "master_10s_omni" if cfg["clip_seconds"] == 10 else ("omni_8_9s" if cfg["clip_seconds"] in (8, 9) else "classic_6s_flow")

    for idx, it in enumerate(items, start=1):
        content = it.get("content", "")
        sc = count_scenes_in_text(content)
        st = count_stories_in_text(content, sc, cfg["scenes_per_story"])
        total_scenes += sc
        total_stories += st
        days_breakdown.append({
            "day_number": idx,
            "source_name": it.get("name", f"Day_{idx:02d}.txt"),
            "scenes_detected": sc,
            "stories_detected": st,
            "clothing_triggers": detect_clothing_changes(content),
        })

    today_tag = datetime.now().strftime("%b-%d_%a")
    roman_summary = (
        f"Scan Complete: {len(items)} Day(s) · {total_stories} Video(s) · {total_scenes} Scenes · "
        f"Channel: {cfg['label']} ({confidence}) · {cfg['clip_seconds']}s."
    )

    return {
        "detected_channel_key": channel_key,
        "channel_scores": scores,
        "channel_config": cfg,
        "confidence": confidence,
        "recommended_clip_seconds": cfg["clip_seconds"],
        "duration_explicitly_detected": detected_hint_sec is not None,
        "template_mode": template_mode,
        "total_files": len(items),
        "total_days": len(items),
        "total_stories": total_stories,
        "total_scenes": total_scenes,
        "date_folder_tag": today_tag,
        "days": days_breakdown,
        "roman_urdu_summary": roman_summary,
    }


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        loaded = []
        for p in sys.argv[1:]:
            if os.path.exists(p):
                with open(p, "r", encoding="utf-8", errors="ignore") as f:
                    loaded.append({"name": os.path.basename(p), "content": f.read()})
        print(json.dumps(analyze_files_payload(loaded), indent=2, ensure_ascii=False))
