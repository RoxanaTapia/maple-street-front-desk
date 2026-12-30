"""Serve the sample site. The work lives in apps/demo/sample_site.py.

Usage: python3 scripts/serve_sample_site.py [--port PORT]
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_SCRIPTS = ROOT / "scripts"
_DEMO = ROOT / "apps" / "demo"
for path in (str(_SCRIPTS), str(_DEMO)):
    if path not in sys.path:
        sys.path.insert(0, path)

import sample_site

# Tests set pricing_live on this module. Bind the same module object.
sys.modules[__name__] = sample_site

if __name__ == "__main__":
    raise SystemExit(sample_site.main())
