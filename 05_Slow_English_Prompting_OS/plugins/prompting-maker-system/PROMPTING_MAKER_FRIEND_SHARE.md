# PROMPTING MAKER SYSTEM v2.0 — LIGHT STUDIO OS (SHARE WITH FRIEND)

**Prompting Maker System (Light Studio OS)** ek **100% Free, Antigravity Chat-First, Low-Token Veo 3 & Google Omni Production Plugin** hai. Ismein bright Light Mode GUI, Connected Green Pipeline, **Smart Mix Auto-Categorizer (Multi-Channel Slots)**, **Gemini 4 Hydrogen Low-Token Engine (Zero Swarm)**, **Direct In-GUI Error Fixes**, aur **1-Click Open in File Explorer** shamil hain.

---

## 1. Friend Setup — Sirf 3 Steps Mein Chalayein

1. **Folder Copy Karein:** Poora `Prompting-Maker-System` folder apne PC par kahin bhi rakhein (e.g., `D:\Prompting-Maker-System` ya `Documents\Prompting-Maker-System`).
   *(Prerequisite: PC par Python 3.10+ aur Google Antigravity installed ho.)*
2. **1-Click Install Run Karein:** Folder ke andar **`INSTALL_SYSTEM.bat`** par double-click karein (ya terminal mein `python install_to_antigravity.py` run karein).
   - Yeh automatically `mcp`, `python-docx`, `pillow` install karega aur plugin ko `~/.gemini/config/plugins/prompting-maker-system` mein sync karega.
3. **Antigravity Chat Mein Chalayein:** Kisi bhi conversation mein likhein:
   > **`Open Prompting Maker System GUI in chat`**
   *(Bas itna likhte hi chat ke andar bright Light Mode GUI khul jayegi!)*

---

## 2. 6-Stage Green Pipeline (Use Karne Ka Tariqa)

1. **Step 1 — Topic & Mode (Smart Mix Auto-Categorizer):**
   - 1 Day (`120`/`240` scenes), 7 Days (`1680` scenes), ya **multiple channels (1–7+) ka mix breakdown** `Ctrl+V` karein aur **🤖 Smart Mix Auto-Categorize** dabayein.
   - System khud har channel ka slot (`Channel 1`, `Channel 2`...) bana kar total scenes, videos, aur days/week nikaal deta hai. Khud bhi **+ Add Channel Slot** / **Remove** kar sakte hain.
2. **Step 2 — Channel & Length Verification:**
   - Har channel ke aage uski **Clip Length (`6s Flow` / `8s` / `9s` / `10s Master Omni 1.2`)**, exact scenes, videos aur days verify/override karein.
3. **Step 3 — Folder + Open in Explorer:**
   - Save folder (`C:\...`, `D:\...`, ya `Documents`) chunein. Kahin bhi **📂 Open in Explorer** button se seedha folder/file khol sakte hain.
4. **Step 4 — Launch (Zero Swarm · Gemini 4 Hydrogen):**
   - **Fresh New Chat** ya **Existing Chat** chunein aur **🚀 Lock Job & Launch** dabayein.
   - **Zero Swarm:** Tokens bachane ke liye swarm completely hata diya gaya hai; sirf low-token sequential **Gemini 4 Hydrogen** mode chalta hai.
5. **Step 5 — Visual & Report:**
   - 5-Image Storyboard check karein (`429` quota par automatic 0-quota **Free Local Pillow PNGs** fallback), approve karein, aur Summary Board + Clothing Audit dekhein.
6. **Step 6 — ✅ Done & Direct In-GUI Fix Hub:**
   - Live scene progress bar, ready `.txt` / `.docx` badges, **📂 Open in Explorer**, aur kisi bhi error par **⚡ Fix Directly in GUI** button!
   - Har job complete hone par GUI khud dubara open ho jati hai final report ke saath.

---

## 3. Jo Jo Files Upgrade & Fix Ki Gayin (Changelog v2.0)

| File | Kya Fix & Upgrade Hua |
| :--- | :--- |
| `gui/chat_studio.html` | Dark/Black UI hata kar **Bright Light Mode**, **6-Stage Green Pipeline**, **Smart Mix Channel Slots (+ Add/Remove)**, **Channel & Length Table**, **Contextual `?` Help Popovers + Full Guide**, **📂 Open in Explorer**, **Live Done Tracker**, aur **⚡ Direct In-GUI Fix** buttons add kiye gaye. |
| `scripts/analyze_breakdowns.py` | **Smart Mix Auto-Categorizer (`smart_categorize_mix`)** add hua jo mixed dumps ko 1–7+ Channel Slots & Days mein split karta hai + `240` vs `241` scene-counting bug fix hua. |
| `scripts/setup_job.py` | `/swarm` completely remove kiya gaya; multi-channel `channel_slots` support, **Gemini 4 Hydrogen Low-Token** prompts, aur completion par auto re-open GUI instruction add hui. |
| `scripts/mcp_server.py` | `smart_categorize_mix` tool, `open_in_explorer` tool, `live_progress` tracker, aur **Direct In-GUI Auto-Fix** (`auto_fix_error` jo DNA, placeholders, minor age, outfit transitions, aur `429` storyboard khud disk par repair karta hai) add hue. |
| `scripts/compile_veo_studio_queue.py` | Per-day `clip_seconds` / `channel_label` overrides aur multi-channel `WEEKLY_MASTER_DASHBOARD.md` grouping add hui. |
| `scripts/error_hub.py` | Sab errors ko direct GUI fix actions (`auto_fix_gui`) ke saath map kiya gaya. |
| `rules/AGENTS.md` & `skills/prompting-maker-os/SKILL.md` | Zero-Swarm Gemini 4 Hydrogen rule, Smart Mix docs, aur completion par mandatory `open_prompting_maker` re-open lock kiya gaya. |
| `plugin.json` | v2.0.0 metadata aur suggested prompts update hue. |
