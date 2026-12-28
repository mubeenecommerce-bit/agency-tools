"""Cloud-First Render Router for Faceless Editor Studio v12.0.

Enforces the 3-Tier Cloud-First Heavy Render Policy:
- Tier 1 (Default): Google Colab NVIDIA GPU (`colab_gpu`) when live pre-flight gate passes.
- Tier 2 (Backup): Official Kaggle CLI Cloud GPU (`kaggle_gpu`, 30 hr/wk Dual-T4) when requested
  or when Colab is unavailable AND Kaggle CLI + `~/.kaggle/kaggle.json` are configured.
- Tier 3 (Emergency Override ONLY): Local Intel QuickSync `h264_qsv` (with Windows
  `BELOW_NORMAL_PRIORITY_CLASS` + max 4 threads) ONLY when `emergency_local_override=True`!

If Colab GPU is NOT live and `emergency_local_override` is False (and Kaggle isn't ready),
raises `RuntimeError("HARD_BLOCKED: Colab Cloud GPU not connected — refusing silent local CPU render!")`.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

import hardware_gpu_detector as hw
import preflight_cloud_gpu_gate as preflight


def _kaggle_available() -> bool:
    kaggle_json = Path.home() / ".kaggle" / "kaggle.json"
    return bool(kaggle_json.is_file() and shutil.which("kaggle"))


def route_render_execution(
    preferred_tier: str = "auto",
    emergency_local_override: bool = False,
    simulate_colab_down: bool = False,
) -> dict[str, Any]:
    pf = preflight.run_preflight_gate(simulate_colab_down=simulate_colab_down)
    tier_req = (preferred_tier or "auto").strip().lower()

    # Tier 1: Colab NVIDIA GPU
    if tier_req in ("auto", "colab", "colab_gpu") and pf.get("colab_gpu_live"):
        return {
            "selected_tier": "tier1_colab_nvidia_gpu",
            "execution_mode": "cloud_colab",
            "encoder": "h264_nvenc",
            "auto_disconnect_guard": True,
            "preflight": pf,
            "message": f"Routing heavy render to Tier 1 Google Colab NVIDIA GPU ({pf['colab_details'].get('gpu_name')}).",
        }

    # Tier 2: Official Kaggle CLI Cloud GPU (30hr/wk Dual-T4)
    if tier_req in ("auto", "kaggle", "kaggle_gpu") and _kaggle_available():
        return {
            "selected_tier": "tier2_kaggle_cloud_gpu",
            "execution_mode": "cloud_kaggle",
            "encoder": "h264_nvenc",
            "auto_disconnect_guard": True,
            "preflight": pf,
            "message": "Colab unavailable -> Routing to Tier 2 Official Kaggle Cloud GPU (30hr/wk Dual-T4).",
        }

    # Tier 3: Emergency Local Hardware Override ONLY when explicitly authorized!
    if emergency_local_override:
        hw_info = hw.detect_hardware_encoders(run_live_probe=True)
        enc = hw_info["recommended_local_encoder"]
        return {
            "selected_tier": "tier3_emergency_local_quicksync",
            "execution_mode": "local_hardware_override",
            "encoder": enc,
            "priority_flag": hw_info["windows_priority_flag"],
            "max_threads": hw_info["max_local_threads"],
            "auto_disconnect_guard": False,
            "preflight": pf,
            "warning": "EMERGENCY_LOCAL_OVERRIDE active: using local hardware encoder at BELOW_NORMAL priority.",
            "message": f"Emergency Local Override authorized -> using `{enc}` (max {hw_info['max_local_threads']} threads, BELOW_NORMAL).",
        }

    raise RuntimeError(
        "HARD_BLOCKED: Colab Cloud GPU not connected — refusing silent local CPU render! "
        "Connect Colab GPU via `open_colab_browser_connection` (or configure Kaggle CLI / pass explicit emergency_local_override=True)."
    )


if __name__ == "__main__":
    try:
        print(json.dumps(route_render_execution(), indent=2))
    except RuntimeError as exc:
        print(json.dumps({"blocked": True, "error": str(exc)}, indent=2))
        raise SystemExit(2)
