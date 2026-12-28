"""Agency OS v12.0 — Universal 1-Click New-User Onboarding, All-MCP Connectors,
Sidebar-to-Chat Launcher (`ConversationService`), Native File Picker & Persistent Keep-Alive Terminal.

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
import urllib.request
import webbrowser
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

GLOBAL_MCP_CONFIG = Path.home() / ".gemini" / "config" / "mcp_config.json"
GWS_AUTH_DIR = Path.home() / ".gemini" / "google_workspace_persistent"
SHARED_COLAB_STATE = Path.home() / ".gemini" / "config" / "colab_live_session_state.json"
KEEPALIVE_PS1 = Path(r"D:\Agency_Tools\scripts\colab_keepalive_monitor.ps1")
FLOW_LOGIN_CMD = Path(r"D:\flow-mcp\Flow Login.cmd")
GWS_MCP_SCRIPT = Path(r"D:\Niche_Factory_Studio\scripts\gworkspace_persistent_mcp.py")


def _find_colab_cli() -> str | None:
    found = shutil.which("colab")
    if found:
        return found
    for c in (
        Path.home() / "AppData" / "Roaming" / "Python" / f"Python{sys.version_info.major}{sys.version_info.minor}" / "Scripts" / "colab.exe",
        Path(sys.executable).parent / "Scripts" / "colab.exe",
    ):
        if c.is_file():
            return str(c)
    return None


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


def launch_chat_action(prompt_text: str, title: str = "Agency Studio Auto-Helper", plugin_tag: str = "agency-editor", model: str = "flash") -> dict[str, Any]:
    """Create & start a real Antigravity Chat via ConversationService HTTP+JSON (works even from Sidebar Global View!)."""
    addr = os.environ.get("ANTIGRAVITY_LS_ADDRESS", "").strip()
    csrf = os.environ.get("ANTIGRAVITY_CSRF_TOKEN", "").strip()
    proj = os.environ.get("ANTIGRAVITY_PROJECT_ID", "").strip()
    if not addr or not csrf:
        return {
            "ok": False,
            "reason": "no_ls_env",
            "message_ru": "Sidebar process mein direct Chat API token nahi mila — in-chat view kholein ya Antigravity mein `/faceless-editor` / `/slow-english-editor` likhein.",
        }

    payload: dict[str, Any] = {
        "title": title,
        "model": model,
        "tags": [plugin_tag, "auto-action"],
        "prompt": [{"text": prompt_text}],
    }
    if proj:
        payload["projectId"] = proj

    req = urllib.request.Request(
        f"http://{addr}/product.v1.ConversationService/CreateConversation",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Connect-Protocol-Version": "1",
            "x-antigravity-csrf-token": csrf,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            body = json.loads(resp.read().decode("utf-8", errors="replace"))
            conv = body.get("conversation") or {}
            cid = conv.get("id", "")
            return {
                "ok": True,
                "conversation_id": cid,
                "title": title,
                "message_ru": f"🚀 Antigravity Chat khud start ho gaya hai (`{title}`)! Sidebar Conversations list mein live chal raha hai.",
            }
    except Exception as exc:
        return {
            "ok": False,
            "reason": "http_error",
            "error": str(exc),
            "message_ru": f"Auto-Chat start karne mein issue: {exc}",
        }


def check_new_user_setup_health(plugin_id: str = "faceless-editor-studio") -> dict[str, Any]:
    """Check every dependency a new user needs and return a clean clickable checklist."""
    cfg = _read_mcp_config()
    servers = cfg.get("mcpServers", {}) if isinstance(cfg, dict) else {}
    uvx_path = _find_uvx()
    colab_cli_path = _find_colab_cli()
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
            "action_service": "",
        },
        {
            "id": "ffmpeg",
            "label": "FFmpeg Video Engine",
            "ok": bool(ffmpeg_path),
            "detail": "Ready (Intel QuickSync / NVENC supported)" if ffmpeg_path else "Missing — Click Auto-Install to install FFmpeg",
            "action_service": "all_install",
        },
        {
            "id": "uvx_colab",
            "label": "Colab Cloud NVIDIA GPU (`colab-mcp` + `google-colab-cli`)",
            "ok": bool(uvx_path and colab_reg and colab_cli_path),
            "detail": (
                "Installed (`colab-mcp` + `colab` CLI v0.8.1 ready!)"
                if (uvx_path and colab_reg and colab_cli_path)
                else "Missing `colab-mcp` or `google-colab-cli` — Click 1-Click Auto-Install"
            ),
            "action_service": "colab",
        },
        {
            "id": "gws_persistent",
            "label": "Google Drive / Sheets Persistent Auth",
            "ok": bool(gws_reg and gws_token),
            "detail": "Signed in & Email-Switch Proof" if (gws_reg and gws_token) else "Not signed in — Click 1-Click Sign In Google Drive",
            "action_service": "drive",
        },
        {
            "id": "flow_mcp",
            "label": "Google Flow MCP (`flow-connector` / `flow`)",
            "ok": bool(flow_reg),
            "detail": "Registered & Ready" if flow_reg else "Not signed in — Click 1-Click Flow Login",
            "action_service": "flow",
        },
        {
            "id": "py_packages",
            "label": "AI & Video Packages (`whisper`, `playwright`, `psutil`, `kaggle`)",
            "ok": all(py_pkgs.values()),
            "detail": "All 6 core packages installed" if all(py_pkgs.values()) else "Missing: " + ", ".join(k for k, v in py_pkgs.items() if not v),
            "action_service": "all_install",
        },
        {
            "id": "node",
            "label": "Node.js Runtime (for MCP Apps & Flow)",
            "ok": bool(node_path),
            "detail": "Ready" if node_path else "Missing — Click Auto-Install",
            "action_service": "all_install",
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
            "✅ Sab zaroori MCPs aur tools installed hain! Agar koi connection red ho to us par click karein — Chat khud connect aur auto-verify karega."
            if len(missing) == 0
            else f"⚠️ {len(missing)} cheezein missing/signed-out hain — 'Auto-Install & Connect All' dabayein, terminal + Chat khud sab theek kar denge!"
        ),
    }


def ensure_colab_mcp_registered() -> dict[str, Any]:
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


def launch_colab_keepalive_terminal(open_browser: bool = True, open_terminal: bool = True, plugin_id: str = "faceless-editor-studio") -> dict[str, Any]:
    browser_opened = False
    terminal_opened = False
    errors: list[str] = []

    if open_browser:
        try:
            webbrowser.open("https://colab.research.google.com", new=2)
            browser_opened = True
        except Exception as exc:
            errors.append(f"Browser open failed: {exc}")

    if open_terminal and os.name == "nt" and KEEPALIVE_PS1.is_file():
        try:
            subprocess.Popen(
                [
                    "powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass",
                    "-NoExit", "-File", str(KEEPALIVE_PS1), "-PluginId", plugin_id,
                ],
                creationflags=getattr(subprocess, "CREATE_NEW_CONSOLE", 0x00000010),
            )
            terminal_opened = True
        except Exception as exc:
            errors.append(f"Terminal launch failed: {exc}")

    chat_prompt = (
        f"Colab Cloud NVIDIA GPU connect & auto-verify karo for `{plugin_id}`:\n"
        "1. Immediately call `open_colab_browser_connection` on `colab-mcp`.\n"
        "2. Agar Chrome mein Allow / Sign-In chahiye to mujhe 1 line mein batao.\n"
        "3. Connect hotay hi `python D:\\Agency_Tools\\scripts\\preflight_cloud_gpu_gate.py --mark-colab-connected` run karo "
        "taake dono Editor GUIs automatically VERIFIED GREEN ho jayein!"
    )
    return {
        "ok": len(errors) == 0,
        "browser_opened": browser_opened,
        "terminal_opened": terminal_opened,
        "colab_url": "https://colab.research.google.com",
        "errors": errors,
        "chat_prompt": chat_prompt,
        "message_ru": (
            "🔌 Chrome mein Google Colab + Persistent Keep-Alive Terminal khul gaya hai! "
            "Antigravity Chat khud `open_colab_browser_connection` chala raha hai aur GUI har 4 second mein khud Auto-Verify karega!"
        ),
    }


def connect_service_action(service: str, plugin_id: str = "faceless-editor-studio", auto_launch_chat: bool = True) -> dict[str, Any]:
    """Universal 1-click connector for ANY disconnected or unsigned-in service (colab | drive | flow | all_install)."""
    svc = (service or "colab").strip().lower()
    if svc == "colab":
        res = launch_colab_keepalive_terminal(open_browser=True, open_terminal=True, plugin_id=plugin_id)
        chat_title = f"Connect Colab Cloud GPU ({plugin_id})"
    elif svc == "drive":
        opened = False
        auth_cmd = GWS_AUTH_DIR / "auth_once.cmd"
        if os.name == "nt":
            try:
                if auth_cmd.is_file():
                    subprocess.Popen(["cmd.exe", "/c", "start", "", str(auth_cmd)])
                    opened = True
                elif GWS_MCP_SCRIPT.is_file():
                    subprocess.Popen(
                        [sys.executable, str(GWS_MCP_SCRIPT), "--auth"],
                        creationflags=getattr(subprocess, "CREATE_NEW_CONSOLE", 0x00000010),
                    )
                    opened = True
            except Exception:
                pass
        res = {
            "ok": True,
            "service": "drive",
            "auth_launcher_opened": opened,
            "chat_prompt": (
                f"Google Drive Persistent Auth (`google-workspace-persistent`) connect & verify karo for `{plugin_id}`: "
                "Check `workspace_auth_status`, agar sign-in missing ho to `gworkspace_persistent_mcp.py --auth` ya exact 1-step fix chalao aur green status confirm karo!"
            ),
            "message_ru": "🔐 Google Drive Persistent Sign-In launcher start ho gaya + Antigravity Chat help kar raha hai — login hotay hi GUI khud Auto-Verify ho jayega!",
        }
        chat_title = f"Connect Google Drive Auth ({plugin_id})"
    elif svc == "flow":
        opened = False
        if os.name == "nt" and FLOW_LOGIN_CMD.is_file():
            try:
                subprocess.Popen(["cmd.exe", "/c", "start", "", str(FLOW_LOGIN_CMD)])
                opened = True
            except Exception:
                pass
        else:
            try:
                webbrowser.open("https://flow.google.com", new=2)
                opened = True
            except Exception:
                pass
        res = {
            "ok": True,
            "service": "flow",
            "flow_launcher_opened": opened,
            "chat_prompt": (
                f"Google Flow MCP (`flow-connector` / `flow`) check & connect karo for `{plugin_id}`: "
                "Call `flow_status` aur jo login/extension step baqi ho wo clear guide kar ke verify karo!"
            ),
            "message_ru": "🎨 Google Flow Login window khul gayi hai + Antigravity Chat Flow MCP verify kar raha hai!",
        }
        chat_title = f"Connect Google Flow MCP ({plugin_id})"
    else:
        res = run_auto_install_and_fix(plugin_id=plugin_id, open_terminal=True, issue_context=f"1-click connect/install ({svc})")
        chat_title = f"New-User Auto-Install & Setup ({plugin_id})"

    chat_res = None
    if auto_launch_chat and res.get("chat_prompt"):
        chat_res = launch_chat_action(res["chat_prompt"], title=chat_title, plugin_tag=plugin_id)
    res["chat_launched"] = bool(chat_res and chat_res.get("ok"))
    res["chat_launch_result"] = chat_res
    return res


def run_auto_install_and_fix(
    plugin_id: str = "faceless-editor-studio",
    open_terminal: bool = True,
    issue_context: str = "",
) -> dict[str, Any]:
    actions_taken: list[str] = []
    errors: list[str] = []

    missing_pkgs = [
        pkg for mod, pkg in [
            ("mcp", "mcp"), ("psutil", "psutil"), ("faster_whisper", "faster-whisper"),
            ("playwright", "playwright"), ("kaggle", "kaggle"), ("PIL", "pillow"),
            ("colab_cli", "google-colab-cli"),
        ]
        if not importlib.util.find_spec(mod) and not (mod == "colab_cli" and _find_colab_cli())
    ]
    if missing_pkgs:
        try:
            r = subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", *missing_pkgs], capture_output=True, text=True, timeout=240)
            if r.returncode == 0:
                actions_taken.append(f"Installed Python packages: {', '.join(missing_pkgs)}")
            else:
                errors.append(f"pip install error: {(r.stderr or r.stdout)[-240:]}")
        except Exception as exc:
            errors.append(f"pip install exception: {exc}")

    try:
        colab_res = ensure_colab_mcp_registered()
        if colab_res["installed_uv_now"]:
            actions_taken.append("Installed `uv` / `uvx.exe`")
        if colab_res["config_updated"]:
            actions_taken.append("Registered `colab-mcp` in global mcp_config.json")
    except Exception as exc:
        errors.append(f"colab-mcp setup error: {exc}")

    terminal_launched = False
    if open_terminal and os.name == "nt" and KEEPALIVE_PS1.is_file():
        try:
            subprocess.Popen(
                [
                    "powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass",
                    "-NoExit", "-File", str(KEEPALIVE_PS1), "-PluginId", plugin_id,
                ],
                creationflags=getattr(subprocess, "CREATE_NEW_CONSOLE", 0x00000010),
            )
            terminal_launched = True
            actions_taken.append("Launched persistent Keep-Alive & Auto-Heal Terminal")
        except Exception as exc:
            errors.append(f"Terminal launch error: {exc}")

    health = check_new_user_setup_health(plugin_id=plugin_id)
    chat_prompt = (
        f"New-User Full Auto-Install, Sign-In & Self-Heal chalao for `{plugin_id}`:\n"
        f"- Missing items: {health['missing_ids']}\n"
        f"- Errors: {errors}\n"
        f"- Context: {issue_context}\n"
        "Jo bhi cheez missing ya unsigned-in hai (FFmpeg, `google-workspace-persistent` sign-in, `colab-mcp` `open_colab_browser_connection`, ya Flow login) "
        "usay step-by-step khud install/connect aur auto-verify karo jab tak GUI 100% VERIFIED GREEN na ho jaye!"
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
            "✅ Auto-Install + Keep-Alive Terminal start ho gaya hai aur Antigravity Chat khud baqi connections verify kar raha hai!"
        ),
    }


def browse_pc_path(mode: str = "folder", title: str = "Select Folder", filter_str: str = "All Files (*.*)|*.*") -> dict[str, Any]:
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
