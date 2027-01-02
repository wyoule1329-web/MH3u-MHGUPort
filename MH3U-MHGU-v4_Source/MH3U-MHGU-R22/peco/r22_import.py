"""Preserve historical builder imports after moving the source into V3 packages."""

import importlib.util
import sys
from pathlib import Path


def expose(name, path):
    root = Path(__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location(name, root / path)
    if not spec or not spec.loader:
        raise ImportError(path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
