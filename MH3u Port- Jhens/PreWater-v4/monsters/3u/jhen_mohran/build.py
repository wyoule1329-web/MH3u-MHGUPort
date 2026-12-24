"""The sieges share executable, stage and item data. Build them together."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from prewater_jhen import package_main

if __name__ == "__main__":
    raise SystemExit(package_main(Path(__file__).resolve().parent.name))
