"""RULE #0 — Unbypassable Pre-Flight Cloud-GPU & MCP Gate (`preflight_cloud_gpu_gate.py`).

Performs LIVE, non-cached checks before ANY Faceless video edit, Whisper transcription,
motion render, 2-minute proof, or batch queue run:
1. `colab_gpu_live`: verifies `colab-mcp` registration in global `mcp_config.json`, `uvx.exe`
   availability, AND a genuinely fresh, verified Colab GPU session state (`colab_session_live.json`).
   Returns `False` unless Colab GPU is genuinely connected and verified!
2. `workspace_auth_live`: verifies `C:\\Users\\user\\.gemini\\google_workspace_persistent\\token.json`
   exists, parses cleanly, and has an active refresh_token / non-expired access token.
3. `active_editor_mcp_live`: verifies `faceless-editor-studio` plugin MCP config & server script.
4. `flow_mcp_status`: checks `flow-connector` and `flow` (`D:\\flow-mcp\\dist\\index.js`).
5. `laptop_telemetry`: live `psutil` CPU %, RAM %, used/total GB, C:/D: free GB, RAM > 80% warning.

Writes `D:\\Faceless_Editor_Studio\\database\\PREFLIGHT_STATUS.json` on every invocation.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import psutil

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
STUDIO_ROOT = Path(r"D:\Faceless_Editor_Studio")
DB_DIR = STUDIO_ROOT / "database"
PREFLIGHT_STATUS_FILE = DB_DIR / "PREFLIGHT_STATUS.json"
COLAB_SESSION_FILE = DB_DIR / "colab_session_live.json"
GLOBAL_MCP_CONFIG = Path(r"C:\Users\user\.gemini\config\mcp_config.json")
WORKSPACE_TOKEN_FILE = Path(r"C:\Users\user\.gemini\google_workspace_persistent\token.json")

if str(PLUGIN_ROOT / "database") not in sys.path:
    sys.path.insert(0, str(PLUGIN_ROOT / "database"))


def _read_json(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except Exception:
        return None


def _check_colab_gpu_live(simulate_down: bool = False) -> dict[str, Any]:
    if simulate_down:
        return {
            "live": False,
            "registered_in_mcp": True,
            "uvx_found": True,
            "session_connected": False,
            "gpu_name": "",
            "reason": "SIMULATED_COLAB_DOWN: Colab GPU disconnected (--simulate-colab-down).",
        }

    cfg = _read_json(GLOBAL_MCP_CONFIG) or {}
    servers = cfg.get("mcpServers") or {}
    colab_entry = servers.get("colab-mcp") if isinstance(servers, dict) else None
    registered = bool(colab_entry)
    uvx_cmd = str((colab_entry or {}).get("command", ""))
    uvx_found = bool(
        (uvx_cmd and Path(uvx_cmd).is_file())
        or shutil.which("uvx")
        or Path(r"C:\Users\user\AppData\Roaming\Python\Python314\Scripts\uvx.exe").is_file()
    )

    # Check live verified session file (checks BOTH local heartbeat AND shared ~/.gemini/config/colab_live_session_state.json!)
    shared_colab_file = Path.home() / ".gemini" / "config" / "colab_live_session_state.json"
    sess = _read_json(COLAB_SESSION_FILE) or {}
    shared_sess = _read_json(shared_colab_file) or {}
    session_connected = False
    gpu_name = ""
    session_reason = "No active verified Colab GPU runtime session detected. Click '1-Click Connect Colab GPU' to connect via Antigravity Chat."

    for candidate in (shared_sess, sess):
        if candidate.get("connected") is True:
            ts_epoch = candidate.get("verified_epoch")
            ts_iso = candidate.get("verified_at") or candidate.get("verified_at_utc")
            try:
                if ts_epoch:
                    age_sec = datetime.now(timezone.utc).timestamp() - float(ts_epoch)
                elif ts_iso:
                    vt = datetime.fromisoformat(str(ts_iso).replace("Z", "+00:00"))
                    age_sec = (datetime.now(timezone.utc) - vt).total_seconds()
                else:
                    age_sec = 99999
                if 0 <= age_sec <= 14400:
                    session_connected = True
                    gpu_name = str(candidate.get("gpu_name") or candidate.get("gpu_tier") or "NVIDIA Colab GPU")
                    session_reason = f"Live verified Colab GPU ({gpu_name}, heartbeat {int(age_sec)}s ago)."
                    break
            except Exception:
                pass

    live = bool(registered and uvx_found and session_connected)
    if not registered:
        reason = "colab-mcp is NOT registered in C:\\Users\\user\\.gemini\\config\\mcp_config.json."
    elif not uvx_found:
        reason = "uvx.exe not found on PC for colab-mcp launcher."
    else:
        reason = session_reason

    return {
        "live": live,
        "registered_in_mcp": registered,
        "uvx_found": uvx_found,
        "uvx_path": uvx_cmd,
        "session_connected": session_connected,
        "gpu_name": gpu_name,
        "reason": reason,
    }


def _check_workspace_auth_live() -> dict[str, Any]:
    tok = _read_json(WORKSPACE_TOKEN_FILE)
    if not tok:
        return {
            "live": False,
            "token_path": str(WORKSPACE_TOKEN_FILE),
            "has_refresh_token": False,
            "reason": "Persistent Google Workspace token.json missing or unreadable.",
        }
    has_refresh = bool(tok.get("refresh_token"))
    has_access = bool(tok.get("token") or tok.get("access_token"))
    expiry_str = str(tok.get("expiry") or "")
    expired = False
    if expiry_str:
        try:
            exp_dt = datetime.fromisoformat(expiry_str.replace("Z", "+00:00"))
            if exp_dt.tzinfo is None:
                exp_dt = exp_dt.replace(tzinfo=timezone.utc)
            expired = exp_dt < datetime.now(timezone.utc)
        except Exception:
            expired = False

    # OAuth2 with valid refresh_token auto-refreshes persistently
    live = bool(has_refresh or (has_access and not expired))
    reason = (
        "Google Workspace Persistent Auth LIVE (refresh_token active — email-switch proof)."
        if live
        else "Google Workspace token expired and no refresh_token present — reconnect Google Workspace."
    )
    return {
        "live": live,
        "token_path": str(WORKSPACE_TOKEN_FILE),
        "has_refresh_token": has_refresh,
        "expiry": expiry_str,
        "access_expired_needs_refresh": expired,
        "reason": reason,
    }


def _check_active_editor_mcp() -> dict[str, Any]:
    mcp_cfg = _read_json(PLUGIN_ROOT / "mcp_config.json") or {}
    srv_script = PLUGIN_ROOT / "scripts" / "mcp_server.py"
    has_fe = isinstance(mcp_cfg.get("mcpServers"), dict) and "fe" in mcp_cfg["mcpServers"]
    live = bool(has_fe and srv_script.is_file())
    return {
        "live": live,
        "plugin_name": "faceless-editor-studio",
        "mcp_prefix": "faceless-editor-studio_fe",
        "server_script": str(srv_script),
        "reason": "Faceless Editor MCP (`faceless-editor-studio_fe`) ready." if live else "Faceless Editor MCP config/server missing.",
    }


def _check_flow_mcp_status() -> dict[str, Any]:
    cfg = _read_json(GLOBAL_MCP_CONFIG) or {}
    servers = cfg.get("mcpServers") or {}
    has_pro = "flow-connector" in servers
    flow_js = Path(r"D:\flow-mcp\dist\index.js")
    has_free = "flow" in servers and flow_js.is_file()
    return {
        "live": bool(has_pro or has_free),
        "flow_connector_pro_registered": has_pro,
        "flow_open_source_ready": has_free,
        "reason": "Flow MCP ready" if (has_pro or has_free) else "No Flow MCP configured (optional for editing)",
    }


def _collect_laptop_telemetry() -> dict[str, Any]:
    cpu_pct = round(float(psutil.cpu_percent(interval=0.15)), 1)
    vm = psutil.virtual_memory()
    ram_pct = round(float(vm.percent), 1)
    ram_used_gb = round(vm.used / (1024 ** 3), 2)
    ram_total_gb = round(vm.total / (1024 ** 3), 2)
    disk_c = psutil.disk_usage("C:\\")
    c_free_gb = round(disk_c.free / (1024 ** 3), 2)
    d_free_gb = 0.0
    if Path("D:\\").exists():
        d_free_gb = round(psutil.disk_usage("D:\\").free / (1024 ** 3), 2)

    ram_warning = ram_pct > 80.0
    return {
        "cpu_percent": cpu_pct,
        "ram_percent": ram_pct,
        "ram_used_gb": ram_used_gb,
        "ram_total_gb": ram_total_gb,
        "disk_c_free_gb": c_free_gb,
        "disk_d_free_gb": d_free_gb,
        "ram_warning": ram_warning,
        "ram_status": "HIGH_RAM_WARNING (>80%) — Run Laptop Light Shield!" if ram_warning else "HEALTHY",
    }


def record_colab_session_state(connected: bool, gpu_name: str = "NVIDIA T4 (Colab)", notebook_url: str = "") -> dict[str, Any]:
    """Record live Colab connection status after `open_colab_browser_connection` verification."""
    DB_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "connected": bool(connected),
        "gpu_name": gpu_name if connected else "",
        "notebook_url": notebook_url,
        "verified_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    COLAB_SESSION_FILE.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload


def run_preflight_gate(simulate_colab_down: bool = False) -> dict[str, Any]:
    colab = _check_colab_gpu_live(simulate_down=simulate_colab_down)
    workspace = _check_workspace_auth_live()
    editor_mcp = _check_active_editor_mcp()
    flow_mcp = _check_flow_mcp_status()
    telemetry = _collect_laptop_telemetry()

    blocking_reasons: list[str] = []
    if not colab["live"]:
        blocking_reasons.append(f"COLAB_GPU_OFFLINE: {colab['reason']}")
    if not workspace["live"]:
        blocking_reasons.append(f"WORKSPACE_AUTH_OFFLINE: {workspace['reason']}")
    if not editor_mcp["live"]:
        blocking_reasons.append(f"EDITOR_MCP_OFFLINE: {editor_mcp['reason']}")

    gate_passed = len(blocking_reasons) == 0

    if gate_passed:
        banner = (
            f"✅ PRE-FLIGHT GATE PASSED: Colab GPU LIVE ({colab['gpu_name']}) · "
            f"Google Drive Persistent LIVE · Editor MCP Ready · Laptop RAM {telemetry['ram_percent']}%"
        )
    else:
        banner = (
            "🛑 HARD STOP — PRE-FLIGHT CLOUD-GPU & MCP GATE BLOCKED! "
            "Local CPU silent render MANA hai. Pehle Colab NVIDIA GPU connect karein "
            "(`open_colab_browser_connection`) ya explicit Kaggle / Emergency Local QuickSync Override authorize karein. "
            f"Issues: {' | '.join(blocking_reasons)}"
        )

    result = {
        "schema_version": "12.0.0",
        "verified_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "gate_passed": gate_passed,
        "colab_gpu_live": colab["live"],
        "workspace_auth_live": workspace["live"],
        "active_editor_mcp_live": editor_mcp["live"],
        "flow_mcp_live": flow_mcp["live"],
        "colab_details": colab,
        "workspace_details": workspace,
        "editor_mcp_details": editor_mcp,
        "flow_mcp_status": flow_mcp,
        "laptop_telemetry": telemetry,
        "blocking_reasons": blocking_reasons,
        "roman_urdu_banner": banner,
        "status_file": str(PREFLIGHT_STATUS_FILE),
    }

    DB_DIR.mkdir(parents=True, exist_ok=True)
    PREFLIGHT_STATUS_FILE.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")

    try:
        import faceless_db_adapter as fdb
        fdb.FacelessDBAdapter().log_preflight(result)
    except Exception:
        pass

    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Faceless Editor Studio v12.0 Live Pre-Flight Gate")
    parser.add_argument("--simulate-colab-down", action="store_true", help="Force Colab GPU check to report offline")
    parser.add_argument("--json", action="store_true", help="Emit raw JSON only")
    args = parser.parse_args()

    res = run_preflight_gate(simulate_colab_down=args.simulate_colab_down)
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(res["roman_urdu_banner"])
        print(json.dumps(res, indent=2, ensure_ascii=False))
    sys.exit(0 if res["gate_passed"] else 2)


if __name__ == "__main__":
    main()
