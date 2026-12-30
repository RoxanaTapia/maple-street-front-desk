"""Check a message for urgent words. The work lives in src/urgent_reply.py.

Usage: python3 scripts/urgent_reply.py "customer message"
"""

import sys
from pathlib import Path

_SRC = Path(__file__).resolve().parents[1] / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from urgent_reply import main

if __name__ == "__main__":
    raise SystemExit(main())
