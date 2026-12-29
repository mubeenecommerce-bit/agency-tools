"""Master Orchestrator: Stage 1 Pre-Prod Boards -> Stage 2 Build -> Stage 3 3-Pass Refine -> Stage 4 Proof Gate."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent


def run_director_pipeline(out_dir: Path, hero_name: str = "Leo (TOI Pure-Code Hero)") -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    steps = [
        ("char_sheet", [sys.executable, str(SCRIPTS / "build_char_sheet_svg.py"), "--out", str(out_dir), "--hero", hero_name]),
        ("world_map", [sys.executable, str(SCRIPTS / "build_world_map_svg.py"), "--out", str(out_dir)]),
        ("storyboard", [sys.executable, str(SCRIPTS / "build_storyboard_svg.py"), "--out", str(out_dir)]),
        ("heavy_refiner", [sys.executable, str(SCRIPTS / "heavy_frame_refiner.py"), "--out", str(out_dir)]),
    ]
    results = {}
    for name, cmd in steps:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        if proc.returncode != 0:
            raise RuntimeError(f"Step {name} failed: {proc.stderr[:400]}")
        results[name] = json.loads(proc.stdout.strip())
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Director Mode v11.5 End-to-End Pipeline (ZERO BLENDER)")
    parser.add_argument("--out", default=r"D:\Code_Video_Studio_OS\director_studio\smoke_test")
    parser.add_argument("--hero", default="Leo (TOI Pure-Code Hero)")
    args = parser.parse_args()
    res = run_director_pipeline(Path(args.out), args.hero)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
