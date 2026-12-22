"""Let the tests import code from the ingest/ and ai/ folders."""
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path[:0] = [str(ROOT / "ingest"), str(ROOT / "ai")]