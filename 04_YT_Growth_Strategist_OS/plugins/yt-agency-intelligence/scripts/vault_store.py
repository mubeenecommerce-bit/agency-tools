"""Persistent Group-Aware Channel & Competitor Vault (Bulk Multi-Link Support)."""

from __future__ import annotations

import importlib.util
import json
import os
import re
import threading
from datetime import datetime
from typing import Any

from env_loader import EXISTING_PLUGINS, SNAPSHOTS_DIR, VAULT_DIR, ensure_dirs

VAULT_FILE = VAULT_DIR / "channels.json"
_VAULT_LOCK = threading.Lock()

DEFAULT_GROUPS: dict[str, dict[str, Any]] = {
    "baby_slow_english": {
        "key": "baby_slow_english",
        "name": "Baby Slow English Channels",
        "niche": "slow_english",
        "sub_niche": "baby",
        "description": "2–4 Baby / Toddler 3D Slow English channels (Miller Baby, Tony Baby, Miller GvB, Passion, Anna, Husky).",
        "discovery_queries": [
            "baby slow english story A2",
            "easy english listening toddler story A2",
            "learn english through story leo baby A2",
        ],
    },
    "family_slow_english": {
        "key": "family_slow_english",
        "name": "Simple Family Slow English Channels",
        "niche": "slow_english",
        "sub_niche": "fam",
        "description": "2–3 Simple Family 3D Slow English channels (Robert, Jack, Carter, Andrew).",
        "discovery_queries": [
            "slow english family story A2 B1",
            "learn english through family story listening practice",
            "daily english conversation family story A2",
        ],
    },
    "faceless_documentary": {
        "key": "faceless_documentary",
        "name": "Faceless Documentary & Lore Channels",
        "niche": "faceless",
        "sub_niche": "faceless",
        "description": "7 Faceless channels (Born in Lore, The Opening, Beyond the Blue, Forgotten Fleet, Fatally Curious, Depth Theory, Deep Dive 2D).",
        "discovery_queries": [
            "weird history 2d animation documentary lore",
            "deep sea ocean mystery documentary faceless",
            "survival disaster documentary storytelling",
        ],
    },
}


def _slug(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "_", (text or "").lower()).strip("_")
    return s[:48] or f"ch_{int(datetime.now().timestamp())}"


def normalize_yt_url(url: str) -> str:
    u = (url or "").strip()
    if not u:
        return ""
    if u.startswith("@"):
        u = f"https://www.youtube.com/{u}"
    elif u.startswith("UC") and len(u) >= 20 and "/" not in u:
        u = f"https://www.youtube.com/channel/{u}"
    elif not u.startswith(("http://", "https://")):
        u = f"https://www.youtube.com/{u.lstrip('/')}"
    u = u.split("?")[0].split("#")[0].rstrip("/")
    for suffix in ("/videos", "/shorts", "/streams", "/playlists", "/featured", "/about"):
        if u.lower().endswith(suffix):
            u = u[: -len(suffix)]
            break
    return u


def _dedupe_urls(urls: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for raw in urls:
        nu = normalize_yt_url(raw)
        if not nu:
            continue
        lk = nu.lower()
        if lk not in seen:
            seen.add(lk)
            out.append(nu)
    return out


def _load_existing_registry() -> tuple[dict[str, Any], dict[str, Any]]:
    reg_path = EXISTING_PLUGINS["video_editor"] / "scripts" / "channel_registry.py"
    if not reg_path.is_file():
        return {}, {}
    spec = importlib.util.spec_from_file_location("_ve_channel_registry", str(reg_path))
    if not spec or not spec.loader:
        return {}, {}
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)  # type: ignore[union-attr]
        channels = mod.load_all_channels() if hasattr(mod, "load_all_channels") else getattr(mod, "PRESET_CHANNELS", {})
        pools = getattr(mod, "COMPETITOR_POOLS", {})
        return dict(channels), dict(pools)
    except Exception:
        return {}, {}


def _map_group(ch: dict[str, Any]) -> str:
    if ch.get("niche") == "faceless":
        return "faceless_documentary"
    if ch.get("pool") == "baby":
        return "baby_slow_english"
    return "family_slow_english"


