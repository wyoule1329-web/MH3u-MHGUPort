"""Bundle a read-only, offline browser check for the 97 files of the R17 patch."""

import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DEST = OUT / "Qurupeco-R17"


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def manifest():
    current = json.loads((DEST / "build.json").read_text())
    assert current["revision"] == 17 and len(current["files"]) == 97
    keys = current["r17"]["changed"]
    all_files = {k: d["sha256"] for k, d in current["files"].items()}
    old = json.loads((OUT / "Sandy-Plains-R16" / "build.json").read_text())
    assert old["sha256"] == current["previous"]
    older = {k: old["files"][k]["sha256"] for k in keys}
    assert {k for k in all_files if all_files[k] != old["files"][k]["sha256"]} == set(
        keys
    )
    mild = OUT / "Sandy-Plains-R16" / "Optional-No-Heat-Shimmer-R16.zip"
    assert sha(mild.read_bytes()) == current["r16"]["no_heat"]
    with zipfile.ZipFile(mild) as z:
        alt = {k: sha(z.read(k)) for k in z.namelist()}
    rooms = current["r16"]["changed"]
    assert len(alt) == 3 and set(alt) < set(rooms)
    groups = {
        "Regular Qurupeco model and neck": [k for k in keys if "/enemy/" in k],
        "A Voice in the Sand · size settings": [k for k in keys if "/quest/" in k],
        "Mod code": [k for k in all_files if k.startswith("exefs/")],
        "Sandy Plains scenery": rooms,
    }
    shown = [key for files in groups.values() for key in files]
    assert len(shown) == len(set(shown)) == 17
    groups["Other files for both hunts"] = sorted(set(all_files) - set(shown))
    return {"expected": all_files, "earlier": older, "mild": alt, "groups": groups}


if __name__ == "__main__":
    template = Path(__file__).with_name("check_install_r17.html").read_text()
    values = json.dumps(manifest(), separators=(",", ":"))
    assert template.count("/*MANIFEST*/null") == 1 and "<" not in values
    (DEST / "Check-R17.html").write_text(template.replace("/*MANIFEST*/null", values))
