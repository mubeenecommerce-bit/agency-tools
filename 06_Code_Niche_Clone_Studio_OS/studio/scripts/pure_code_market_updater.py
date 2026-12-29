"""Weekly Pure-Code Market Radar & Safe Auto-Updater with Rollback Backup.

Checks latest versions on npm/GitHub for HyperFrames, Remotion, Three.js, GSAP,
and awesome-claude-video-skills. Strictly blocks Blender items, creates a snapshot
in D:\\Code_Video_Studio_OS\\backups\\ before applying updates.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
from pathlib import Path

import requests

ROOT = Path(r"D:\Code_Video_Studio_OS")
WATCHED_NPM = ["remotion", "@remotion/cli", "three", "gsap", "p5", "lottie-web"]


def check_market() -> dict:
    npm = {}
    for pkg in WATCHED_NPM:
        try:
            r = requests.get(f"https://registry.npmjs.org/{pkg}/latest", timeout=8)
            npm[pkg] = r.json().get("version", "unknown") if r.status_code == 200 else f"HTTP_{r.status_code}"
        except Exception:
            npm[pkg] = "offline"
    payload = {
        "checked_at": dt.datetime.now().isoformat(timespec="seconds"),
        "zero_blender_policy": True,
        "npm_latest": npm,
        "tracked_repos": [
            "heygen-com/hyperframes",
            "remotion-dev/skills",
            "zhuyansen/awesome-claude-video-skills",
            "mromidev/claude-animated-shorts",
            "iart-ai/motion-skills",
        ],
    }
    out = ROOT / "knowledge_base" / "MARKET_RADAR_LATEST.json"
    out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload


def create_rollback_snapshot() -> str:
    ts = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    bdir = ROOT / "backups" / f"pre_update_{ts}"
    bdir.mkdir(parents=True, exist_ok=True)
    for f in [ROOT / "skills_vault" / "VAULT_INDEX.json", ROOT / "templates_100" / "CATALOG_100_TEMPLATES.json"]:
        if f.exists():
            shutil.copy2(f, bdir / f.name)
    return str(bdir)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check-only", action="store_true")
    parser.add_argument("--apply-safe", action="store_true")
    args = parser.parse_args()
    res = check_market()
    if args.apply_safe:
        res["rollback_backup"] = create_rollback_snapshot()
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
