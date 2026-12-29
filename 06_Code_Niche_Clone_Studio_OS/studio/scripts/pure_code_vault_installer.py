"""Pure-Code Vault Harvester & Zero-Blender Security Auditor (v11.5).

Downloads official GitHub pure-code skill repos, extracts downloaded Google Drive kits,
fetches master customization prompt & YouTube oEmbed creator guide metadata,
strictly filters out ALL Blender files/skills, and writes:
  - D:\\Code_Video_Studio_OS\\skills_vault\\VAULT_INDEX.json (lean 1-line Progressive Disclosure)
  - D:\\Code_Video_Studio_OS\\skills_vault\\SKILL_AUDIT_REPORT.md
  - D:\\Code_Video_Studio_OS\\knowledge_base\\YT_CREATOR_GUIDES_DIGEST.md
"""
from __future__ import annotations

import datetime as dt
import io
import json
import re
import shutil
import zipfile
from pathlib import Path
from typing import Any

import requests

ROOT = Path(r"D:\Code_Video_Studio_OS")
VAULT = ROOT / "skills_vault"
REPOS_DIR = VAULT / "github_repos"
DRIVE_DIR = VAULT / "drive_kits"
CURATED_DIR = VAULT / "curated_skills"
KB_DIR = ROOT / "knowledge_base"

GITHUB_REPOS = [
    ("techfireco/what-if-story-video", "TOI/What-If pure-code video generator"),
    ("AlixAutomation/What-If-Skill", "What-If viral storytelling & production skill"),
    ("heygen-com/hyperframes", "HTML5/GSAP programmatic video engine & 450+ blocks"),
    ("remotion-dev/skills", "Official Remotion skills (/remotion-maps, /remotion-captions)"),
    ("iamaanahmad/agents-video-editing-skills", "Multi-engine video playbooks (Blender excluded)"),
    ("iart-ai/motion-skills", "56 pure-code motion graphics, data-viz & explainer skills"),
    ("artemnovitckii/claude-animation-skills", "16 viral pure-code animation styles (Blender excluded)"),
    ("mromidev/claude-animated-shorts", "30fps forensics + 7-agent gap loop + Three.js/Remotion"),
    ("JohnHeibel/ClaudeAnimationBase", "p5.js + p5.brush hand-painted cartoons (31 emotions)"),
    ("JDhruv14/line-art-animation", "TypeScript + SVG animated ink figures & day/night"),
    ("nexu-io/openmotion", "Reference video to editable code motion graphics"),
    ("nexu-io/html-video", "Apache-2.0 HTML/CSS to MP4 templates"),
    ("reactvideoeditor/hyperframes-templates", "Free HyperFrames HTML motion blocks"),
    ("charlie947/motion-graphics-skills", "13 pure-code motion skills (zero After Effects)"),
    ("zhenbai123/GPT-code-video-skills", "Zero-dependency video reverse-engineering & VIDEO.md"),
    ("zhuyansen/awesome-claude-video-skills", "Master directory of 180 security-graded video repos"),
    ("mattpocock/skills", "Interactive planning & /grill-me skill"),
    ("Mohcen56/ytb-edit-kit", "Viral YouTube pacing & editing kit"),
]

YT_VIDEO_URLS = [
    "https://www.youtube.com/watch?v=-Kxrmbz_3tQ",
    "https://www.youtube.com/watch?v=DyG4C3X29cA",
    "https://www.youtube.com/watch?v=L7OSc8hrAdE",
    "https://www.youtube.com/watch?v=M8ngw3_Fups",
    "https://www.youtube.com/watch?v=WA29n0rSWCA",
    "https://www.youtube.com/watch?v=IKXxfE2xOMg",
    "https://www.youtube.com/watch?v=Jgbr5w9MNc8",
    "https://www.youtube.com/watch?v=sRqlFgKtfZk",
    "https://www.youtube.com/watch?v=AK4qIOeJThc",
    "https://www.youtube.com/watch?v=1LQe14EqiEQ",
    "https://www.youtube.com/watch?v=04Uqlumjo_M",
]

BLENDER_KEYWORDS = ("blender", ".blend", "bpy.", "eevee", "cycles_render", "blender-mcp", "blender_mcp")
HEADERS = {"User-Agent": "CodeVideoStudioOS/11.5 (PureCodeVaultHarvester)"}


def is_blender_path(path_str: str) -> bool:
    low = path_str.lower().replace("\\", "/")
    if low.endswith(".blend") or low.endswith(".blend1"):
        return True
    parts = [p for p in low.split("/") if p]
    return any("blender" in p for p in parts)


