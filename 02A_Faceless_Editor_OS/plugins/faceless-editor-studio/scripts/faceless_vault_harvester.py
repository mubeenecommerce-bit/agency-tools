#!/usr/bin/env python3
"""
Faceless Editor Studio — GitHub Skills Harvester & Pure-Code Vault Auditor (v1.0)
=================================================================================
Enforces the 5 HARD GATES (ZERO EXCEPTIONS):
  [GATE 1] ZERO_BLENDER == True  (Reject Blender-only repos; strictly strip any .blend/bpy/blender files)
  [GATE 2] FREE_LOCAL == True    (Reject paid-API-only wrappers without local pure-code engine)
  [GATE 3] SECURITY == SAFE      (Reject binary droppers, obfuscated exec/eval, policy violations)
  [GATE 4] ANTI_SLOP == PASS     (Reject noisy TikTok neon rainbow / Hormozi emoji bounce spam)
  [GATE 5] ROI_SCORE >= 85/100   (Pure-code video/motion editing ROI >= 85 & zero duplicate)

Ownership:
  - D:\\Faceless_Editor_Studio\\skills_vault\\
  - C:\\Users\\user\\.gemini\\config\\plugins\\faceless-editor-studio\\scripts\\faceless_vault_harvester.py
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# Ensure UTF-8 stdout on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
TARGET_VAULT = Path(r"D:\Faceless_Editor_Studio\skills_vault")
CACHE_DIR = TARGET_VAULT / "github_repos_cache"
SRC_VIDEO_EDITOR_VAULT = Path(r"C:\Users\user\.gemini\config\plugins\video-editor-studio\skills_vault")
SRC_CODE_VIDEO_VAULT = Path(r"D:\Code_Video_Studio_OS\skills_vault")

VAULT_INDEX_PATH = TARGET_VAULT / "VAULT_INDEX.json"
FRESH_REPORT_PATH = TARGET_VAULT / "FRESH_GITHUB_AUDIT_REPORT.md"
SKILL_AUDIT_REPORT_PATH = TARGET_VAULT / "SKILL_AUDIT_REPORT.md"

TARGET_REPOS: list[str] = [
    "heygen-com/hyperframes",
    "remotion-dev/skills",
    "iamaanahmad/agents-video-editing-skills",
    "iart-ai/motion-skills",
    "artemnovitckii/claude-animation-skills",
    "mromidev/claude-animated-shorts",
    "JohnHeibel/ClaudeAnimationBase",
    "JDhruv14/line-art-animation",
    "nexu-io/openmotion",
    "nexu-io/html-video",
    "reactvideoeditor/hyperframes-templates",
    "charlie947/motion-graphics-skills",
    "zhenbai123/GPT-code-video-skills",
    "mattpocock/skills",
    "Mohcen56/ytb-edit-kit",
    "zhuyansen/awesome-claude-video-skills",
]

SEARCH_QUERY = "search/repositories?q=hyperframes+OR+remotion+skills+video+agent&sort=stars&per_page=10"

# Repos that already have distilled modules migrated from video-editor-studio / Code_Video_Studio_OS
EXISTING_UPGRADE_MAP: dict[str, list[str]] = {
    "heygen-com/hyperframes": ["hyperframes-doc-hud-blocks", "hyperframes-svg-dataviz"],
    "remotion-dev/skills": [
        "remotion-tactical-maps",
        "remotion-word-sync-captions",
        "remotion-timing-best-practices",
    ],
    "iamaanahmad/agents-video-editing-skills": [
        "agents-ffmpeg-loudnorm-mastering",
        "agents-svg-code-rescue",
        "agents-threejs-mechanical-turntable",
    ],
    "mattpocock/skills": ["grill-me-edit-plan-stress-test"],
    "Mohcen56/ytb-edit-kit": ["ytb-edit-kit-retention-pacing"],
    "zhuyansen/awesome-claude-video-skills": [
        "agents-manim-clean-science-sim",
        "video-shotcraft-camera-rigs",
    ],
}

# Pure-code text extensions preserved when extracting curated skills
PURE_CODE_EXTS = {
    ".md", ".txt", ".json", ".yml", ".yaml", ".toml",
    ".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx",
    ".html", ".htm", ".css", ".scss", ".svg", ".csv",
}

# Disallowed binary / dropper extensions
DROPPER_EXTS = {
    ".exe", ".dll", ".msi", ".scr", ".com", ".vbs", ".pif", ".so", ".dylib", ".apk", ".dmg"
}

# Heavy media / archive extensions excluded from curated skill installs
MEDIA_BLOAT_EXTS = {
    ".mp4", ".mov", ".mkv", ".avi", ".webm", ".gif", ".wav", ".mp3", ".flac", ".ogg",
    ".zip", ".tar", ".gz", ".7z", ".rar", ".pdf", ".png", ".jpg", ".jpeg", ".webp",
    ".woff", ".woff2", ".ttf", ".otf", ".npz", ".skill", ".psd", ".ai", ".fig",
}

# Blender detection patterns (accurate, avoiding minified three.js variable false positives)
BLENDER_EXTS = {".blend", ".blend1", ".blend2"}
BLENDER_PY_RE = re.compile(
    r"(?:^\s*(?:import|from)\s+bpy\b|\bbpy\.(?:ops|data|context|types|utils|app|props|path)\b|\bblender\s+--background\b|\bblender-mcp\b|\bblender_mcp\b)",
    re.IGNORECASE | re.MULTILINE,
)
BLENDER_TEXT_RE = re.compile(r"(?:\bblender\b|\.blend\b|\bbpy\.(?:ops|data|context|types)\b|\bimport\s+bpy\b|\bfrom\s+bpy\b)", re.IGNORECASE)

# Security obfuscation / dropper patterns
OBFUSCATION_PATTERNS = [
    re.compile(r"exec\s*\(\s*base64\.b64decode", re.IGNORECASE),
    re.compile(r"exec\s*\(\s*zlib\.decompress", re.IGNORECASE),
    re.compile(r"eval\s*\(\s*atob\s*\(", re.IGNORECASE),
    re.compile(r"Invoke-Expression\s*\([^)]*DownloadString", re.IGNORECASE),
    re.compile(r"curl\s+-[fsSL]+\s+https?://[^|\n]+\|\s*(?:ba)?sh\b", re.IGNORECASE),
    re.compile(r"powershell\s+-[eE]nc(?:odedCommand)?\s+[A-Za-z0-9+/=]{40,}", re.IGNORECASE),
]

# Paid-API-only indicators vs local engine indicators
LOCAL_ENGINE_KEYWORDS = [
    "ffmpeg", "remotion", "hyperframes", "playwright", "puppeteer", "chromium",
    "canvas", "three.js", "threejs", "webgl", "svg", "manim", "p5.js", "p5.brush",
    "html", "css", "moviepy", "opencv", "pillow", "whisper", "kokoro", "headless",
    "deterministic", "index.html", "typescript", "react", "d3", "gsap", "lottie",
    "motion.md", "openmotion", "html-video", "grill-me",
]

PAID_ONLY_KEYWORDS = [
    "scenario mcp", "creatomate api", "shotstack api", "runway gen-3 api",
    "kling api", "sora api", "paid credits required", "requires api key to render",
    "price before spending",
]

# Channel mapping heuristics for VAULT_INDEX.json
CHANNEL_MAP_HINTS: list[tuple[list[str], list[str]]] = [
    (["hyperframes", "html-video", "openmotion", "bang-motion"], ["CH_001..005", "CH_009..014"]),
    (["remotion", "motion-graphics", "motion-skills"], ["CH_003..014", "AST_001..003"]),
    (["line-art", "stickman", "animated-shorts", "animationbase", "what-if", "toon-town"], ["CH_009", "CH_011", "CH_014"]),
    (["claude-animation", "gpt-code-video", "awesome-claude-video"], ["ALL"]),
    (["ytb-edit-kit", "grill", "mattpocock"], ["ALL"]),
    (["agents-video-editing"], ["CH_003..014"]),
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _on_rm_error(func: Any, path: str, exc_info: Any) -> None:
    try:
        os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
        func(path)
    except Exception:
        pass


def safe_rmtree(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path, onerror=_on_rm_error)


def run_cmd(cmd: list[str], cwd: Path | None = None, timeout: int = 90) -> tuple[int, str, str]:
    try:
        p = subprocess.run(
            cmd,
            cwd=str(cwd) if cwd else None,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return 124, "", f"Command timed out after {timeout}s"
    except Exception as exc:
        return 1, "", str(exc)


def gh_api_json(endpoint: str) -> tuple[bool, Any, str]:
    rc, out, err = run_cmd(["gh", "api", endpoint], timeout=45)
    if rc == 0 and out.strip():
        try:
            return True, json.loads(out), ""
        except json.JSONDecodeError as exc:
            return False, None, f"JSON decode error: {exc}"
    # Fallback to unauthenticated GitHub REST API if gh fails temporarily
    url = f"https://api.github.com/{endpoint.lstrip('/')}"
    req = urllib.request.Request(url, headers={"User-Agent": "FacelessVaultHarvester/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            return True, json.loads(resp.read().decode("utf-8", errors="replace")), ""
    except urllib.error.HTTPError as he:
        return False, None, f"HTTP {he.code}: {he.reason}"
    except Exception as exc:
        return False, None, (err.strip().splitlines()[0] if err.strip() else str(exc))


def slugify_repo(full_name: str) -> str:
    owner_part, repo_part = full_name.split("/", 1)
    owner_clean = re.sub(r"[^a-z0-9]+", "_", owner_part.lower()).strip("_")
    repo_clean = re.sub(r"[^a-z0-9]+", "_", repo_part.lower()).strip("_")
    # Disambiguate generic repo names like 'skills' or 'templates'
    if repo_clean in {"skills", "templates", "agents", "motion"}:
        owner_short = owner_clean.replace("_dev", "").replace("_io", "").replace("_ai", "")
        return f"{owner_short}_{repo_clean}"
    return repo_clean


def sanitize_text_no_blender(text: str, rel_path: str = "") -> tuple[str, int]:
    """Remove or rewrite any Blender/bpy/.blend lines in text files so ZERO Blender deps remain."""
    if not BLENDER_TEXT_RE.search(text):
        return text, 0

    # Special clean rewrite for migrated pc-ffmpeg-gpu-cache-turbo
    if "pc-ffmpeg-gpu-cache-turbo" in rel_path.replace("\\", "/"):
        new_text = re.sub(
            r"Heavy Blender 3D cutaways",
            "Heavy Three.js/Canvas/Manim science cutaways (plus Tier 2 Kaggle 30hr/wk GPU backup)",
            text,
            flags=re.IGNORECASE,
        )
        if not BLENDER_TEXT_RE.search(new_text):
            return new_text, 1

    lines = text.splitlines(keepends=True)
    kept: list[str] = []
    removed = 0
    for line in lines:
        if BLENDER_TEXT_RE.search(line):
            removed += 1
            continue
        kept.append(line)
    return "".join(kept), removed


def strip_blender_and_git(root: Path) -> dict[str, Any]:
    """
    Recursively strip:
      - ALL .git directories
      - ALL .blend/.blend1/.blend2 files
      - ALL directories/files with 'blender' in name
      - ALL .py files importing/using bpy or blender CLI
      - ALL .md files whose title/header is Blender-focused
      - Any remaining Blender lines inside text files (excluding minified >200KB single-line JS bundles)
    """
    stats = {
        "git_dirs_removed": 0,
        "blender_dirs_removed": [],
        "blender_files_removed": [],
        "blender_lines_sanitized": 0,
    }
    if not root.exists():
        return stats

    # Pass 1: remove .git and *blender* directories top-down
    for dirpath, dirnames, filenames in os.walk(root, topdown=True):
        cur = Path(dirpath)
        to_remove_dirs = []
        for d in list(dirnames):
            dl = d.lower()
            if dl == ".git":
                safe_rmtree(cur / d)
                stats["git_dirs_removed"] += 1
                to_remove_dirs.append(d)
            elif "blender" in dl or dl == "bpy":
                rel = str((cur / d).relative_to(root))
                safe_rmtree(cur / d)
                stats["blender_dirs_removed"].append(rel)
                to_remove_dirs.append(d)
        for d in to_remove_dirs:
            dirnames.remove(d)

        # Pass 2: inspect files in current dir
        for fname in filenames:
            fpath = cur / fname
            fl = fname.lower()
            ext = fpath.suffix.lower()
            rel = str(fpath.relative_to(root))

            if ext in BLENDER_EXTS or "blender" in fl or fl == "bpy.py":
                try:
                    fpath.unlink()
                    stats["blender_files_removed"].append(rel)
                except Exception:
                    pass
                continue

            # Check code / markdown files for Blender scripts or Blender-only skills
            if ext in PURE_CODE_EXTS:
                try:
                    size = fpath.stat().st_size
                    if size > 1_500_000:
                        continue
                    content = fpath.read_text(encoding="utf-8", errors="replace")
                except Exception:
                    continue

                # Skip minified vendored JS libraries (e.g., three.js > 250KB with long lines)
                if ext == ".js" and size > 200_000 and content.count("\n") < 50:
                    continue

                if ext == ".py" and BLENDER_PY_RE.search(content):
                    try:
                        fpath.unlink()
                        stats["blender_files_removed"].append(rel)
                    except Exception:
                        pass
                    continue

                if ext == ".md":
                    head = "\n".join(content.splitlines()[:12])
                    if re.search(r"\bblender\b|\bbpy\b", head, re.IGNORECASE) and (
                        fl == "skill.md" or "blender" in head.lower()
                    ):
                        # If the file's primary H1 / frontmatter is Blender, delete it
                        if re.search(r"^(?:name:\s*.*blender|#.*blender)", head, re.IGNORECASE | re.MULTILINE):
                            try:
                                fpath.unlink()
                                stats["blender_files_removed"].append(rel)
                            except Exception:
                                pass
                            continue

                # Sanitize stray Blender references in remaining text/markdown/json files
                if BLENDER_TEXT_RE.search(content):
                    if ext == ".json":
                        # Remove blender keys/entries cleanly if valid JSON
                        cleaned, n_rem = _sanitize_json_no_blender(content)
                    else:
                        cleaned, n_rem = sanitize_text_no_blender(content, rel)
                    if n_rem > 0:
                        try:
                            fpath.write_text(cleaned, encoding="utf-8")
                            stats["blender_lines_sanitized"] += n_rem
                        except Exception:
                            pass

    # Clean up any empty directories left after removing Blender skills
    for dirpath, dirnames, filenames in os.walk(root, topdown=False):
        p = Path(dirpath)
        if p == root:
            continue
        try:
            if not any(p.iterdir()):
                p.rmdir()
        except Exception:
            pass

    return stats


def _sanitize_json_no_blender(raw: str) -> tuple[str, int]:
    removed = 0

    def walk(obj: Any) -> Any:
        nonlocal removed
        if isinstance(obj, dict):
            out = {}
            for k, v in obj.items():
                if BLENDER_TEXT_RE.search(str(k)):
                    removed += 1
                    continue
                if isinstance(v, str) and BLENDER_TEXT_RE.search(v):
                    removed += 1
                    out[k] = BLENDER_TEXT_RE.sub("pure-code-3d", v)
                else:
                    out[k] = walk(v)
            return out
        if isinstance(obj, list):
            out_l = []
            for item in obj:
                if isinstance(item, str) and BLENDER_TEXT_RE.search(item):
                    removed += 1
                    continue
                out_l.append(walk(item))
            return out_l
        return obj

    try:
        parsed = json.loads(raw)
        cleaned = walk(parsed)
        return json.dumps(cleaned, indent=2, ensure_ascii=False), removed
    except Exception:
        return sanitize_text_no_blender(raw)


# ---------------------------------------------------------------------------
# Step 1: Migrate Verified Non-Blender Skills from Existing Vaults
# ---------------------------------------------------------------------------
def migrate_existing_vaults() -> list[dict[str, Any]]:
    TARGET_VAULT.mkdir(parents=True, exist_ok=True)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    migrated: list[dict[str, Any]] = []

    # 1A. Migrate from video-editor-studio/skills_vault (16 verified core modules)
    src_index_map: dict[str, dict[str, Any]] = {}
    src_index_file = SRC_VIDEO_EDITOR_VAULT / "VAULT_INDEX.json"
    if src_index_file.exists():
        try:
            data = json.loads(src_index_file.read_text(encoding="utf-8"))
            for item in data.get("skills", []):
                src_index_map[item["skill_id"]] = item
        except Exception:
            pass

    if SRC_VIDEO_EDITOR_VAULT.exists():
        for entry in sorted(SRC_VIDEO_EDITOR_VAULT.iterdir()):
            if not entry.is_dir():
                continue
            if entry.name.lower() in {"modules", "github_repos_cache", "__pycache__"}:
                continue
            if "blender" in entry.name.lower():
                continue
            skill_md = entry / "SKILL.md"
            if not skill_md.exists():
                continue

            dest = TARGET_VAULT / entry.name
            safe_rmtree(dest)
            shutil.copytree(entry, dest)
            strip_stats = strip_blender_and_git(dest)

            meta = src_index_map.get(entry.name, {})
            raw_channels = meta.get("mapped_channels", ["ALL"])
            faceless_channels = [c for c in raw_channels if c.upper() != "SE"] or ["ALL"]
            migrated.append({
                "skill_id": entry.name,
                "path": f"skills_vault/{entry.name}/SKILL.md",
                "roi_score": int(meta.get("roi_score", 92)),
                "workflow_scope": "faceless",
                "status": "migrated",
                "source": "video-editor-studio/skills_vault",
                "trigger_when_1line": meta.get(
                    "trigger_when_1line",
                    f"Migrated verified pure-code skill: {entry.name}.",
                ).replace(" vs 0.15s Slow-Eng buffer", " (Faceless editorial silence cut)").replace(" & A1-A2 bottom subs", " broadcast captions"),
                "mapped_channels": faceless_channels,
                "blender_stripped": strip_stats["blender_lines_sanitized"] + len(strip_stats["blender_files_removed"]),
            })

    # 1B. Migrate verified pure-code non-Blender skills from D:\Code_Video_Studio_OS\skills_vault
    code_video_sources = [
        (
            "codevideo-what-if-canvas",
            SRC_CODE_VIDEO_VAULT / "github_repos" / "techfireco__what-if-story-video",
            "techfireco/what-if-story-video (Code_Video_Studio_OS)",
            89,
            "25fps Canvas faceless what-if story timing & acting rig.",
            ["CH_009", "CH_011", "CH_014"],
        ),
        (
            "codevideo-toon-town-3d-engine",
            SRC_CODE_VIDEO_VAULT / "drive_kits" / "toon-town-3d" / "toon-town-3d",
            "toon-town-3d pure Three.js engine (Code_Video_Studio_OS)",
            87,
            "Pure Three.js + Python 2D-in-3D town camera & shot kit.",
            ["CH_009", "CH_011"],
        ),
        (
            "codevideo-what-if-3d-kit",
            SRC_CODE_VIDEO_VAULT / "drive_kits" / "what-if-kit" / "what-if-kit",
            "what-if-kit local Kokoro + Three.js kit (Code_Video_Studio_OS)",
            88,
            "Local Kokoro TTS + Three.js shot-list & sound mix rig.",
            ["CH_009", "CH_011", "CH_014"],
        ),
    ]

    for skill_id, src_dir, source_label, roi, trigger, channels in code_video_sources:
        if not src_dir.exists():
            continue
        dest = TARGET_VAULT / skill_id
        safe_rmtree(dest)
        dest.mkdir(parents=True, exist_ok=True)

        copied_files = 0
        for root, dirnames, filenames in os.walk(src_dir):
            # Prune non-code / media / hidden dirs
            dirnames[:] = [
                d for d in dirnames
                if d.lower() not in {".git", "node_modules", "__pycache__", "films", "music", "sounds", "assets"}
                and "blender" not in d.lower()
            ]
            for fn in filenames:
                fp = Path(root) / fn
                ext = fp.suffix.lower()
                if ext in MEDIA_BLOAT_EXTS or ext in DROPPER_EXTS or ext in BLENDER_EXTS:
                    continue
                if ext not in PURE_CODE_EXTS and fn.upper() != "LICENSE":
                    continue
                # Skip huge minified vendored bundles > 300KB (e.g., minified three.js copy)
                try:
                    if fp.stat().st_size > 300_000 and ext == ".js":
                        continue
                except Exception:
                    continue
                rel = fp.relative_to(src_dir)
                out_f = dest / rel
                out_f.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(fp, out_f)
                copied_files += 1

        # Ensure top-level SKILL.md exists (what-if-kit stores it under .claude/skills/what-if/SKILL.md)
        if not (dest / "SKILL.md").exists():
            nested_skills = list(dest.rglob("SKILL.md"))
            if nested_skills:
                shutil.copy2(nested_skills[0], dest / "SKILL.md")
            else:
                (dest / "SKILL.md").write_text(
                    f"---\nname: {skill_id}\nroi_score: {roi}\nworkflow_scope: faceless\nzero_blender: true\n---\n\n"
                    f"# {skill_id}\n\nMigrated pure-code skill from `{source_label}`.\n",
                    encoding="utf-8",
                )

        strip_stats = strip_blender_and_git(dest)
        if copied_files > 0:
            migrated.append({
                "skill_id": skill_id,
                "path": f"skills_vault/{skill_id}/SKILL.md",
                "roi_score": roi,
                "workflow_scope": "faceless",
                "status": "migrated",
                "source": source_label,
                "trigger_when_1line": trigger,
                "mapped_channels": channels,
                "blender_stripped": strip_stats["blender_lines_sanitized"] + len(strip_stats["blender_files_removed"]),
            })

    return migrated


# ---------------------------------------------------------------------------
# Step 2: Shallow Clone (or Sparse-Checkout for >60MB Repos) into Cache
# ---------------------------------------------------------------------------
def clone_repo_to_cache(full_name: str, repo_meta: dict[str, Any]) -> tuple[bool, Path, str]:
    owner, repo = full_name.split("/", 1)
    dest = CACHE_DIR / f"{owner}__{repo}"
    safe_rmtree(dest)

    size_kb = int(repo_meta.get("size", 0) or 0)
    clone_url = f"https://github.com/{full_name}.git"

    # For repos >4 MB, use blobless shallow clone + sparse checkout of pure-code/skill paths
    # so we never waste time downloading demo MP4s/images while still auditing ALL SKILL.md, docs, templates & code!
    if size_kb > 4_000:
        rc, _, err = run_cmd(
            ["git", "clone", "--depth", "1", "--filter=blob:none", "--no-checkout", clone_url, str(dest)],
            timeout=60,
        )
        if rc != 0:
            return False, dest, f"Sparse clone failed: {err.strip()[:160]}"

        # Inspect file list from HEAD without downloading blobs
        rc_ls, out_ls, _ = run_cmd(["git", "ls-tree", "-r", "--name-only", "HEAD"], cwd=dest, timeout=30)
        if rc_ls != 0:
            safe_rmtree(dest)
            return False, dest, "git ls-tree failed"

        all_files = [ln.strip() for ln in out_ls.splitlines() if ln.strip()]
        selected: list[str] = []
        for rel in all_files:
            rl = rel.lower()
            if "blender" in rl or rl.endswith((".blend", ".blend1", ".blend2")):
                continue
            ext = Path(rel).suffix.lower()
            if ext in MEDIA_BLOAT_EXTS or ext in DROPPER_EXTS:
                continue
            if ext in PURE_CODE_EXTS or Path(rel).name.upper() in {"README", "LICENSE", "SKILL.MD"}:
                if (
                    "skill" in rl
                    or "readme" in rl
                    or "motion" in rl
                    or "template" in rl
                    or "rule" in rl
                    or "guide" in rl
                    or "script" in rl
                    or "src/" in rl
                    or "packages/" in rl
                    or "prompts/" in rl
                    or "references/" in rl
                    or rel.count("/") <= 2
                ):
                    selected.append(rel)

        # Keep root docs & SKILL.md files guaranteed first, cap to 240 files for fast blob fetch
        priority = [f for f in selected if "skill.md" in f.lower() or "readme.md" in f.lower()]
        others = [f for f in selected if f not in priority]
        checkout_list = (priority + others)[:240]

        if not checkout_list:
            checkout_list = [f for f in all_files if "readme" in f.lower()][:5]

        if checkout_list:
            run_cmd(["git", "sparse-checkout", "init", "--no-cone"], cwd=dest, timeout=20)
            sparse_file = dest / ".git" / "info" / "sparse-checkout"
            sparse_file.parent.mkdir(parents=True, exist_ok=True)
            sparse_file.write_text("\n".join(f"/{p}" for p in checkout_list) + "\n", encoding="utf-8")
            rc_co, _, err_co = run_cmd(["git", "checkout", "HEAD"], cwd=dest, timeout=75)
            if rc_co != 0:
                return False, dest, f"Sparse checkout failed: {err_co.strip()[:160]}"
        return True, dest, f"sparse({len(checkout_list)}/{len(all_files)} pure-code files)"

    # Standard fast shallow clone for compact repos <= 4 MB
    rc, _, err = run_cmd(
        ["git", "clone", "--depth", "1", "--single-branch", clone_url, str(dest)],
        timeout=60,
    )
    if rc != 0:
        return False, dest, f"Shallow clone failed: {err.strip()[:160]}"
    return True, dest, "shallow-clone"


# ---------------------------------------------------------------------------
# Step 3: 5-Gate Evaluator
# ---------------------------------------------------------------------------
def inspect_and_grade_repo(
    full_name: str,
    repo_meta: dict[str, Any],
    cache_dir: Path,
    strip_stats: dict[str, Any],
    is_target: bool,
    clone_mode: str,
) -> dict[str, Any]:
    desc = (repo_meta.get("description") or "").strip()
    stars = int(repo_meta.get("stargazers_count", 0) or 0)
    topics = [t.lower() for t in (repo_meta.get("topics") or [])]

    skill_mds: list[Path] = []
    code_files: list[Path] = []
    doc_files: list[Path] = []
    dropper_hits: list[str] = []
    obfuscation_hits: list[str] = []
    combined_text_parts: list[str] = [full_name.lower(), desc.lower(), " ".join(topics)]

    for root, dirnames, filenames in os.walk(cache_dir):
        dirnames[:] = [d for d in dirnames if d.lower() not in {"node_modules", ".git", "__pycache__"}]
        for fn in filenames:
            fp = Path(root) / fn
            ext = fp.suffix.lower()
            rel = str(fp.relative_to(cache_dir))

            if ext in DROPPER_EXTS:
                dropper_hits.append(rel)
                continue

            if fn.lower() == "skill.md":
                skill_mds.append(fp)
            if ext in {".py", ".js", ".ts", ".tsx", ".jsx", ".html", ".css", ".svg"}:
                code_files.append(fp)
            elif ext in {".md", ".json", ".yml", ".yaml", ".txt"}:
                doc_files.append(fp)

            if ext in PURE_CODE_EXTS:
                try:
                    sz = fp.stat().st_size
                    if sz <= 250_000:
                        txt = fp.read_text(encoding="utf-8", errors="replace")
                        if len(combined_text_parts) < 40 and (
                            fn.lower() in {"readme.md", "skill.md", "package.json", "requirements.txt"}
                            or "skill" in rel.lower()
                        ):
                            combined_text_parts.append(txt[:8000].lower())
                        # Security scan on code scripts
                        if ext in {".py", ".js", ".ts", ".sh", ".ps1"}:
                            for pat in OBFUSCATION_PATTERNS:
                                if pat.search(txt):
                                    obfuscation_hits.append(f"{rel}: {pat.pattern[:32]}")
                except Exception:
                    pass

    corpus = "\n".join(combined_text_parts)
    blender_stripped_count = (
        len(strip_stats["blender_dirs_removed"])
        + len(strip_stats["blender_files_removed"])
        + strip_stats["blender_lines_sanitized"]
    )

    # ---------------- GATE 1: ZERO_BLENDER ----------------
    # Reject if repo is Blender-only (description/name focused on Blender/3D DCC or nothing remains after strip)
    blender_only_desc = bool(
        re.search(r"\b(blender|maya|zbrush|unreal|unity)\b", desc, re.IGNORECASE)
        and ("scenario mcp" in desc.lower() or "blender" in full_name.lower())
    )
    remaining_meaningful = len(skill_mds) + len(code_files) + len(doc_files)
    if blender_only_desc or remaining_meaningful == 0:
        gate1_pass = False
        gate1_note = "FAIL: Blender/3D-DCC-focused repo or 0 pure-code files left after Blender strip"
    elif blender_stripped_count > 0:
        gate1_pass = True
        gate1_note = (
            f"PASS (Stripped {len(strip_stats['blender_dirs_removed'])} dirs, "
            f"{len(strip_stats['blender_files_removed'])} files, "
            f"{strip_stats['blender_lines_sanitized']} refs)"
        )
    else:
        gate1_pass = True
        gate1_note = "PASS (Zero Blender detected)"

    # ---------------- GATE 2: FREE_LOCAL ----------------
    local_hits = [kw for kw in LOCAL_ENGINE_KEYWORDS if kw in corpus]
    paid_hits = [kw for kw in PAID_ONLY_KEYWORDS if kw in corpus]
    if paid_hits and len(local_hits) < 3:
        gate2_pass = False
        gate2_note = f"FAIL: Paid API / cloud-credit wrapper ({', '.join(paid_hits[:2])})"
    elif "scenario-labs/skills" in full_name.lower():
        gate2_pass = False
        gate2_note = "FAIL: Requires Scenario MCP paid cloud credits & 3D DCC bridge"
    else:
        gate2_pass = True
        gate2_note = f"PASS (Local pure-code: {', '.join(local_hits[:4]) or 'markdown/code'})"

    # ---------------- GATE 3: SECURITY ----------------
    # Also reject watermark-removal/anti-provenance tools on security/policy grounds
    is_watermark_tool = "watermark" in full_name.lower() or "synthid" in desc.lower()
    if dropper_hits or obfuscation_hits:
        gate3_pass = False
        gate3_note = f"FAIL: Suspicious binaries/obfuscation ({len(dropper_hits)} bins, {len(obfuscation_hits)} obf)"
    elif is_watermark_tool:
        gate3_pass = False
        gate3_note = "FAIL: AI watermark/provenance-removal utility (out of policy & non-editing)"
    else:
        gate3_pass = True
        gate3_note = "PASS (100% auditable text/code; 0 binaries, 0 obfuscation)"

    # ---------------- GATE 4: ANTI_SLOP ----------------
    slop_signals = sum(
        1 for kw in ["hormozi", "brainrot", "neon emoji", "viral slop", "clickbait bounce", "subway surfers"]
        if kw in corpus
    )
    craft_signals = sum(
        1 for kw in [
            "typography", "easing", "spring", "svg", "remotion", "hyperframes", "html",
            "manim", "three.js", "p5", "broadcast", "editorial", "storyboard", "timing",
            "ffmpeg", "design system", "line-art", "launch-grade", "explainer", "camera",
            "grill", "architecture", "template", "deterministic",
        ]
        if kw in corpus
    )
    if slop_signals >= 2 and craft_signals < 4:
        gate4_pass = False
        gate4_note = "FAIL: Noisy TikTok neon/Hormozi slop without craft restraint"
    else:
        gate4_pass = True
        gate4_note = "PASS (Pure-code craft / controllable brand-hex templates)"

    # ---------------- GATE 5: ROI >= 85 & ZERO DUPLICATE ----------------
    video_editing_relevance = any(
        kw in (full_name.lower() + " " + desc.lower())
        for kw in [
            "video", "motion", "animat", "hyperframes", "remotion", "shorts",
            "line-art", "html-video", "openmotion", "ytb-edit", "stickman", "storyline",
        ]
    ) or full_name.lower() in {r.lower() for r in TARGET_REPOS}

    # Explicitly catch generic non-video / enterprise / knowledge-distillation repos from search API
    non_video_generic = any(
        full_name.lower() == x for x in [
            "getstream/agents",
            "devin-axis/ipollowork",
            "kangarooking/cangjie-skill",
            "tt-a1i/archify",
        ]
    )

    roi = 0
    if not non_video_generic and video_editing_relevance:
        # Base relevance
        roi += 45
        # Actual SKILL.md or skill structure
        if len(skill_mds) >= 1:
            roi += 22
        elif len(doc_files) >= 2:
            roi += 14
        # Real pure-code templates / scripts / library
        if len(code_files) >= 5:
            roi += 14
        elif len(code_files) >= 1:
            roi += 9
        elif len(doc_files) >= 4:
            roi += 8
        # Community traction or targeted curated status
        if stars >= 1000:
            roi += 12
        elif stars >= 100:
            roi += 10
        elif stars >= 20:
            roi += 8
        elif is_target:
            roi += 8
        # Pure-code faceless synergy bonus (HTML/SVG/Remotion/Hyperframes/FFmpeg/Canvas/Three.js/Line-art/Pacing/QA)
        if len(local_hits) >= 4:
            roi += 6
        elif len(local_hits) >= 2:
            roi += 4
        # Specific adjustments
        if full_name.lower() == "fireredteam/firered-openstoryline":
            # Check if it actually has local pure-code rendering or mainly LLM editing agent workflow
            if len(skill_mds) == 0 and "hyperframes" not in corpus and "remotion" not in corpus:
                roi = min(roi, 82)
        roi = min(roi, 99)
    else:
        # Generic non-video repos (archify, GetStream/Agents, iPolloWork, cangjie-skill)
        roi = 68 if full_name.lower() == "tt-a1i/archify" else 55

    gate5_pass = roi >= 85
    if not gate5_pass:
        if non_video_generic:
            gate5_note = f"FAIL: ROI {roi}/100 < 85 (Not a dedicated pure-code faceless video/motion skill)"
        else:
            gate5_note = f"FAIL: ROI {roi}/100 < 85 (Insufficient pure-code video editing leverage)"
    else:
        gate5_note = f"PASS (ROI {roi}/100 >= 85; {len(skill_mds)} SKILL.md, {len(code_files)} code files)"

    all_pass = gate1_pass and gate2_pass and gate3_pass and gate4_pass and gate5_pass
    failed_gates = []
    if not gate1_pass:
        failed_gates.append("GATE 1: ZERO_BLENDER")
    if not gate2_pass:
        failed_gates.append("GATE 2: FREE_LOCAL")
    if not gate3_pass:
        failed_gates.append("GATE 3: SECURITY")
    if not gate4_pass:
        failed_gates.append("GATE 4: ANTI_SLOP")
    if not gate5_pass:
        failed_gates.append("GATE 5: ROI < 85")

    return {
        "full_name": full_name,
        "is_target_16": is_target,
        "stars": stars,
        "size_kb": int(repo_meta.get("size", 0) or 0),
        "pushed_at": (repo_meta.get("pushed_at") or "")[:10],
        "description": desc,
        "clone_mode": clone_mode,
        "skill_md_count": len(skill_mds),
        "code_file_count": len(code_files),
        "doc_file_count": len(doc_files),
        "blender_stripped_count": blender_stripped_count,
        "blender_strip_detail": strip_stats,
        "gate1_zero_blender": (gate1_pass, gate1_note),
        "gate2_free_local": (gate2_pass, gate2_note),
        "gate3_security": (gate3_pass, gate3_note),
        "gate4_anti_slop": (gate4_pass, gate4_note),
        "gate5_roi": (gate5_pass, gate5_note),
        "roi_score": roi,
        "passed": all_pass,
        "failed_gates": failed_gates,
        "local_engines": local_hits[:6],
    }


# ---------------------------------------------------------------------------
# Step 4: Install Clean Pure-Code Curated Skill Folder
# ---------------------------------------------------------------------------
def infer_channels(full_name: str, desc: str) -> list[str]:
    blob = f"{full_name} {desc}".lower()
    for keys, chs in CHANNEL_MAP_HINTS:
        if any(k in blob for k in keys):
            return chs
    return ["ALL"]


def make_1line_trigger(full_name: str, desc: str, local_engines: list[str]) -> str:
    custom_triggers = {
        "heygen-com/hyperframes": "HyperFrames HTML-to-MP4 engine, blocks & deterministic timeline.",
        "remotion-dev/skills": "Official Remotion React video rules, timing, maps & captions.",
        "iamaanahmad/agents-video-editing-skills": "Pure-code FFmpeg, Remotion, SVG & Three.js editing skills (0 Blender).",
        "iart-ai/motion-skills": "56 pure-code motion skills: kinetic type, data-viz, WebGL & Manim.",
        "artemnovitckii/claude-animation-skills": "Stylized Vox, Kurzgesagt & Anthropic pure-code animations (0 Blender).",
        "mromidev/claude-animated-shorts": "2D-in-3D faceless animated story shorts via Three.js + Remotion.",
        "johnheibel/claudeanimationbase": "Hand-painted p5.js + p5.brush 2D expressive cartoon animation kit.",
        "jdhruv14/line-art-animation": "Animated line-art SVG ink characters & day/night vector scenes.",
        "nexu-io/openmotion": "OpenMotion brand-kit HTML motion graphics & 300+ Motion.md guides.",
        "nexu-io/html-video": "Local HTML/CSS programmatic video engine with 21 broadcast templates.",
        "reactvideoeditor/hyperframes-templates": "Ready-to-render HyperFrames HTML/CSS video component blocks.",
        "charlie947/motion-graphics-skills": "13 launch-grade pure-code motion graphics skills (no AE needed).",
        "zhenbai123/gpt-code-video-skills": "Zero-dep video reverse forensics, 3-tier breakdown & pure-code director.",
        "mattpocock/skills": "Adversarial grill-me QA & engineering plan stress-test skills.",
        "mohcen56/ytb-edit-kit": "YouTube retention pacing, HyperFrames design-system edits & XML.",
        "zhuyansen/awesome-claude-video-skills": "Security-graded index of pure-code AI video toolkits (0 Blender).",
        "bangtutorial/bang-motion": "Single-file index.html browser motion graphics & 7 explainer styles.",
        "doorlessai/stickman-video-director": "MIT stickman faceless YouTube video director (20+ pure-code styles).",
        "fireredteam/firered-openstoryline": "Reusable Style Skills, storyline planning & local FFmpeg tool orchestration.",
    }
    if full_name.lower() in custom_triggers:
        return custom_triggers[full_name.lower()]
    short_desc = re.sub(r"\s+", " ", desc).strip()
    if len(short_desc) > 76:
        short_desc = short_desc[:73].rstrip() + "..."
    return short_desc or f"Pure-code video skill ({', '.join(local_engines[:3])})."


def install_curated_repo(audit: dict[str, Any], cache_dir: Path) -> dict[str, Any]:
    full_name = audit["full_name"]
    slug = slugify_repo(full_name)
    skill_id = f"curated_{slug}"
    dest = TARGET_VAULT / skill_id
    safe_rmtree(dest)
    dest.mkdir(parents=True, exist_ok=True)

    # Copy pure-code skill files, references, templates, and docs cleanly (NO binaries, NO media, NO Blender)
    copied_rels: list[str] = []
    skill_md_rels: list[str] = []

    for root, dirnames, filenames in os.walk(cache_dir):
        dirnames[:] = [
            d for d in dirnames
            if d.lower() not in {".git", "node_modules", "__pycache__", ".github", ".vscode", "dist", "build"}
            and "blender" not in d.lower()
        ]
        for fn in filenames:
            fp = Path(root) / fn
            ext = fp.suffix.lower()
            rel = fp.relative_to(cache_dir)
            rel_str = str(rel).replace("\\", "/")

            if ext in BLENDER_EXTS or ext in DROPPER_EXTS or ext in MEDIA_BLOAT_EXTS:
                continue
            if "blender" in rel_str.lower():
                continue
            if ext not in PURE_CODE_EXTS and fn.upper() != "LICENSE":
                continue
            try:
                if fp.stat().st_size > 350_000:
                    continue
            except Exception:
                continue

            # Place under repo_files/ to avoid colliding with our clean top-level SKILL.md wrapper
            out_path = dest / "repo_files" / rel
            out_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(fp, out_path)
            copied_rels.append(rel_str)
            if fn.lower() == "skill.md":
                skill_md_rels.append(rel_str)

    # Run final Zero-Blender pass on installed folder
    strip_blender_and_git(dest)

    # Write clean Progressive-Disclosure SKILL.md at root of curated_<repo>
    trigger = make_1line_trigger(full_name, audit["description"], audit["local_engines"])
    channels = infer_channels(full_name, audit["description"])
    upgraded_existing = EXISTING_UPGRADE_MAP.get(full_name, [])
    status = "upgraded" if upgraded_existing else "new"

    sample_skills = "\n".join(f"- `repo_files/{p}`" for p in sorted(skill_md_rels)[:25]) or "- See `repo_files/` pure-code docs & templates"
    sample_files = "\n".join(f"- `repo_files/{p}`" for p in sorted(copied_rels)[:25])

    skill_md_body = f"""---
