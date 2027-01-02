"""Export the two R22 in-game portraits as transparent package icons."""

import argparse
import json
import sys
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/prewater_src/mh3uv3/gigginox/v01"))
from PIL import Image
from ref import tools_tex as tex


def export(archive, check):
    manifest = json.loads(
        (ROOT / "release/r22/manifest.json").read_text(encoding="utf-8")
    )
    with ZipFile(archive) as z:
        for prefix, name in [("peco", "Qurupeco"), ("cpeco", "Crimson_Qurupeco")]:
            key = "romfs/nativeNX/mhgu_de/" + prefix + "_hd.tex"
            raw = z.read(key)
            if sha256(raw).hexdigest() != manifest["files"][key]["sha256"]:
                raise ValueError(f"Wrong texture for {name}")
            out = ROOT / ".github/icons" / f"{name}.png"
            portrait = Image.fromarray(tex.decode(raw)[:144, :144])
            if check:
                with Image.open(out) as saved:
                    if (
                        saved.size != portrait.size
                        or saved.convert("RGBA").tobytes() != portrait.tobytes()
                    ):
                        raise ValueError(f"Changed icon for {name}")
            else:
                portrait.save(out)
            print(name, sha256(out.read_bytes()).hexdigest())


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("archive", type=Path)
    ap.add_argument("--check", action="store_true")
    options = ap.parse_args()
    export(options.archive, options.check)
