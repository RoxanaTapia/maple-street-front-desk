"""Count public chat messages. The work lives in src/chat_limit.py.

Usage: python3 scripts/chat_limit.py
"""

import importlib.util
import sys
from pathlib import Path

_SRC = Path(__file__).resolve().parents[1] / "src"
_FILE = _SRC / "chat_limit.py"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

_NAME = "chat_limit" if __name__ == "__main__" else __name__
_SPEC = importlib.util.spec_from_file_location(_NAME, _FILE)
_MOD = importlib.util.module_from_spec(_SPEC)
sys.modules[_NAME] = _MOD
_SPEC.loader.exec_module(_MOD)
sys.modules[__name__] = _MOD

if __name__ == "__main__":
    raise SystemExit(_MOD.main())
