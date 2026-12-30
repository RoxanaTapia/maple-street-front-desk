"""Check an answer for prices. The work lives in src/price_reply.py.

Usage: python3 scripts/price_reply.py "answer" [site address]
       python3 scripts/price_reply.py --asked "question" "answer" [site address]
"""

import sys
from pathlib import Path

_SRC = Path(__file__).resolve().parents[1] / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from price_reply import main

if __name__ == "__main__":
    raise SystemExit(main())