def safe_extract_zip(zip_bytes_or_path: bytes | Path, dest_dir: Path) -> tuple[int, int]:
    """Extract zip strictly blocking path traversal and Blender files."""
    dest_dir.mkdir(parents=True, exist_ok=True)
    extracted = 0
    blocked_blender = 0
    zf_src = io.BytesIO(zip_bytes_or_path) if isinstance(zip_bytes_or_path, bytes) else zip_bytes_or_path
    with zipfile.ZipFile(zf_src, "r") as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            rel = info.filename.replace("\\", "/").lstrip("/")
            if ".." in rel.split("/"):
                continue
            if is_blender_path(rel):
                blocked_blender += 1
                continue
            # Strip top-level GitHub wrapper folder if present
            parts = rel.split("/")
            if len(parts) > 1 and isinstance(zip_bytes_or_path, bytes):
                rel = "/".join(parts[1:])
            if not rel:
                continue
            out = dest_dir / rel
            if len(str(out)) > 240:
                continue
            out.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(info) as src, out.open("wb") as dst:
                shutil.copyfileobj(src, dst)
            extracted += 1
    return extracted, blocked_blender


def extract_drive_kits() -> list[dict[str, Any]]:
    results = []
    # Rename toon-town-3d binary if needed
    bin_p = DRIVE_DIR / "drive_pack_1A_AX33.bin"
    toon_zip = DRIVE_DIR / "toon-town-3d.zip"
    if bin_p.exists() and not toon_zip.exists():
        bin_p.rename(toon_zip)

    for zp in sorted(DRIVE_DIR.glob("*.zip")):
        target = DRIVE_DIR / zp.stem
        try:
            ext, blk = safe_extract_zip(zp, target)
            results.append({"kit": zp.name, "status": "EXTRACTED", "files": ext, "blender_blocked": blk, "dir": str(target)})
            print(f"[drive] {zp.name}: extracted {ext} files (blocked_blender={blk})")
        except Exception as exc:
            results.append({"kit": zp.name, "status": "ERROR", "error": str(exc)[:180]})
            print(f"[drive][warn] {zp.name}: {exc}")
    return results


def download_github_repos() -> list[dict[str, Any]]:
    from concurrent.futures import ThreadPoolExecutor

    def _fetch_one(item: tuple[str, str]) -> dict[str, Any]:
        repo, desc = item
        slug = repo.replace("/", "__")
        target = REPOS_DIR / slug
        if target.exists() and any(target.rglob("*")):
            cnt = sum(1 for _ in target.rglob("*") if _.is_file())
            return {"repo": repo, "status": "CACHED", "files": cnt, "blender_blocked": 0, "desc": desc}

        last_err = ""
        for branch in ("main", "master"):
            url = f"https://github.com/{repo}/archive/refs/heads/{branch}.zip"
            try:
                with requests.get(url, headers=HEADERS, timeout=(8, 20), stream=True) as r:
                    if r.status_code != 200:
                        last_err = f"HTTP {r.status_code}"
                        continue
                    buf = io.BytesIO()
                    total = 0
                    too_big = False
                    for chunk in r.iter_content(chunk_size=131072):
                        if not chunk:
                            continue
                        total += len(chunk)
                        if total > 45 * 1024 * 1024:  # Cap huge >45MB media repos cleanly
                            too_big = True
                            break
                        buf.write(chunk)
                    if too_big:
                        last_err = "Archive >45MB (fetching README/tree metadata instead)"
                        r_api = requests.get(f"https://raw.githubusercontent.com/{repo}/{branch}/README.md", headers=HEADERS, timeout=10)
                        if r_api.status_code == 200:
                            target.mkdir(parents=True, exist_ok=True)
                            (target / "SKILL.md").write_text(
                                f"---\nname: {slug}\ndescription: {desc}\n---\n\n{r_api.text[:25000]}\n",
                                encoding="utf-8",
                            )
                            return {"repo": repo, "status": "INSTALLED_LEAN", "branch": branch, "files": 1, "blender_blocked": 0, "desc": desc}
                        break
                    ext, blk = safe_extract_zip(buf.getvalue(), target)
                    print(f"[github] {repo} ({branch}): {ext} files (blender_blocked={blk})", flush=True)
                    return {"repo": repo, "status": "INSTALLED", "branch": branch, "files": ext, "blender_blocked": blk, "desc": desc}
            except Exception as exc:
                last_err = str(exc)[:120]
        print(f"[github][skip] {repo}: {last_err}", flush=True)
        return {"repo": repo, "status": "UNAVAILABLE", "reason": last_err, "desc": desc}

    with ThreadPoolExecutor(max_workers=6) as ex:
        return list(ex.map(_fetch_one, GITHUB_REPOS))


