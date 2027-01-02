"""Make a self-contained mod ZIP, then compare every output against its selected input."""

import argparse
import hashlib
import json
import zipfile
from pathlib import Path, PurePosixPath

BASE = "f7a23498a5f3c1a5901e829824263ebda86265febd231bd1984584d82f8089d1"
FOLDER = "MHGU-V3-Qurupeco-G1/"


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def merge(original, patch, output):
    if not __debug__:
        raise ValueError("Run with assertions enabled")
    assert digest(original) == BASE
    meta = json.loads((patch.parent / "build.json").read_text())
    assert digest(patch) == meta["sha256"]
    version = meta.get("revision", 1)
    assert version in range(1, 23)
    assert meta["quest"] == (11166 if version >= 11 else 11165)
    added = 80 if version >= 11 else 40
    count = 85 if version >= 11 else 45 if version >= 9 else 44
    if version >= 16:
        rooms = {f"romfs/nativeNX/arc/stage/m40d/a{a:02}.arc" for a in range(12)}
        assert set(meta["r16"]["changed"]) == rooms <= meta["files"].keys()
        count += len(rooms)
    if version >= 20:
        added += 480
        count += 480
    folder = f"MHGU-V3-Qurupeco-G1-R{version}/" if version > 1 else FOLDER
    with zipfile.ZipFile(original) as src, zipfile.ZipFile(patch) as changes:
        old = {
            k.split("/", 1)[1]: (src, k) for k in src.namelist() if not k.endswith("/")
        }
        delta = {k: (changes, k) for k in changes.namelist()}
        assert (
            len(old) == 5682
            and len(delta) == count
            and set(delta) == set(meta["files"])
        )
        assert set(old) & set(delta) == {
            k for k, v in meta["files"].items() if v["replace"]
        }
        selected = old | delta
        assert len(selected) == len(old) + added
        with zipfile.ZipFile(output, "x") as dest:
            for k, (z, name) in sorted(selected.items()):
                assert (
                    (
                        k.startswith(("romfs/", "exefs/"))
                        or k in {"mhgu-de-install.json", "mod.json"}
                    )
                    and ".." not in PurePosixPath(k).parts
                    and "\\" not in k
                )
                data = z.read(name)
                if k in delta:
                    assert (
                        hashlib.sha256(data).hexdigest() == meta["files"][k]["sha256"]
                    )
                dest.writestr(
                    zipfile.ZipInfo(folder + k, (2026, 1, 1, 0, 0, 0)),
                    data,
                    compress_type=zipfile.ZIP_DEFLATED,
                    compresslevel=1,
                )
        with zipfile.ZipFile(output) as verify:
            assert len(verify.namelist()) == len(selected)
            for k, (z, name) in selected.items():
                assert verify.read(folder + k) == z.read(name), k
    print(
        f"PASS {len(selected) - len(delta):,} unchanged files, {len(delta) - added} replacements, {added} additions, {len(selected):,} exact byte comparisons"
    )
    print(output.name, output.stat().st_size, digest(output))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    for arg in ("original", "patch", "output"):
        ap.add_argument(arg, type=Path)
    args = ap.parse_args()
    merge(args.original, args.patch, args.output)
