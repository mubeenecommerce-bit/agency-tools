# Naye Laptop / New User Setup Guide — Prompting Maker Verify Studio v3.0

Agar aap yeh folder kisi **naye laptop** ya **friend ke PC** par copy-paste karke chalana chahein, to sirf yeh 3 cheezein aur 3 steps chahiyein:

---

## 1. Naye Laptop Par Kya Chahiye? (Requirements)
1. **Google Antigravity** installed aur signed-in ho.
2. **Python 3.10+** installed ho (`Add Python to PATH` tick karke, `python.org`).
3. **Sirf 1 API Key — Gemini API Key** (`https://aistudio.google.com/apikey` se free ban jati hai):
   - **Yeh API kyun chahiye?** Sirf GUI ke Step 2 (`gemini-flash-latest`) mein aapki pasted script ki exact scenes, gaps, duplicates, stories, cast aur kapre verify karne ke liye.
   - **Koi aur API chahiye?** **NAHI!** YouTube API, OpenAI API, Claude API ya Veo API ki zaroorat **nahi** hai — asal Veo JSON prompting Antigravity Chat khud karega!

---

## 2. Install Karne Ke 3 Asaan Steps
1. **Folder Copy Karein:** Yeh poora `prompting-maker-system` folder (aur saath agar `progress-report` plugin folder ho to woh bhi) naye laptop ke `C:\Users\<USER>\.gemini\config\plugins\` mein rakhein (ya kahin bhi rakh kar Step 2 chalayein — installer khud copy kar dega!).
   > ⚠️ **Security Note:** Apne laptop ki `.env` file kisi ko share na karein! `.env.example` share karein taake naya user apni Gemini API Key dale.
2. **`INSTALL_SYSTEM.bat` Double-Click Karein:**
   - Yeh khud check karega ke Python ready hai, `mcp`, `python-docx`, aur `pillow` install karega, `mcp_config.json` mein naye laptop ka Python path set karega, aur aapse **Gemini API Key** poochega (optional — chahain to wahin paste karein ya Enter daba kar GUI mein daalein).
3. **Antigravity Chat Mein Chalayein:**
   - Nayi chat kholein aur likhein:
     `Open Prompting Maker System GUI in chat`
   - Agar Gemini API Key abhi set nahi hogi, to **GUI khud upar ek "🔑 Naya Setup / Gemini API Key Chahiye" box dikhayegi** — wahan key paste karke **Save & Test Key** dabate hi sab green ho jayega!

---

## 3. Daily Kaam Karne Ka 2-Protocol Flow
1. **Protocol 1 (GUI):** Channel chunein -> Day 1..7 paste karein (byte-for-byte `day_XX_raw.txt` auto-save hota hai) -> Clip length (`6s`/`8s`/`9s`/`10s`) chunein -> **Verify** dabayein (`gemini-flash-latest` + local `verify_day.py` cross-check, dobara verify karne par `0 AI Tokens · Cached`) -> **Lock & Start Verified Job in Chat** dabayein.
2. **Protocol 2 (Antigravity Chat):** Chat pehle `verify_day.py` chalakar Roman Urdu mein exact ginti, line numbers, gaps/duplicates, aur Family Reference dikhayegi. Jab aap **`OK`** likhenge tabhi 10-10 scenes ke chunks mein Veo JSON banega, aur end par Input vs Output scene count match + Progress Report khulegi!
