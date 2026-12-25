"""CLI Orchestrator for YT Growth Strategist v3.0 (Zero-API, Zero-/swarm, Sequential Local Engine)."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import bridge_exporter  # noqa: E402
import competitor_discovery  # noqa: E402
import dual_report_builder  # noqa: E402
import job_store  # noqa: E402
import local_video_analyzer  # noqa: E402
import memory_store  # noqa: E402
import metrics_engine  # noqa: E402
import vault_store  # noqa: E402
import yt_fetcher  # noqa: E402
from env_loader import DATA_DIR, PLUGIN_ROOT, ensure_dirs  # noqa: E402


def _slug_url(u: str) -> str:
    return vault_store._slug(u.replace("https://www.youtube.com/", "").replace("/videos", ""))


def _is_snapshot_fresh(snap: dict[str, Any] | None, max_age_hours: float = 4.0) -> bool:
    if not snap or not snap.get("fetched_at"):
        return False
    try:
        dt = datetime.fromisoformat(str(snap["fetched_at"]))
        return (datetime.now() - dt).total_seconds() < max_age_hours * 3600
    except Exception:
        return False


def _load_job(job_arg: str) -> dict[str, Any]:
    p = Path(job_arg) if Path(job_arg).is_absolute() else (PLUGIN_ROOT / job_arg)
    return json.loads(p.read_text(encoding="utf-8"))


def run_group_sync(
    group_key: str,
    run_discovery: bool = False,
    custom_queries: list[str] | None = None,
    force: bool = False,
) -> dict[str, Any]:
    vault_store.deduplicate_group(group_key)
    vault = vault_store.load_vault()
    grp = vault.get("groups", {}).get(group_key)
    if not grp:
        raise ValueError(f"Group '{group_key}' nahi mila.")
    pool = vault.get("competitor_pool", {})
    synced_my, synced_comp, skipped_fresh, errors = [], [], [], []

    tasks: list[tuple[str, str, str]] = []
    for u in (grp.get("my_urls") or []):
        tasks.append(("my", _slug_url(u), u))
    for ck in (grp.get("competitor_keys") or []):
        comp = pool.get(ck)
        if comp and comp.get("url"):
            tasks.append(("comp", ck, comp["url"]))

    def _sync_one(kind: str, key: str, url: str) -> tuple[str, str, str]:
        if not force:
            existing = yt_fetcher.load_latest_snapshot(key)
            if _is_snapshot_fresh(existing, max_age_hours=4.0):
                return kind, key, "fresh"
        yt_fetcher.sync_channel(url, key, max_videos=20, enrich_top=4)
        return kind, key, "synced"

    with ThreadPoolExecutor(max_workers=4) as ex:
        fut_map = {ex.submit(_sync_one, kind, k, u): (kind, k, u) for kind, k, u in tasks}
        for fut in as_completed(fut_map):
            kind, k, _ = fut_map[fut]
            try:
                _, _, flag = fut.result()
                if flag == "fresh":
                    skipped_fresh.append(k)
                (synced_my if kind == "my" else synced_comp).append(k)
            except Exception as e:
                errors.append(f"{kind}:{k}: {e}")

    disc_res: dict[str, Any] = {}
    if run_discovery:
        try:
            disc_res = competitor_discovery.discover_booming_competitors(
                group_key,
                custom_queries=custom_queries or None,
                auto_add_to_group=True,
            )
        except Exception as e:
            errors.append(f"discovery: {e}")

    return {
        "group_key": group_key,
        "synced_my": synced_my,
        "synced_comp": synced_comp,
        "skipped_fresh": skipped_fresh,
        "discovery_found": disc_res.get("found_count", 0),
        "errors": errors,
    }


def collect_local_analysis_targets(group_key: str, max_ours: int = 2, max_comp: int = 2) -> list[dict[str, Any]]:
    vault_store.deduplicate_group(group_key)
    vault = vault_store.load_vault()
    grp = vault.get("groups", {}).get(group_key, {})
    niche = grp.get("niche", "slow_english")

    ours: list[dict[str, Any]] = []
    comps: list[dict[str, Any]] = []
    seen: set[str] = set()

    for u in (grp.get("my_urls") or []):
        k = _slug_url(u)
        snap = yt_fetcher.load_latest_snapshot(k)
        if not snap:
            continue
        m = metrics_engine.compute_channel_metrics(snap, niche=niche)
        # Prioritize latest upload first, then weakest video
        picks = (m.get("latest_videos") or [])[:1] + (m.get("bottom_videos") or [])[:1]
        for v in picks:
            vid = v.get("video_id")
            if vid and vid not in seen and not v.get("is_short"):
                seen.add(vid)
                ours.append({
                    "video_id": vid,
                    "url": f"https://www.youtube.com/watch?v={vid}",
                    "title": v.get("title", ""),
                    "channel_name": m.get("channel_name", k),
                    "ownership": "ours",
                    "outlier_score": v.get("outlier_score", 0),
                })

    # Prioritize booming competitors with Outlier >= 3x!
    comp_candidates: list[dict[str, Any]] = []
    for ck in (grp.get("competitor_keys") or [])[:10]:
        snap = yt_fetcher.load_latest_snapshot(ck)
        if not snap:
            continue
        m = metrics_engine.compute_channel_metrics(snap, niche=niche)
        for v in (m.get("viral_outliers") or m.get("top_videos") or [])[:2]:
            vid = v.get("video_id")
            if vid and vid not in seen and not v.get("is_short"):
                comp_candidates.append({
                    "video_id": vid,
                    "url": f"https://www.youtube.com/watch?v={vid}",
                    "title": v.get("title", ""),
                    "channel_name": m.get("channel_name", ck),
                    "ownership": "competitor",
                    "outlier_score": v.get("outlier_score", 0),
                })
    comp_candidates.sort(key=lambda x: float(x.get("outlier_score") or 0), reverse=True)
    for c in comp_candidates:
        if c["video_id"] not in seen:
            seen.add(c["video_id"])
            comps.append(c)
        if len(comps) >= max_comp:
            break

    return ours[:max_ours] + comps[:max_comp]


def run_build_dual_html(job: dict[str, Any], synthesis_path: str = "") -> dict[str, Any]:
    ensure_dirs()
    gk = job["group_key"]
    vault_store.deduplicate_group(gk)
    vault = vault_store.load_vault()
    grp = vault.get("groups", {}).get(gk) or {"key": gk, "name": job.get("group_name", gk), "niche": job.get("niche", "slow_english")}
    niche = grp.get("niche", "slow_english")

    our_metrics: list[dict[str, Any]] = []
    for u in (grp.get("my_urls") or []):
        snap = yt_fetcher.load_latest_snapshot(_slug_url(u))
        if snap:
            our_metrics.append(metrics_engine.compute_channel_metrics(snap, niche=niche))

    comp_metrics: list[dict[str, Any]] = []
    for ck in (grp.get("competitor_keys") or []):
        snap = yt_fetcher.load_latest_snapshot(ck)
        if snap:
            comp_metrics.append(metrics_engine.compute_channel_metrics(snap, niche=niche))

    disc_file = DATA_DIR / f"discoveries_{gk}.json"
    discovered = []
    if disc_file.is_file():
        try:
            discovered = json.loads(disc_file.read_text(encoding="utf-8")).get("discovered_competitors", [])
        except Exception:
            discovered = []

    all_m = our_metrics + comp_metrics
    keywords = metrics_engine.extract_niche_keywords(all_m)
    radar = metrics_engine.build_topic_radar(comp_metrics, keywords)

    # Load cached local video forensics (prioritize our channels + top competitors)
    local_analyses: list[dict[str, Any]] = []
    seen_la: set[str] = set()
    for target in collect_local_analysis_targets(gk, max_ours=3, max_comp=3):
        la = local_video_analyzer.get_cached_local_analysis(target["video_id"])
        if la and target["video_id"] not in seen_la:
            seen_la.add(target["video_id"])
            local_analyses.append(la)

    synthesis: dict[str, Any] = {}
    if synthesis_path:
        sp = Path(synthesis_path) if Path(synthesis_path).is_absolute() else (PLUGIN_ROOT / synthesis_path)
        if sp.is_file():
            try:
                synthesis = json.loads(sp.read_text(encoding="utf-8"))
            except Exception:
                synthesis = {}

    # Aggregate active issues for Weekly Memory Delta
    active_issues: list[str] = []
    for m in our_metrics:
        for f in (m.get("critical_faults") or []) + (m.get("warnings") or []):
            active_issues.append(f)
    for la in local_analyses:
        if la.get("ownership") == "ours":
            active_issues.extend(la.get("measured_issues") or [])

    keep_kill_test = synthesis.get("keep_kill_test") or metrics_engine.build_default_keep_kill_test(our_metrics, comp_metrics, local_analyses)
    pre_gate = metrics_engine.build_pre_upload_gate(our_metrics, local_analyses)
    exp_note = "; ".join(keep_kill_test.get("test") or [])[:220]

    mem_delta = memory_store.compute_memory_delta(gk, our_metrics, comp_metrics, discovered, active_issues, experiment_note=exp_note)
    memory_store.save_weekly_snapshot(gk, mem_delta)

    # Export Production Bridge
    bridge_playbook = {
        "next_3_video_briefs": synthesis.get("next_3_video_briefs") or [],
        "ypp_monetization_verdict": synthesis.get("ypp_coppa_verdict") or {},
        "length_strategy_roman_urdu": synthesis.get("length_strategy_roman_urdu") or "",
        "visual_changes_guide_roman_urdu": synthesis.get("audio_pacing_audit_roman_urdu") or "",
    }
    bridge_paths = bridge_exporter.export_production_bridge(grp, our_metrics, comp_metrics, [], bridge_playbook, keywords)

    # Build BOTH Long-Coded Offline HTML Dashboards
    rep = dual_report_builder.build_dual_html_reports(
        group=grp,
        our_metrics=our_metrics,
        comp_metrics=comp_metrics,
        discovered=discovered,
        local_analyses=local_analyses,
        keywords=keywords,
        radar=radar,
        memory_delta=mem_delta,
        synthesis=synthesis,
        pre_upload_gate=pre_gate,
        keep_kill_test=keep_kill_test,
        studio_notes=job.get("studio_metrics_notes", ""),
        bridge_paths=bridge_paths,
    )

    # Copy all deliverables into zero-overwrite local_output_dir
    out_visual = rep["visual_guide_html"]
    out_play = rep["strategy_playbook_html"]
    out_brief = bridge_paths["brief_md"]
    out_editor = bridge_paths["editor_spec_json"]
    if job.get("local_output_dir"):
        out_dir = Path(job["local_output_dir"])
        out_dir.mkdir(parents=True, exist_ok=True)
        for src in (rep["visual_guide_html"], rep["strategy_playbook_html"], rep["summary_md"], bridge_paths["brief_md"], bridge_paths["editor_spec_json"], bridge_paths["patterns_json"]):
            if src and Path(src).is_file():
                shutil.copy2(src, out_dir / Path(src).name)
        out_visual = str(out_dir / Path(rep["visual_guide_html"]).name)
        out_play = str(out_dir / Path(rep["strategy_playbook_html"]).name)
        out_brief = str(out_dir / Path(bridge_paths["brief_md"]).name)
        out_editor = str(out_dir / Path(bridge_paths["editor_spec_json"]).name)

    job_store.update_job_progress(
        job["job_id"],
        phase="Stage 05: Both HTML Dashboards & Bridge Ready",
        percent=100,
        status="completed",
        visual_guide_html=out_visual,
        strategy_playbook_html=out_play,
        bridge_paths=bridge_paths,
    )
    job_store.log_completed_report(job, out_visual, out_play, out_brief, out_editor)

    return {
        "visual_guide_html": out_visual,
        "strategy_playbook_html": out_play,
        "summary_md": rep["summary_md"],
        "bridge": bridge_paths,
        "memory_delta": mem_delta.get("summary_roman_urdu", ""),
        "keep_kill_test": keep_kill_test,
    }


def main() -> None:
    p = argparse.ArgumentParser(description="YT Growth Strategist v3.0 (Zero-API Sequential Engine)")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check-tools")
    sub.add_parser("list")

    sj = sub.add_parser("sync-job")
    sj.add_argument("--job", required=True)
    sj.add_argument("--discover", action="store_true")
    sj.add_argument("--force", action="store_true")

    aj = sub.add_parser("analyze-job")
    aj.add_argument("--job", required=True)
    aj.add_argument("--max-ours", type=int, default=2)
    aj.add_argument("--max-comp", type=int, default=2)
    aj.add_argument("--whisper", action="store_true")
    aj.add_argument("--keep-mp4", action="store_true")
    aj.add_argument("--skip-download", action="store_true")
    aj.add_argument("--force", action="store_true")

    bj = sub.add_parser("build-dual-html")
    bj.add_argument("--job", required=True)
    bj.add_argument("--synthesis", default="")

    dc = sub.add_parser("discover")
    dc.add_argument("--group", required=True)

    args = p.parse_args()
    if args.cmd == "check-tools":
        print(json.dumps(local_video_analyzer.check_local_tools(), indent=2))
    elif args.cmd == "list":
        v = vault_store.load_vault()
        for gk, g in v.get("groups", {}).items():
            print(f"{gk}: my={len(g.get('my_urls', []))}, comps={len(g.get('competitor_keys', []))}")
    elif args.cmd == "discover":
        res = competitor_discovery.discover_booming_competitors(args.group)
        print(json.dumps({"found_count": res.get("found_count", 0), "added": len(res.get("auto_added_keys", []))}))
    elif args.cmd == "sync-job":
        job = _load_job(args.job)
        job_store.update_job_progress(job["job_id"], "Stage 01: Auto-Fetcher & Outlier Radar", 20, "running")
        res = run_group_sync(
            job["group_key"],
            run_discovery=args.discover or job.get("discover_new_competitors", True),
            custom_queries=job.get("niche_keywords"),
            force=args.force,
        )
        print(json.dumps(res, ensure_ascii=False))
    elif args.cmd == "analyze-job":
        job = _load_job(args.job)
        job_store.update_job_progress(job["job_id"], "Stage 02: Local Video Forensics (FFmpeg + Whisper)", 45, "running")
        targets = collect_local_analysis_targets(job["group_key"], max_ours=args.max_ours, max_comp=args.max_comp)
        out = []
        for t in targets:
            res = local_video_analyzer.analyze_video_local(
                video_url=t["url"],
                video_id=t["video_id"],
                ownership=t["ownership"],
                channel_name=t["channel_name"],
                force=args.force,
                use_whisper=args.whisper or bool(job.get("use_whisper")),
                keep_mp4=args.keep_mp4,
                skip_download=args.skip_download,
            )
            out.append({
                "video_id": t["video_id"],
                "ownership": t["ownership"],
                "title": (res.get("meta") or {}).get("title", "")[:60],
                "cuts_per_min": (res.get("pacing") or {}).get("cuts_per_min"),
                "longest_static_sec": (res.get("pacing") or {}).get("longest_static_shot_sec"),
                "silence_pct": (res.get("audio") or {}).get("silence_pct"),
                "avg_wpm": (res.get("transcript") or {}).get("avg_wpm"),
                "comments": (res.get("comments") or {}).get("total_fetched", 0),
                "hook_grid": (res.get("assets") or {}).get("hook_grid_path", ""),
                "timeline_grid": (res.get("assets") or {}).get("timeline_grid_path", ""),
                "flagged_grid": (res.get("assets") or {}).get("flagged_grid_path", ""),
                "thumb_path": (res.get("assets") or {}).get("thumb_path", ""),
                "cache_json": str(DATA_DIR / "video_cache" / f"{t['video_id']}_local.json"),
            })
        print(json.dumps({"analyzed_count": len(out), "videos": out}, ensure_ascii=False))
    elif args.cmd == "build-dual-html":
        job = _load_job(args.job)
        job_store.update_job_progress(job["job_id"], "Stage 04: Building Dual HTML Dashboards", 88, "running")
        res = run_build_dual_html(job, synthesis_path=args.synthesis or job.get("synthesis_file", ""))
        print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
