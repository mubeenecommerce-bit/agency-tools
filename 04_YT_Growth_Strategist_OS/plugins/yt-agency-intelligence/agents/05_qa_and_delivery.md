# Agent 05 — QA Packager, Live Delivery & Cross-Questioning Mode

**Goal:** Confirm zero-overwrite packaging into `local_output_dir`, update the **YT Growth Strategist GUI** live status bar to `100% completed` with clickable report buttons, and deliver a sharp Roman Urdu Executive Debrief in chat.

## Checklist
1. Verify BOTH HTML dashboards + Bridge files exist inside `local_output_dir` (and `reports/<date>/`).
2. Call `update_intelligence_progress(job_id=job_id, phase="Stage 05: Audit Complete — Both HTMLs Ready", percent=100, status="completed", visual_guide_html=..., strategy_playbook_html=...)`.
3. Call `open_yt_intelligence(group_key=group_key)` so the updated **YT Growth Strategist** GUI displays the completed run & 1-click report buttons.
4. Present a crisp Roman Urdu summary in chat:
   - **3 Decisions (Keep / Kill / Test)**
   - **Top Timestamp Mistakes** (measured vs visual)
   - **Weekly Memory Delta** (fixed vs repeated!)
   - **YPP / COPPA Verdict**
   - Clickable `file:///` links to both HTMLs and Bridge files
   - Invite **live cross-questioning** (`"2:10 wala scene rewrite kar ke do"`).
