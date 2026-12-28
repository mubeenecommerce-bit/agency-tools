"""Agency OS v12.0 — 1-Click New-User Auto-Installer, Self-Healer, Native File Picker & Colab Keep-Alive Launcher.

Canonical Master Copy: D:\\Agency_Tools\\scripts\\auto_setup_and_heal.py
Mirrored cleanly as standalone copies in BOTH:
  - faceless-editor-studio/scripts/auto_setup_and_heal.py
  - slow-english-video-editor/scripts/auto_setup_and_heal.py
(Zero cross-plugin runtime coupling!)
"""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import webbrowser
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

GLOBAL_MCP_CONFIG = Path.home() / ".gemini" / "config" / "mcp_config.json"
GWS_AUTH_DIR = Path.home() / ".gemini" / "google_workspace_persistent"
KEEPALIVE_PS1 = Path(r"D:\Agency_Tools\scripts\colab_keepalive_monitor.ps1")


def _find_uvx() -> str | None:
    found = shutil.which("uvx")
    if found:
        return found
    candidates = [
        Path.home() / "AppData" / "Roaming" / "Python" / f"Python{sys.version_info.major}{sys.version_info.minor}" / "Scripts" / "uvx.exe",
        Path.home() / ".local" / "bin" / "uvx.exe",
        Path(sys.executable).parent / "Scripts" / "uvx.exe",
    ]
    for c in candidates:
        if c.is_file():
            return str(c)
    return None


def _read_mcp_config() -> dict[str, Any]:
    if GLOBAL_MCP_CONFIG.is_file():
        try:
            return json.loads(GLOBAL_MCP_CONFIG.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"mcpServers": {}}


def check_new_user_setup_health(plugin_id: str = "faceless-editor-studio") -> dict[str, Any]:
    """Check every dependency a new user needs and return a clean human-friendly checklist."""
    cfg = _read_mcp_config()
    servers = cfg.get("mcpServers", {}) if isinstance(cfg, dict) else {}
    uvx_path = _find_uvx()
    ffmpeg_path = shutil.which("ffmpeg")
    node_path = shutil.which("node")
    gws_token = (GWS_AUTH_DIR / "token.json").is_file()
    colab_reg = "colab-mcp" in servers
    gws_reg = "google-workspace-persistent" in servers
    flow_reg = ("flow-connector" in servers) or ("flow" in servers)

    py_pkgs = {
        "mcp": bool(importlib.util.find_spec("mcp")),
        "psutil": bool(importlib.util.find_spec("psutil")),
        "faster_whisper": bool(importlib.util.find_spec("faster_whisper")),
        "playwright": bool(importlib.util.find_spec("playwright")),
        "kaggle": bool(importlib.util.find_spec("kaggle")),
        "PIL": bool(importlib.util.find_spec("PIL")),
    }

    items = [
        {
            "id": "python",
            "label": "Python Runtime",
            "ok": True,
            "detail": f"Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
            "auto_fixable": False,
        },
        {
            "id": "ffmpeg",
            "label": "FFmpeg Video Engine",
            "ok": bool(ffmpeg_path),
            "detail": "Ready (Intel QuickSync / NVENC supported)" if ffmpeg_path else "Missing — click Auto-Install to install via winget",
            "auto_fixable": True,
        },
        {
            "id": "uvx_colab",
            "label": "Colab Cloud NVIDIA GPU MCP (`colab-mcp`)",
            "ok": bool(uvx_path and colab_reg),
            "detail": "Installed & registered in mcp_config.json" if (uvx_path and colab_reg) else "Missing `uv` / `colab-mcp` entry — click Auto-Install",
            "auto_fixable": True,
        },
        {
            "id": "gws_persistent",
            "label": "Google Drive / Sheets Persistent Auth",
            "ok": bool(gws_reg and gws_token),
            "detail": "Connected & Email-Switch Proof" if (gws_reg and gws_token) else "Needs 1-time Google sign-in (`auth_once.cmd`)",
            "auto_fixable": True,
        },
        {
            "id": "flow_mcp",
            "label": "Google Flow MCP (`flow-connector` / `flow`)",
            "ok": bool(flow_reg),
            "detail": "Registered & Ready" if flow_reg else "Optional — click Auto-Install if using Flow generation",
            "auto_fixable": True,
        },
        {
            "id": "py_packages",
            "label": "Core AI & Video Python Packages (`whisper`, `playwright`, `psutil`, `kaggle`)",
            "ok": all(py_pkgs.values()),
            "detail": "All 6 core packages installed" if all(py_pkgs.values()) else "Missing: " + ", ".join(k for k, v in py_pkgs.items() if not v),
            "auto_fixable": True,
        },
        {
            "id": "node",
            "label": "Node.js Runtime (for MCP Apps & Flow)",
            "ok": bool(node_path),
            "detail": "Ready" if node_path else "Optional — install OpenJS.NodeJS.LTS via winget",
            "auto_fixable": True,
        },
    ]

    missing = [it for it in items if not it["ok"]]
    return {
        "ok": True,
        "plugin_id": plugin_id,
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "all_installed": len(missing) == 0,
        "installed_count": len(items) - len(missing),
        "total_count": len(items),
        "missing_count": len(missing),
        "missing_ids": [m["id"] for m in missing],
        "items": items,
        "summary_ru": (
            "✅ Sab zaroori MCPs aur tools pehle se installed aur ready hain! Bas Step 2 mein Colab GPU connect karein."
            if len(missing) == 0
            else f"⚠️ {len(missing)} cheezein missing/incomplete hain — '1-Click Auto-Install & Fix' dabayein, system khud terminal + Chat mein theek kar dega!"
        ),
    }


