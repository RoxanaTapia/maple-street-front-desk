"""Start the demo chat. The work lives in apps/demo.

Usage: python3 deploy/start.py
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_SRC = ROOT / "src"
_DEMO = ROOT / "apps" / "demo"
for path in (str(_SRC), str(_DEMO)):
    if path not in sys.path:
        sys.path.insert(0, path)

from start import main

if __name__ == "__main__":
    raise SystemExit(main())
