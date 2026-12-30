"""Start the demo chat. The work lives in apps/demo.

Usage: python3 scripts/demo_chat.py
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_SCRIPTS = ROOT / "scripts"
_DEMO = ROOT / "apps" / "demo"
for path in (str(_SCRIPTS), str(_DEMO)):
    if path not in sys.path:
        sys.path.insert(0, path)

from chat_page import booking_page, chat_page
from files import static_file
from listen import DEFAULT_HOST, DEFAULT_PORT, HOST_ENV, PORT_ENV, listen_address
from reply import _KEY_MIN, safe_reply, trace_fields
from server import DemoHandler, make_server
from sources import cited_sources
from start import USAGE, main

__all__ = [
    "DEFAULT_HOST",
    "DEFAULT_PORT",
    "HOST_ENV",
    "PORT_ENV",
    "USAGE",
    "DemoHandler",
    "_KEY_MIN",
    "booking_page",
    "chat_page",
    "cited_sources",
    "listen_address",
    "main",
    "make_server",
    "safe_reply",
    "static_file",
    "trace_fields",
]


if __name__ == "__main__":
    raise SystemExit(main())
