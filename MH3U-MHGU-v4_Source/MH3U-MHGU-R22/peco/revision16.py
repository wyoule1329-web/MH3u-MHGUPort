"""R16. Port moving scenery from the supplied MH3U Sandy Plains."""

import json

import plains_r16 as sp
import revision15 as r15
from plains_r9 import DISPLAY
from scan import NX, OUT, arc, archive, prior, readarc, sha, writezip

BASE15 = "3156bc807fa8545a65ffbf43e0ffbc8fb36e1fdd423d83c67b06281ab3af6e9a"
R16 = OUT / "Sandy-Plains-R16"
UPDATE = R16 / "Sandy-Plains-Ambience-R15-to-R16.zip"
FULL = R16 / "Both-Qurupecos-Sandy-Plains-R16-V3-patch.zip"
UNDO = R16 / "Restore-R15-Sandy-Plains.zip"
MILD = R16 / "Optional-No-Heat-Shimmer-R16.zip"


def load15():
    with archive(r15.FULL, BASE15) as z:
        before = {k: z.read(k) for k in z.namelist()}
    info = json.loads((r15.R15 / "build.json").read_text())
    assert info["revision"] == 15 and info["sha256"] == BASE15
    assert len(before) == 85 and all(
        sha(v) == info["files"][k]["sha256"] for k, v in before.items()
    )
    return before, info


def assemble():
    before, info = load15()
    changes = {}
    undo = {}
    mild = {}
    records = []
    for a, zone in enumerate(DISPLAY):
        k = NX + sp.room(a)
        assert k not in before
        undo[k] = prior(k)
        src = sp.source(a)
        dst = readarc(undo[k])[1]
        materials = {(n, p): (b, blend) for n, p, b, blend in sp.cafe_materials(src, a)}
        layers = sp.mist(src, dst, a, materials)
        if a == 6:
            sp.ground_dust(src, dst)
        birds = sp.flight(src, dst) if a == 1 else {}
        tracks = sp.animate(dst, a, materials)
        unfiltered = dst.copy()
        haze = sp.heat(src, dst, a)
        if haze:
            mild[k] = arc(unfiltered)
        changes[k] = arc(dst)
        records.append(
            {
                "area": zone,
                "path": k,
                "original": sha(undo[k]),
                "tracks": tracks,
                "extra_meshes": layers,
                "flight": birds,
                "haze": haze,
            }
        )
        print(
            f"Area {zone:2}   {len(tracks):2} tracks   {layers} mist draws   {bool(haze)} heat   {bool(birds)} birds",
            flush=True,
        )
    for path, parts in [
        (UPDATE, changes),
        (FULL, before | changes),
        (UNDO, undo),
        (MILD, mild),
    ]:
        writezip(path, parts)
        print(path.name, path.stat().st_size, sha(path.read_bytes()))
    for k, v in changes.items():
        info["files"][k] = {"replace": True, "sha256": sha(v), "size": len(v)}
    info.update(
        revision=16,
        previous=BASE15,
        delta=sha(UPDATE.read_bytes()),
        sha256=sha(FULL.read_bytes()),
        rollback=sha(UNDO.read_bytes()),
        r16={
            "changed": list(changes),
            "areas": records,
            "no_heat": sha(MILD.read_bytes()),
        },
    )
    (R16 / "build.json").write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    assemble()
