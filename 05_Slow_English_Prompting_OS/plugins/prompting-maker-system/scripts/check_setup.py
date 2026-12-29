import os
import sys

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
os.chdir(ROOT_DIR)
if os.path.join(ROOT_DIR, "scripts") not in sys.path:
    sys.path.insert(0, os.path.join(ROOT_DIR, "scripts"))

import job_store  # noqa: E402

print("=" * 68)
print("  PROMPTING MAKER STUDIO v4.0 (ZERO-API) — READINESS CHECK")
print("=" * 68)
print(f"[OK] Python Version: {sys.version.split()[0]}")

for mod, pkg in [("mcp", "mcp"), ("docx", "python-docx"), ("PIL", "pillow"), ("tkinter", "tkinter")]:
    try:
        __import__(mod)
        print(f"[OK] {pkg}: READY")
    except Exception as e:
        print(f"[WARN] {pkg} missing ({e})")

required_paths = [
    "plugin.json",
    "mcp_config.json",
    "rules/AGENTS.md",
    "skills/prompting-maker-os/SKILL.md",
    "gui/chat_studio.html",
    "gui/days_breakdown.html",
    "scripts/mcp_server.py",
    "scripts/job_store.py",
    "scripts/analyze_breakdowns.py",
    "scripts/verify_day.py",
    "scripts/setup_job.py",
    "scripts/get_input_chunk.py",
    "scripts/validate_veo_json.py",
    "scripts/compile_veo_studio_queue.py",
    "scripts/error_hub.py",
]

missing = [p for p in required_paths if not os.path.exists(p)]
prompts = sorted([f for f in os.listdir("prompt_systems") if f.endswith(".md")]) if os.path.exists("prompt_systems") else []
print(f"[OK] Prompt Systems Loaded ({len(prompts)} files)")
st = job_store.get_studio_settings(ROOT_DIR)
print(f"[OK] Output Root: {st['output_root']} | Zero-API Mode: ACTIVE")

if missing:
    print("[ERROR] Missing files:", missing)
    sys.exit(1)

print("=" * 68)
print("ALL SYSTEMS READY! Prompting Maker v4.0 (2-GUI Zero-API) + Progress Report ready.")
