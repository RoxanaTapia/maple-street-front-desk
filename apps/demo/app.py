"""Demo chat entry. The work lives in the files beside this one.

Story: a visitor opens the chat. The sample pages start. Each message goes through the front desk.
Steps: start the sample pages, then serve the chat.
"""

import sys
from pathlib import Path

_DEMO = Path(__file__).resolve().parent
_SRC = Path(__file__).resolve().parents[2] / "src"
for path in (str(_SRC), str(_DEMO)):
    if path not in sys.path:
        sys.path.insert(0, path)

from start import main

if __name__ == "__main__":
    raise SystemExit(main())
