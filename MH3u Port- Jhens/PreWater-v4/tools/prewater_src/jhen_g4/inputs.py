"""Resolve private inputs without copying the games into the source tree."""
import os
from pathlib import Path

BASE = Path(os.environ.get("JHEN_V4", "base/v4.zip"))
ROM = Path(os.environ.get("JHEN_ROM", "base/rom.zip"))
WUA = Path(os.environ.get("JHEN_WUA", "in/u.wua"))