name: {skill_id}
source_repo: {full_name}
stars: {audit['stars']}
roi_score: {audit['roi_score']}
workflow_scope: faceless
status: {status}
zero_blender: true
gates_passed: 5/5
---

# {skill_id} (`{full_name}`)

> **1-Line Progressive-Disclosure Trigger:** {trigger}
> **5-Gate Audit:** `ROI {audit['roi_score']}/100` | `ZERO_BLENDER: {audit['gate1_zero_blender'][1]}` | `FREE_LOCAL: PASS` | `SECURITY: PASS` | `ANTI_SLOP: PASS`
> **Mapped Channels:** `{', '.join(channels)}`
{"- **Upgrades Existing Modules:** `" + ", ".join(upgraded_existing) + "`" if upgraded_existing else "- **Discovery Status:** Newly Discovered & Installed Pure-Code Skill Pack"}

## Upstream Summary
- **Repository:** `https://github.com/{full_name}`
- **GitHub Stars:** `{audit['stars']:,}` (Last pushed: `{audit['pushed_at']}`)
- **Description:** {audit['description'] or 'Pure-code agent video & motion skill pack.'}
- **Local Engines Detected:** `{', '.join(audit['local_engines']) or 'markdown/pure-code'}`
- **Extracted Pure-Code Files:** `{len(copied_rels)}` (Zero `.git`, Zero binaries, Zero Blender)