def _seed_vault() -> dict[str, Any]:
    ensure_dirs()
    reg_channels, pools = _load_existing_registry()
    my_channels: list[dict[str, Any]] = []
    comp_pool: dict[str, dict[str, Any]] = {}
    groups = {k: {**v, "my_urls": [], "competitor_keys": []} for k, v in DEFAULT_GROUPS.items()}

    for pool_name, items in pools.items():
        grp = "faceless_documentary" if pool_name == "faceless" else ("baby_slow_english" if pool_name == "baby" else "family_slow_english")
        for it in items:
            url = normalize_yt_url(it.get("url", ""))
            cid = _slug(it.get("name", "") or url)
            if cid not in comp_pool:
                comp_pool[cid] = {
                    "key": cid,
                    "name": it.get("name", cid),
                    "url": url,
                    "channel_id": "",
                    "handle": "",
                    "style": it.get("style", ""),
                    "group": grp,
                    "discovered": False,
                }
            if cid not in groups[grp]["competitor_keys"]:
                groups[grp]["competitor_keys"].append(cid)

    for k, ch in reg_channels.items():
        grp = _map_group(ch)
        handle = ch.get("handle", "")
        url = normalize_yt_url(handle) if handle else ""
        comp_keys: list[str] = []
        for c in (ch.get("all_competitors") or []):
            ck = _slug(c.get("name", ""))
            if ck and ck in comp_pool and ck not in comp_keys:
                comp_keys.append(ck)
        my_channels.append({
            "key": k,
            "name": ch.get("name", k),
            "niche": ch.get("niche", "slow_english"),
            "pool": ch.get("pool", "fam"),
            "group": grp,
            "url": url,
            "channel_id": "",
            "handle": handle,
            "target_clip_seconds": ch.get("target_clip_seconds", 9.5),
            "bgm_mood": ch.get("bgm_mood", ""),
            "competitors": comp_keys,
            "added_on": datetime.now().strftime("%Y-%m-%d"),
            "is_preset": True,
        })
        if url and url not in groups[grp]["my_urls"]:
            groups[grp]["my_urls"].append(url)

    data = {"version": 2, "groups": groups, "my_channels": my_channels, "competitor_pool": comp_pool}
    save_vault(data)
    return data


def load_vault() -> dict[str, Any]:
    ensure_dirs()
    with _VAULT_LOCK:
        if VAULT_FILE.is_file():
            try:
                data = json.loads(VAULT_FILE.read_text(encoding="utf-8"))
                if isinstance(data, dict) and data.get("version", 1) >= 2 and "groups" in data:
                    return data
            except Exception as e:
                # Never silently wipe a valid file if transient read issue; back it up first
                try:
                    bak = VAULT_FILE.with_suffix(".corrupt.bak")
                    bak.write_bytes(VAULT_FILE.read_bytes())
                except Exception:
                    pass
                print("load_vault warning:", e)
    return _seed_vault()


def save_vault(data: dict[str, Any]) -> dict[str, Any]:
    ensure_dirs()
    with _VAULT_LOCK:
        tmp = VAULT_FILE.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, VAULT_FILE)
    return data


def classify_channel_group(url_or_name: str, title_hint: str = "") -> str:
    txt = f"{url_or_name} {title_hint}".lower()
    if any(k in txt for k in ("borninlore", "theopening", "beyondtheblue", "forgottenfleet", "fatallycurious", "depththeory", "deepdive2d", "lore", "fleet", "abyss", "faceless")):
        return "faceless_documentary"
    if any(k in txt for k in ("robert", "millerfamily", "familyenglish", "carter", "jack", "andrew")):
        return "family_slow_english"
    if any(k in txt for k in ("baby", "tony", "millerslow", "passion", "leo", "henry", "charlie", "toddler", "anna", "husky")):
        return "baby_slow_english"
    return "family_slow_english"


def auto_arrange_bulk_links(raw_links_text: str) -> dict[str, list[str]]:
    """Split a mixed paste of channel URLs automatically into baby / family / faceless groups."""
    vault = load_vault()
    urls = [normalize_yt_url(x) for x in re.split(r"[\r\n,;]+", raw_links_text or "") if x.strip()]
    urls = list(dict.fromkeys([u for u in urls if u]))
    routed: dict[str, list[str]] = {"baby_slow_english": [], "family_slow_english": [], "faceless_documentary": []}
    for u in urls:
        gk = classify_channel_group(u)
        routed.setdefault(gk, []).append(u)
        grp = vault.get("groups", {}).get(gk)
        if grp and u not in grp["my_urls"]:
            grp["my_urls"].append(u)
    save_vault(vault)
    return routed