def ensure_colab_mcp_registered() -> dict[str, Any]:
    """Ensure `colab-mcp` is safely registered in global mcp_config.json without touching other servers."""
    uvx = _find_uvx()
    installed_uv_now = False
    if not uvx:
        subprocess.run([sys.executable, "-m", "pip", "install", "--user", "--quiet", "uv"], capture_output=True, text=True, timeout=180)
        uvx = _find_uvx()
        installed_uv_now = bool(uvx)

    cfg = _read_mcp_config()
    servers = cfg.setdefault("mcpServers", {})
    changed = False
    if "colab-mcp" not in servers and uvx:
        servers["colab-mcp"] = {
            "command": uvx,
            "args": ["git+https://github.com/googlecolab/colab-mcp"],
            "timeoutSeconds": 600,
        }
        GLOBAL_MCP_CONFIG.parent.mkdir(parents=True, exist_ok=True)
        GLOBAL_MCP_CONFIG.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
        changed = True
    return {"uvx_path": uvx, "installed_uv_now": installed_uv_now, "config_updated": changed}


def launch_colab_keepalive_terminal(open_browser: bool = True, open_terminal: bool = True) -> dict[str, Any]:
    """Open Google Colab in default browser AND launch a persistent lightweight PowerShell status terminal."""
    browser_opened = False
    terminal_opened = False
    errors: list[str] = []

    if open_browser:
        try:
            webbrowser.open("https://colab.research.google.com", new=2)
            browser_opened = True
        except Exception as exc:
            errors.append(f"Browser open failed: {exc}")

    if open_terminal and os.name == "nt":
        try:
            script = KEEPALIVE_PS1
            if script.is_file():
                subprocess.Popen(
                    [
                        "powershell.exe",
                        "-NoProfile",
                        "-ExecutionPolicy",
                        "Bypass",
                        "-NoExit",
                        "-File",
                        str(script),
                    ],
                    creationflags=getattr(subprocess, "CREATE_NEW_CONSOLE", 0x00000010),
                )
                terminal_opened = True
            else:
                errors.append(f"Keep-alive script missing: {script}")
        except Exception as exc:
            errors.append(f"Terminal launch failed: {exc}")

    return {
        "ok": len(errors) == 0,
        "browser_opened": browser_opened,
        "terminal_opened": terminal_opened,
        "colab_url": "https://colab.research.google.com",
        "terminal_script": str(KEEPALIVE_PS1),
        "errors": errors,
        "chat_prompt": (
            "Colab Cloud NVIDIA GPU connect karo: `open_colab_browser_connection` run karo, "
            "aur agar koi issue ya login block aaye to mujhe clear guide karo aur connect hotay hi "
            "`preflight_cloud_gpu_gate.py --mark-colab-connected` se status VERIFIED update karo!"
        ),
        "message_ru": (
            "🔌 Chrome mein Google Colab khul gaya hai + Terminal Keep-Alive Monitor active ho gaya hai! "
            "Chat ab khud `open_colab_browser_connection` chala raha hai — popup par bas 'Allow / Connect' click karein."
        ),
    }


