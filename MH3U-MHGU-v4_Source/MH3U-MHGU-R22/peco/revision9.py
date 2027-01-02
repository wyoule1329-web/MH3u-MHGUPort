"""Qurupeco R9. Fit the throat fold, restore the solo board icon and update the shared stage."""

from revision8 import *
import plains_r9 as plains

BASE8 = "33680bb1a86f93c5e26d7012d43f05f0172b853d08b82b95ea6205b2d6f03b5a"
R9 = OUT / "Qurupeco-R9"
PATCH9 = R9 / "Qurupeco-G1-R9-V3-patch.zip"
DELTA9 = R9 / "Qurupeco-G1-R8-to-R9.zip"

# Quantized bind offsets, local joint palette and weights in ten-thousandths.
# Fit the two narrow rings in the throat to the surrounding skin across
# R8 poses. Keep the full sac as the target when its driver expands.
# Each centreline vertex is mirrored in UV space. Update the copies together.
FITS = {
    (26, 100): ((0, -109, -99), (33, 43, 44, 18), (4198, 1007, 4418, 377)),
    (27, 101): ((0, 28, 131), (33, 43, 44, 34), (0, 6542, 2023, 1435)),
    (14, -92): ((-25, -90, -93), (33, 43, 44, 18), (4294, 1049, 4366, 291)),
    (15, -91): ((-6, -2, 149), (33, 43, 44, 34), (0, 6742, 1815, 1443)),
    (8, -86): ((-2, -110, -36), (33, 43, 44, 18), (5105, 875, 3541, 479)),
    (6, -90): ((-37, -5, 169), (33, 43, 44, 34), (0, 6778, 1548, 1674)),
    (18, 72, 78, 106): ((0, -40, -94), (34, 35, 36, 43), (2179, 4782, 0, 3039)),
    (1, 71, -79, -107): ((22, -14, -68), (34, 35, 36, 43), (2354, 4970, 0, 2676)),
}


def throat(raw):
    out = bytearray(raw)
    m = tm.parse(raw)
    pair = [s for s in m["mesh_list"] if s["group"] in (4, 5)]
    assert len(pair) == 2
    for s in pair:
        assert (s["stride"], s["numVertices"], s["weights"]) == (28, 146, 4)
        start = m["offsets"]["vb"] + s["streamOff"] + s["vertexStart"] * 28
        for indices, (delta, bones, parts) in FITS.items():
            assert sum(parts) == 10000
            order = sorted(range(4), key=lambda j: -parts[j])
            ids = [bones[j] for j in order]
            weights = [parts[j] / 10000 for j in order]
            if not weights[3]:
                ids[3] = ids[0]
            for i in indices:
                p = start + abs(i) * 28
                x, y, z = up("<3h", raw, p)
                dx, dy, dz = delta
                put(
                    "<4h",
                    out,
                    p,
                    x + (dx if i >= 0 else -dx),
                    y + dy,
                    z + dz,
                    round(weights[0] * 32767),
                )
                put("<4B", out, p + 16, *ids)
                put("<2e", out, p + 24, *weights[1:3])
    return bytes(out)


def load8():
    with archive(PATCH8, BASE8) as z:
        parts = {k: z.read(k) for k in z.namelist()}
    meta = json.loads((R8 / "build.json").read_text())
    assert len(parts) == 44 and all(
        sha(b) == meta["files"][k]["sha256"] for k, b in parts.items()
    )
    return parts, meta


def build9():
    parts, meta = load8()
    rows = readarc(parts[ACTOR])[1]
    rows[4] = (*rows[4][:2], throat(rows[4][2]))
    parts[ACTOR] = arc(rows)
    q = readarc(parts[QUEST])[1]
    d = bytearray(parts[DATA])
    assert q[18][2] == d and d[215] == 1 and up("<H", d, 113) == (1,)
    d[215] = 0
    parts[DATA] = bytes(d)
    q[18] = (*q[18][:2], parts[DATA])
    parts[QUEST] = arc(q)
    parts[plains.MAP], zones = plains.updated()
    update = {k: parts[k] for k in (ACTOR, DATA, QUEST, plains.MAP)}
    for k, b in update.items():
        meta["files"].setdefault(k, {"replace": True}).update(
            size=len(b), sha256=sha(b)
        )
    writezip(DELTA9, update)
    writezip(PATCH9, parts)
    meta.update(
        revision=9,
        previous=BASE8,
        delta=sha(DELTA9.read_bytes()),
        sha256=sha(PATCH9.read_bytes()),
        r9=dict(
            display_areas=plains.DISPLAY,
            zones=zones,
            wall=7,
            throat_groups=[4, 5],
            board_icons=["Qurupeco"],
        ),
    )
    (R9 / "build.json").write_text(json.dumps(meta, indent=2) + "\n")
    for p, k in [(DELTA9, "delta"), (PATCH9, "sha256")]:
        print(p.name, p.stat().st_size, meta[k])


if __name__ == "__main__":
    build9()
