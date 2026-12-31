"""Let the tests import code from the ingest/ folder."""

import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path[:0] = [str(ROOT / "ingest")]
