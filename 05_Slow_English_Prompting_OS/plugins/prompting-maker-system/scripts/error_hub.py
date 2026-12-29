"""Error logging and direct in-GUI self-service troubleshooting hub for Prompting Maker System."""

from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any

KNOWN_SOLUTIONS: dict[str, dict[str, str]] = {
    "EMPTY_BREAKDOWN": {
        "title": "Scene Breakdown Empty / Draft Sync Notice",
        "why": "Day tab mein paste kiya hua breakdown disk par sync nahi hua tha ya empty tha.",
        "free_fix": "Step 1 mein Day 1/Day 2 tab check karein (ya 'Load PC Files' se dobara load karein) aur '⚡ Fix Directly in GUI' dabakar workspace sync karein.",
        "action": "auto_fix_gui",
        "action_label": "⚡ Sync Workspace & Clear Notice",
    },
    "IMAGE_QUOTA_429": {
        "title": "Image Generator Quota Full (HTTP 429 — 4h+ Reset)",
        "why": "Antigravity ke built-in free image-generator ki hourly capacity fill ho gayi hai (RESOURCE_EXHAUSTED).",
        "free_fix": "Bilkul tension na lein! '⚡ Fix Directly in GUI' dabayein — 0 quota mein aapke PC par hi 5 free local Storyboard PNGs foran ban jayengi.",
        "action": "run_free_storyboard",
        "action_label": "🆓 Generate Free Local Storyboard Now",
    },
    "VALIDATION_DNA_SHORT": {
        "title": "Character DNA 60 Words Se Kam Hai",
        "why": "Kisi scene JSON mein `canonical_identity_dna` 60 words se chhota likha gaya hai, jis se Veo video mein chehre badal sakte hain.",
        "free_fix": "'⚡ Fix Directly in GUI' dabayein — system khud locked `.md` prompt file se full 60+ word DNA repair karke re-validate kar dega.",
        "action": "auto_fix_gui",
        "action_label": "⚡ Fix DNA Directly in GUI",
    },
    "VALIDATION_MINOR_AGE": {
        "title": "Minor Safety Lock — Numeric Child Age Found",
        "why": "Kisi visual JSON field mein bachay ki numeric age (jaise 'age 5' ya 'age 7') likh di gayi hai, jo safety filter block kar sakta hai.",
        "free_fix": "'⚡ Fix Directly in GUI' dabayein — numeric age hata kar safe life-stage + height automatically update ho jayegi.",
        "action": "auto_fix_gui",
        "action_label": "⚡ Fix Minor Safety in GUI",
    },
    "VALIDATION_PLACEHOLDER": {
        "title": "Lazy Placeholder Detected ('same outfit' / 'same as before')",
        "why": "Veo har 6s/10s clip ko alag render karta hai; 'same as before' likhne se kapde aur chehra match nahi hota.",
        "free_fix": "'⚡ Fix Directly in GUI' dabayein — pichle scene ka poora `outfit_dna` automatically har jagah fill ho jayega.",
        "action": "auto_fix_gui",
        "action_label": "⚡ Fix Placeholders in GUI",
    },
    "OUTFIT_CHANGE_MISSING": {
        "title": "Story Clothes / Outfit Change Protocol Review",
        "why": "Script mein clothing change trigger mila lekin scenes mein outfit transition note log nahi hua.",
        "free_fix": "'⚡ Fix Directly in GUI' dabayein — transition state `prop_and_outfit_state` mein add ho kar re-validate ho jayega.",
        "action": "auto_fix_gui",
        "action_label": "👗 Fix Outfit Transition in GUI",
    },
    "MCP_TOOL_LIMIT": {
        "title": "MCP Tool Click / Enable Issue (64-Char Limit)",
        "why": "Agar Antigravity tool ka full name 64 characters se lamba ho jaye to woh disabled dikhta hai.",
        "free_fix": "`mcp_config.json` mein short server name `pm` hona chahiye aur plugin refresh karke state reload karein.",
        "action": "refresh_state",
        "action_label": "🔄 Refresh System State",
    },
    "MODEL_CONTEXT_UNSUPPORTED": {
        "title": "UI Host Context Sync Notice (Auto-Fixable)",
        "why": "Antigravity ke kuch inline views mein `updateModelContext` support nahi hota, lekin job lock aur chat launch phir bhi kaam karte hain.",
        "free_fix": "'⚡ Fix Directly in GUI' dabayein — UI automatically is notice ko safely resolve kar degi.",
        "action": "auto_fix_gui",
        "action_label": "⚡ Auto-Resolve Notice",
    },
    "GENERAL_ERROR": {
        "title": "Setup / Script / Folder Error",
        "why": "Kisi file path, empty breakdown, ya missing folder ki wajah se process ruka hai.",
        "free_fix": "'⚡ Fix Directly in GUI' dabayein — missing folders create ho jayenge aur staging validation dobara run hogi.",
        "action": "auto_fix_gui",
        "action_label": "⚡ Auto-Fix in GUI",
    },
}