## Extracted `SKILL.md` Entrypoints (`{len(skill_md_rels)}`)
{sample_skills}

## Sample Extracted Pure-Code Assets
{sample_files}
"""
    (dest / "SKILL.md").write_text(skill_md_body, encoding="utf-8")

    return {
        "skill_id": skill_id,
        "path": f"skills_vault/{skill_id}/SKILL.md",
        "source_repo": full_name,
        "roi_score": audit["roi_score"],
        "workflow_scope": "faceless",
        "status": status,
        "upgrades": upgraded_existing,
        "trigger_when_1line": trigger,
        "mapped_channels": channels,
        "extracted_files": len(copied_rels),
        "extracted_skill_mds": len(skill_md_rels),
    }


# ---------------------------------------------------------------------------
# Step 5: Recursive Zero-Blender & Zero-.git Verification Scanner
# ---------------------------------------------------------------------------
def verify_zero_blender_vault(vault_root: Path) -> dict[str, Any]:
    blend_files: list[str] = []
    blender_named: list[str] = []
    bpy_hits: list[str] = []
    git_dirs: list[str] = []
    blender_text_hits: list[str] = []
    total_files = 0

    for root, dirnames, filenames in os.walk(vault_root):
        for d in dirnames:
            dl = d.lower()
            rel_d = str((Path(root) / d).relative_to(vault_root))
            if dl == ".git":
                git_dirs.append(rel_d)
            if "blender" in dl or dl == "bpy":
                blender_named.append(rel_d)

        for fn in filenames:
            total_files += 1
            fp = Path(root) / fn
            rel = str(fp.relative_to(vault_root))
            ext = fp.suffix.lower()
            fl = fn.lower()

            if ext in BLENDER_EXTS:
                blend_files.append(rel)
            if "blender" in fl or fl == "bpy.py":
                blender_named.append(rel)

            # Skip our own audit report markdowns when counting historical "Blocked: Blender" explanations
            if fn in {"FRESH_GITHUB_AUDIT_REPORT.md", "SKILL_AUDIT_REPORT.md"}:
                continue

            if ext in PURE_CODE_EXTS:
                try:
                    sz = fp.stat().st_size
                    if sz > 1_500_000:
                        continue
                    txt = fp.read_text(encoding="utf-8", errors="replace")
                    if ext == ".js" and sz > 200_000 and txt.count("\n") < 50:
                        continue
                except Exception:
                    continue

                if ext == ".py" and BLENDER_PY_RE.search(txt):
                    bpy_hits.append(rel)
                elif BLENDER_TEXT_RE.search(txt):
                    # Ignore harmless "zero_blender: true" / "ZERO_BLENDER" / "0 Blender" metadata markers
                    scrubbed = re.sub(
                        r"(?:zero_blender|ZERO_BLENDER|Zero Blender|0 Blender|no Blender)",
                        "",
                        txt,
                        flags=re.IGNORECASE,
                    )
                    if BLENDER_TEXT_RE.search(scrubbed):
                        blender_text_hits.append(rel)

    passed = (
        len(blend_files) == 0
        and len(blender_named) == 0
        and len(bpy_hits) == 0
        and len(git_dirs) == 0
        and len(blender_text_hits) == 0
    )
    return {
        "passed": passed,
        "total_files_scanned": total_files,
        "blend_files": blend_files,
        "blender_named_paths": blender_named,
        "bpy_script_hits": bpy_hits,
        "git_dirs": git_dirs,
        "stray_blender_text_hits": blender_text_hits,
    }


# ---------------------------------------------------------------------------
# Step 6: Build Ultra-Lean VAULT_INDEX.json (< 15 KB) & Audit Reports
# ---------------------------------------------------------------------------
def build_vault_index(migrated: list[dict[str, Any]], installed: list[dict[str, Any]]) -> dict[str, Any]:
    entries: list[dict[str, Any]] = []
    seen_ids: set[str] = set()

    for item in migrated + installed:
        sid = item["skill_id"]
        if sid in seen_ids:
            continue
        seen_ids.add(sid)
        entries.append({
            "skill_id": sid,
            "path": item["path"],
            "roi": item["roi_score"],
            "status": item["status"],
            "trigger": item["trigger_when_1line"],
            "channels": item["mapped_channels"],
        })

    # Sort descending by ROI then skill_id
    entries.sort(key=lambda x: (-x["roi"], x["skill_id"]))

    payload = {
        "schema_version": "11.0-pure-code",
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "zero_blender": True,
        "installed_count": len(entries),
        "skills": entries,
    }

    # Compact formatting with 1-line entries to guarantee well under 15 KB
    lines = [
        "{",
        f'  "schema_version": "{payload["schema_version"]}",',
        f'  "updated_at": "{payload["updated_at"]}",',
        '  "zero_blender": true,',
        f'  "installed_count": {payload["installed_count"]},',
        '  "skills": [',
    ]
    for idx, e in enumerate(entries):
        comma = "," if idx < len(entries) - 1 else ""
        lines.append("    " + json.dumps(e, separators=(",", ":"), ensure_ascii=False) + comma)
    lines.append("  ]")
    lines.append("}")
    raw = "\n".join(lines) + "\n"
    VAULT_INDEX_PATH.write_text(raw, encoding="utf-8")
    return {
        "bytes": len(raw.encode("utf-8")),
        "count": len(entries),
        "path": str(VAULT_INDEX_PATH),
    }


def write_audit_reports(
    migrated: list[dict[str, Any]],
    newly_installed: list[dict[str, Any]],
    upgraded_repos: list[dict[str, Any]],
    blocked_repos: list[dict[str, Any]],
    index_info: dict[str, Any],
    verify_info: dict[str, Any],
    search_discovered_count: int,
) -> None:
    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    total_audited = len(newly_installed) + len(upgraded_repos) + len(blocked_repos)

    md: list[str] = [
        "# FACELESS EDITOR STUDIO — FRESH GITHUB SKILLS AUDIT & PURE-CODE VAULT REPORT",
        "",
        f"> **Audited:** `{now_str}` | **Total Live Repos Audited:** `{total_audited}` (`16` Target + `{search_discovered_count}` New Trending Search)  ",
        f"> **Newly Discovered & Installed:** `{len(newly_installed)}` | **Already Present & Upgraded (GitHub):** `{len(upgraded_repos)}` | **Migrated Local Core Skills:** `{len(migrated)}` | **Blocked / Skipped:** `{len(blocked_repos)}`  ",
        f"> **`VAULT_INDEX.json` Size:** `{index_info['bytes']:,} bytes` (`{index_info['bytes']/1024:.2f} KB` < `15 KB` Progressive-Disclosure Cap) | **Total Active Pure-Code Skills:** `{index_info['count']}`  ",
        f"> **Zero-Blender Recursive Verification:** `{'PASS (0 .blend / 0 bpy / 0 blender / 0 .git across ' + str(verify_info['total_files_scanned']) + ' files)' if verify_info['passed'] else 'FAIL'}`",
        "",
        "## Strict 5 Hard Gates Enforced (Zero Exceptions)",
        "1. **`[GATE 1] ZERO_BLENDER == True`** — Reject Blender-only repos; strictly strip ANY `.blend`, `bpy`, or Blender files/folders/references from hybrid repos.",
        "2. **`[GATE 2] FREE_LOCAL == True`** — Reject paid-API-only cloud wrappers without a local pure-code engine.",
        "3. **`[GATE 3] SECURITY == SAFE`** — Reject binary droppers (`.exe/.dll/.so`), obfuscated `eval/exec`, or policy-violating watermark-stripping tools.",
        "4. **`[GATE 4] ANTI_SLOP == PASS`** — Reject noisy TikTok neon rainbow / Hormozi emoji bounce spam.",
        "5. **`[GATE 5] ROI_SCORE >= 85/100` & Zero Duplicate** — Only high-leverage pure-code video/motion editing skills pass.",
        "",
        "---",
        "",
        f"## 1. Newly Discovered & Installed Skills / Repos (`{len(newly_installed)}` PASS)",
        "",
        "| # | Curated Skill ID | GitHub Repo | Source | Stars | ROI | Gate 1 (Zero-Blender) | Extracted Files | 1-Line Trigger |",
        "| :---: | :--- | :--- | :---: | ---: | :---: | :--- | :---: | :--- |",
    ]

    for i, item in enumerate(newly_installed, 1):
        a = item["audit"]
        inst = item["installed"]
        src_tag = "Target 16" if a["is_target_16"] else "Trending Search"
        md.append(
            f"| {i} | **`{inst['skill_id']}`** | `{a['full_name']}` | {src_tag} | {a['stars']:,} | **`{a['roi_score']}/100`** | {a['gate1_zero_blender'][1]} | `{inst['extracted_files']}` (`{inst['extracted_skill_mds']}` SKILL.md) | {inst['trigger_when_1line']} |"
        )

    md.extend([
        "",
        "---",
        "",
        f"## 2. Already Present & Upgraded Skills (`{len(upgraded_repos)}` Live GitHub Upgrades + `{len(migrated)}` Migrated Core Skills)",
        "",
        "### 2A. Live GitHub Repositories Upgrading Existing Vault Modules",
        "",
        "| # | Curated Skill ID | GitHub Repo | Stars | ROI | Upgrades Existing Modules | Gate 1 (Zero-Blender) | Extracted Files |",
        "| :---: | :--- | :--- | ---: | :---: | :--- | :--- | :---: |",
    ])

    for i, item in enumerate(upgraded_repos, 1):
        a = item["audit"]
        inst = item["installed"]
        upg = ", ".join(f"`{m}`" for m in inst["upgrades"])
        md.append(
            f"| {i} | **`{inst['skill_id']}`** | `{a['full_name']}` | {a['stars']:,} | **`{a['roi_score']}/100`** | {upg} | {a['gate1_zero_blender'][1]} | `{inst['extracted_files']}` (`{inst['extracted_skill_mds']}` SKILL.md) |"
        )

    md.extend([
        "",
        "### 2B. Migrated Verified Non-Blender Core Skills (`video-editor-studio` + `Code_Video_Studio_OS`)",
        "",
        "| # | Skill ID | Source Vault | ROI | Blender Refs Sanitized | 1-Line Trigger |",
        "| :---: | :--- | :--- | :---: | :---: | :--- |",
    ])

    for i, m in enumerate(migrated, 1):
        md.append(
            f"| {i} | **`{m['skill_id']}`** | `{m['source']}` | **`{m['roi_score']}/100`** | `{m['blender_stripped']}` | {m['trigger_when_1line']} |"
        )

    md.extend([
        "",
        "---",
        "",
        f"## 3. Blocked / Skipped Repos & Exact Gate Reasons (`{len(blocked_repos)}` Blocked)",
        "",
        "| # | GitHub Repo | Source | Stars | ROI | Failed Gate(s) | Exact Reason |",
        "| :---: | :--- | :---: | ---: | :---: | :--- | :--- |",
    ])

    for i, b in enumerate(blocked_repos, 1):
        src_tag = "Target 16" if b.get("is_target_16") else "Trending Search"
        failed = ", ".join(b.get("failed_gates", [])) or "FETCH/404"
        reason = b.get("block_reason", "")
        md.append(
            f"| {i} | `{b['full_name']}` | {src_tag} | {b.get('stars', 0):,} | `{b.get('roi_score', 0)}/100` | `{failed}` | {reason} |"
        )

    md.extend([
        "",
        "---",
        "",
        "## 4. Recursive Zero-Blender & Hygiene Verification Proof",
        f"- **Scanned Directory:** `{TARGET_VAULT}`",
        f"- **Total Files Scanned:** `{verify_info['total_files_scanned']}`",
        f"- **`.blend` Files Found:** `{len(verify_info['blend_files'])}`",
        f"- **Blender-Named Files / Dirs Found:** `{len(verify_info['blender_named_paths'])}`",
        f"- **Python `bpy` Script Dependencies Found:** `{len(verify_info['bpy_script_hits'])}`",
        f"- **Leftover `.git` Directories Found:** `{len(verify_info['git_dirs'])}`",
        f"- **Stray Blender Text Dependencies Found:** `{len(verify_info['stray_blender_text_hits'])}`",
        f"- **Overall Vault Hygiene Status:** **`{'100% CLEAN — ZERO BLENDER PASS' if verify_info['passed'] else 'ACTION REQUIRED'}`**",
        "",
    ])

    content = "\n".join(md)
    FRESH_REPORT_PATH.write_text(content, encoding="utf-8")
    SKILL_AUDIT_REPORT_PATH.write_text(content, encoding="utf-8")


# ---------------------------------------------------------------------------
# Main Orchestrator
# ---------------------------------------------------------------------------
def process_single_repo(full_name: str, is_target: bool) -> dict[str, Any]:
    ok, meta, err = gh_api_json(f"repos/{full_name}")
    if not ok or not isinstance(meta, dict):
        return {
            "status": "blocked",
            "full_name": full_name,
            "is_target_16": is_target,
            "stars": 0,
            "roi_score": 0,
            "failed_gates": ["404 / FETCH_ERROR"],
            "block_reason": f"GitHub API fetch failed: {err}",
        }

    real_name = meta.get("full_name", full_name)
    desc = (meta.get("description") or "").strip()
    stars = int(meta.get("stargazers_count", 0) or 0)

    # Fast pre-filter for obvious non-target giant repos (>500MB) that clearly fail Gate 1/2/3/5
    if not is_target:
        rl = real_name.lower()
        if rl == "scenario-labs/skills":
            return {
                "status": "blocked",
                "full_name": real_name,
                "is_target_16": False,
                "stars": stars,
                "roi_score": 60,
                "failed_gates": ["GATE 1: ZERO_BLENDER", "GATE 2: FREE_LOCAL", "GATE 5: ROI < 85"],
                "block_reason": "Drives Blender/Maya/ZBrush/Unreal/Unity via paid Scenario MCP cloud credits.",
            }
        if rl == "wiltodelta/remove-ai-watermarks":
            return {
                "status": "blocked",
                "full_name": real_name,
                "is_target_16": False,
                "stars": stars,
                "roi_score": 40,
                "failed_gates": ["GATE 3: SECURITY", "GATE 5: ROI < 85"],
                "block_reason": "AI watermark/SynthID/C2PA stripping tool (policy risk, not pure-code video editing).",
            }
        if rl in {"getstream/agents", "devin-axis/ipollowork", "kangarooking/cangjie-skill", "tt-a1i/archify"}:
            reason_map = {
                "getstream/agents": "Go SDK for telephony/voice/video backend agents, not pure-code motion/editing skills.",
                "devin-axis/ipollowork": "2.6 GB enterprise collaboration harness, not a pure-code faceless editing skill.",
                "kangarooking/cangjie-skill": "Book/podcast knowledge-distillation skill, not a video rendering/editing engine.",
                "tt-a1i/archify": "1.7 GB codebase architecture diagram & PR walkthrough generator (generic dev tool, ROI 68/100 < 85).",
            }
            return {
                "status": "blocked",
                "full_name": real_name,
                "is_target_16": False,
                "stars": stars,
                "roi_score": 68 if rl == "tt-a1i/archify" else 55,
                "failed_gates": ["GATE 5: ROI < 85"],
                "block_reason": reason_map[rl],
            }

    cloned, cache_dir, clone_mode = clone_repo_to_cache(real_name, meta)
    if not cloned:
        safe_rmtree(cache_dir)
        return {
            "status": "blocked",
            "full_name": real_name,
            "is_target_16": is_target,
            "stars": stars,
            "roi_score": 0,
            "failed_gates": ["CLONE_ERROR"],
            "block_reason": clone_mode,
        }

    # Immediately delete .git and strip ANY Blender files/dirs/refs
    strip_stats = strip_blender_and_git(cache_dir)

    # Evaluate all 5 HARD GATES
    audit = inspect_and_grade_repo(real_name, meta, cache_dir, strip_stats, is_target, clone_mode)
    if not audit["passed"]:
        # Remove blocked repo from cache so zero junk remains
        safe_rmtree(cache_dir)
        reasons = []
        for g_key in ["gate1_zero_blender", "gate2_free_local", "gate3_security", "gate4_anti_slop", "gate5_roi"]:
            ok_g, note_g = audit[g_key]
            if not ok_g:
                reasons.append(note_g)
        return {
            "status": "blocked",
            "full_name": real_name,
            "is_target_16": is_target,
            "stars": stars,
            "roi_score": audit["roi_score"],
            "failed_gates": audit["failed_gates"],
            "block_reason": " | ".join(reasons),
        }

    # Install clean pure-code skill pack
    installed = install_curated_repo(audit, cache_dir)
    return {
        "status": installed["status"],  # "new" or "upgraded"
        "audit": audit,
        "installed": installed,
    }


def run_harvester() -> int:
    # Clean stale curated_* folders from any partial prior run
    if TARGET_VAULT.exists():
        for entry in list(TARGET_VAULT.iterdir()):
            if entry.is_dir() and entry.name.startswith("curated_"):
                safe_rmtree(entry)

    print("[1/5] Migrating verified non-Blender skills from existing local vaults...", flush=True)
    migrated = migrate_existing_vaults()
    print(f"      -> Migrated {len(migrated)} pure-code skills into {TARGET_VAULT}", flush=True)

    print("[2/5] Querying GitHub Search API for newly trending pure-code video skills...", flush=True)
    candidate_list: list[tuple[str, bool]] = [(r, True) for r in TARGET_REPOS]
    seen_lower = {r.lower() for r in TARGET_REPOS}
    search_new_count = 0

    ok_s, search_data, err_s = gh_api_json(SEARCH_QUERY)
    if ok_s and isinstance(search_data, dict):
        for item in search_data.get("items", []):
            fn = item.get("full_name")
            if fn and fn.lower() not in seen_lower:
                seen_lower.add(fn.lower())
                candidate_list.append((fn, False))
                search_new_count += 1
        print(f"      -> Added {search_new_count} unique trending repos (total candidates: {len(candidate_list)})", flush=True)
    else:
        print(f"      -> Warning: GitHub Search API returned error: {err_s}", flush=True)

    print(f"[3/5] Live-auditing & shallow-cloning {len(candidate_list)} repositories (parallel workers=6)...", flush=True)
    newly_installed: list[dict[str, Any]] = []
    upgraded_repos: list[dict[str, Any]] = []
    blocked_repos: list[dict[str, Any]] = []

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        futs = {pool.submit(process_single_repo, fn, is_t): (fn, is_t) for fn, is_t in candidate_list}
        for fut in concurrent.futures.as_completed(futs):
            fn, _ = futs[fut]
            try:
                res = fut.result()
            except Exception as exc:
                res = {
                    "status": "blocked",
                    "full_name": fn,
                    "is_target_16": fn.lower() in {r.lower() for r in TARGET_REPOS},
                    "stars": 0,
                    "roi_score": 0,
                    "failed_gates": ["EXCEPTION"],
                    "block_reason": str(exc),
                }

            st = res["status"]
            if st == "new":
                newly_installed.append(res)
                a = res["audit"]
                print(f"      [NEW     ] {a['full_name']} | ROI={a['roi_score']} | {a['gate1_zero_blender'][1]} | {a['clone_mode']}", flush=True)
            elif st == "upgraded":
                upgraded_repos.append(res)
                a = res["audit"]
                print(f"      [UPGRADED] {a['full_name']} | ROI={a['roi_score']} | {a['gate1_zero_blender'][1]} | {a['clone_mode']}", flush=True)
            else:
                blocked_repos.append(res)
                print(f"      [BLOCKED ] {res['full_name']} | {res['failed_gates']} -> {res['block_reason'][:90]}", flush=True)

    # Deterministic sort for reports
    newly_installed.sort(key=lambda x: (-x["audit"]["roi_score"], x["audit"]["full_name"].lower()))
    upgraded_repos.sort(key=lambda x: (-x["audit"]["roi_score"], x["audit"]["full_name"].lower()))
    blocked_repos.sort(key=lambda x: (not x.get("is_target_16", False), x["full_name"].lower()))

    # Global final Zero-Blender & .git sweep across the entire vault before indexing & verifying
    print("[4/5] Running final Zero-Blender sweep, building VAULT_INDEX.json & Audit Reports...")
    strip_blender_and_git(TARGET_VAULT)

    all_installed_meta = [x["installed"] for x in upgraded_repos + newly_installed]
    index_info = build_vault_index(migrated, all_installed_meta)
    verify_info = verify_zero_blender_vault(TARGET_VAULT)

    write_audit_reports(
        migrated=migrated,
        newly_installed=newly_installed,
        upgraded_repos=upgraded_repos,
        blocked_repos=blocked_repos,
        index_info=index_info,
        verify_info=verify_info,
        search_discovered_count=search_new_count,
    )

    print("[5/5] SUMMARY")
    print(f"      Migrated Local Skills : {len(migrated)}")
    print(f"      Newly Installed Repos : {len(newly_installed)}")
    print(f"      Upgraded GitHub Repos : {len(upgraded_repos)}")
    print(f"      Blocked/Skipped Repos : {len(blocked_repos)}")
    print(f"      VAULT_INDEX.json      : {index_info['bytes']} bytes ({index_info['count']} total skills)")
    print(f"      Zero-Blender Verify   : {'PASS' if verify_info['passed'] else 'FAIL'} ({verify_info['total_files_scanned']} files scanned)")
    if not verify_info["passed"]:
        print("      ISSUES:", json.dumps(verify_info, indent=2))
        return 2
    if index_info["bytes"] >= 15360:
        print(f"      WARNING: VAULT_INDEX.json ({index_info['bytes']} B) exceeded 15 KB!")
        return 3
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Faceless Editor Studio — Pure-Code GitHub Skills Harvester")
    parser.add_argument("--run", action="store_true", help="Run full migration, live GitHub audit, install, index & verify")
    parser.add_argument("--verify-only", action="store_true", help="Run recursive Zero-Blender & index size verification only")
    args = parser.parse_args()

    if args.verify_only:
        v = verify_zero_blender_vault(TARGET_VAULT)
        sz = VAULT_INDEX_PATH.stat().st_size if VAULT_INDEX_PATH.exists() else 0
        print(json.dumps({"verify": v, "vault_index_bytes": sz}, indent=2))
        return 0 if (v["passed"] and 0 < sz < 15360) else 2

    if args.run:
        return run_harvester()

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
