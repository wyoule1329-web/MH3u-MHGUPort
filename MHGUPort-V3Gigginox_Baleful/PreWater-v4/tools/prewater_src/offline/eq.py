"""Use already extracted Cafe inputs for V2. No Drive account or WUA is needed."""
from pathlib import Path
def extract(name):
    p = Path("scratch/3u") / name
    if not p.is_file():
        raise FileNotFoundError(p)
    return p
def get(m):
    return f"arc/player/mod/m/pl{m:03}/m_body{m:03}.arc"
def weapon(i, j):
    return f"arc/weapon/mod/w{i:02}/w{i:02}_{j:02}.arc"
