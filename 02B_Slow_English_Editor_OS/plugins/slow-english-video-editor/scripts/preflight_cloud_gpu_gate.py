"""RULE #0 — Unbypassable Pre-Flight Cloud-GPU & MCP Gate (v12.0).

Checks live runtime readiness before ANY Slow English edit, Whisper run,
karaoke build, or Day 1-7 batch queue:
  1. `colab_gpu_live`        — live Colab runtime bridge / signal check
  2. `workspace_auth_live`   — persistent Google Workspace / Drive token check
  3. `active_editor_mcp_live`— Slow English Editor MCP config & server integrity
  4. `flow_mcp_status`       — optional Flow connector / local flow-mcp status
  5. `laptop_telemetry`      — live psutil RAM, disk, and QuickSync `h264_qsv` telemetry

Outputs `D:\\Slow_English_Editor_Studio\\jobs\\PREFLIGHT_STATUS.json`.
"""

from __future__ import annotations

import argparse
import json
import os
import socket
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from laptop_light_shield import collect_laptop_telemetry

SCRIPTS_DIR = Path(__file__).resolve().parent
PLUGIN_ROOT = SCRIPTS_DIR.parent
LOCAL_STUDIO_ROOT = Path(r"D:\Slow_English_Editor_Studio")
PREFLIGHT_OUT = LOCAL_STUDIO_ROOT / "jobs" / "PREFLIGHT_STATUS.json"
COLAB_HEARTBEAT_FILE = LOCAL_STUDIO_ROOT / "inbox_bridge" / "colab_gpu_heartbeat.json"
WORKSPACE_TOKEN_FILE = Path(r"C:\Users\user\.gemini\google_workspace_persistent\token.json")
KAGGLE_JSON_FILE = Path.home() / ".kaggle" / "kaggle.json"
FLOW_MCP_DIR = Path(r"D:\flow-mcp")


def _probe_tcp(host: str, port: int, timeout: float = 0.4) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def _check_colab_gpu_live() -> dict[str, Any]:
    # 1. Explicit environment override or bridge signal from connected Colab MCP session
    env_flag = os.environ.get("SE_COLAB_GPU_CONNECTED", "").strip().lower()
    if env_flag in ("1", "true", "yes", "connected"):
        return {
            "live": True,
            "tier": "tier1_colab_gpu",
            "gpu_name": os.environ.get("SE_COLAB_GPU_NAME", "NVIDIA T4 / L4 (Colab)"),
            "source": "env_signal",
        }

    # 2. Fresh heartbeat written by shared ~/.gemini/config/colab_live_session_state.json OR local bridge (<= 4 hr fresh)
    shared_colab_file = Path.home() / ".gemini" / "config" / "colab_live_session_state.json"
    for hb_path in (shared_colab_file, COLAB_HEARTBEAT_FILE):
        if hb_path.is_file():
            try:
                hb = json.loads(hb_path.read_text(encoding="utf-8"))
                ts = hb.get("verified_epoch") or hb.get("updated_at_epoch") or 0
                age_sec = datetime.now(timezone.utc).timestamp() - float(ts)
                if hb.get("connected") is True and 0 <= age_sec <= 14400:
                    return {
                        "live": True,
                        "tier": "tier1_colab_gpu",
                        "gpu_name": hb.get("gpu_name") or hb.get("gpu_tier") or "NVIDIA Cloud GPU",
                        "age_sec": int(age_sec),
                        "source": str(hb_path.name),
                    }
            except Exception:
                pass

    # 3. Kaggle Tier 2 backup check (still flags Colab disconnected so user sees real status)
    kaggle_ready = KAGGLE_JSON_FILE.is_file() or bool(os.environ.get("KAGGLE_KEY"))
    return {
        "live": False,
        "tier": "tier2_kaggle_ready" if kaggle_ready else "disconnected",
        "kaggle_backup_ready": kaggle_ready,
        "gpu_name": "Not Connected",
        "source": "live_probe",
        "action_needed": "Call open_colab_browser_connection / trigger_colab_connect to connect Colab NVIDIA GPU.",
    }


def _check_workspace_auth_live() -> dict[str, Any]:
    if WORKSPACE_TOKEN_FILE.is_file():
        try:
            data = json.loads(WORKSPACE_TOKEN_FILE.read_text(encoding="utf-8"))
            has_token = bool(data.get("token") or data.get("refresh_token") or data.get("access_token"))
            return {
                "live": has_token,
                "token_path": str(WORKSPACE_TOKEN_FILE),
                "provider": "google-workspace-persistent",
            }
        except Exception as exc:
            return {"live": False, "token_path": str(WORKSPACE_TOKEN_FILE), "error": str(exc)}
    return {
        "live": False,
        "token_path": str(WORKSPACE_TOKEN_FILE),
        "provider": "google-workspace-persistent",
    }


