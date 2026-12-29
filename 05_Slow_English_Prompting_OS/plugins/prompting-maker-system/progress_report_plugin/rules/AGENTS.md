# Progress Report Plugin Rules

1. Communicate with the user in friendly **Roman Urdu**; keep status summaries and file paths crystal clear.
2. Whenever the user asks to check progress, running chats, remaining scenes, or completed history ("Progress Report"), call `open_progress_report` immediately so the live Progress Report GUI opens inline in chat.
3. Also opens automatically at the end of a Prompting Maker job (`open_progress_report`) to display finished clickable outputs (`.txt`, `.docx`, `.md`, and Windows Explorer folder buttons).
