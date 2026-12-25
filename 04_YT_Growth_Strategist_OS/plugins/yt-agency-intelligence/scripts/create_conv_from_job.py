"""Create and immediately start a real Antigravity New Chat from a locked job.json."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import requests


def main() -> None:
    p = argparse.ArgumentParser(description="Create & start a New Antigravity Chat from job.json")
    p.add_argument("--job", required=True, help="Path to job.json (absolute or relative to plugin root)")
    p.add_argument("--model", default="flash", help="Model alias: flash, flash_lite, or pro")
    args = p.parse_args()

    plugin_root = Path(__file__).resolve().parent.parent
    jf = Path(args.job) if Path(args.job).is_absolute() else (plugin_root / args.job)
    if not jf.is_file():
        print(json.dumps({"ok": False, "error": f"Job file not found: {jf}"}))
        raise SystemExit(1)

    job = json.loads(jf.read_text(encoding="utf-8"))
    prompt_text = job.get("master_chat_prompt", "").strip()
    if not prompt_text:
        print(json.dumps({"ok": False, "error": "master_chat_prompt missing in job.json"}))
        raise SystemExit(1)

    addr = os.environ.get("ANTIGRAVITY_LS_ADDRESS", "").strip()
    csrf = os.environ.get("ANTIGRAVITY_CSRF_TOKEN", "").strip()
    proj = os.environ.get("ANTIGRAVITY_PROJECT_ID", "").strip()
    if not addr or not csrf:
        print(json.dumps({"ok": False, "error": "ANTIGRAVITY_LS_ADDRESS / ANTIGRAVITY_CSRF_TOKEN not set in shell"}))
        raise SystemExit(1)

    title = f"YT Audit: {job.get('group_name', job.get('job_id', 'Job'))}"
    payload = {
        "title": title,
        "model": args.model,
        "tags": ["yt-agency-intelligence"],
        "prompt": [{"text": prompt_text}],
    }
    if proj:
        payload["projectId"] = proj

    r = requests.post(
        f"http://{addr}/product.v1.ConversationService/CreateConversation",
        headers={
            "Content-Type": "application/json",
            "Connect-Protocol-Version": "1",
            "x-antigravity-csrf-token": csrf,
        },
        json=payload,
        timeout=15,
    )
    if r.status_code != 200:
        print(json.dumps({"ok": False, "status": r.status_code, "error": r.text[:300]}))
        raise SystemExit(1)

    data = r.json()
    conv = data.get("conversation") or {}
    cid = conv.get("id", "")
    print(json.dumps({"ok": True, "conversation_id": cid, "title": title, "link": f"conversation://{cid}"}))


if __name__ == "__main__":
    main()
