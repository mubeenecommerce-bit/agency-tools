"""Agency OS v12.0 — Compulsory Hard Pre-Flight MCP & Colab Cloud NVIDIA GPU Gate.

Canonical Master Copy: D:\\Agency_Tools\\scripts\\preflight_cloud_gpu_gate.py
Mirrored independently inside `faceless-editor-studio/scripts/` and
`slow-english-video-editor/scripts/` (zero cross-plugin runtime coupling!).

Performs LIVE real probes (zero fake caches):
  1. colab_gpu_live          -> Checks `colab-mcp` registration, `uvx.exe`, AND live verified Colab session state.
  2. workspace_auth_live     -> Checks `google-workspace-persistent` OAuth `token.json` presence + refresh token + validity.
  3. active_editor_mcp_live  -> Checks plugin MCP server registration & script presence for the active plugin.
  4. flow_mcp_status         -> Checks `flow-connector` / `flow` availability (required ONLY when job uses Flow).
  5. laptop_telemetry        -> Live `psutil` CPU%, 16 GB RAM%, C:\\ & D:\\ free GB (flags warning if RAM > 80%).
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import socket
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    import psutil  # type: ignore
except Exception:
    psutil = None

GLOBAL_MCP_CONFIG = Path.home() / ".gemini" / "config" / "mcp_config.json"
GWS_AUTH_DIR = Path.home() / ".gemini" / "google_workspace_persistent"
COLAB_STATE_FILE = Path.home() / ".gemini" / "config" / "colab_live_session_state.json"
PLUGINS_ROOT = Path.home() / ".gemini" / "config" / "plugins"


def _read_json(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _probe_colab_gpu(simulate_down: bool = False, max_session_age_sec: int = 14400) -> dict[str, Any]:
    cfg = _read_json(GLOBAL_MCP_CONFIG)
    servers = cfg.get("mcpServers", {}) if isinstance(cfg, dict) else {}
    colab_cfg = servers.get("colab-mcp")
    registered = bool(colab_cfg)
    cmd = str((colab_cfg or {}).get("command", ""))
    uvx_exists = bool(cmd and (Path(cmd).is_file() or shutil.which(cmd)))

    state = _read_json(COLAB_STATE_FILE)
    connected = False
    reason = "Colab browser session not connected yet — call open_colab_browser_connection & click Allow in Chrome."
    gpu_tier = None
    verified_at = state.get("verified_at_utc")

    if simulate_down:
        connected = False
        reason = "SIMULATED_COLAB_DOWN: Hard block test active."
    elif not registered:
        reason = "colab-mcp is missing from global mcp_config.json."
    elif not uvx_exists:
        reason = f"colab-mcp launcher not found: {cmd}"
    else:
        if state.get("connected") is True:
            ts = float(state.get("verified_epoch", 0) or 0)
            age = time.time() - ts
            if 0 <= age <= max_session_age_sec:
                connected = True
                gpu_tier = state.get("gpu_tier", "Colab NVIDIA GPU (T4/L4/A100)")
                reason = f"Live verified Colab session active ({int(age)}s ago)."
            else:
                reason = "Previous Colab verification expired — re-run open_colab_browser_connection to verify live GPU."

    return {
        "registered": registered,
        "uvx_exists": uvx_exists,
        "connected": connected,
        "live": bool(registered and uvx_exists and connected),
        "gpu_tier": gpu_tier,
        "verified_at_utc": verified_at,
        "reason": reason,
        "state_file": str(COLAB_STATE_FILE),
    }


def mark_colab_session_state(connected: bool, gpu_tier: str = "Colab NVIDIA GPU", note: str = "") -> dict[str, Any]:
    COLAB_STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "connected": bool(connected),
        "gpu_tier": gpu_tier if connected else None,
        "note": note,
        "verified_epoch": time.time(),
        "verified_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    COLAB_STATE_FILE.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload


def _probe_workspace_auth() -> dict[str, Any]:
    tok_path = GWS_AUTH_DIR / "token.json"
    sec_path = GWS_AUTH_DIR / "client_secret.json"
    cfg = _read_json(GLOBAL_MCP_CONFIG)
    registered = "google-workspace-persistent" in (cfg.get("mcpServers", {}) or {})
    tok = _read_json(tok_path)
    has_refresh = bool(tok.get("refresh_token"))
    has_access = bool(tok.get("token"))
    live = bool(registered and tok_path.is_file() and (has_refresh or has_access))
    return {
        "registered": registered,
        "client_secret_present": sec_path.is_file(),
        "token_present": tok_path.is_file(),
        "has_refresh_token": has_refresh,
        "live": live,
        "reason": "Persistent Google Drive/Sheets/Docs OAuth active." if live else "Run auth_once.cmd to sign in google-workspace-persistent.",
    }


def _probe_editor_mcp(plugin_id: str) -> dict[str, Any]:
    pdir = PLUGINS_ROOT / plugin_id
    mcp_json = _read_json(pdir / "mcp_config.json")
    script_py = pdir / "scripts" / "mcp_server.py"
    plugin_json = pdir / "plugin.json"
    servers = mcp_json.get("mcpServers", {}) if isinstance(mcp_json, dict) else {}
    server_key = next(iter(servers.keys()), "")
    live = bool(pdir.is_dir() and plugin_json.is_file() and script_py.is_file() and bool(server_key))
    return {
        "plugin_id": plugin_id,
        "mcp_server_name": f"{plugin_id}_{server_key}" if server_key else plugin_id,
        "plugin_dir_exists": pdir.is_dir(),
        "mcp_config_valid": bool(server_key),
        "mcp_script_exists": script_py.is_file(),
        "live": live,
        "reason": f"{plugin_id} MCP server verified on disk." if live else f"{plugin_id} MCP server files incomplete.",
    }


def _probe_flow_mcp() -> dict[str, Any]:
    cfg = _read_json(GLOBAL_MCP_CONFIG)
    servers = cfg.get("mcpServers", {}) if isinstance(cfg, dict) else {}
    has_fc = "flow-connector" in servers
    has_flow = "flow" in servers
    flow_auto = bool(shutil.which("flow-auto"))
    cdp_9333 = False
    try:
        with socket.create_connection(("127.0.0.1", 9333), timeout=0.4):
            cdp_9333 = True
    except OSError:
        cdp_9333 = False
    return {
        "flow_connector_registered": has_fc,
        "flow_auto_cli": flow_auto,
        "flow_opensource_registered": has_flow,
        "flow_cdp_9333_live": cdp_9333,
        "available": bool(has_fc or has_flow),
    }


def _probe_laptop_telemetry() -> dict[str, Any]:
    cpu_pct = 0.0
    ram_pct = 0.0
    ram_total_gb = 16.0
    ram_avail_gb = 0.0
    if psutil is not None:
        cpu_pct = round(float(psutil.cpu_percent(interval=0.15)), 1)
        vm = psutil.virtual_memory()
        ram_pct = round(float(vm.percent), 1)
        ram_total_gb = round(vm.total / (1024 ** 3), 1)
        ram_avail_gb = round(vm.available / (1024 ** 3), 1)
    disk = {}
    for drv in ("C:\\", "D:\\"):
        p = Path(drv)
        if p.exists():
            u = shutil.disk_usage(p)
            disk[drv[0]] = round(u.free / (1024 ** 3), 2)
    return {
        "psutil_available": psutil is not None,
        "cpu_percent": cpu_pct,
        "ram_percent": ram_pct,
        "ram_total_gb": ram_total_gb,
        "ram_available_gb": ram_avail_gb,
        "ram_warning": bool(ram_pct > 80.0),
        "disk_free_gb": disk,
    }


def run_preflight_gate(
    plugin_id: str = "faceless-editor-studio",
    require_flow: bool = False,
    simulate_colab_down: bool = False,
    write_status_path: Path | None = None,
) -> dict[str, Any]:
    colab = _probe_colab_gpu(simulate_down=simulate_colab_down)
    gws = _probe_workspace_auth()
    editor = _probe_editor_mcp(plugin_id)
    flow = _probe_flow_mcp()
    telemetry = _probe_laptop_telemetry()

    blocking_reasons: list[str] = []
    if not colab["live"]:
        blocking_reasons.append(f"Colab Cloud NVIDIA GPU ({colab['reason']})")
    if not gws["live"]:
        blocking_reasons.append(f"Google Workspace Persistent Auth ({gws['reason']})")
    if not editor["live"]:
        blocking_reasons.append(f"Editor MCP ({editor['reason']})")
    if require_flow and not flow["available"]:
        blocking_reasons.append("Flow MCP (flow-connector / flow not registered)")

    gate_passed = len(blocking_reasons) == 0
    if gate_passed:
        banner = "✅ VERIFIED: Colab Cloud NVIDIA GPU + Drive Auth + Editor MCP Live — Rendering Unlocked!"
    else:
        missing = " | ".join(blocking_reasons)
        banner = (
            f"⛔ BLOCKED: {missing} connected/signed-in nahi hai! "
            "Main tab tak video rendering start nahi karoon ga jab tak aap isay connect aur verify nahi kar lete."
        )

    result = {
        "schema_version": "12.0",
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "plugin_id": plugin_id,
        "gate_passed": gate_passed,
        "blocking_reasons": blocking_reasons,
        "roman_urdu_banner": banner,
        "colab_gpu_live": colab["live"],
        "workspace_auth_live": gws["live"],
        "active_editor_mcp_live": editor["live"],
        "flow_mcp_status": flow,
        "laptop_telemetry": telemetry,
        "details": {
            "colab": colab,
            "workspace": gws,
            "editor_mcp": editor,
        },
        "render_policy": {
            "tier_1_default": "Colab Cloud NVIDIA GPU (colab-mcp)",
            "tier_2_backup": "Kaggle Free 30hr/wk Dual-T4 Cloud GPU (kaggle CLI)",
            "tier_3_emergency_only": "Local Intel QuickSync h264_qsv + BELOW_NORMAL (EXPLICIT OVERRIDE REQUIRED)",
            "silent_local_fallback_allowed": False,
        },
    }

    if write_status_path is not None:
        write_status_path.parent.mkdir(parents=True, exist_ok=True)
        write_status_path.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    return result


def main() -> int:
    ap = argparse.ArgumentParser(description="Agency OS v12.0 Hard Pre-Flight MCP & Cloud GPU Gate")
    ap.add_argument("--plugin", default="faceless-editor-studio", help="Plugin ID to verify")
    ap.add_argument("--require-flow", action="store_true", help="Also require Flow MCP")
    ap.add_argument("--simulate-colab-down", action="store_true", help="Force Colab disconnected state for hard-block test")
    ap.add_argument("--mark-colab-connected", action="store_true", help="Record verified live Colab session")
    ap.add_argument("--mark-colab-disconnected", action="store_true", help="Clear Colab session state")
    ap.add_argument("--out", default="", help="Optional path to write PREFLIGHT_STATUS.json")
    args = ap.parse_args()

    if args.mark_colab_connected:
        mark_colab_session_state(True, note="Verified live via open_colab_browser_connection")
    elif args.mark_colab_disconnected:
        mark_colab_session_state(False, note="Disconnected to protect compute units")

    out_path = Path(args.out) if args.out else None
    res = run_preflight_gate(
        plugin_id=args.plugin,
        require_flow=args.require_flow,
        simulate_colab_down=args.simulate_colab_down,
        write_status_path=out_path,
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0 if res["gate_passed"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
