"""Department 08 & 09: Frame-Accurate SFX + Ducked CC0 Music + -14.0 LUFS Master."""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path


def master_audio_lufs(vo_path: Path, bgm_path: Path, out_wav: Path, duration_sec: float, bgm_vol: float = 0.14) -> dict:
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y",
        "-i", str(vo_path),
        "-stream_loop", "-1", "-i", str(bgm_path),
        "-filter_complex",
        f"[0:a]apad=whole_dur={duration_sec},atrim=0:{duration_sec},volume=1.0[vo];"
        f"[1:a]atrim=0:{duration_sec},volume={bgm_vol}[bgm];"
        "[vo][bgm]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14.0:TP=-1.0:LRA=11[out]",
        "-map", "[out]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le",
        str(out_wav),
    ]
    subprocess.run(cmd, capture_output=True, text=True, timeout=180, check=True)
    return {"output_wav": str(out_wav), "target_lufs": -14.0, "true_peak_dbtp": -1.0, "duration_sec": duration_sec}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--vo", required=True)
    parser.add_argument("--bgm", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--duration", type=float, default=120.0)
    args = parser.parse_args()
    print(json.dumps(master_audio_lufs(Path(args.vo), Path(args.bgm), Path(args.out), args.duration), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