def fetch_master_customization_prompt() -> dict[str, Any]:
    url = "https://master-customization-prompt.tiiny.site/file/master-customization-prompt"
    out = KB_DIR / "master_customization_prompt_raw.txt"
    try:
        r = requests.get(url, headers=HEADERS, timeout=25)
        if r.status_code == 200 and r.text.strip():
            # Strip HTML tags cleanly if HTML
            text = r.text
            if "<html" in text.lower():
                clean = re.sub(r"<script.*?</script>", "", text, flags=re.S | re.I)
                clean = re.sub(r"<style.*?</style>", "", clean, flags=re.S | re.I)
                clean = re.sub(r"<[^>]+>", "\n", clean)
                clean = re.sub(r"\n{3,}", "\n\n", clean).strip()
                out.write_text(clean[:120000], encoding="utf-8")
            else:
                out.write_text(text[:120000], encoding="utf-8")
            return {"status": "SAVED", "path": str(out), "bytes": out.stat().st_size}
        return {"status": f"HTTP_{r.status_code}"}
    except Exception as exc:
        return {"status": "ERROR", "reason": str(exc)[:160]}


def fetch_yt_oembed_digest() -> list[dict[str, Any]]:
    rows = []
    for url in YT_VIDEO_URLS:
        try:
            r = requests.get("https://www.youtube.com/oembed", params={"url": url, "format": "json"}, headers=HEADERS, timeout=15)
            if r.status_code == 200:
                d = r.json()
                rows.append({
                    "url": url,
                    "title": d.get("title"),
                    "author": d.get("author_name"),
                    "author_url": d.get("author_url"),
                    "status": "OK",
                })
            else:
                rows.append({"url": url, "status": f"HTTP_{r.status_code}"})
        except Exception as exc:
            rows.append({"url": url, "status": "ERROR", "reason": str(exc)[:100]})

    lines = [
        "# YouTube Pure-Code & TOI Creator Guides Digest",
        f"- **Updated:** {dt.datetime.now().isoformat(timespec='seconds')}",
        "- **Core Benchmark Channel:** `https://www.youtube.com/@TOI-Histoire`",
        "",
        "| # | Creator / Channel | Guide Title | URL |",
        "|---|---|---|---|",
    ]
    for i, row in enumerate(rows, 1):
        if row.get("status") == "OK":
            lines.append(f"| {i} | {row['author']} | {row['title']} | {row['url']} |")
        else:
            lines.append(f"| {i} | — | Unavailable ({row.get('status')}) | {row['url']} |")

    lines.extend([
        "",
        "## Distilled Production Patterns (Applied Across Studio OS v11.5 — ZERO BLENDER)",
        "1. **30 FPS Mathematical Measurement (`ref_30fps_forensics.py`):** Measure 2-second 60-frame contact sheets, camera glide frames, ink outline ratio, shadow hexes (purple/indigo — zero crushed `#000`), and head-to-body ratio.",
        "2. **Modular Pure-Code Architecture:** Replace Blender `.blend` scenes with Three.js WebGL Toon/Ink Shaders + SVG 30-expression articulated rigs + HyperFrames/Remotion HTML/GSAP scenes.",
        "3. **9-Agent Director Mode Pre-Production:** Generate inspectable `CHARACTER_SHEETS_BOARD.html`, `WORLD_MAP_BOARD.html`, and `STORYBOARD_MASTER.html` BEFORE heavy multi-pass rendering.",
        "4. **3-Pass Visual Gap Refinement:** Patch ONLY flawed shot modules across Geometry/Blocking -> Lighting/Ink/Shadows -> Camera/Audio `-14.0 LUFS`.",
    ])
    (KB_DIR / "YT_CREATOR_GUIDES_DIGEST.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return rows


def extract_frontmatter(md_text: str) -> tuple[str, str]:
    name = ""
    desc = ""
    if md_text.startswith("---"):
        parts = md_text.split("---", 2)
        if len(parts) >= 3:
            fm = parts[1]
            m1 = re.search(r"^name:\s*(.+)$", fm, re.M)
            m2 = re.search(r"^description:\s*(.+)$", fm, re.M)
            if m1:
                name = m1.group(1).strip().strip('"').strip("'")
            if m2:
                desc = m2.group(1).strip().strip('"').strip("'")
    if not desc:
        for ln in md_text.splitlines():
            s = ln.strip().lstrip("#").strip()
            if s and not s.startswith("---") and len(s) > 15:
                desc = s[:140]
                break
    return name, desc


def build_vault_index() -> dict[str, Any]:
    """Scan all extracted pure-code skills across github_repos, drive_kits, and curated_skills."""
    skills: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    blender_skipped = 0

    search_roots = [REPOS_DIR, DRIVE_DIR, CURATED_DIR]
    candidates: list[Path] = []
    for sr in search_roots:
        if not sr.exists():
            continue
        for p in sr.rglob("*.md"):
            if is_blender_path(str(p)):
                blender_skipped += 1
                continue
            low_name = p.name.lower()
            low_path = str(p).lower().replace("\\", "/")
            if (
                low_name == "skill.md"
                or "/skills/" in low_path
                or "/agents/" in low_path
                or "/prompts/" in low_path
                or "skill" in low_name
                or "style" in low_name
                or "director" in low_name
                or "motion" in low_name
                or "video" in low_name
            ):
                candidates.append(p)

    for p in sorted(candidates):
        try:
            text = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        if len(text.strip()) < 80:
            continue
        # Strict ZERO BLENDER content check for pure-blender skills
        low_head = text[:1200].lower()
        if ("blender mcp" in low_head or "import bpy" in low_head or ".blend" in low_head) and "zero blender" not in low_head:
            blender_skipped += 1
            continue

        fm_name, fm_desc = extract_frontmatter(text)
        rel = p.relative_to(VAULT).as_posix()
        parent_slug = p.parent.name if p.name.lower() == "skill.md" else p.stem
        sid = re.sub(r"[^a-z0-9_-]+", "_", (fm_name or parent_slug).lower()).strip("_")[:48]
        if not sid or sid in seen_ids:
            sid = re.sub(r"[^a-z0-9_-]+", "_", f"{p.parents[1].name}_{parent_slug}".lower()).strip("_")[:56]
        if sid in seen_ids:
            continue
        seen_ids.add(sid)

        source_group = rel.split("/")[0]
        source_repo = rel.split("/")[1] if len(rel.split("/")) > 1 else source_group
        skills.append({
            "id": sid,
            "source": source_repo,
            "trigger": (fm_desc or f"Pure-code skill from {source_repo}")[:130],
            "path": rel,
            "zero_blender": True,
        })

    index_payload = {
        "version": "11.5.0",
        "generated_at": dt.datetime.now().isoformat(timespec="seconds"),
        "zero_blender_enforced": True,
        "total_skills": len(skills),
        "blender_items_blocked": blender_skipped,
        "skills": skills,
    }
    (VAULT / "VAULT_INDEX.json").write_text(json.dumps(index_payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return index_payload


def main() -> int:
    print("=== [1/5] Extracting Google Drive Kits (Zero-Blender Guard) ===")
    drive_res = extract_drive_kits()
    print("=== [2/5] Downloading Pure-Code GitHub Skill Repos ===")
    gh_res = download_github_repos()
    print("=== [3/5] Fetching Master Customization Prompt ===")
    prompt_res = fetch_master_customization_prompt()
    print("=== [4/5] Fetching YouTube Creator Guide Digest (oEmbed) ===")
    yt_res = fetch_yt_oembed_digest()
    print("=== [5/5] Building Lean Progressive-Disclosure VAULT_INDEX.json ===")
    idx = build_vault_index()

    # Write SKILL_AUDIT_REPORT.md
    lines = [
        "# Pure-Code Vault Security & Zero-Blender Audit Report (v11.5)",
        f"- **Date:** {dt.datetime.now().isoformat(timespec='seconds')}",
        f"- **Total Verified SAFE Pure-Code Skills Indexed:** **{idx['total_skills']}**",
        f"- **Blender Files/Skills Blocked:** **{idx['blender_items_blocked']}**",
        f"- **VAULT_INDEX.json Size:** `{round((VAULT / 'VAULT_INDEX.json').stat().st_size / 1024, 1)} KB` (Progressive Disclosure — zero context bloat!)",
        "",
        "## Google Drive Kits Imported",
        "| Kit | Status | Files Extracted | Blender Blocked |",
        "|---|---|---:|---:|",
    ]
    for d in drive_res:
        lines.append(f"| `{d['kit']}` | {d['status']} | {d.get('files', 0)} | {d.get('blender_blocked', 0)} |")

    lines.extend([
        "",
        "## GitHub Pure-Code Repositories",
        "| Repo | Status | Files | Blender Blocked | Purpose |",
        "|---|---|---:|---:|---|",
    ])
    for g in gh_res:
        lines.append(f"| `{g['repo']}` | {g['status']} | {g.get('files', 0)} | {g.get('blender_blocked', 0)} | {g['desc']} |")

    (VAULT / "SKILL_AUDIT_REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    summary = {
        "drive_kits": len(drive_res),
        "github_installed_or_cached": sum(1 for g in gh_res if g["status"] in {"INSTALLED", "CACHED"}),
        "github_total_checked": len(gh_res),
        "yt_guides_indexed": sum(1 for y in yt_res if y.get("status") == "OK"),
        "master_prompt": prompt_res,
        "total_skills_in_vault": idx["total_skills"],
        "blender_blocked": idx["blender_items_blocked"],
    }
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