def save_group_bulk_links(
    group_key: str,
    my_links_text: str,
    comp_links_text: str,
    group_name: str = "",
    niche: str = "",
) -> dict[str, Any]:
    vault = load_vault()
    groups = vault.setdefault("groups", {})
    if group_key not in groups:
        groups[group_key] = {
            "key": group_key,
            "name": group_name or group_key,
            "niche": niche or "slow_english",
            "sub_niche": "custom",
            "description": "Custom channel group",
            "discovery_queries": [],
            "my_urls": [],
            "competitor_keys": [],
        }
    grp = groups[group_key]
    if group_name:
        grp["name"] = group_name
    if niche:
        grp["niche"] = niche

    my_urls = _dedupe_urls([x for x in re.split(r"[\r\n,;]+", my_links_text or "") if x.strip()])
    grp["my_urls"] = my_urls

    # Also register each pasted my_url into my_channels
    for u in my_urls:
        ck = _slug(u.replace("https://www.youtube.com/", "").replace("/videos", ""))
        existing = next((c for c in vault["my_channels"] if normalize_yt_url(c.get("url", "")).lower() == u.lower() or c["key"] == ck), None)
        if not existing:
            vault["my_channels"].append({
                "key": ck,
                "name": u.rstrip("/").split("/")[-1],
                "niche": grp.get("niche", "slow_english"),
                "pool": grp.get("sub_niche", "fam"),
                "group": group_key,
                "url": u,
                "channel_id": "",
                "handle": u.split("/")[-1] if "/@" in u else "",
                "competitors": [],
                "added_on": datetime.now().strftime("%Y-%m-%d"),
                "is_preset": False,
            })

    comp_urls = _dedupe_urls([x for x in re.split(r"[\r\n,;]+", comp_links_text or "") if x.strip()])
    pool = vault.setdefault("competitor_pool", {})
    new_comp_keys: list[str] = []
    seen_comp_urls: set[str] = set()
    for u in comp_urls:
        if u.lower() in seen_comp_urls:
            continue
        seen_comp_urls.add(u.lower())
        # Match existing pool entry by normalized URL first
        matched = next((k for k, v in pool.items() if normalize_yt_url(v.get("url", "")).lower() == u.lower()), None)
        if not matched:
            matched = _url_slug(u)
            pool[matched] = {
                "key": matched,
                "name": u.rstrip("/").split("/")[-1] or matched,
                "url": u,
                "channel_id": _extract_uc_id(u),
                "handle": u.split("/")[-1] if "/@" in u else "",
                "style": "",
                "group": group_key,
                "discovered": False,
            }
        if matched not in new_comp_keys:
            new_comp_keys.append(matched)
    grp["competitor_keys"] = new_comp_keys
    save_vault(vault)
    return grp


def add_discovered_competitors(group_key: str, discovered: list[dict[str, Any]]) -> list[str]:
    vault = load_vault()
    grp = vault.get("groups", {}).get(group_key)
    pool = vault.setdefault("competitor_pool", {})
    existing_urls_to_key = {
        normalize_yt_url(v.get("url", "")).lower(): k
        for k, v in pool.items()
        if normalize_yt_url(v.get("url", ""))
    }
    existing_cids_to_key = {
        v.get("channel_id", "").strip().lower(): k
        for k, v in pool.items()
        if v.get("channel_id", "").strip()
    }
    added: list[str] = []
    for item in discovered:
        u = normalize_yt_url(item.get("url", ""))
        if not u:
            continue
        cid = (item.get("channel_id") or "").strip().lower()
        k = existing_cids_to_key.get(cid) or existing_urls_to_key.get(u.lower()) or _slug(item.get("channel_id") or item.get("name") or u)
        if k not in pool:
            pool[k] = {
                "key": k,
                "name": item.get("name", k),
                "url": u,
                "channel_id": item.get("channel_id", ""),
                "handle": item.get("handle", ""),
                "style": item.get("reason", "Discovered booming competitor"),
                "group": group_key,
                "discovered": True,
            }
            existing_urls_to_key[u.lower()] = k
            if cid:
                existing_cids_to_key[cid] = k
            added.append(k)
        if grp and k not in grp["competitor_keys"]:
            grp["competitor_keys"].append(k)
    save_vault(vault)
    return added


def _extract_uc_id(url: str) -> str:
    m = re.search(r"/channel/(UC[A-Za-z0-9_-]{20,})", url or "")
    return m.group(1) if m else ""


def _url_slug(url: str) -> str:
    nu = normalize_yt_url(url)
    uc = _extract_uc_id(nu)
    if uc:
        return _slug(uc)
    return _slug(nu.replace("https://www.youtube.com/", ""))