def _log_path(root_dir: str | Path) -> Path:
    return Path(root_dir) / "workspace" / "error_log.json"


def read_errors(root_dir: str | Path) -> list[dict[str, Any]]:
    p = _log_path(root_dir)
    if not p.exists():
        return []
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def _atomic_write(p: Path, data: Any) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, p)


def classify_error(raw_message: str) -> str:
    low = (raw_message or "").lower()
    if "khali hai" in low or "empty" in low or "breakdown paste karein" in low:
        return "EMPTY_BREAKDOWN"
    if "model context" in low or "update-model-context" in low:
        return "MODEL_CONTEXT_UNSUPPORTED"
    if "429" in low or "resource_exhausted" in low or "quota" in low:
        return "IMAGE_QUOTA_429"
    if "dna only" in low or "need 60+" in low or ("dna" in low and "short" in low):
        return "VALIDATION_DNA_SHORT"
    if "numeric minor age" in low:
        return "VALIDATION_MINOR_AGE"
    if "forbidden phrase" in low or "same outfit" in low or "same as before" in low or "static verb" in low:
        return "VALIDATION_PLACEHOLDER"
    if "outfit" in low and ("review" in low or "transition" in low):
        return "OUTFIT_CHANGE_MISSING"
    if "violates" in low or "64" in low or "not enabled" in low:
        return "MCP_TOOL_LIMIT"
    return "GENERAL_ERROR"


def resolve_error(root_dir: str | Path, error_id: str, code: str = "", raw_message: str = "") -> list[dict[str, Any]]:
    norm_raw = (raw_message or "").strip().lower()
    items = [
        it for it in read_errors(root_dir)
        if it.get("id") != error_id
        and not (
            (code and it.get("code") == code and (not norm_raw or it.get("raw_message", "").strip().lower() == norm_raw))
        )
    ]
    _atomic_write(_log_path(root_dir), items)
    return items


def resolve_by_codes(root_dir: str | Path, codes: set[str]) -> list[dict[str, Any]]:
    items = [it for it in read_errors(root_dir) if it.get("code") not in codes]
    _atomic_write(_log_path(root_dir), items)
    return items


def log_error(
    root_dir: str | Path,
    raw_message: str,
    code: str = "",
    source: str = "system",
) -> dict[str, Any]:
    resolved_code = code if code in KNOWN_SOLUTIONS else classify_error(raw_message)
    meta = KNOWN_SOLUTIONS[resolved_code]
    clean_msg = raw_message.strip()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    items = read_errors(root_dir)
    for idx, existing in enumerate(items):
        if existing.get("code") == resolved_code and existing.get("raw_message", "").strip().lower() == clean_msg.lower():
            existing["timestamp"] = now_str
            existing["source"] = source
            existing["occurrences"] = int(existing.get("occurrences", 1) or 1) + 1
            items.pop(idx)
            items.insert(0, existing)
            _atomic_write(_log_path(root_dir), items[:25])
            return existing

    entry = {
        "id": f"err_{int(datetime.now().timestamp() * 1000)}",
        "timestamp": now_str,
        "code": resolved_code,
        "source": source,
        "occurrences": 1,
        "title": meta["title"],
        "raw_message": clean_msg,
        "why": meta["why"],
        "free_fix": meta["free_fix"],
        "action": meta["action"],
        "action_label": meta["action_label"],
    }
    items.insert(0, entry)
    items = items[:25]
    _atomic_write(_log_path(root_dir), items)
    return entry


def clear_errors(root_dir: str | Path) -> None:
    _atomic_write(_log_path(root_dir), [])


def get_error_knowledge_base() -> list[dict[str, str]]:
    return [{"code": k, **v} for k, v in KNOWN_SOLUTIONS.items()]
