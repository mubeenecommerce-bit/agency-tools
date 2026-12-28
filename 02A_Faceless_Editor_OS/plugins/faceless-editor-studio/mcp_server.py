"""Top-level MCP server shim for Faceless Editor Studio v12.0.

Delegates seamlessly to `scripts/mcp_server.py` so both entry paths work identically.
"""

from __future__ import annotations

import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from mcp_server import main  # noqa: E402

if __name__ == "__main__":
    main()