def deduplicate_group(group_key: str) -> dict[str, Any]:
    """Clean duplicate URLs and duplicate competitor keys (including @handle vs UCid) inside an existing group."""
    vault = load_vault()
    grp = vault.get("groups", {}).get(group_key)
    if not grp:
        return {}
    grp["my_urls"] = _dedupe_urls(grp.get("my_urls", []))
    pool = vault.get("competitor_pool", {})
    seen_urls: set[str] = set()
    seen_cids: set[str] = set()
    clean_keys: list[str] = []
    for ck in grp.get("competitor_keys", []):
        entry = pool.get(ck)
        if not entry:
            continue
        nu = normalize_yt_url(entry.get("url", ""))
        if nu:
            entry["url"] = nu
        snap_cid = ""
        for cand_k in (ck, _url_slug(nu)):
            snap_p = SNAPSHOTS_DIR / cand_k / "latest.json"
            if snap_p.is_file():
                try:
                    snap_cid = json.loads(snap_p.read_text(encoding="utf-8")).get("channel_id", "")
                    if snap_cid:
                        break
                except Exception:
                    pass
        cid = (entry.get("channel_id") or snap_cid or _extract_uc_id(nu)).strip().lower()
        url_id = nu.lower()
        if url_id and url_id in seen_urls:
            continue
        if cid and cid in seen_cids:
            continue
        if url_id:
            seen_urls.add(url_id)
        if cid:
            seen_cids.add(cid)
        clean_keys.append(ck)
    grp["competitor_keys"] = clean_keys
    save_vault(vault)
    return grp


def add_my_channel(url_or_handle: str, name: str = "", niche: str = "slow_english", channel_key: str = "") -> dict[str, Any]:
    vault = load_vault()
    url = normalize_yt_url(url_or_handle)
    key = channel_key.strip() or _slug(name or url_or_handle)
    for ch in vault["my_channels"]:
        if ch["key"] == key or (url and ch.get("url") == url):
            if url:
                ch["url"] = url
            if name:
                ch["name"] = name
            grp = ch.get("group", "family_slow_english")
            if grp in vault.get("groups", {}) and url and url not in vault["groups"][grp]["my_urls"]:
                vault["groups"][grp]["my_urls"].append(url)
            save_vault(vault)
            return ch
    grp = "faceless_documentary" if niche == "faceless" else "family_slow_english"
    entry = {
        "key": key,
        "name": name or url_or_handle,
        "niche": niche,
        "pool": "faceless" if niche == "faceless" else "fam",
        "group": grp,
        "url": url,
        "channel_id": "",
        "handle": url_or_handle if url_or_handle.startswith("@") else "",
        "competitors": [],
        "added_on": datetime.now().strftime("%Y-%m-%d"),
        "is_preset": False,
    }
    vault["my_channels"].append(entry)
    if url and url not in vault["groups"][grp]["my_urls"]:
        vault["groups"][grp]["my_urls"].append(url)
    save_vault(vault)
    return entry


def remove_my_channel(key_or_name: str) -> bool:
    vault = load_vault()
    t = key_or_name.strip().lower()
    before = len(vault["my_channels"])
    removed_urls = {c.get("url") for c in vault["my_channels"] if c["key"].lower() == t or c["name"].lower() == t}
    vault["my_channels"] = [c for c in vault["my_channels"] if c["key"].lower() != t and c["name"].lower() != t]
    for grp in vault.get("groups", {}).values():
        grp["my_urls"] = [u for u in grp.get("my_urls", []) if u not in removed_urls]
    if len(vault["my_channels"]) < before:
        save_vault(vault)
        return True
    return False


def add_competitor(url_or_handle: str, to_channel_key: str = "", name: str = "", style: str = "") -> dict[str, Any]:
    vault = load_vault()
    url = normalize_yt_url(url_or_handle)
    ck = _slug(name or url_or_handle.replace("https://www.youtube.com/", "").replace("/videos", ""))
    pool = vault.setdefault("competitor_pool", {})
    if ck not in pool:
        pool[ck] = {"key": ck, "name": name or url.split("/")[-1] or ck, "url": url, "channel_id": "", "handle": "", "style": style, "group": "custom", "discovered": False}
    for ch in vault["my_channels"]:
        if ch["key"] == to_channel_key and ck not in ch["competitors"]:
            ch["competitors"].append(ck)
            grp = ch.get("group")
            if grp in vault.get("groups", {}) and ck not in vault["groups"][grp]["competitor_keys"]:
                vault["groups"][grp]["competitor_keys"].append(ck)
    save_vault(vault)
    return pool[ck]


def remove_competitor(comp_key_or_name: str, from_channel_key: str = "") -> bool:
    vault = load_vault()
    t = comp_key_or_name.strip().lower()
    changed = False
    for ch in vault["my_channels"]:
        if from_channel_key and ch["key"] != from_channel_key:
            continue
        b = len(ch["competitors"])
        ch["competitors"] = [ck for ck in ch["competitors"] if ck.lower() != t]
        if len(ch["competitors"]) < b:
            changed = True
    for grp in vault.get("groups", {}).values():
        b = len(grp.get("competitor_keys", []))
        grp["competitor_keys"] = [ck for ck in grp.get("competitor_keys", []) if ck.lower() != t]
        if len(grp["competitor_keys"]) < b:
            changed = True
    if changed:
        save_vault(vault)
    return changed
