"""Cafe em003 skeletal motion -> em008 engine slots. Keep the NX event clocks."""

from scan import *
import motion, numpy as np, nxmodel
from collections import Counter

# Source IDs are bank * 100 + slot. These are pose matches, not matching numeric IDs.
# Slots 0/14-15, 18-20 and most of bank 3 share lengths to within two frames.
MAP = [
    {
        1: 1,
        2: 2,
        3: 7,
        4: 7,
        5: 6,
        6: 8,
        9: 10,
        10: 11,
        11: 12,
        12: 13,
        13: 14,
        14: 17,
        15: 18,
        18: 23,
        19: 24,
        20: 25,
        21: 19,
        22: 37,
        23: 38,
        24: 42,
        25: 37,
        26: 27,
        27: 38,
        28: 28,
        29: 37,
        30: 38,
        101: 230,
        102: 42,
        103: 50,
        104: 5,
        105: 19,
        106: 206,
        112: 1,
        113: 231,
        114: 227,
        115: 31,
        116: 207,
        117: 12,
        118: 13,
        128: 2,
    },
    {
        1: 41,
        4: 42,
        6: 28,
        7: 28,
        9: 37,
        10: 38,
        14: 27,
        15: 38,
        16: 42,
        17: 45,
        19: 46,
        22: 54,
        23: 56,
        24: 68,
        25: 64,
        26: 28,
        31: 28,
        37: 45,
        38: 66,
        97: 1,
        101: 42,
        102: 61,
        104: 66,
        105: 68,
        106: 225,
    },
    {
        1: 5,
        2: 210,
        3: 227,
        4: 208,
        5: 207,
        6: 217,
        7: 209,
        9: 200,
        12: 47,
        17: 204,
        18: 202,
        19: 221,
        20: 214,
        21: 222,
        22: 223,
        23: 208,
        24: 235,
        34: 213,
        35: 212,
        36: 211,
        37: 205,
        40: 203,
        42: 210,
        46: 214,
        48: 225,
        49: 215,
        50: 217,
    },
    {
        1: 100,
        2: 101,
        3: 102,
        4: 103,
        5: 104,
        6: 105,
        7: 106,
        8: 107,
        9: 108,
        10: 112,
        11: 113,
        12: 114,
        13: 115,
        14: 116,
        16: 124,
        17: 125,
        18: 127,
        19: 128,
        20: 130,
        23: 122,
        24: 117,
        25: 117,
        26: 233,
        28: 219,
        29: 131,
        101: 232,
        102: 117,
        103: 130,
    },
]
# Normal call, response and recovery. Include the two-part flint display.
CHAINS = {
    (2, 1): [5, 200, 201],
    (2, 17): [203, 218, 220],
    (2, 18): [202, 204, 201],
    (2, 7): [209, 210],
    (2, 40): [203, 205],
    (2, 24): [235, 237],
}


def build_banks():
    from timing import timeline

    src = motion.alltracks()
    m = tm.parse(nxmodel.port(pe[3][2], flip=True))
    assert m["bones"] == 45 and len(src) == 97
    repl = {}
    report = []
    for bank, (key, d) in enumerate(lm(ku)):
        off = clips(d, "<")
        assert set(MAP[bank]) == {i for i, h in enumerate(off) if h}
        out = bytearray(d[: up("<I", d, min(h for h in off if h))[0]])
        for i, h in enumerate(off):
            if not h:
                continue
            p, n, g, loop = up("<4I", d, h)
            ids = CHAINS.get((bank, i), [MAP[bank][i]])
            q, r, u, f = src[ids[0]]
            oldloop = up(">I", q, clips(q, ">")[ids[0] % 100] + 12)[0]
            tracks = [
                motion.rawtrack(d, a)
                for a in range(p, p + 36 * n, 36)
                if d[a + 3] == 255
            ]
            # Avoid historical stage-specific special cases in timing.timeline.
            plan = timeline((-1, i), ids, src, g, loop, d, None)
            tracks.append(
                (
                    bytearray(pk("<4Bf2I4fI", 2, 0, 0, 0, 1.0, 0, 0, 0, 0, 0, 1, 0)),
                    b"",
                    b"",
                )
            )
            indices = sorted(
                (j for j in range(r, r + 36 * u, 36) if q[j] != 255),
                key=lambda j: (m["remap"][q[j]], q[j + 2]),
            )
            assert len(indices) > 40 and q[indices[0]] == 0
            for a in indices:
                assert m["remap"][q[a]] < 45
                tracks.append(
                    motion.bake(q, a, f, g, oldloop, loop, plan=plan, sourcebank=src)
                )
            motion.packbank(out, h, d, tracks)
            report.append([bank, i, ids, g, len(indices)])
        repl[key] = bytes(out)
        print("Converted", bank, len(out), flush=True)
    return repl, report


if __name__ == "__main__":
    import json

    r, t = build_banks()
    for i, b in enumerate(r.values()):
        (ROOT / f"work/peco/bank{i}").write_bytes(b)
    (ROOT / "work/peco/banks.json").write_text(json.dumps(t))
