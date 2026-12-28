"""16 GB Laptop Light Shield — Safe Zombie Cleaner & RAM Hygiene (v12.0).

Safety Laws:
- Supports `--dry-run` (default safe inspection) and `--clean`.
- Targets ONLY stale headless Playwright/Chromium render helpers and orphaned FFmpeg workers
  whose command line explicitly includes `--headless` or Slow English temp scratch paths.
- NEVER kills the user's real Chrome, Edge, VS Code, or Antigravity browser sessions!
- Cleans stale temporary PNG/concat scratch directories inside `D:\\Slow_English_Editor_Studio\\jobs\\_tmp`.
"""

from __future__ import annotations

import argparse
import json
import shutil
import time
from pathlib import Path
from typing import Any

import psutil

from hardware_gpu_detector import detect_hardware_encoders

LOCAL_STUDIO_ROOT = Path(r"D:\Slow_English_Editor_Studio")
STALE_TEMP_DIRS = [
    LOCAL_STUDIO_ROOT / "jobs" / "_tmp",
    LOCAL_STUDIO_ROOT / "backups" / "_scratch",
]
STALE_AGE_SECONDS = 3600  # 1 hour


def collect_laptop_telemetry() -> dict[str, Any]:
    vm = psutil.virtual_memory()
    disk_target = "D:\\" if Path("D:\\").exists() else "C:\\"
    du = psutil.disk_usage(disk_target)
    hw = detect_hardware_encoders()
    return {
        "ram_total_gb": round(vm.total / (1024 ** 3), 2),
        "ram_used_gb": round(vm.used / (1024 ** 3), 2),
        "ram_available_gb": round(vm.available / (1024 ** 3), 2),
        "ram_percent": round(vm.percent, 1),
        "disk_mount": disk_target,
        "disk_free_gb": round(du.free / (1024 ** 3), 2),
        "h264_qsv_available": hw.get("h264_qsv_available", False),
        "preferred_local_gpu": hw.get("preferred_local_gpu", "none"),
    }


def _is_safe_zombie_candidate(proc: psutil.Process) -> tuple[bool, str]:
    try:
        name = (proc.name() or "").lower()
        cmdline = " ".join(proc.cmdline() or []).lower()
        age_sec = time.time() - proc.create_time()
    except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
        return False, ""

    # Strictly NEVER touch real interactive Chrome/Edge/Brave/Firefox profiles
    if "chrome.exe" in name or "msedge.exe" in name:
        if "--headless" in cmdline and ("playwright" in cmdline or "slow_english_editor_studio" in cmdline):
            if age_sec > 300:
                return True, f"Stale headless Playwright helper ({int(age_sec)}s old)"
        return False, ""

    if "chromium" in name and "--headless" in cmdline and age_sec > 300:
        return True, f"Stale headless Chromium helper ({int(age_sec)}s old)"

    if "ffmpeg" in name and "slow_english_editor_studio" in cmdline and age_sec > 1800:
        return True, f"Orphaned Slow English FFmpeg worker ({int(age_sec)}s old)"

    return False, ""


def run_laptop_shield(clean: bool = False) -> dict[str, Any]:
    candidates: list[dict[str, Any]] = []
    terminated: list[int] = []
    temp_items: list[str] = []
    freed_bytes = 0

    for proc in psutil.process_iter(["pid", "name"]):
        ok, reason = _is_safe_zombie_candidate(proc)
        if not ok:
            continue
        info = {"pid": proc.pid, "name": proc.info.get("name", ""), "reason": reason}
        candidates.append(info)
        if clean:
            try:
                proc.terminate()
                proc.wait(timeout=3)
                terminated.append(proc.pid)
            except Exception:
                try:
                    proc.kill()
                    terminated.append(proc.pid)
                except Exception:
                    pass

    now = time.time()
    for tdir in STALE_TEMP_DIRS:
        if not tdir.is_dir():
            continue
        for item in tdir.iterdir():
            try:
                age = now - item.stat().st_mtime
                if age < STALE_AGE_SECONDS:
                    continue
                size = item.stat().st_size if item.is_file() else sum(
                    f.stat().st_size for f in item.rglob("*") if f.is_file()
                )
                temp_items.append(str(item))
                if clean:
                    if item.is_dir():
                        shutil.rmtree(item, ignore_errors=True)
                    else:
                        item.unlink(missing_ok=True)
                    freed_bytes += size
            except Exception:
                pass

    return {
        "mode": "clean" if clean else "dry_run",
        "safe_guard": "Real Chrome/Edge browsers untouched",
        "zombie_candidates": candidates,
        "terminated_pids": terminated,
        "stale_temp_items": temp_items,
        "freed_mb": round(freed_bytes / (1024 * 1024), 2),
        "telemetry": collect_laptop_telemetry(),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Slow English v12.0 Laptop Light Shield")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--dry-run", action="store_true", help="Inspect without deleting or terminating")
    group.add_argument("--clean", action="store_true", help="Safely clean stale helpers and scratch temps")
    args = parser.parse_args()
    res = run_laptop_shield(clean=bool(args.clean))
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
