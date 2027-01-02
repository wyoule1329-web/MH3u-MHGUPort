"""Isolate both Qurupeco throats from the live Kut-Ku ear rotations in MHGU."""

import json

import numpy as np
import revision17 as r17
from scan import OUT, arc, archive, clips, lm, readarc, sha, tm, up, writezip

BASE17 = "f2871d43d122c54a6a66e3bbf683a8d991dd0cc3003c58b58d344dda6c437b68"
R18 = OUT / "Qurupeco-R18"
FULL = R18 / "Qurupeco-R18-Complete-V3-Patch.zip"
UPDATE = R18 / "Qurupeco-R17-to-R18-Neck-Fix.zip"
UNDO = R18 / "Restore-R17-Qurupecos.zip"
ACTORS = (r17.ACTOR, r17.CRIMSON)
# The host rewrites 132-134. After the R3/R5 bill corrections, the three
# skull flare helpers are unweighted leaves. Keep 134 there. Swap logical
# IDs only, so neither the physical rig nor any animation sample moves.
RENAME = {132: 135, 133: 136, 135: 132, 136: 133}
HOST = (132, 133, 134)
INERT = (40, 41, 39)


def load17():
    info = json.loads((r17.R17 / "build.json").read_text())
    assert info["revision"] == 17 and info["sha256"] == BASE17
    with archive(r17.FULL, BASE17) as z:
        before = {k: z.read(k) for k in z.namelist()}
    assert len(before) == 97 and set(before) == set(info["files"])
    assert all(sha(v) == info["files"][k]["sha256"] for k, v in before.items())
    return before, info


def skeleton(blob):
    model = tm.parse(blob)
    bones = model["bone_list"]
    assert model["bones"] == 45 and tuple(
        model["remap"][k] for k in (132, 133, 134, 135, 136)
    ) == (33, 43, 39, 40, 41)
    assert all(bones[j]["parent"] == 37 for j in INERT)
    assert not set(INERT).intersection(b["parent"] for b in bones)
    # Check every vertex index, even zero-weight channels, broken parts,
    # the second throat and the hidden proxy geometry.
    for part in model["mesh_list"]:
        assert part["stride"] == 28
        pos = part["streamOff"] + 28 * part["vertexStart"]
        indices = np.frombuffer(
            model["vb"], "u1", 28 * part["numVertices"], pos
        ).reshape(-1, 28)[:, 16:20]
        assert not np.isin(indices, INERT).any()
    result = bytearray(blob)
    offset = model["offsets"]["bones"]
    table = offset + model["bones"] * 152
    for src, dst in RENAME.items():
        slot = model["remap"][src]
        assert blob[offset + 24 * slot] == src and blob[table + src] == slot
        result[offset + 24 * slot] = dst
        result[table + dst] = slot
    return bytes(result)


def bank(data):
    # Headers may share a track table. Always read the original byte.
    result = bytearray(data)
    for off in clips(data, "<"):
        if not off:
            continue
        p, n = up("<II", data, off)
        for desc in range(p, p + n * 36, 36):
            key = data[desc + 3]
            if key in RENAME:
                result[desc + 3] = RENAME[key]
    return bytes(result)


def repair(blob):
    rows = readarc(blob)[1]
    assert len(rows) == 546 + rows[-1][2].startswith(b"EAN") and lm(rows) == [
        (k, d) for k, _, d in rows[6:10]
    ]
    for i, convert in [(4, skeleton), *[(n, bank) for n in range(6, 10)]]:
        rows[i] = (*rows[i][:2], convert(rows[i][2]))
    return arc(rows)


def assemble():
    before, info = load17()
    edits = {k: repair(before[k]) for k in ACTORS}
    for dest, files in [
        (FULL, before | edits),
        (UPDATE, edits),
        (UNDO, {k: before[k] for k in ACTORS}),
    ]:
        writezip(dest, files)
        print(dest.name, dest.stat().st_size, sha(dest.read_bytes()), flush=True)
    for k, v in edits.items():
        info["files"][k].update(size=len(v), sha256=sha(v))
    info.update(
        revision=18,
        previous=BASE17,
        sha256=sha(FULL.read_bytes()),
        delta=sha(UPDATE.read_bytes()),
        rollback=sha(UNDO.read_bytes()),
        r18={
            "changed": list(ACTORS),
            "quests": [11165, 11166],
            "joint_ids": RENAME,
            "host_writes": HOST,
            "unweighted_targets": INERT,
        },
    )
    (R18 / "build.json").write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    assemble()
