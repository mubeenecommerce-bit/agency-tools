"""Builds exports/ bridge files & v12.0 isolated editor inbox_bridge patches (Faceless vs Slow English)."""

from __future__ import annotations

import csv
import json
from datetime import datetime
from pathlib import Path
from typing import Any

from env_loader import EXPORTS_DIR, IMPORTS_DIR, ensure_dirs

FACELESS_INBOX_BRIDGE = Path(r"D:\Faceless_Editor_Studio\inbox_bridge")
SLOW_ENGLISH_INBOX_BRIDGE = Path(r"D:\Slow_English_Editor_Studio\inbox_bridge")


def read_published_tracker() -> list[dict[str, str]]:
    ensure_dirs()
    csv_path = IMPORTS_DIR / "published_videos.csv"
    if not csv_path.is_file():
        return []
    rows: list[dict[str, str]] = []
    try:
        with csv_path.open("r", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                rows.append(dict(r))
    except Exception:
        pass
    return rows


def export_production_bridge(
    group_or_channel: dict[str, Any],
    our_metrics_list: list[dict[str, Any]],
    comp_metrics: list[dict[str, Any]],
    watched_videos: list[dict[str, Any]],
    playbook: dict[str, Any],
    keywords: list[dict[str, Any]],
) -> dict[str, str]:
    ensure_dirs()
    key = group_or_channel.get("key", "group")
    niche = group_or_channel.get("niche", "slow_english")
    briefs = playbook.get("next_3_video_briefs") or []

    patterns = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "group_key": key,
        "group_name": group_or_channel.get("name", key),
        "niche": niche,
        "ypp_verdict": playbook.get("ypp_monetization_verdict", {}),
        "length_strategy": playbook.get("length_strategy_roman_urdu", ""),
        "top_niche_keywords": keywords[:14],
        "our_channels_summary": [
            {k: m.get(k) for k in ("key", "channel_name", "subscribers", "avg_views", "vs_ratio", "quality_score", "critical_faults")}
            for m in our_metrics_list
        ],
        "competitor_benchmarks": [
            {
                "name": cm.get("channel_name"),
                "quality_score": cm.get("quality_score"),
                "vs_ratio": cm.get("vs_ratio"),
                "engagement_pct": cm.get("engagement_pct"),
                "top_outlier": (cm.get("top_videos") or [{}])[0],
            }
            for cm in comp_metrics
        ],
        "watched_teardowns": watched_videos[:10],
    }
    patterns_path = EXPORTS_DIR / f"{key}_winning_patterns.json"
    patterns_path.write_text(json.dumps(patterns, indent=2, ensure_ascii=False), encoding="utf-8")

    is_faceless = str(niche or "").strip().lower() == "faceless"
    target_editor_plugin = "faceless-editor-studio" if is_faceless else "slow-english-video-editor"
    target_editor_mcp = "faceless-editor-studio_fe" if is_faceless else "slow-english-video-editor_se"
    target_editor_cmd = "/faceless-editor" if is_faceless else "/slow-english-editor"
    inbox_bridge_dir = FACELESS_INBOX_BRIDGE if is_faceless else SLOW_ENGLISH_INBOX_BRIDGE

    cuts_vals = [w.get("scene_pacing", {}).get("cuts_per_min", 0) for w in watched_videos if w.get("scene_pacing")]
    avg_cuts = round(sum(cuts_vals) / len(cuts_vals), 1) if cuts_vals else (16.0 if is_faceless else 10.0)
    editor_spec = {
        "schema_version": "12.0",
        "group_key": key,
        "niche": niche,
        "target_editor_plugin": target_editor_plugin,
        "target_editor_mcp": target_editor_mcp,
        "target_editor_command": target_editor_cmd,
        "inbox_bridge_dir": str(inbox_bridge_dir),
        "recommended_length": playbook.get("length_strategy_roman_urdu", ""),
        "recommended_cuts_per_min": avg_cuts,
        "slow_english_wpm_target": "95-115 WPM" if not is_faceless else "135-155 WPM",
        "visual_changes_rules": playbook.get("visual_changes_guide_roman_urdu", ""),
        "teaching_overlays": ["Level Badge (A2)", "Highlighted Vocab Popup", "Shadowing Pause", "30s End Quiz"] if not is_faceless else ["3s Tension Cuts", "Sub-Riser SFX"],
        "competitor_urls": [cm.get("handle") or "" for cm in comp_metrics if cm.get("handle")],
        "editor_notes": [b.get("editor_checklist", "") for b in briefs if b.get("editor_checklist")],
    }
    editor_path = EXPORTS_DIR / f"{key}_editor_spec.json"
    editor_spec_json_txt = json.dumps(editor_spec, indent=2, ensure_ascii=False)
    editor_path.write_text(editor_spec_json_txt, encoding="utf-8")

    target_tool = "Prompting Maker System (setup_veo_job)" if not is_faceless else "Faceless Agency Studio (setup_faceless_job)"
    lines = [
        f"# Production Bridge Brief — {group_or_channel.get('name', key)}",
        f"- **Target Studio:** {target_tool}",
        f"- **Target v12.0 Editor:** `{target_editor_plugin}` (`{target_editor_cmd}`, MCP `{target_editor_mcp}`)",
        f"- **Editor Inbox Bridge:** `{inbox_bridge_dir}`",
        f"- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"- **Top Niche Keywords:** {', '.join(k['keyword'] for k in keywords[:10]) or 'N/A'}",
        f"- **Recommended Video Length:** {playbook.get('length_strategy_roman_urdu', 'See HTML report')}",
        "",
        "## Ready-to-Paste Video Concepts",
    ]
    for i, b in enumerate(briefs, 1):
        lines.extend([
            f"### Concept {i}: {b.get('title', '')}",
            f"- **Recommended Length:** {b.get('recommended_length', '10-12 min')}",
            f"- **Thumbnail Visual:** {b.get('thumbnail_visual', '')}",
            f"- **Cold Open (Scenes 1–5):** {b.get('cold_open_5_scenes', '')}",
            f"- **Target Vocab / Key Terms:** {', '.join(b.get('vocab_5_words') or [])}",
            f"- **Moral / Twist:** {b.get('moral_twist', '')}",
            f"- **Wardrobe & Setting (YPP Anti-Repetition):** {b.get('wardrobe_setting', '')}",
            f"- **Video Editor Checklist:** {b.get('editor_checklist', '')}",
            "",
        ])
    brief_txt = "\n".join(lines)
    brief_path = EXPORTS_DIR / f"{key}_next_videos_brief.md"
    brief_path.write_text(brief_txt, encoding="utf-8")

    # Route isolated v12.0 patch briefs directly to Faceless vs Slow English inbox_bridge
    inbox_spec_path = ""
    inbox_brief_path = ""
    try:
        inbox_bridge_dir.mkdir(parents=True, exist_ok=True)
        isp = inbox_bridge_dir / f"{key}_yt_audit_editor_spec.json"
        ibp = inbox_bridge_dir / f"{key}_yt_audit_patch_brief.md"
        isp.write_text(editor_spec_json_txt, encoding="utf-8")
        ibp.write_text(brief_txt, encoding="utf-8")
        inbox_spec_path = str(isp)
        inbox_brief_path = str(ibp)
    except Exception:
        pass

    return {
        "patterns_json": str(patterns_path),
        "editor_spec_json": str(editor_path),
        "brief_md": str(brief_path),
        "target_editor_plugin": target_editor_plugin,
        "inbox_bridge_spec_json": inbox_spec_path,
        "inbox_bridge_brief_md": inbox_brief_path,
    }
