"""Check this Tundra monster against the shared MH3uV3 release."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from prewater_mh3uv3 import package_main

if __name__ == "__main__":
    raise SystemExit(package_main(Path(__file__).resolve().parent.name))
