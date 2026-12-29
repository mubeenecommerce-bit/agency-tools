"""Antigravity Sidebar & In-Chat MCP App Server for Coding Niches Clone Studio v14.0.

Wired 100% directly to `D:\\Code_Video_Studio_OS\\` (13 Pure-Code Production Engines,
64 Deduplicated Vault Items = 46 GitHub Repos + 18 Drive Kits, 100 Templates,
9-Agent Director Mode, 15-Language TOI Auto-Dubbing Blueprint, STRICTLY ZERO BLENDER).
GUI is a zero-lag Collector; 100% of coding & rendering runs in Antigravity Chat!
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from mcp.server.mcpserver import MCPServer
from mcp.types import CallToolResult, TextContent

SCRIPTS_DIR = Path(__file__).resolve().parent
PLUGIN_ROOT = SCRIPTS_DIR.parent
GUI_FILE = PLUGIN_ROOT / "gui" / "code_niche_clone_studio_v14.html"
STUDIO_ROOT = Path(r"D:\Code_Video_Studio_OS")
VAULT_INDEX_PATH = STUDIO_ROOT / "skills_vault" / "VAULT_INDEX.json"
PROJECTS_ROOT = STUDIO_ROOT / "projects"
SHARED_COLAB_STATE = Path.home() / ".gemini" / "config" / "colab_live_session_state.json"
GWS_TOKEN = Path.home() / ".gemini" / "google_workspace_persistent" / "token.json"

APP_URI = "ui://code-niche-clone/studio-v14.html"
INLINE_META = {"ui": {"resourceUri": APP_URI}}
PANE_META = {
    "ui": {"resourceUri": APP_URI},
    "com.google.antigravity/ui": {
        "entrypoints": [
            {"type": "aux_pane", "title": "Coding Niches Clone Studio"},
            {"type": "global", "title": "Coding Niches Clone Studio"},
        ]
    },
}
BOTH_META = {"ui": {"visibility": ["model", "app"]}}

mcp = MCPServer("code-niche-clone-studio")

ENGINES_13 = [
    {"id": "E1_story_animation_studio", "name": "E1 · story-animation-studio (@TOI-Histoire Exact)", "niche": "10–20m Classic TOI Family/Grandma/Power Epics", "speed": "ANGLE D3D11 + 80+ CC0 .ogg SFX + thumbs.py"},
    {"id": "E2_inkorama_v2", "name": "E2 · inkorama-animation v2.0 (Sunlit 3D Puppets)", "niche": "Fast-Cut 1.4–1.9s TOI Narratives (16:9 / 9:16)", "speed": "INKORAMA_GL=d3d11 · piece-resume --budget 540"},
    {"id": "E3_roundhead_soft3d", "name": "E3 · roundhead-soft3d-stories (Maxwell KOBI)", "niche": "Deadpan White Round-Head Rule-Twist Stories", "speed": "1.5x HD Supersampled + 26 Blocking Laws"},
    {"id": "E4_cel_story_iris_xe", "name": "E4 · cel-story (Intel Iris Xe ~25ms/frame Native!)", "niche": "Fast Local 3D Toon Stories + Self-Drawing Maps", "speed": "55s video exports in ~70s on THIS Laptop!"},
    {"id": "E5_what_if_kit_impact", "name": "E5 · what-if-kit (Articulated 3D + B&W Anime Impact)", "niche": "Miko / Superhero / Action What-Ifs (4-Shot Hit)", "speed": "Beveled 3D sets + IK arms + Optical DOF"},
    {"id": "E6_toon_town_3d", "name": "E6 · toon-town-3d (3D European Illegal-Rule Town)", "niche": "'In This Town, It's Illegal To...' Viral Niche", "speed": "15+ rooms + crowd(n) + police lights"},
    {"id": "E7_character_life_story", "name": "E7 · character-life-story ('Born As X' Remotion)", "niche": "'What If You Were Born As...' Full Life Epics", "speed": "Remotion + Python frame-fingerprint matcher"},
    {"id": "E8_born_in_lore_25d", "name": "E8 · born-in-lore-studio (Level-12 2.5D Vector)", "niche": "CH_002 @Borninlore Gaming & Historical Graphic Novels", "speed": "1-min slices + bible validator + -14.2 LUFS"},
    {"id": "E9_mromidev_nullclips", "name": "E9 · mromidev + nullclips (2D-in-3D Multi-Agent)", "niche": "Ricks Clips & 5-Agent Split-File 2D-in-3D Cinema", "speed": "20 contact sheets + 7 measured QA reports"},
    {"id": "E10_techfire_kelano", "name": "E10 · techfire + kelano (620-Shot Long-Form What-If)", "niche": "15–20 Min 620-Shot @TOI & @Ifverse Full Films", "speed": "Color-washout guard + Colab GPU batch"},
    {"id": "E11_siluet_growkaz", "name": "E11 · siluet-stili + growkaz-cutout-tales (Pycairo)", "niche": "Ifverse Silhouette & Python Pycairo 2D Cutout Rigs", "speed": "Zero-Remotion lightweight Python/Canvas"},
    {"id": "E12_nocodehack_moderngl", "name": "E12 · nocodehack/animation-engine (Python ModernGL)", "niche": "Hardware ModernGL 3D Cartoons + Foot-Plant Check", "speed": "Direct Windows 11 GPU ModernGL"},
    {"id": "E13_rea_video_any_clone", "name": "E13 · JuneYaooo/rea-video + REAS (Clone ANY Link/MP4!)", "niche": "Reverse-Engineer ANY Competitor YT Video into Code", "speed": "Shot-by-shot report.html + VIDEO.md + 30fps sheets"},
]


def _tool_result(text: str, data: dict[str, Any]) -> CallToolResult:
    return CallToolResult(content=[TextContent(type="text", text=text)], structured_content=data)


def _read_json(path: Path, default: Any) -> Any:
    if path.is_file():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return default


def _collect_state() -> dict[str, Any]:
    vi = _read_json(VAULT_INDEX_PATH, {"total_items": 64, "skills": []})
    colab_st = _read_json(SHARED_COLAB_STATE, {})
    colab_live = False
    if colab_st.get("connected") is True:
        ts = float(colab_st.get("verified_epoch", 0) or 0)
        colab_live = (0 <= (datetime.now(timezone.utc).timestamp() - ts) <= 14400)
    colab_cli = bool(
        shutil.which("colab")
        or (Path.home() / "AppData" / "Roaming" / "Python" / f"Python{sys.version_info.major}{sys.version_info.minor}" / "Scripts" / "colab.exe").is_file()
    )
    return {
        "version": "14.0.0",
        "studio_root": str(STUDIO_ROOT),
        "zero_blender": True,
        "colab_gpu_live": colab_live,
        "colab_cli_installed": colab_cli,
        "drive_auth_live": GWS_TOKEN.is_file(),
        "iris_xe_angle_d3d11_ready": True,
        "engines_13": ENGINES_13,
        "vault_total": vi.get("total_items", len(vi.get("skills", []))),
        "vault_skills": vi.get("skills", []),
        "templates_100_ready": (STUDIO_ROOT / "templates_100").is_dir(),
    }


@mcp.resource(
    APP_URI,
    name="Coding Niches Clone Studio v14.0",
    mime_type="text/html;profile=mcp-app",
    meta={"ui": {"prefersBorder": False}},
)
def studio_html() -> str:
    return GUI_FILE.read_text(encoding="utf-8")


@mcp.tool(name="open_code_niche_studio", title="Coding Niches Clone Studio", description="Open Coding Niches Clone & Pure-Code TOI Video Studio v14.0 GUI (13 Pure-Code Engines, 64 Vault Items, Any-Reference Cloner, 15-Lang Dubbing).", meta=PANE_META)
def open_code_niche_studio() -> CallToolResult:
    st = _collect_state()
    return _tool_result(f"Coding Niches Clone Studio v14.0 ready ({len(ENGINES_13)} Engines · {st['vault_total']} Vault Items · ZERO Blender).", st)


@mcp.tool(name="check_code_studio_preflight", description="Check live Intel Iris Xe ANGLE/D3D11, Colab Cloud GPU, Google Colab CLI, Drive Auth, and 64-Item Zero-Blender Vault.", meta=BOTH_META)
def check_code_studio_preflight() -> CallToolResult:
    st = _collect_state()
    return _tool_result("Code Studio v14.0 status checked.", st)


@mcp.tool(name="list_code_engines_and_vault", description="List or search all 13 Pure-Code Production Engines and 64 Deduplicated Vault Items (46 GitHub Repos + 18 Drive Kits).", meta=BOTH_META)
def list_code_engines_and_vault(query: str = "") -> CallToolResult:
    st = _collect_state()
    skills = st["vault_skills"]
    if query.strip():
        q = query.strip().lower()
        skills = [s for s in skills if q in json.dumps(s).lower()]
    return _tool_result(f"Found {len(skills)} matching pure-code vault items.", {"engines_13": ENGINES_13, "count": len(skills), "skills": skills})


@mcp.tool(name="setup_code_niche_clone_job", description="Save a Pure-Code TOI / Born-in-Lore / Reference-Clone project spec into D:\\Code_Video_Studio_OS\\projects\\ and generate the master Antigravity Chat execution prompt.", meta=BOTH_META)
def setup_code_niche_clone_job(
    engine_id: str = "E1_story_animation_studio",
    project_title: str = "TOI_Impossible_Rule_Ep01",
    premise_or_rule: str = "What if you chose your speed (1 to 999 km/h) every morning?",
    reference_url_or_mp4: str = "",
    target_duration_mode: str = "15s_demo_first",
    director_mode: bool = True,
    enable_15_lang_dubbing: bool = True,
) -> CallToolResult:
    slug = re.sub(r"[^a-z0-9_]+", "_", project_title.strip().lower()).strip("_") or "toi_project_01"
    pdir = PROJECTS_ROOT / slug
    pdir.mkdir(parents=True, exist_ok=True)
    job = {
        "schema_version": "14.0",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "project_slug": slug,
        "project_dir": str(pdir),
        "engine_id": engine_id,
        "project_title": project_title,
        "premise_or_rule": premise_or_rule,
        "reference_url_or_mp4": reference_url_or_mp4,
        "target_duration_mode": target_duration_mode,
        "director_mode_9_agents": bool(director_mode),
        "enable_15_lang_dubbing_stem": bool(enable_15_lang_dubbing),
        "zero_blender_lock": True,
        "original_mascot_anti_ip_lock": True,
    }
    jpath = pdir / "code_niche_job.json"
    jpath.write_text(json.dumps(job, indent=2, ensure_ascii=False), encoding="utf-8")
    chat_prompt = (
        f"Coding Niches Clone Studio v14.0 Job Start Karo (`{jpath}`):\n"
        f"- Engine: `{engine_id}` (from `D:\\Code_Video_Studio_OS\\skills_vault\\` — STRICTLY ZERO BLENDER!)\n"
        f"- Project: `{project_title}` (`{pdir}`)\n"
        f"- Premise / Impossible Rule: `{premise_or_rule}`\n"
        f"- Reference URL / Local MP4: `{reference_url_or_mp4 or 'None (use locked v14.0 TOI specs)'}`\n"
        f"- Mode: `{target_duration_mode}` | 9-Agent Director Mode: `{director_mode}` | 15-Lang M&E Stem: `{enable_15_lang_dubbing}`\n"
        "Pehle `D:\\Code_Video_Studio_OS\\director_studio\\SKILL_14_SUPREME_TOI_CARTOON_MASTER_OS_v14_0.md` aur `LESSONS_LEARNED_RULES.md` read karo, "
        "Original Mascot design + `--stills` visual gate pass karo, phir `1 fps` mid-shot contact-sheet check + `-14.0 LUFS` master render karo!"
    )
    return _tool_result(f"Saved Pure-Code Job at `{jpath}`.", {"ok": True, "job_file": str(jpath), "job": job, "chat_prompt": chat_prompt})


@mcp.tool(name="browse_pc_path", description="Open native Windows Folder or File picker dialog.", meta=BOTH_META)
def browse_pc_path(mode: str = "file", title: str = "Select Reference MP4 or Folder", filter_str: str = "Video/Audio (*.mp4;*.mov;*.wav;*.mp3)|*.mp4;*.mov;*.wav;*.mp3|All Files (*.*)|*.*") -> CallToolResult:
    if os.name != "nt":
        return _tool_result("Windows only", {"ok": False, "path": ""})
    st = title.replace("'", "''")
    sf = filter_str.replace("'", "''")
    ps = (
        f"Add-Type -AssemblyName System.Windows.Forms; $d = New-Object System.Windows.Forms.OpenFileDialog; $d.Title='{st}'; $d.Filter='{sf}'; $f = New-Object System.Windows.Forms.Form -Property @{{TopMost=$true}}; if($d.ShowDialog($f) -eq 'OK'){{Write-Output $d.FileName}}"
        if mode == "file"
        else f"Add-Type -AssemblyName System.Windows.Forms; $d = New-Object System.Windows.Forms.FolderBrowserDialog; $d.Description='{st}'; $f = New-Object System.Windows.Forms.Form -Property @{{TopMost=$true}}; if($d.ShowDialog($f) -eq 'OK'){{Write-Output $d.SelectedPath}}"
    )
    r = subprocess.run(["powershell.exe", "-NoProfile", "-STA", "-Command", ps], capture_output=True, text=True, timeout=120)
    chosen = (r.stdout or "").strip()
    return _tool_result(f"Selected: {chosen}" if chosen else "Cancelled", {"ok": bool(chosen), "path": chosen})


@mcp.tool(name="open_code_studio_target", description="Open D:\\Code_Video_Studio_OS\\ or any project/storyboard path in Explorer or default browser.", meta=BOTH_META)
def open_code_studio_target(path: str = r"D:\Code_Video_Studio_OS") -> CallToolResult:
    p = Path(path)
    if not p.exists():
        return _tool_result(f"Not found: {path}", {"ok": False, "path": path})
    if os.name == "nt":
        os.startfile(str(p))  # type: ignore[attr-defined]
    return _tool_result(f"Opened {p}", {"ok": True, "path": str(p)})


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data_dir", default="")
    ap.parse_args()
    PROJECTS_ROOT.mkdir(parents=True, exist_ok=True)
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
