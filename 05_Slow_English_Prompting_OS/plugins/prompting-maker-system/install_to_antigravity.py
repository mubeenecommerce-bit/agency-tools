"""One-click global Antigravity plugin installer for Prompting Maker Studio v4.0 (Zero-API)."""

from __future__ import annotations

import argparse
import importlib
import json
import os
import shutil
import subprocess
import sys

SOURCE_DIR = os.path.dirname(os.path.abspath(__file__))
PLUGINS_ROOT = os.path.join(os.path.expanduser("~"), ".gemini", "config", "plugins")
PLUGIN_TARGET = os.path.join(PLUGINS_ROOT, "prompting-maker-system")
PROGRESS_SOURCE = os.path.join(SOURCE_DIR, "progress_report_plugin")
PROGRESS_TARGET = os.path.join(PLUGINS_ROOT, "progress-report")

COPY_ITEMS = [
    "plugin.json",
    "mcp_config.json",
    ".env.example",
    "rules",
    "skills",
    "prompt_systems",
    "gui",
    "scripts",
    "INSTALL_SYSTEM.bat",
    "install_to_antigravity.py",
    "NEW_LAPTOP_SETUP_GUIDE.md",
    "README_ROMAN_URDU_MASTER_GUIDE.md",
    "PROMPTING_MAKER_FRIEND_SHARE.md",
    "TECHNICAL_DIRECTOR_MASTER_GUIDE.md",
    "COMMANDS.txt",
]

REQUIRED_PACKAGES = [
    ("mcp", "mcp"),
    ("docx", "python-docx"),
    ("PIL", "pillow"),
]


def _ensure_packages() -> None:
    for mod_name, pip_name in REQUIRED_PACKAGES:
        try:
            importlib.import_module(mod_name)
        except Exception:
            print(f"[PIP] Installing {pip_name}...")
            subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", pip_name], check=True)


def _write_resolved_mcp_config(dst_path: str) -> None:
    with open(dst_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    for srv in cfg.get("mcpServers", {}).values():
        cmd = str(srv.get("command", ""))
        if cmd in ("python", "python3") or cmd.lower().endswith("python.exe"):
            srv["command"] = sys.executable
    with open(dst_path, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)
        f.write("\n")


def _sync_plugin_dir(src_root: str, dst_root: str, items: list[str]) -> None:
    os.makedirs(dst_root, exist_ok=True)
    same_root = os.path.abspath(src_root).lower() == os.path.abspath(dst_root).lower()
    if not same_root:
        for item in items:
            src = os.path.join(src_root, item)
            dst = os.path.join(dst_root, item)
            if os.path.isdir(src):
                shutil.copytree(src, dst, dirs_exist_ok=True)
            elif os.path.isfile(src):
                shutil.copy2(src, dst)
            print(f"[SYNC] {item} -> {dst}")

    installed_mcp = os.path.join(dst_root, "mcp_config.json")
    if os.path.isfile(installed_mcp):
        _write_resolved_mcp_config(installed_mcp)
        print(f"[LOCK] MCP Python -> {sys.executable} ({installed_mcp})")


def _interactive_api_setup(target_dir: str) -> None:
    env_file = os.path.join(target_dir, ".env")
    has_real_key = False
    if os.path.isfile(env_file):
        with open(env_file, "r", encoding="utf-8", errors="ignore") as f:
            txt = f.read()
        has_real_key = "GEMINI_API_KEY=" in txt and "your_gemini_api_key_here" not in txt

    if has_real_key:
        print("[OK] Gemini API Key (.env) already configured.")
        return

    print("\n--- GEMINI API KEY SETUP (Step 2 Verify Monitor ke liye) ---")
    print("Free/Paid key link: https://aistudio.google.com/apikey")
    print("(Skip karne ke liye Enter dabayein — baad mein GUI Settings mein bhi daal sakte hain)")
    key = input("Gemini API Key paste karein: ").strip()
    if key:
        with open(env_file, "w", encoding="utf-8") as f:
            f.write(f"GEMINI_API_KEY={key}\nGEMINI_MODEL=gemini-flash-latest\n")
        print(f"[OK] Saved Gemini API Key to {env_file}")
    else:
        print("[INFO] Skipped for now — GUI open hone par upar hi API Key paste karne ka box dikhega.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--interactive", action="store_true")
    args = parser.parse_args()

    print("=" * 68)
    print("  PROMPTING MAKER STUDIO v4.0 (ZERO-API) — GLOBAL INSTALLER")
    print("=" * 68)

    _ensure_packages()

    for sub in ("workspace/jobs", "workspace/draft_days", "workspace/inbox_scripts", "workspace/staging_scenes", "default_output"):
        os.makedirs(os.path.join(PLUGIN_TARGET, sub), exist_ok=True)

    _sync_plugin_dir(SOURCE_DIR, PLUGIN_TARGET, COPY_ITEMS)

    if os.path.isdir(PROGRESS_SOURCE):
        print("\n[SYNC] Installing companion Progress Report plugin...")
        _sync_plugin_dir(
            PROGRESS_SOURCE,
            PROGRESS_TARGET,
            ["plugin.json", "mcp_config.json", "rules", "skills", "gui", "scripts"],
        )
    elif os.path.isdir(PROGRESS_TARGET):
        _write_resolved_mcp_config(os.path.join(PROGRESS_TARGET, "mcp_config.json"))

    print("\n[CHECK] Running readiness check...")
    subprocess.run([sys.executable, os.path.join(PLUGIN_TARGET, "scripts", "check_setup.py")], check=True)
    print("\n[DONE] Installed globally:")
    print(f"       1) Prompting Maker v4.0 -> {PLUGIN_TARGET}")
    if os.path.isdir(PROGRESS_TARGET):
        print(f"       2) Progress Report      -> {PROGRESS_TARGET}")


if __name__ == "__main__":
    main()
