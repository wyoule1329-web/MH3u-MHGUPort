"""Repair High Rank helmet visibility, names and smithy progression over R21."""

import json
from itertools import accumulate
from struct import pack_into, unpack_from

import board_r21 as board
import hr_gear as gear
import models
from base import (
    NX,
    OUT,
    arc,
    archive,
    catalog,
    files,
    prior,
    serialize,
    sha,
    table,
    writezip,
)
from hr_data import HUNTS
from scan import one, readarc

DEST = OUT / "MH3U-High-Rank-R22"
DIGEST = "837ca800890e28a6fef5ea34f7f362ec8589a20583e21be654e6b32b88f7aed4"
UPDATE = DEST / "MH3U-R21-to-R22-Armor.zip"
FULL = DEST / "MH3U-R22-Complete-V3-Patch.zip"
UNDO = DEST / "Restore-R21-Armor.zip"
DB = NX + gear.TUNDRA
XFS = models.regear.XFS
# The first series in each pair is Blademaster. GU and V3 store the
# corresponding Gunner records immediately after them.
BASE = {
    497: (307, "Kut-Ku S"),
    499: (307, "Kut-Ku S"),
    513: (264, "Jaggi S"),
    515: (264, "Jaggi S"),
    517: (327, "Ludroth S"),
    519: (722, "Barroth"),
    284: (375, "Khezu S"),
    288: (375, "Khezu S"),
    290: (728, "Barioth"),
    294: (410, "Uragaan S"),
    296: (452, "Lagiacrus S"),
    269: (1357, "Dah'ren Mohran (V3)"),
}
# Model slots, independent of series numbers. Each tuple supplies male
# and female visibility references. Preserve the hunter's hair on open
# crowns. For built-in manes, avoid displaying a second layer of hair.
PROFILES = {
    497: (40, 91),
    498: (3, 91),
    499: (40, 91),
    500: (3, 91),
    513: (470, 470),
    # Some long styles extend above male V3 474 and 541/542. Use GU 3
    # to retain the base hair layer while tucking those styles under the hat.
    514: (3, 474),
    515: (3, 541),
    516: (3, 542),
    517: (14, 14),
    518: (15, 15),
    519: (31, 31),
    520: (32, 32),
    284: (91, 91),
    285: (91, 91),
    288: (91, 91),
    289: (91, 91),
    290: (45, 45),
    291: (46, 46),
    294: (47, 47),
    295: (48, 48),
    # Closed male helm vs. exposed lower face on the cap. Female
    # versions have their own hair and cover the ears.
    296: (39, 484),
    297: (40, 485),
    # V3 female 55 inherits the closed male mask despite being a band.
    269: (55, 91),
    270: (56, 91),
}


def helmet(g, slot):
    return models.armor(g, slot, "helm")


def masks(d):
    assert len(d) == 1097 and b"mDispFlag0" in d and b"mDispFlag1" in d
    assert unpack_from("<I", d, 453) == (32,)
    rows = []
    for j in range(32):
        a, h, b, f = unpack_from("<IHIH", d, 465 + 20 * j)
        assert a == b == 1
        rows.append((h, f))
    return rows


def helmets(before):
    assert set(PROFILES) == {h.slot + j for h in HUNTS for j in (0, 1)}
    changed = {}
    for slot, refs in PROFILES.items():
        for g, ref in zip("mf", refs, strict=True):
            path = NX + helmet(g, slot)
            rows = readarc(before[path])[1]
            old = one(rows, XFS)
            assert masks(old) == [(0xFC00, 0xFFFF)] * 32
            controls = one(readarc(gear.get(helmet(g, ref)))[1], XFS)
            d = bytearray(old)
            for j, (hair, face) in enumerate(masks(controls)):
                pack_into("<H", d, 469 + 20 * j, hair)
                pack_into("<H", d, 475 + 20 * j, face)
            assert masks(d) == masks(controls)
            if d != old:
                changed[path] = arc(
                    [(k, t, bytes(d) if t == XFS else raw) for k, t, raw in rows]
                )
    return changed


def reference(native, i):
    if i < 1287:
        row = native[8 + 127 * i : 8 + 127 * (i + 1)]
    else:
        [(base, _, _, data)] = [
            r for r in gear.db()["table\\armorSeriesData"] if r[0] <= i < r[0] + r[1]
        ]
        row = data[(i - base) * 127 : (i - base + 1) * 127]
    assert unpack_from("<I", row) == (i,) and len(row) == 127
    return row


def defense(raw, report):
    a = bytearray(raw)
    db = table("loc/arc/resident.arc")
    growth = db["armorBuildData"]
    for ix, h in enumerate(HUNTS):
        base, title = BASE[h.slot]
        for j in range(2):
            n = ix * 2 + j
            off = n * 127
            assert unpack_from("<H", a, off + 11) == (h.slot + j,)
            ref = reference(db["armorSeriesData"], base + j)
            a[off + 104 : off + 108] = ref[104:108]
            cap, extra, value, curve = ref[104:108]
            start = 8 + curve * 20
            adds = growth[start : start + cap + extra - 1]
            assert len(adds) == cap + extra - 1 and all(adds)
            assert report[n]["id"] == 1424 + n
            report[n].update(
                counterpart=title,
                reference=base + j,
                defense=value,
                curve=curve,
                cap=cap,
                levels=list(accumulate(adds, initial=value)),
            )
    return bytes(a)


