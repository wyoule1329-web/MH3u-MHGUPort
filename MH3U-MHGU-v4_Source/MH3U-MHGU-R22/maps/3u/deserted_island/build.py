"""Check this package or build the combined R22 overlay with its shared tables."""

import sys
from pathlib import Path

PACKAGE = Path(__file__).resolve().parent
sys.path.insert(0, str(PACKAGE.parents[2] / "tools"))
import r22

if __name__ == "__main__":
    sys.exit(r22.main(sys.argv[1:] or ["catalog"], package=PACKAGE.name))
