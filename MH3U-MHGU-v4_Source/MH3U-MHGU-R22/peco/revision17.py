"""R17 repair for regular Qurupeco, quest 11165. Rebuild from pinned R16."""

import json

import numpy as np
import revision14 as fit
import revision16 as r16
import verify_r3
from crimson import ACTOR as CRIMSON
from revision9 import ACTOR, DATA, LINK, QUEST
from scan import NX, OUT, Q, arc, archive, lm, pe, pk, readarc, sha, tm, up, writezip

BASE16 = "9d97f34dbf8bcb0ad9dc9b91f680c5a76e72a751f6ddb258def9aedab6702bc1"
R17 = OUT / "Qurupeco-R17"
FULL = R17 / "Qurupeco-R17-Complete-V3-Patch.zip"
UPDATE = R17 / "Qurupeco-R16-to-R17.zip"
UNDO = R17 / "Restore-R16-Regular-Qurupeco.zip"
PERCENT = 135
SIZE_TABLE = 0


def load16():
    with archive(r16.FULL, BASE16) as z:
        before = {k: z.read(k) for k in z.namelist()}
    meta = json.loads((r16.R16 / "build.json").read_text())
    assert meta["revision"] == 16 and meta["sha256"] == BASE16
    assert len(before) == 97 and all(
        sha(v) == meta["files"][k]["sha256"] for k, v in before.items()
    )
    return before, meta


def resize(before):
    # The 13-byte boss records start at 100. Change only the first boss's
    # u16 size and variation table. Table zero is GU's 100%-only roll.
    data = before[DATA]
    assert up("<I", data, 12) == (Q,) and up("<HBBBBBBBHBB", data, 100) == (
        8,
        0,
        0,
        1,
        68,
        81,
        84,
        2,
        125,
        5,
        3,
    )
    assert up("<H", data, 113) == (1,) and data[214:219] == bytes([252, 0, 0, 0, 0])
    result = data[:109] + pk("<HB", PERCENT, SIZE_TABLE) + data[112:]
    rows = readarc(before[QUEST])[1]
    # R8 inserted a guest spawn before the header. Match its path so a
    # future index change cannot send this update to another resource.
    (index,) = [
        j
        for j, (key, t, v) in enumerate(rows)
        if NX + key.replace(chr(92), "/") + ".ext" == DATA
    ]
    key, t, v = rows[index]
    assert data == v and any(v == before[LINK] for k, t, v in rows)
    rows[index] = (key, t, result)
    return {DATA: result, QUEST: arc(rows)}


def neck(before):
    rows = readarc(before[ACTOR])[1]
    reference = readarc(before[CRIMSON])[1]
    assert pe[0][0].endswith("em003_BM") and pe[1][0].endswith("em003_NM_MIRROR")
    # Use regular MH3U albedo coverage and gloss, decoding the two BC2
    # alpha planes separately. Preserve every RGB and BC5 normal block.
    fit.convert(rows, [0], pe[0][2], 20)
    fit.convert(rows, [2], pe[1][2], 0)
    # The R9 meshes share their throat rig, bind positions and animation
    # keys. Reuse the R14 fit, never the other monster's geometry or UVs.
    base = tm.parse(rows[4][2])
    other = tm.parse(reference[4][2])
    assert (
        base["bone_list"] == other["bone_list"] and base["invbind"] == other["invbind"]
    )
    assert [b for _, b in lm(rows)] == [b for _, b in lm(reference)]
    fixed = fit.throat(rows[4][2])
    new = tm.parse(fixed)
    for group in (4, 5):
        a, b, c = [verify_r3.vertices(m, group) for m in (base, new, other)]
        assert np.array_equal(a[:, :6], c[:, :6])
        assert np.array_equal(a[:, 8:16], b[:, 8:16])
        assert np.array_equal(a[:, 20:24], b[:, 20:24])
        sel = [6, 7, 16, 17, 18, 19, 24, 25, 26, 27]
        assert np.array_equal(b[:, sel], c[:, sel])
    rows[4] = (*rows[4][:2], fixed)
    return arc(rows)


def assemble():
    before, info = load16()
    changes = resize(before)
    changes[ACTOR] = neck(before)
    for path, parts in [
        (FULL, before | changes),
        (UPDATE, changes),
        (UNDO, {k: before[k] for k in changes}),
    ]:
        writezip(path, parts)
        print(path.name, path.stat().st_size, sha(path.read_bytes()), flush=True)
    for k, v in changes.items():
        info["files"][k].update(size=len(v), sha256=sha(v))
    info.update(
        revision=17,
        previous=BASE16,
        sha256=sha(FULL.read_bytes()),
        delta=sha(UPDATE.read_bytes()),
        rollback=sha(UNDO.read_bytes()),
        r17={
            "quest": Q,
            "size_percent": PERCENT,
            "size_table": SIZE_TABLE,
            "neck_groups": [4, 5],
            "changed": sorted(changes),
        },
    )
    (R17 / "build.json").write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    assemble()
