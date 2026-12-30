"""Run one message through the front desk. The work lives in src/front_desk.py.

Usage: python3 scripts/front_desk.py "customer message" [site address]
"""

import sys
from pathlib import Path

_SRC = Path(__file__).resolve().parents[1] / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from front_desk import main

if __name__ == "__main__":
    raise SystemExit(main())
