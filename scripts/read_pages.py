"""Read the agreed pages. The work lives in src/read_pages.py.

Usage: python3 scripts/read_pages.py [site address]
"""

import sys
from pathlib import Path

_SRC = Path(__file__).resolve().parents[1] / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from read_pages import main

if __name__ == "__main__":
    raise SystemExit(main())
