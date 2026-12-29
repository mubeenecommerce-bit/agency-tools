"""Antigravity MCP Server for Progress Report — Live Multi-Chat Monitor & History Plugin."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any

from mcp.server.mcpserver import MCPServer
from mcp.types import CallToolResult, TextContent

SCRIPTS_DIR = Path(__file__).resolve().parent
PLUGIN_ROOT = SCRIPTS_DIR.parent
GUI_DIR = PLUGIN_ROOT / "gui"


def _find_pm_root() -> Path:
    env_p = os.environ.get("PROMPTING_MAKER_ROOT", "").strip()
    if env_p and Path(env_p).is_dir():
        return Path(env_p)
    global_pm = Path.home() / ".gemini" / "config" / "plugins" / "prompting-maker-system"
    if global_pm.is_dir():
        return global_pm
    source_pm = PLUGIN_ROOT.parent
    if (source_pm / "scripts" / "job_store.py").is_file():
        return source_pm
    return global_pm


PM_ROOT = _find_pm_root()
PM_SCRIPTS = PM_ROOT / "scripts"
if PM_SCRIPTS.is_dir() and str(PM_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(PM_SCRIPTS))

import error_hub  # noqa: E402
import job_store  # noqa: E402

APP_URI = "ui://progress-report/dashboard.html"
INLINE_META = {"ui": {"resourceUri": APP_URI}}
PANE_META = {
    "ui": {"resourceUri": APP_URI},
    "com.google.antigravity/ui": {
        "entrypoints": [
            {"type": "aux_pane", "title": "Progress Report"},
            {"type": "global", "title": "Progress Report"},
        ]
    },
}
APP_ONLY_META = {"ui": {"visibility": ["app"]}}
BOTH_META = {"ui": {"visibility": ["model", "app"]}}

mcp = MCPServer("progress-report")


def _tool_result(summary_text: str, data: dict[str, Any]) -> CallToolResult:
    return CallToolResult(
        content=[TextContent(type="text", text=summary_text)],
        structured_content=data,
    )


def _get_report_state() -> dict[str, Any]:
    pm_root = _find_pm_root()
    jobs = job_store.list_all_jobs_live(pm_root, limit=30)
    running = [j for j in jobs if j.get("status") in ("running", "queued")]
    done_jobs = [j for j in jobs if j.get("status") == "completed"]
    history = job_store.get_history_summary(pm_root)
    errors = error_hub.read_errors(pm_root)
    return {
        "pm_root": str(pm_root),
        "last_synced": datetime.now().strftime("%H:%M:%S"),
        "running_count": len(running),
        "completed_jobs_count": len(done_jobs),
        "jobs": jobs,
        "history": history,
        "errors": errors,
    }


@mcp.resource(
    APP_URI,
    name="Progress Report Dashboard",
    mime_type="text/html;profile=mcp-app",
    meta={"ui": {"prefersBorder": False}},
)
def app_html() -> str:
    return (GUI_DIR / "dashboard.html").read_text(encoding="utf-8")


@mcp.tool(
    name="open_progress_report",
    title="Open Progress Report (In-Chat GUI)",
    description="Opens the live Progress Report dashboard showing all running Prompting Maker chats, done vs remaining scenes, finished clickable outputs, and errors.",
    meta=INLINE_META,
)
def open_progress_report() -> CallToolResult:
    st = _get_report_state()
    return _tool_result(
        f"Progress Report open ho gaya ({st['running_count']} running job(s), {st['history'].get('today_count', 0)} completed today).",
        st,
    )


@mcp.tool(
    name="open_progress_report_pane",
    title="Progress Report",
    description="Opens Progress Report in the Antigravity side pane or sidebar.",
    meta=PANE_META,
)
def open_progress_report_pane() -> CallToolResult:
    return open_progress_report()


@mcp.tool(name="get_progress_report_state", meta=APP_ONLY_META)
def get_progress_report_state() -> CallToolResult:
    return _tool_result("ok", _get_report_state())


@mcp.tool(name="open_pc_target", title="Open Folder or File", meta=BOTH_META)
def open_pc_target(target_path: str, open_mode: str = "auto") -> CallToolResult:
    p = Path((target_path or "").strip())
    if not p.exists():
        cur = p
        while not cur.exists() and cur != cur.parent:
            cur = cur.parent
        p = cur if cur.exists() else _find_pm_root()

    try:
        if sys.platform == "win32":
            if p.is_file() and open_mode != "explorer":
                os.startfile(str(p))  # noqa: S606
            elif p.is_file():
                subprocess.Popen(["explorer.exe", f'/select,"{str(p)}"'])
            else:
                subprocess.Popen(["explorer.exe", str(p)])
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(p)])
        else:
            subprocess.Popen(["xdg-open", str(p)])
        return _tool_result(f"Opened: {p}", {"ok": True, "path": str(p)})
    except Exception as e:
        return _tool_result(f"Open error: {e}", {"ok": False, "error": str(e)})


@mcp.tool(name="manage_job_record", meta=APP_ONLY_META)
def manage_job_record(job_id: str, action: str = "completed") -> CallToolResult:
    pm_root = _find_pm_root()
    job_store.archive_job_record(pm_root, job_id, new_status=action)
    return _tool_result("Updated job record.", _get_report_state())


@mcp.tool(name="clear_pm_errors", meta=APP_ONLY_META)
def clear_pm_errors() -> CallToolResult:
    pm_root = _find_pm_root()
    error_hub.clear_errors(pm_root)
    return _tool_result("Cleared errors.", _get_report_state())


@mcp.tool(name="launch_resume_chat", meta=APP_ONLY_META)
def launch_resume_chat(
    job_id: str,
    job_file: str = "",
    resume_day: int = 1,
    resume_scene: int = 1,
) -> CallToolResult:
    jf = job_file or f"workspace/jobs/{job_id}/job.json"
    cmd = (
        f"[JOB {job_id}] Resume Prompting Maker job {job_id} from Day {resume_day} Scene {resume_scene}. "
        f"Use prompting-maker-os skill, read ONLY {jf}, check staging_scenes/day_{int(resume_day):02d}/scenes_json, "
        f"continue cleanly from Scene {resume_scene}, and call update_job_progress every 10 scenes."
    )
    addr = os.environ.get("ANTIGRAVITY_LS_ADDRESS", "").strip()
    csrf = os.environ.get("ANTIGRAVITY_CSRF_TOKEN", "").strip()
    proj = os.environ.get("ANTIGRAVITY_PROJECT_ID", "").strip()
    if addr and csrf:
        payload: dict[str, Any] = {
            "title": f"[JOB {job_id}] Resume Scene {resume_scene}",
            "model": "flash",
            "tags": ["prompting-maker"],
            "prompt": [{"text": cmd}],
        }
        if proj:
            payload["projectId"] = proj
        req = urllib.request.Request(
            f"http://{addr}/product.v1.ConversationService/CreateConversation",
            data=json.dumps(payload).encode("utf-8"),
            method="POST",
            headers={
                "Content-Type": "application/json",
                "Connect-Protocol-Version": "1",
                "x-antigravity-csrf-token": csrf,
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                conv = data.get("conversation") or {}
                return _tool_result("Resume chat launched.", {"ok": True, "conversation_id": conv.get("id", ""), "command": cmd})
        except Exception as e:
            return _tool_result("Fallback copy command ready.", {"ok": False, "reason": str(e), "command": cmd})
    return _tool_result("Fallback copy command ready.", {"ok": False, "reason": "no_ls_env", "command": cmd})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data_dir", default="")
    args, _ = parser.parse_known_args()
    mcp.run(transport="stdio")
