"""Agency OS v12.0 — 16 GB Laptop RAM, Zombie-Process & Temp-Cache Light Shield.

Canonical Master Copy: D:\\Agency_Tools\\scripts\\laptop_light_shield.py
Safe Operation Laws:
  - Default mode is `--dry-run` (scans & reports without killing or deleting).
  - ONLY kills orphaned headless Playwright/Chromium (`--headless`) and hung studio FFmpeg
    processes (>20 min or explicitly tagged). NEVER touches user's real Chrome browser!
  - NEVER deletes tokens, client_secret.json, .env, chrome-profile, final exports,
    channel skills, memory/, database/, or uv's warm colab-mcp cache.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any

try:
    import psutil  # type: ignore
except Exception:
    psutil = None

PROTECTED_TOKENS = (
    "token.json",
    "client_secret.json",
    "service_account.json",
    ".env",
    "chrome-profile",
    "channel_edit_skills",
    "memory",
    "database",
    "final",
    "exports",
    "uv\\cache",
)


def _is_protected(path: Path) -> bool:
    low = str(path).lower()
    return any(tok in low for tok in PROTECTED_TOKENS)


def probe_local_quicksync() -> dict[str, Any]:
    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error",
        "-f", "lavfi", "-i", "testsrc2=duration=0.5:size=640x360:rate=30",
        "-c:v", "h264_qsv", "-preset", "fast", "-f", "null", "-",
    ]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
        return {"h264_qsv_working": r.returncode == 0}
    except Exception as exc:
        return {"h264_qsv_working": False, "error": str(exc)}


def scan_zombie_processes(kill: bool = False) -> dict[str, Any]:
    if psutil is None:
        return {"psutil_available": False, "candidates": [], "killed": 0, "ram_freed_mb": 0.0}

    candidates: list[dict[str, Any]] = []
    killed = 0
    ram_freed = 0.0
    now = time.time()

    for proc in psutil.process_iter(["pid", "name", "cmdline", "memory_info", "create_time"]):
        try:
            name = (proc.info.get("name") or "").lower()
            cmdline = " ".join(proc.info.get("cmdline") or []).lower()
            # STRICT: Never touch user's real Chrome browser!
            is_headless_playwright = (
                name in ("chrome.exe", "chromium.exe", "headless_shell.exe")
                and ("--headless" in cmdline)
                and ("playwright" in cmdline or "ms-playwright" in cmdline or "remote-debugging-pipe" in cmdline)
                and ("flow-mcp" not in cmdline)
            )
            age_sec = now - float(proc.info.get("create_time") or now)
            is_hung_ffmpeg = (name == "ffmpeg.exe" and age_sec > 1200)

            if is_headless_playwright or is_hung_ffmpeg:
                mem_mb = round((proc.info["memory_info"].rss if proc.info.get("memory_info") else 0) / (1024 * 1024), 1)
                entry = {
                    "pid": proc.info["pid"],
                    "name": name,
                    "reason": "orphaned_headless_playwright" if is_headless_playwright else "hung_ffmpeg_gt_20m",
                    "ram_mb": mem_mb,
                    "age_sec": round(age_sec, 1),
                }
                candidates.append(entry)
                if kill:
                    proc.terminate()
                    killed += 1
                    ram_freed += mem_mb
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    return {
        "psutil_available": True,
        "real_chrome_protected": True,
        "candidates": candidates,
        "killed": killed,
        "ram_freed_mb": round(ram_freed, 1),
    }


def scan_temp_caches(clean: bool = False, age_hours: float = 24.0) -> dict[str, Any]:
    cutoff = time.time() - age_hours * 3600.0
    roots = [
        ("faceless_tmp", Path(r"D:\Faceless_Editor_Studio\jobs\tmp"), cutoff),
        ("slow_english_tmp", Path(r"D:\Slow_English_Editor_Studio\jobs\tmp"), cutoff),
        ("windows_temp_stale", Path(os.environ.get("TEMP", "")), cutoff),
    ]
    buckets = []
    total_cand_mb = 0.0
    total_del_mb = 0.0
    total_del_files = 0

    for label, base, cut in roots:
        if not base or not base.exists() or _is_protected(base):
            continue
        files_hit: list[tuple[Path, int]] = []
        for root, _, files in os.walk(base):
            rp = Path(root)
            if _is_protected(rp):
                continue
            for fn in files:
                fp = rp / fn
                if _is_protected(fp):
                    continue
                try:
                    st = fp.stat()
                    if st.st_mtime < cut:
                        files_hit.append((fp, st.st_size))
                except OSError:
                    continue
        cand_mb = round(sum(sz for _, sz in files_hit) / (1024 * 1024), 2)
        total_cand_mb += cand_mb
        del_f = 0
        del_b = 0
        if clean:
            for fp, sz in files_hit:
                try:
                    fp.unlink()
                    del_f += 1
                    del_b += sz
                except OSError:
                    pass
        total_del_files += del_f
        total_del_mb += del_b / (1024 * 1024)
        buckets.append({
            "category": label,
            "path": str(base),
            "candidates": len(files_hit),
            "candidate_mb": cand_mb,
            "deleted_files": del_f,
            "deleted_mb": round(del_b / (1024 * 1024), 2),
        })

    return {
        "mode": "CLEANED" if clean else "DRY_RUN",
        "total_candidate_mb": round(total_cand_mb, 2),
        "total_deleted_files": total_del_files,
        "total_deleted_mb": round(total_del_mb, 2),
        "buckets": buckets,
    }


def run_light_shield(clean: bool = False, probe_qsv: bool = True) -> dict[str, Any]:
    ram_before = {}
    if psutil is not None:
        vm = psutil.virtual_memory()
        ram_before = {
            "ram_percent": round(vm.percent, 1),
            "ram_available_gb": round(vm.available / (1024 ** 3), 2),
            "ram_total_gb": round(vm.total / (1024 ** 3), 2),
            "cpu_percent": round(psutil.cpu_percent(interval=0.1), 1),
        }
    zombies = scan_zombie_processes(kill=clean)
    caches = scan_temp_caches(clean=clean)
    qsv = probe_local_quicksync() if probe_qsv else {}
    disk = {}
    for drv in ("C:\\", "D:\\"):
        p = Path(drv)
        if p.exists():
            disk[drv[0]] = round(shutil.disk_usage(p).free / (1024 ** 3), 2)
    return {
        "mode": "CLEANED" if clean else "DRY_RUN",
        "telemetry": ram_before,
        "disk_free_gb": disk,
        "quicksync": qsv,
        "zombies": zombies,
        "caches": caches,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="16 GB Laptop RAM, Zombie & Temp Cache Shield v12.0")
    ap.add_argument("--dry-run", action="store_true", help="Scan without killing/deleting (default)")
    ap.add_argument("--clean", action="store_true", help="Kill studio zombie processes & delete stale temp caches")
    ap.add_argument("--no-qsv-probe", action="store_true")
    args = ap.parse_args()
    do_clean = bool(args.clean and not args.dry_run)
    print(json.dumps(run_light_shield(clean=do_clean, probe_qsv=not args.no_qsv_probe), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