def upgrades(raw, report):
    # Retain all existing costs. Follow the late sphere tiers of the V3
    # twelve- and ten-level families and keep each hunt's own materials.
    assert len(raw) == 72 * 38
    buf = bytearray()
    for ix, h in enumerate(HUNTS):
        rows = raw[ix * 228 : (ix + 1) * 228]
        buf += rows
        maximum = len(report[2 * ix]["levels"])
        assert maximum == len(report[2 * ix + 1]["levels"])
        spheres = {12: [350, 350, 350, 351, 352], 10: [352, 352, 352]}[maximum]
        for j, sphere in enumerate(spheres):
            row = bytearray(rows[38 * (j % 3) : 38 * (j % 3 + 1)])
            assert unpack_from("<HH", row) == (1424 + 2 * ix, 1425 + 2 * ix)
            pack_into("<HH", row, 8, j + 8, sphere)
            buf += row
    return bytes(buf)


def update_db(raw, stats):
    old = gear.get(gear.TUNDRA)
    assert list(catalog.sections(raw))[:-2] == list(catalog.sections(old))
    extra = list(catalog.tables(raw))[len(list(catalog.tables(old))) :]
    data = [(k, i, h, d) for k, i, n, h, d in extra if k.startswith("table\\")]
    texts = [(k[4:], i, None, d) for k, i, n, h, d in extra if k.startswith("GMD/")]

    def pack():
        return serialize.pack(
            old,
            [("TBLA", serialize.block(data)), ("TXTA", serialize.block(texts, True))],
        )

    assert pack() == raw
    key, i, h, d = data[1]
    assert (key, i) == ("table\\armorSeriesData", 1424)
    data[1] = (key, i, h, defense(d, stats["armor"]))
    key, i, h, d = data.pop()
    assert (key, i) == ("table\\armorProcessA00", 5607)
    rows = upgrades(d, stats["armor"])
    # Each matching entry is appended in order by gear_tables_loaded.
    # tbl_append has 4096 bytes of scratch including 64 bytes of padding.
    # Split between complete pairs, with chained base counts.
    split = sum(len(r["levels"]) - 1 for r in stats["armor"][:12:2])
    data.extend(
        [(key, i, h, rows[: split * 38]), (key, i + split, h, rows[split * 38 :])]
    )
    assert all(0 < len(payload) <= 4096 - 64 for _, _, _, payload in data)
    key, i, h, names = texts[1]
    assert (key, i, len(names)) == ("armorSeriesData", 14240, 1680)
    fixed = [v.removeprefix("HR ") if j % 10 < 5 else v for j, v in enumerate(names)]
    assert sum(x != y for x, y in zip(names, fixed, strict=True)) == 210
    texts[1] = (key, i, h, fixed)
    out = pack()
    stats["free"] = (
        0x1C0000
        - sum(len(prior(k)) for k in files if k.endswith(".bin") and k != DB)
        - len(out)
    )
    stats["upgrade_pairs"] = len(rows) // 38
    assert stats["free"] > 0
    return out


def checker(info, undo):
    original = (board.DEST / "Check-R21.html").read_text()
    head, rest = original.split("const spec = ", 1)
    spec, n = json.JSONDecoder().raw_decode(rest)
    spec["expected"] = {k: v["sha256"] for k, v in info["files"].items()}
    spec["earlier"] = {k: sha(v) for k, v in undo.items()}
    tail = (
        rest[n:]
        .replace("complete R21", "complete R22")
        .replace("matching R20", "matching R21")
    )
    tail = tail.replace(
        "look for Noisy Neighbor just after the Kut-Ku quests at Village 7★ or Hub 4★",
        "check the smithy for 50 starting defense on Gigginox Helm S once unlocked",
    )
    (DEST / "Check-R22.html").write_text(
        head.replace("R21", "R22")
        + "const spec = "
        + json.dumps(spec, separators=(",", ":"))
        + tail
    )


def build():
    with archive(board.FULL, DIGEST) as z:
        before = {k: z.read(k) for k in z.namelist()}
    info = json.loads((board.DEST / "build.json").read_text())
    assert info["revision"] == 21 and info["sha256"] == DIGEST and len(before) == 577
    assert all(sha(d) == info["files"][k]["sha256"] for k, d in before.items())
    delta = helmets(before)
    delta[DB] = update_db(before[DB], info["gear"])
    undo = {k: before[k] for k in delta}
    for path, parts in [(UPDATE, delta), (UNDO, undo), (FULL, before | delta)]:
        writezip(path, parts)
        print(
            path.name,
            len(parts),
            path.stat().st_size,
            sha(path.read_bytes()),
            flush=True,
        )
    info.update(
        revision=22,
        previous=DIGEST,
        sha256=sha(FULL.read_bytes()),
        delta=sha(UPDATE.read_bytes()),
        rollback=sha(UNDO.read_bytes()),
    )
    for k, d in delta.items():
        info["files"][k].update(sha256=sha(d), size=len(d))
    (DEST / "build.json").write_text(
        json.dumps(info, indent=2, ensure_ascii=False) + "\n"
    )
    checker(info, undo)


if __name__ == "__main__":
    build()