def _check_editor_mcp_live() -> dict[str, Any]:
    cfg_ok = (PLUGIN_ROOT / "mcp_config.json").is_file()
    srv_ok = (SCRIPTS_DIR / "mcp_server.py").is_file()
    return {
        "live": bool(cfg_ok and srv_ok),
        "plugin": "slow-english-video-editor",
        "server_key": "slow-english-video-editor_se",
        "mcp_config_present": cfg_ok,
        "mcp_server_present": srv_ok,
    }


def _check_flow_mcp_status() -> dict[str, Any]:
    cdp_9333 = _probe_tcp("127.0.0.1", 9333)
    gui_8787 = _probe_tcp("127.0.0.1", 8787)
    installed = FLOW_MCP_DIR.is_dir()
    return {
        "installed": installed,
        "cdp_9333_open": cdp_9333,
        "studio_8787_open": gui_8787,
        "live": bool(cdp_9333 or gui_8787),
        "optional_for_editing": True,
    }


def run_preflight_gate(emergency_local_override: bool = False) -> dict[str, Any]:
    colab = _check_colab_gpu_live()
    workspace = _check_workspace_auth_live()
    editor_mcp = _check_editor_mcp_live()
    flow = _check_flow_mcp_status()
    laptop = collect_laptop_telemetry()

    blocking_reasons: list[str] = []
    if not editor_mcp["live"]:
        blocking_reasons.append("Slow English Video Editor MCP server files missing.")
    if not workspace["live"]:
        blocking_reasons.append("Google Workspace Persistent Drive auth token missing/expired.")

    cloud_gpu_ready = bool(colab["live"] or colab.get("kaggle_backup_ready"))
    local_qsv_allowed = bool(emergency_local_override and laptop.get("h264_qsv_available"))

    if not cloud_gpu_ready and not local_qsv_allowed:
        if emergency_local_override and not laptop.get("h264_qsv_available"):
            blocking_reasons.append(
                "Emergency Local Override requested, but Intel QuickSync (h264_qsv) was not detected — silent CPU rendering is blocked."
            )
        else:
            blocking_reasons.append(
                "Colab NVIDIA GPU connected nahi hai (aur Kaggle backup bhi active nahi). Silent local CPU render BLOCKED hai."
            )

    if laptop["ram_percent"] >= 92.0:
        blocking_reasons.append(
            f"Laptop RAM critically high ({laptop['ram_percent']}%). Pehle run_laptop_light_cleanup chalayein."
        )

    gate_passed = len(blocking_reasons) == 0

    if gate_passed and colab["live"]:
        banner = (
            f"GREEN GATE PASSED: Colab NVIDIA GPU ({colab['gpu_name']}) + Drive Persistent + "
            f"Slow English Editor MCP LIVE! Laptop RAM {laptop['ram_percent']}% safe hai."
        )
    elif gate_passed and local_qsv_allowed:
        banner = (
            f"AMBER OVERRIDE ACTIVE: User-authorized Emergency Local Intel QuickSync (h264_qsv) active. "
            f"Laptop RAM {laptop['ram_percent']}%. Colab connect karna ab bhi recommended hai."
        )
    elif gate_passed and colab.get("kaggle_backup_ready"):
        banner = (
            "GREEN GATE PASSED (TIER 2 KAGGLE): Kaggle 30hr/wk Cloud GPU Backup ready + Drive Persistent LIVE!"
        )
    else:
        banner = (
            "RED GATE BLOCKED: Colab NVIDIA GPU disconnected hai — heavy render LOCKED! "
            "Pehle 'Connect Colab GPU Now' dabayein (ya explicit Emergency QuickSync Override check karein)."
        )

    status: dict[str, Any] = {
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "plugin": "slow-english-video-editor",
        "version": "12.0.0",
        "gate_passed": gate_passed,
        "emergency_local_override": bool(emergency_local_override),
        "code_rescue_enabled": False,
        "colab_gpu_live": colab["live"],
        "workspace_auth_live": workspace["live"],
        "active_editor_mcp_live": editor_mcp["live"],
        "flow_mcp_status": flow,
        "laptop_telemetry": laptop,
        "details": {
            "colab": colab,
            "workspace": workspace,
            "editor_mcp": editor_mcp,
        },
        "blocking_reasons": blocking_reasons,
        "roman_urdu_banner": banner,
    }

    PREFLIGHT_OUT.parent.mkdir(parents=True, exist_ok=True)
    PREFLIGHT_OUT.write_text(json.dumps(status, indent=2, ensure_ascii=False), encoding="utf-8")
    return status


def main() -> None:
    parser = argparse.ArgumentParser(description="Slow English v12.0 Pre-Flight Cloud-GPU & MCP Gate")
    parser.add_argument("--emergency-local-override", action="store_true")
    args = parser.parse_args()
    res = run_preflight_gate(emergency_local_override=bool(args.emergency_local_override))
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
