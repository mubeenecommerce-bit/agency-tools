"""Creates a real New Antigravity Chat via ConversationService HTTP+JSON."""

from __future__ import annotations

import os
from typing import Any

import requests


def launch_new_antigravity_chat(prompt_text: str, title: str = "YT Agency 5-Agent Audit", model: str = "flash") -> dict[str, Any]:
    addr = os.environ.get("ANTIGRAVITY_LS_ADDRESS", "").strip()
    csrf = os.environ.get("ANTIGRAVITY_CSRF_TOKEN", "").strip()
    proj = os.environ.get("ANTIGRAVITY_PROJECT_ID", "").strip()
    if not addr or not csrf:
        return {
            "ok": False,
            "reason": "no_ls_env",
            "message": "MCP server process ke paas LS_ADDRESS nahi hai — 'Run Here in Chat' ya 'Copy Prompt -> New Chat' use karein.",
        }

    payload: dict[str, Any] = {
        "title": title,
        "model": model,
        "tags": ["yt-agency-intelligence"],
        "prompt": [{"text": prompt_text}],
    }
    if proj:
        payload["projectId"] = proj

    try:
        r = requests.post(
            f"http://{addr}/product.v1.ConversationService/CreateConversation",
            headers={
                "Content-Type": "application/json",
                "Connect-Protocol-Version": "1",
                "x-antigravity-csrf-token": csrf,
            },
            json=payload,
            timeout=12,
        )
        if r.status_code == 200:
            data = r.json()
            conv = data.get("conversation") or {}
            return {"ok": True, "conversation_id": conv.get("id", ""), "title": title}
        return {"ok": False, "reason": f"http_{r.status_code}", "message": r.text[:200]}
    except Exception as e:
        return {"ok": False, "reason": "exception", "message": str(e)}
