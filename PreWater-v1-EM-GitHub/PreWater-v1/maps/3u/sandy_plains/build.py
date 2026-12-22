"""Import this package and check its files with the Definitive step runner."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'tools'))
import prewater

if __name__ == '__main__':
    prewater.steps_for(Path(__file__).resolve().parent.name)
