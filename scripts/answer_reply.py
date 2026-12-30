"""Write a short answer from the pages. The work lives in src/answer_reply.py.

Usage: python3 scripts/answer_reply.py "customer question" [site address]
"""

import sys
from pathlib import Path

_SRC = Path(__file__).resolve().parents[1] / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from answer_reply import main

if __name__ == "__main__":
    raise SystemExit(main())
