"""SE_09 — A1-A2 Word-by-Word Karaoke Subtitle Engine (ASS + SRT).

Features:
- Active word highlight in warm sunny gold (#FACC15 -> ASS &H0015CCFA&)
- Rounded bold legible family typography on 1920x1080 PlayRes
- Strictly max 2 lines, <= 42 characters per line, bottom: 72px safe zone
- 0.15s speech-end readability cushion (never clips words)
- Built-in Python spell-check & banned meta-token sanitizer
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

HIGHLIGHT_HEX = "#FACC15"
ASS_HIGHLIGHT_BGR = "&H0015CCFA&"  # #FACC15 in ASS (&HBBGGRR&)
ASS_WHITE_BGR = "&H00FFFFFF&"
ASS_OUTLINE_BGR = "&H002A170F&"  # #0F172A deep warm navy outline
ASS_BACK_BGR = "&H880F172A&"

MAX_LINES = 2
MAX_CHARS_PER_LINE = 42
BOTTOM_SAFE_MARGIN_PX = 72
DEFAULT_DIALOGUE_BUFFER_SEC = 0.15

BANNED_META_PATTERNS = [
    re.compile(r"\bPOST[-_ ]?EDIT\b", re.IGNORECASE),
    re.compile(r"\bEDIT[-_ ]?ONLY\b", re.IGNORECASE),
    re.compile(r"\bTELEMETRY\b", re.IGNORECASE),
    re.compile(r"\bOVERLAY\b", re.IGNORECASE),
    re.compile(r"\bSC_\d+\b", re.IGNORECASE),
    re.compile(r"\bNAR_\d+\b", re.IGNORECASE),
]

COMMON_TYPO_FIXES = {
    "teh": "the",
    "hte": "the",
    "adn": "and",
    "recieve": "receive",
    "seperate": "separate",
    "definately": "definitely",
    "occured": "occurred",
    "untill": "until",
    "freind": "friend",
    "frend": "friend",
    "becuase": "because",
    "beacuse": "because",
    "dont": "don't",
    "cant": "can't",
    "wont": "won't",
    "im": "I'm",
    "ive": "I've",
    "didnt": "didn't",
    "doesnt": "doesn't",
    "isnt": "isn't",
    "wasnt": "wasn't",
    "youre": "you're",
    "theyre": "they're",
    "lets": "let's",
    "thats": "that's",
    "whats": "what's",
}


@dataclass
class TimedWord:
    text: str
    start: float
    end: float


def sanitize_and_spellcheck_text(raw: str) -> tuple[str, list[str]]:
    """Strip banned internal meta tokens and apply safe A1-A2 typo fixes."""
    warnings: list[str] = []
    cleaned = raw.strip()
    for pat in BANNED_META_PATTERNS:
        if pat.search(cleaned):
            warnings.append(f"Removed banned meta-token matching {pat.pattern}")
            cleaned = pat.sub("", cleaned)

    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    tokens = cleaned.split(" ") if cleaned else []
    fixed_tokens: list[str] = []
    for tok in tokens:
        m = re.match(r"^([^A-Za-z']*)([A-Za-z']+)([^A-Za-z']*)$", tok)
        if not m:
            fixed_tokens.append(tok)
            continue
        lead, core, trail = m.groups()
        low = core.lower()
        if low in COMMON_TYPO_FIXES:
            rep = COMMON_TYPO_FIXES[low]
            if core[0].isupper() and not rep[0].isupper():
                rep = rep[0].upper() + rep[1:]
            warnings.append(f"Spell-check fixed '{core}' -> '{rep}'")
            core = rep
        fixed_tokens.append(f"{lead}{core}{trail}")
    return " ".join(fixed_tokens).strip(), warnings


def sanitize_words(words: list[dict[str, Any]]) -> tuple[list[TimedWord], list[str]]:
    """Convert raw word timing dicts into sanitized TimedWord entries."""
    out: list[TimedWord] = []
    warnings: list[str] = []
    for w in words:
        txt = str(w.get("word") or w.get("text") or "").strip()
        if not txt:
            continue
        clean_txt, w_warns = sanitize_and_spellcheck_text(txt)
        warnings.extend(w_warns)
        if not clean_txt:
            continue
        start = max(0.0, float(w.get("start", 0.0)))
        end = max(start + 0.05, float(w.get("end", start + 0.25)))
        out.append(TimedWord(text=clean_txt, start=start, end=end))
    return out, warnings


def _format_ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    cs = int(round((sec - int(sec)) * 100))
    if cs >= 100:
        cs = 0
        s += 1
        if s >= 60:
            s = 0
            m += 1
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def _format_srt_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    ms = int(round((sec - int(sec)) * 1000))
    if ms >= 1000:
        ms = 0
        s += 1
        if s >= 60:
            s = 0
            m += 1
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _ass_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}")


def chunk_words_into_cues(
    words: list[TimedWord],
    max_lines: int = MAX_LINES,
    max_chars_per_line: int = MAX_CHARS_PER_LINE,
    max_gap_sec: float = 0.85,
) -> list[list[list[TimedWord]]]:
    """Group timed words into cues of <= max_lines, each line <= max_chars_per_line."""
    cues: list[list[list[TimedWord]]] = []
    cur_lines: list[list[TimedWord]] = []
    cur_line: list[TimedWord] = []
    cur_len = 0

    def flush_line() -> None:
        nonlocal cur_line, cur_len
        if cur_line:
            cur_lines.append(cur_line)
            cur_line = []
            cur_len = 0

    def flush_cue() -> None:
        nonlocal cur_lines
        flush_line()
        if cur_lines:
            cues.append(cur_lines)
            cur_lines = []

    prev_end: float | None = None
    for w in words:
        if prev_end is not None and (w.start - prev_end) > max_gap_sec:
            flush_cue()
        add_len = len(w.text) if not cur_line else len(w.text) + 1
        if cur_line and (cur_len + add_len > max_chars_per_line):
            flush_line()
            if len(cur_lines) >= max_lines:
                flush_cue()
        cur_line.append(w)
        cur_len += len(w.text) if len(cur_line) == 1 else len(w.text) + 1
        prev_end = w.end
        if w.text.endswith((".", "!", "?")) and len(cur_lines) >= 1:
            flush_cue()
    flush_cue()
    return cues


def build_karaoke_ass_and_srt(
    words: list[dict[str, Any]],
    out_ass: Path,
    out_srt: Path | None = None,
    font_name: str = "Arial Rounded MT Bold",
    font_size: int = 62,
    dialogue_buffer_sec: float = DEFAULT_DIALOGUE_BUFFER_SEC,
) -> dict[str, Any]:
    """Generate ASS karaoke file (with #FACC15 active word highlight) and optional SRT."""
    timed_words, warnings = sanitize_words(words)
    cues = chunk_words_into_cues(timed_words)

    ass_header = f"""[Script Info]
Title: Slow English Video Editor v12.0 Karaoke Subtitles
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: SE_Karaoke,{font_name},{font_size},{ASS_WHITE_BGR},{ASS_HIGHLIGHT_BGR},{ASS_OUTLINE_BGR},{ASS_BACK_BGR},-1,0,0,0,100,100,0.5,0,1,4.5,2.2,2,96,96,{BOTTOM_SAFE_MARGIN_PX},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ass_events: list[str] = []
    srt_blocks: list[str] = []

    for idx, cue_lines in enumerate(cues, start=1):
        flat = [w for line in cue_lines for w in line]
        if not flat:
            continue
        cue_start = flat[0].start
        next_start = cues[idx][0][0].start if idx < len(cues) and cues[idx] and cues[idx][0] else None
        cue_end = flat[-1].end + dialogue_buffer_sec
        if next_start is not None:
            cue_end = min(cue_end, max(flat[-1].end, next_start - 0.02))

        # Build crisp word-by-word active highlight events so the currently spoken word turns #FACC15
        for w_idx, active_w in enumerate(flat):
            seg_start = active_w.start
            seg_end = flat[w_idx + 1].start if (w_idx + 1) < len(flat) else cue_end
            seg_end = max(seg_start + 0.05, seg_end)
            rendered_lines: list[str] = []
            cursor = 0
            for line in cue_lines:
                parts: list[str] = []
                for tok in line:
                    esc = _ass_escape(tok.text)
                    if cursor == w_idx:
                        parts.append(f"{{\\c{ASS_HIGHLIGHT_BGR}\\fscx108\\fscy108}}{esc}{{\\c{ASS_WHITE_BGR}\\fscx100\\fscy100}}")
                    else:
                        parts.append(esc)
                    cursor += 1
                rendered_lines.append(" ".join(parts))
            ass_text = "\\N".join(rendered_lines)
            ass_events.append(
                f"Dialogue: 0,{_format_ass_time(seg_start)},{_format_ass_time(seg_end)},SE_Karaoke,,0,0,0,,{ass_text}"
            )

        srt_text = "\n".join(" ".join(t.text for t in line) for line in cue_lines)
        srt_blocks.append(
            f"{idx}\n{_format_srt_time(cue_start)} --> {_format_srt_time(cue_end)}\n{srt_text}\n"
        )

    out_ass.parent.mkdir(parents=True, exist_ok=True)
    out_ass.write_text(ass_header + "\n".join(ass_events) + "\n", encoding="utf-8")
    if out_srt is not None:
        out_srt.parent.mkdir(parents=True, exist_ok=True)
        out_srt.write_text("\n".join(srt_blocks), encoding="utf-8")

    return {
        "ass_path": str(out_ass),
        "srt_path": str(out_srt) if out_srt else "",
        "cue_count": len(cues),
        "word_count": len(timed_words),
        "highlight_hex": HIGHLIGHT_HEX,
        "max_lines": MAX_LINES,
        "max_chars_per_line": MAX_CHARS_PER_LINE,
        "bottom_safe_px": BOTTOM_SAFE_MARGIN_PX,
        "dialogue_buffer_sec": dialogue_buffer_sec,
        "warnings": warnings,
    }


def synthesize_timed_words_from_script(
    script_text: str,
    total_duration_sec: float,
    lead_in_sec: float = 0.20,
    tail_pad_sec: float = 0.20,
) -> list[dict[str, Any]]:
    """Fallback alignment when synthetic or clean transcript timing is needed."""
    clean, _ = sanitize_and_spellcheck_text(script_text)
    tokens = clean.split()
    if not tokens:
        return []
    usable = max(0.5, total_duration_sec - lead_in_sec - tail_pad_sec)
    step = usable / len(tokens)
    out: list[dict[str, Any]] = []
    t = lead_in_sec
    for tok in tokens:
        out.append({"word": tok, "start": round(t, 3), "end": round(t + max(0.08, step * 0.92), 3)})
        t += step
    return out
