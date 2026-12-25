"""Antigravity MCP Server & Sidebar/In-Chat GUI for YT Growth Strategist v3.0.

100% Zero External API, Zero /swarm:
- GUI is pure INTAKE + LIVE WORKING STATUS BAR + DUAL HTML REPORT LAUNCHER.
- All heavy fetching, FFmpeg/Whisper forensics, visual inspection, and HTML generation
  run sequentially inside Antigravity Chat.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

from mcp.server.mcpserver import MCPServer
from mcp.types import CallToolResult, TextContent

SCRIPTS_DIR = Path(__file__).resolve().parent
PLUGIN_ROOT = SCRIPTS_DIR.parent
if str(PLUGIN_ROOT) not in sys.path:
    sys.path.insert(0, str(PLUGIN_ROOT))
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import job_store  # noqa: E402
import local_video_analyzer  # noqa: E402
import memory_store  # noqa: E402
import metrics_engine  # noqa: E402
import new_chat_launcher  # noqa: E402
import vault_store  # noqa: E402
import yt_fetcher  # noqa: E402
from env_loader import DATA_DIR, GUI_DIR, VIDEO_CACHE_DIR  # noqa: E402

APP_URI = "ui://yt-agency-intelligence/studio.html"
INLINE_META = {"ui": {"resourceUri": APP_URI}}
PANE_META = {
    "ui": {"resourceUri": APP_URI},
    "com.google.antigravity/ui": {
        "entrypoints": [
            {"type": "aux_pane", "title": "YT Growth Strategist"},
            {"type": "global", "title": "YT Growth Strategist"},
        ]
    },
}
APP_ONLY_META = {"ui": {"visibility": ["app"]}}
BOTH_META = {"ui": {"visibility": ["model", "app"]}}

mcp = MCPServer("yt-growth-strategist")


def _res(text: str, data: dict[str, Any]) -> CallToolResult:
    return CallToolResult(content=[TextContent(type="text", text=text)], structured_content=data)


def _build_state(selected_group: str = "") -> dict[str, Any]:
    vault = vault_store.load_vault()
    groups = vault.get("groups", {})
    pool = vault.get("competitor_pool", {})
    sel_g = selected_group if selected_group in groups else next(iter(groups.keys()), "baby_slow_english")
    if sel_g in groups:
        vault_store.deduplicate_group(sel_g)
        vault = vault_store.load_vault()
        groups = vault.get("groups", {})
        pool = vault.get("competitor_pool", {})
    grp = groups.get(sel_g, {})

    my_urls = grp.get("my_urls", [])
    comp_keys = grp.get("competitor_keys", [])
    comp_urls = [pool[ck]["url"] for ck in comp_keys if ck in pool and pool[ck].get("url")]

    our_cards = []
    for u in my_urls:
        k = vault_store._slug(u.replace("https://www.youtube.com/", "").replace("/videos", ""))
        snap = yt_fetcher.load_latest_snapshot(k)
        m = metrics_engine.compute_channel_metrics(snap, grp.get("niche", "slow_english")) if snap else None
        our_cards.append({
            "key": k,
            "url": u,
            "name": (m or {}).get("channel_name") or u.split("/")[-1],
            "synced": bool(m),
            "subs": (m or {}).get("subscribers"),
            "avg_views": (m or {}).get("avg_views"),
            "score": (m or {}).get("quality_score"),
            "vs_ratio": (m or {}).get("vs_ratio"),
            "rep_risk": ((m or {}).get("anti_repetition") or {}).get("template_risk_pct", 0),
        })

    comp_cards = []
    for ck in comp_keys[:15]:
        c = pool.get(ck, {})
        snap = yt_fetcher.load_latest_snapshot(ck)
        m = metrics_engine.compute_channel_metrics(snap, grp.get("niche", "slow_english")) if snap else None
        comp_cards.append({
            "key": ck,
            "name": c.get("name", ck),
            "url": c.get("url", ""),
            "discovered": c.get("discovered", False),
            "synced": bool(m),
            "subs": (m or {}).get("subscribers"),
            "avg_views": (m or {}).get("avg_views"),
            "score": (m or {}).get("quality_score"),
        })

    mem_hist = memory_store.load_weekly_history(sel_g)
    jobs_live = job_store.list_jobs_live(limit=8)
    active_job = jobs_live[0] if jobs_live else {}
    cli_tools = local_video_analyzer.check_local_tools()

    return {
        "brand_name": "YT Growth Strategist",
        "version": "3.0.0",
        "engine_mode": "ZERO_API_SEQUENTIAL_CHAT",
        "selected_group": sel_g,
        "groups": list(groups.values()),
        "group_data": grp,
        "my_urls_text": "\n".join(my_urls),
        "comp_urls_text": "\n".join(comp_urls),
        "keywords_text": "\n".join(grp.get("discovery_queries") or []),
        "our_cards": our_cards,
        "comp_cards": comp_cards,
        "comp_total_count": len(comp_keys),
        "memory_runs_count": len(mem_hist),
        "last_memory_date": mem_hist[0].get("date") if mem_hist else "",
        "active_job": active_job,
        "jobs_live": jobs_live,
        "completed_history": job_store.load_completed_history()[:12],
        "ui_draft": job_store.load_ui_draft(),
        "default_local_root": job_store.DEFAULT_LOCAL_ROOT,
        "cached_local_analyses": len(list(VIDEO_CACHE_DIR.glob("*_local.json"))) if VIDEO_CACHE_DIR.is_dir() else 0,
        "cli_tools": cli_tools,
        "links_json_path": str(job_store.LINKS_JSON_FILE),
    }


@mcp.resource(APP_URI, name="YT Growth Strategist", title="YT Growth Strategist", mime_type="text/html;profile=mcp-app", meta={"ui": {"prefersBorder": False}})
def app_html() -> str:
    return (GUI_DIR / "studio.html").read_text(encoding="utf-8")


@mcp.tool(name="open_yt_intelligence", title="Open YT Growth Strategist", meta=INLINE_META)
def open_yt_intelligence(group_key: str = "", channel_key: str = "") -> CallToolResult:
    sel = group_key or ("baby_slow_english" if "baby" in channel_key else ("faceless_documentary" if channel_key in {"born_in_lore", "the_opening", "beyond_the_blue", "forgotten_fleet", "fatally_curious", "depth_theory", "deep_dive_2d"} else ""))
    return _res("YT Growth Strategist v3.0 GUI open ho gaya hai (Zero-API · Sequential Chat · Live Working Status Bar).", _build_state(sel))


@mcp.tool(name="open_yt_intelligence_pane", title="YT Growth Strategist", meta=PANE_META)
def open_yt_intelligence_pane(group_key: str = "", channel_key: str = "") -> CallToolResult:
    return open_yt_intelligence(group_key, channel_key)


@mcp.tool(name="get_intelligence_state", meta=APP_ONLY_META)
def get_intelligence_state(group_key: str = "") -> CallToolResult:
    return _res("State loaded.", _build_state(group_key))


@mcp.tool(name="save_draft_state", meta=APP_ONLY_META)
def save_draft_state(draft: dict[str, Any]) -> CallToolResult:
    job_store.save_ui_draft(draft)
    return _res("Draft saved.", {"ok": True})


@mcp.tool(name="auto_arrange_channels")
def auto_arrange_channels(raw_links_text: str, selected_group: str = "baby_slow_english") -> CallToolResult:
    routed = vault_store.auto_arrange_bulk_links(raw_links_text)
    return _res("Links automatically arranged into Baby / Family / Faceless groups!", {"routed": routed, "state": _build_state(selected_group)})


@mcp.tool(name="save_group_bulk")
def save_group_bulk(
    group_key: str,
    my_links_text: str,
    comp_links_text: str,
    keywords_text: str = "",
    group_name: str = "",
    niche: str = "",
) -> CallToolResult:
    grp = vault_store.save_group_bulk_links(group_key, my_links_text, comp_links_text, group_name=group_name, niche=niche)
    kws = [x.strip() for x in (keywords_text or "").splitlines() if x.strip()]
    if kws:
        vault = vault_store.load_vault()
        if group_key in vault.get("groups", {}):
            vault["groups"][group_key]["discovery_queries"] = kws
            vault_store.save_vault(vault)
    vault = vault_store.load_vault()
    pool = vault.get("competitor_pool", {})
    comp_urls = [pool[ck]["url"] for ck in grp.get("competitor_keys", []) if ck in pool and pool[ck].get("url")]
    job_store.save_links_mirror(group_key, grp.get("my_urls", []), comp_urls, kws or grp.get("discovery_queries", []))
    return _res(
        f"Group '{grp['name']}' saved ({len(grp['my_urls'])} my channels, {len(grp['competitor_keys'])} competitors). links.json updated!",
        {"group": grp, "state": _build_state(group_key)},
    )


@mcp.tool(name="setup_intelligence_job")
def setup_intelligence_job(
    group_key: str,
    my_links_text: str = "",
    comp_links_text: str = "",
    keywords_text: str = "",
    studio_metrics_notes: str = "",
    local_inputs_text: str = "",
    group_name: str = "",
    niche: str = "",
    discover_new: bool = True,
    watch_ours: bool = True,
    use_whisper: bool = False,
    use_swarm: bool = False,  # Forced False in v3.0
    local_root: str = "",
) -> CallToolResult:
    grp = vault_store.save_group_bulk_links(group_key, my_links_text, comp_links_text, group_name=group_name, niche=niche)
    kws = [x.strip() for x in (keywords_text or "").splitlines() if x.strip()]
    if kws:
        vault = vault_store.load_vault()
        if group_key in vault.get("groups", {}):
            vault["groups"][group_key]["discovery_queries"] = kws
            vault_store.save_vault(vault)
    vault = vault_store.load_vault()
    pool = vault.get("competitor_pool", {})
    comp_urls = [pool[ck]["url"] for ck in grp.get("competitor_keys", []) if ck in pool and pool[ck].get("url")]
    local_paths = [x.strip() for x in local_inputs_text.splitlines() if x.strip()]
    job = job_store.create_agency_job(
        group_key=group_key,
        group_name=grp["name"],
        niche=grp.get("niche", "slow_english"),
        my_urls=grp.get("my_urls", []),
        competitor_urls=comp_urls,
        local_video_or_script_paths=local_paths,
        niche_keywords=kws or grp.get("discovery_queries", []),
        studio_metrics_notes=studio_metrics_notes,
        discover_new_competitors=discover_new,
        deep_watch_ours=watch_ours,
        use_whisper=use_whisper,
        use_swarm=False,
        local_root=local_root or job_store.DEFAULT_LOCAL_ROOT,
    )
    return _res(
        f"Job '{job['job_id']}' locked! Pure Zero-API Sequential Chat prompt ready — GUI status bar ab live progress dikhayega.",
        {"job": job, "state": _build_state(group_key)},
    )


@mcp.tool(name="update_intelligence_progress", meta=BOTH_META)
def update_intelligence_progress(
    job_id: str = "",
    phase: str = "",
    percent: int = 0,
    status: str = "running",
    html_report_path: str = "",
    visual_guide_html: str = "",
    strategy_playbook_html: str = "",
    error: str = "",
) -> CallToolResult:
    upd = job_store.update_job_progress(
        job_id=job_id,
        phase=phase,
        percent=percent,
        status=status,
        html_report_path=html_report_path,
        visual_guide_html=visual_guide_html,
        strategy_playbook_html=strategy_playbook_html,
        error=error,
    )
    return _res(f"Live Status: {phase} ({percent}%) [{status}]", {"job": upd})


@mcp.tool(name="launch_new_chat")
def launch_new_chat(prompt_text: str, title: str = "YT Growth Strategist Weekly Audit", use_swarm: bool = False) -> CallToolResult:
    res = new_chat_launcher.launch_new_antigravity_chat(prompt_text, title=title, model="flash")
    return _res(res.get("message") or ("New Chat launched!" if res.get("ok") else "Fallback"), res)


@mcp.tool(name="open_pc_file", meta=APP_ONLY_META)
def open_pc_file(path: str) -> CallToolResult:
    p = Path(path)
    if not p.exists():
        return _res("File not found.", {"ok": False})
    if os.name == "nt":
        os.startfile(str(p))  # noqa: S606
    else:
        subprocess.Popen(["xdg-open", str(p)])
    return _res("Opened.", {"ok": True})


@mcp.tool(name="clear_live_ops", meta=APP_ONLY_META)
def clear_live_ops(group_key: str = "") -> CallToolResult:
    job_store.clear_finished_live_ops()
    return _res("Cleared.", {"state": _build_state(group_key)})


# Backward-compatibility stubs (zero external API work inside GUI)
@mcp.tool(name="sync_channel_data")
def sync_channel_data(group_key: str, run_discovery: bool = False, force: bool = False, async_mode: bool = False) -> CallToolResult:
    return _res(
        "YT Growth Strategist v3.0 mein heavy sync chat ke andar chalta hai (`python main.py sync-job --job <job_file> --discover`). GUI sirf intake + live status bar ke liye hai!",
        {"chat_only": True, "state": _build_state(group_key)},
    )


@mcp.tool(name="discover_new_competitors")
def discover_new_competitors(group_key: str, custom_queries_text: str = "", async_mode: bool = False) -> CallToolResult:
    return _res(
        "Discovery chat ke andar run hoti hai (`python main.py discover --group " + group_key + "`).",
        {"chat_only": True, "state": _build_state(group_key)},
    )


@mcp.tool(name="generate_channel_report")
def generate_channel_report(group_key: str, local_inputs_text: str = "", job_id: str = "", async_mode: bool = False) -> CallToolResult:
    return _res(
        "Dual HTML reports chat ke andar generate hotay hain (`python main.py build-dual-html --job <job_file>`).",
        {"chat_only": True, "state": _build_state(group_key)},
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data_dir", default="")
    parser.parse_known_args()
    mcp.run()
