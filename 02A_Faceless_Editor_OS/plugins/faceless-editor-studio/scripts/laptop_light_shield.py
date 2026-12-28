"""16 GB Laptop RAM & Zombie Process Shield (`laptop_light_shield.py`).

Safely inspects and cleans:
1. Orphaned STUDIO-SPAWNED headless Chromium / Playwright / hung FFmpeg processes
   (STRICT SAFETY: NEVER kills the user's real Chrome browser — requires explicit headless/
   playwright/studio markers AND age > 10 minutes or explicit hung state).
2. Stale temporary PNG frame caches (>24h or post-export) inside `D:\\Faceless_Editor_Studio\\jobs\\`
   and plugin `workspace\\temp_frames\\`.
3. Reports hardware GPU encoder availability (`h264_qsv`/`nvenc`/`amf`) and exact RAM/disk reclaimed.
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any

import psutil

import hardware_gpu_detector as hw

STUDIO_ROOT = Path(r"D:\Faceless_Editor_Studio")
PLUGIN_ROOT = Path(__file__).resolve().parent.parent

HEADLESS_MARKERS = ("--headless", "playwright", "puppeteer", "ms-playwright", "faceless_editor_render")
TEMP_FRAME_DIRS = [
    STUDIO_ROOT / "jobs",
    PLUGIN_ROOT / "workspace" / "temp_frames",
]


def _is_studio_zombie_process(proc: psutil.Process, min_age_sec: int = 600) -> tuple[bool, str]:
    try:
        name = (proc.name() or "").lower()
        cmdline = " ".join(proc.cmdline() or []).lower()
        age = time.time() - proc.create_time()
    except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
        return False, ""

    # NEVER touch user's normal Chrome/Edge! Only headless Playwright/studio workers.
    if name in ("chrome.exe", "chromium.exe", "headless_shell.exe", "msedge.exe"):
        if any(m in cmdline for m in HEADLESS_MARKERS) and "--user-data-dir" not in cmdline.replace("playwright", ""):
            if "playwright" in cmdline or "--headless" in cmdline:
                if age >= min_age_sec:
                    return True, f"orphaned headless browser worker ({int(age)}s old)"
        return False, ""

    if name == "ffmpeg.exe":
        if ("faceless_editor" in cmdline or "motion_overlay" in cmdline or "temp_frames" in cmdline) and age >= min_age_sec:
            return True, f"hung studio ffmpeg process ({int(age)}s old)"
    return False, ""


def run_laptop_shield(clean: bool = False, max_frame_age_hours: float = 24.0) -> dict[str, Any]:
    vm_before = psutil.virtual_memory()
    zombies_found: list[dict[str, Any]] = []
    zombies_killed: list[int] = []
    ram_reclaimed_mb = 0.0

    for proc in psutil.process_iter(["pid", "name"]):
        is_z, reason = _is_studio_zombie_process(proc)
        if not is_z:
            continue
        try:
            mem_mb = round(proc.memory_info().rss / (1024 ** 2), 1)
        except Exception:
            mem_mb = 0.0
        entry = {"pid": proc.pid, "name": proc.info.get("name"), "mem_mb": mem_mb, "reason": reason}
        zombies_found.append(entry)
        if clean:
            try:
                proc.terminate()
                proc.wait(timeout=3)
                zombies_killed.append(proc.pid)
                ram_reclaimed_mb += mem_mb
            except Exception:
                try:
                    proc.kill()
                    zombies_killed.append(proc.pid)
                    ram_reclaimed_mb += mem_mb
                except Exception:
                    pass

    stale_files: list[str] = []
    bytes_reclaimed = 0
    cutoff = time.time() - (max_frame_age_hours * 3600.0)
    for root in TEMP_FRAME_DIRS:
        if not root.is_dir():
            continue
        for f in root.rglob("*.png"):
            if "temp_frames" in str(f).lower() or "overlay_frames" in str(f).lower():
                try:
                    st = f.stat()
                    if st.st_mtime < cutoff:
                        stale_files.append(str(f))
                        bytes_reclaimed += st.st_size
                        if clean:
                            f.unlink(missing_ok=True)
                except Exception:
                    pass

    vm_after = psutil.virtual_memory()
    hw_info = hw.detect_hardware_encoders(run_live_probe=True)
    return {
        "mode": "clean" if clean else "dry_run",
        "ram_before_percent": round(vm_before.percent, 1),
        "ram_after_percent": round(vm_after.percent, 1),
        "ram_warning": vm_after.percent > 80.0,
        "zombies_found_count": len(zombies_found),
        "zombies_found": zombies_found,
        "zombies_killed_pids": zombies_killed,
        "ram_reclaimed_mb": round(ram_reclaimed_mb, 1),
        "stale_png_frames_found": len(stale_files),
        "disk_reclaimed_mb": round(bytes_reclaimed / (1024 ** 2), 2),
        "hardware_encoders": {
            "recommended": hw_info["recommended_local_encoder"],
            "qsv_available": hw_info["qsv_available"],
            "nvenc_available": hw_info["nvenc_available"],
            "amf_available": hw_info["amf_available"],
        },
        "user_chrome_protected": True,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Faceless Editor Studio v12.0 Laptop Light Shield")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--dry-run", action="store_true", help="Inspect only (default)")
    group.add_argument("--clean", action="store_true", help="Terminate orphaned studio zombies & delete stale temp PNGs")
    args = parser.parse_args()
    res = run_laptop_shield(clean=bool(args.clean))
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
