"""R10. Repair hunter exits while retaining R9's climb and high return."""

from revision9 import (
    PATCH9,
    R9,
    OUT,
    archive,
    prior,
    readarc,
    plains,
    sha,
    writezip,
    up,
    put,
)
import json

BASE9 = "a96c393f9ef2e6b682025195094bd18b5b2175969787cf58e7f20bfa4e0576c9"
R10 = OUT / "Qurupeco-R10"
PATCH10 = R10 / "Qurupeco-G1-R10-V3-patch.zip"
DELTA10 = R10 / "Qurupeco-G1-R9-to-R10.zip"
UNDO10 = R10 / "Rollback-R10-to-R9.zip"
MAP = plains.MAP
# Displayed area numbers. Keep the doorway on the deck y=300..310.
# The lower floor and the landing after returning from 11 stay clear.
DECK = (-2250.0, 305.0, 2335.0, 630.0, 220.0)


def load9():
    with archive(PATCH9, BASE9) as z:
        parts = {k: z.read(k) for k in z.namelist()}
    meta = json.loads((R9 / "build.json").read_text())
    assert len(parts) == 45 and meta["revision"] == 9 and meta["sha256"] == BASE9
    assert all(sha(d) == meta["files"][k]["sha256"] for k, d in parts.items())
    return parts, meta


def geometry(t):
    return up("<3f", t, 4) + up("<ff", t, 20)


def repair(raw):
    report = {}
    rows = readarc(raw)[1]
    original = readarc(prior(MAP))[1]
    assert len(rows) == len(original) == 581
    changes = {}
    display = plains.DISPLAY
    for idx, ((k, t, b), (name, kind, v3)) in enumerate(zip(rows, original)):
        assert (k, t) == (name, kind)
        if t != 0x65375D5:
            continue
        room = display[int(k[-8:-6])]
        output = bytearray(b)
        exits = list(plains.chunks(b))[1]
        base = list(plains.chunks(v3))[1]
        for (j, prev), (off, ref) in zip(exits, base, strict=True):
            assert j == off and prev[:4] + prev[16:20] == ref[:4] + ref[16:20]
            dest = display[ref[17]]
            # GU tests Y +/- half the height. Use V3's terrain-adjusted
            # positions and radii for all ordinary passages.
            new = DECK if (room, dest) == (7, 11) else geometry(ref)
            put("<3f", output, j + 4, *new[:3])
            put("<ff", output, j + 20, *new[3:])
            report[f"{room}->{dest}"] = dict(r9=geometry(prev), installed=new)
        changes[idx] = bytes(output)
    assert len(changes) == 12 and len(report) == 39
    return plains.repack(raw, rows, changes), report


def build10():
    parts, meta = load9()
    original = parts[MAP]
    parts[MAP], zones = repair(original)
    writezip(DELTA10, {MAP: parts[MAP]})
    writezip(PATCH10, parts)
    writezip(UNDO10, {MAP: original})
    meta["files"][MAP].update(size=len(parts[MAP]), sha256=sha(parts[MAP]))
    meta.update(
        revision=10,
        previous=BASE9,
        delta=sha(DELTA10.read_bytes()),
        sha256=sha(PATCH10.read_bytes()),
        r10=dict(
            zones=zones,
            geometry=["center_x", "center_y", "center_z", "radius", "height"],
            rollback=sha(UNDO10.read_bytes()),
        ),
    )
    (R10 / "build.json").write_text(json.dumps(meta, indent=2) + "\n")
    for p in (DELTA10, PATCH10, UNDO10):
        print(p.name, p.stat().st_size, sha(p.read_bytes()))


if __name__ == "__main__":
    build10()