def run_auto_install_and_fix(
    plugin_id: str = "faceless-editor-studio",
    open_terminal: bool = True,
    issue_context: str = "",
) -> dict[str, Any]:
    """1-Click New-User Auto-Installer & Self-Healer: installs missing packages, registers colab-mcp, and launches live terminal."""
    actions_taken: list[str] = []
    errors: list[str] = []

    # 1. Ensure required Python packages
    missing_pkgs = [
        pkg for mod, pkg in [
            ("mcp", "mcp"),
            ("psutil", "psutil"),
            ("faster_whisper", "faster-whisper"),
            ("playwright", "playwright"),
            ("kaggle", "kaggle"),
            ("PIL", "pillow"),
        ]
        if not importlib.util.find_spec(mod)
    ]
    if missing_pkgs:
        try:
            r = subprocess.run(
                [sys.executable, "-m", "pip", "install", "--quiet", *missing_pkgs],
                capture_output=True, text=True, timeout=240,
            )
            if r.returncode == 0:
                actions_taken.append(f"Installed Python packages: {', '.join(missing_pkgs)}")
            else:
                errors.append(f"pip install error: {(r.stderr or r.stdout)[-240:]}")
        except Exception as exc:
            errors.append(f"pip install exception: {exc}")

    # 2. Ensure uvx + colab-mcp in mcp_config.json
    try:
        colab_res = ensure_colab_mcp_registered()
        if colab_res["installed_uv_now"]:
            actions_taken.append("Installed `uv` / `uvx.exe`")
        if colab_res["config_updated"]:
            actions_taken.append("Registered `colab-mcp` in global mcp_config.json")
    except Exception as exc:
        errors.append(f"colab-mcp setup error: {exc}")

    # 3. Launch visible persistent terminal if requested (runs live setup check + stays open as health monitor)
    terminal_launched = False
    if open_terminal and os.name == "nt" and KEEPALIVE_PS1.is_file():
        try:
            subprocess.Popen(
                [
                    "powershell.exe",
                    "-NoProfile",
                    "-ExecutionPolicy",
                    "Bypass",
                    "-NoExit",
                    "-File",
                    str(KEEPALIVE_PS1),
                    "-PluginId",
                    plugin_id,
                ],
                creationflags=getattr(subprocess, "CREATE_NEW_CONSOLE", 0x00000010),
            )
            terminal_launched = True
            actions_taken.append("Launched live background Keep-Alive & Auto-Heal Terminal")
        except Exception as exc:
            errors.append(f"Terminal launch error: {exc}")

    health = check_new_user_setup_health(plugin_id=plugin_id)
    chat_prompt = (
        f"Auto-Install & Self-Heal chalao for `{plugin_id}`: "
        f"Missing items={health['missing_ids']}, errors={errors}, context='{issue_context}'. "
        "Jo bhi cheez missing ya disconnected hai (jaise FFmpeg, Google Drive auth, ya `open_colab_browser_connection`) "
        "usay khud fix/install aur verify kar ke mujhe green status batao!"
    )
    return {
        "ok": len(errors) == 0,
        "plugin_id": plugin_id,
        "actions_taken": actions_taken,
        "errors": errors,
        "terminal_launched": terminal_launched,
        "health": health,
        "chat_prompt": chat_prompt,
        "message_ru": (
            "✅ Auto-Install complete aur background terminal start ho gaya hai! "
            + ("Sab core tools ready hain." if health["all_installed"] else f"Baqi {health['missing_count']} step(s) Chat khud fix kar raha hai.")
        ),
    }


def browse_pc_path(mode: str = "folder", title: str = "Select Folder", filter_str: str = "All Files (*.*)|*.*") -> dict[str, Any]:
    """Open native Windows Folder/File picker dialog cleanly via STA PowerShell so users never manually type paths."""
    if os.name != "nt":
        return {"ok": False, "cancelled": True, "path": "", "error": "Windows dialog only"}
    safe_title = title.replace("'", "''")
    safe_filter = filter_str.replace("'", "''")
    if mode == "file":
        ps = (
            "Add-Type -AssemblyName System.Windows.Forms; "
            "$d = New-Object System.Windows.Forms.OpenFileDialog; "
            f"$d.Title = '{safe_title}'; $d.Filter = '{safe_filter}'; "
            "$f = New-Object System.Windows.Forms.Form -Property @{TopMost = $true}; "
            "if ($d.ShowDialog($f) -eq 'OK') { Write-Output $d.FileName }"
        )
    else:
        ps = (
            "Add-Type -AssemblyName System.Windows.Forms; "
            "$d = New-Object System.Windows.Forms.FolderBrowserDialog; "
            f"$d.Description = '{safe_title}'; "
            "$f = New-Object System.Windows.Forms.Form -Property @{TopMost = $true}; "
            "if ($d.ShowDialog($f) -eq 'OK') { Write-Output $d.SelectedPath }"
        )
    try:
        r = subprocess.run(["powershell.exe", "-NoProfile", "-STA", "-Command", ps], capture_output=True, text=True, timeout=120)
        chosen = (r.stdout or "").strip()
        return {"ok": bool(chosen), "cancelled": not bool(chosen), "path": chosen}
    except Exception as exc:
        return {"ok": False, "cancelled": True, "path": "", "error": str(exc)}
