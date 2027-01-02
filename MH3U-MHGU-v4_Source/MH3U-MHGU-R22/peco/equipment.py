"""Append Qurupeco item, forge, weapon, armor and Notes records to the final V3 tables."""

from scan import *
from spec import *
import hunt

TUNDRA = "mhgu_de/tundra.bin"
ITEMS = (484, 486, 492, 494, 488, None)


def recipe(req):
    assert len(req) == len(set(k for k, v in req)) == 4 and all(
        SCALE <= k < SCRAP and 1 <= v <= 5 for k, v in req
    )
    return b"".join(
        pk("<HBB", item, ct, 2 if j == 0 else 0) for j, (item, ct) in enumerate(req)
    ) + pk("<8H", 0, 0, SCRAP, 2, 0, 0, 0, 0)


def make():
    db = C.defaultdict(dict)
    for k, i, n, h, d in old_tables():
        db[k][i] = (n, h, d)

    def end(k):
        return max(i + n for i, (n, h, d) in db[k].items())

    def previous(key):
        for i, (n, h, d) in sorted(db["table\\" + key].items()):
            r = len(d) // n
            for j in range(n):
                yield i + j, bytearray(d[j * r : j * r + r])

    tr = []
    tx = []

    def table_row(key, payload):
        k = "table\\" + key
        i = end(k)
        _, h, _ = db[k][max(db[k])]
        assert len(payload) % up("<H", h, 26)[0] == 0
        tr.append((k, i, h, bytes(payload)))
        return i

    src = [messages(k) for k in list(hunt.TEXT)[:5]]
    src.extend(src[:1] * 2)

    def strings(k, get):
        start = end("GMD/" + k)
        rows = [get(m, j) for j, m in enumerate(src)]
        assert len({len(v) for v in rows}) == 1
        texts = [
            s.replace("\r\n", "\n").replace("\n", "\r\n") for row in rows for s in row
        ]
        assert not any("\ufffd" in s or "\0" in s or not s.strip() for s in texts)
        tx.append((k, start, None, texts))
        return start

    cafe = rodata()
    olditems = dict(previous("itemData"))
    mats = []
    for j, (id3, icon, price) in enumerate(
        zip(ITEMS, [11, 11, 13, 22, 10, 49], [2180, 2430, 4800, 2650, 2960, 30])
    ):
        r = bytearray(olditems[3315 if id3 is None else 3311])
        num = SCALE + j
        put("<I", r, 0, num)
        put("<H", r, 7, num + 1)
        r[16] = icon
        r[17] = cafe[0x1178 + id3 * 20 + 5] if id3 else 3
        put("<II", r, 19, price, 10 * price)
        mats.append(r)
    assert table_row("itemData", b"".join(mats)) == SCALE
    assert (
        strings(
            "itemData",
            lambda m, j: (
                [m[k][n] for n in ITEMS[:-1] for k in ("Item00", "ItemDetail")]
                + [
                    "Qurupeco Scrap+",
                    "Feather trimmings from forging\nQurupeco equipment.",
                ]
            ),
        )
        == 2 * SCALE
    )
    arm = []
    skills = gmd_strings(table("eng/arc/resident_eng.arc")["skillTypeData_eng"])[::2]
    for j in range(2):
        d = dict(previous("armorSeriesData"))[1418 + j]
        assert all(cafe[o - 60 * 24 + j * 24 + 2] == 92 + j for k, i, o in ARM)
        put("<IH", d, 0, 1420 + j, 1420 + j)
        put("<H", d, 11, MODELS[j])
        put("<I", d, 17, 7200)
        put("<5b", d, 23, 2, -1, 0, -3, 1)
        d[28:103] = bytes(75)
        for part in range(5):
            for h, (skill, pts) in enumerate(
                [("Wide-Range", 3), ("Maestro", 2), ("Fire Res", 2), ("Ice Res", -2)]
            ):
                put("<Hb", d, 28 + 15 * part + 3 * h, skills.index(skill), pts)
        d[103] = 7
        d[106] = 100 if not j else 60
        arm.append(d)
    assert table_row("armorSeriesData", b"".join(arm)) == 1420
    assert (
        strings(
            "armorSeriesData",
            lambda m, j: [
                m[k + s][ix + a]
                for a in (0, 1)
                for s in ("", "_Exp")
                for k, ix, _ in ARM
            ],
        )
        == 14200
    )
    for j, req in enumerate(
        [
            [(SCALE, 2), (FEATHER, 2), (BEAK, 1), (SAC, 1)],
            [(SCALE, 3), (FEATHER, 1), (FLINT, 1), (SAC, 2)],
            [(FEATHER, 2), (FLINT, 2), (SAC, 1), (SCALE, 2)],
            [(SCALE, 2), (FEATHER, 2), (SAC, 1), (FLINT, 1)],
            [(SCALE, 2), (SAC, 1), (FEATHER, 1), (FLINT, 2)],
        ]
    ):
        table_row(f"armorCreateA{j:02}", pk("<HH", 1420, 1421) + bytes(6) + recipe(req))
    ups = []
    for _, d in list(previous("armorProcessA00"))[-6:]:
        assert up("<5H", d) == (1418, 1419, 0, 0, len(ups) + 2)
        put("<HH", d, 0, 1420, 1421)
        put("<HB", d, 13, [SCALE, FEATHER, FLINT, SAC, BEAK, BEAK][len(ups)], 1)
        ups.append(d)
    assert len(ups) == 6 and all(r[104] + r[105] == len(ups) + 1 for r in arm)
    table_row("armorProcessA00", b"".join(ups))
    weapons = []
    for n, (key, ix, o, model, slot) in WEAPONS.items():
        assert cafe[o + ix * (100 if n in (4, 10) else 28)] == model
        nn = f"{n:02}"
        b, l, m = ["weapon" + nn + s + "Data" for s in ("Base", "Level", "Msg")]
        no = LAST[n]
        lid = end("table\\" + l)
        old, x = list(previous(b))[-1]
        assert old == no - 1 and x[9:11] == bytes([1, 0])
        put("<IH", x, 0, no, slot)
        x[11] = 7
        put("<I", x, 12, 62500)
        seq = max(up("<H", d, len(d) - 14)[0] for _, d in previous(b)) + 1
        x[-14:] = pk("<H", seq) + bytes(12)
        y = next(d for _, d in previous(l) if d[4] == old and d[5] == 1)
        put("<IBB", y, 0, lid, no, 1)
        if n not in (4, 10):
            x[17] = 1
            atk, elem = {
                1: (255, 26),
                2: (270, 24),
                8: (265, 28),
                9: (260, 26),
                12: (265, 25),
            }[n]
            put("<HBBH", y, 8, atk, 0, 10, elem)
        else:
            put("<H", y, 6, 260)
            if n == 10:
                x[17] = 1
        assert (
            table_row(b, x) == no
            and table_row(l, y) == lid
            and table_row(m, pk("<I", no)) == no
        )
        req = [
            (FLINT if n in (1, 2, 8, 9) else FEATHER, 3),
            (SCALE, 3),
            (BEAK, 1),
            (SAC, 2),
        ]
        table_row("weaponCreateW" + nn, pk("<HHH", 1, no, 0) + recipe(req))
        table_row("weaponProcessW" + nn, pk("<HH", no, 1) + bytes(28))
        assert (
            strings(m, lambda lang, j: [lang[key][ix], lang[key + "_Exp"][ix]] * 3)
            == no * 6
        )
        weapons.append(dict(weapon=src[0][key][ix], class_id=n, id=no, model=slot))
    assert (
        strings("monsterName", lambda m, j: [(["Qurupeco"] * 5 + ["彩鳥", "彩鸟"])[j]])
        == NAME
    )
    assert strings("HN_MonsterListMsg", lambda m, j: [m["HNote"][28]]) == NOTE
    before = mod(TUNDRA)
    out = serialize.pack(
        before, [("TBLA", serialize.block(tr)), ("TXTA", serialize.block(tx, True))]
    )
    assert list(catalog.sections(out))[:-2] == list(catalog.sections(before))
    records = list(catalog.tables(out))[-len(tr) - len(tx) :]
    for (k, i, n, h, d), (a, b, _, v) in zip(records, tr + tx):
        assert (k, i, d) == (("GMD/" + a if type(v) == list else a), b, v)
    upgrades = next(d for k, i, n, h, d in records if k.endswith("armorProcessA00"))
    for j in range(6):
        assert up("<5H", upgrades, j * 38) == (1420, 1421, 0, 0, 2 + j)
        assert SCALE <= up("<H", upgrades, j * 38 + 13)[0] < SCRAP
    print("PASS direct forge recipes and armor upgrade levels 2 through 7")
    free = (
        0x1C0000
        - sum(len(prior(p)) for p in files if p.endswith(".bin"))
        + len(before)
        - len(out)
    )
    assert free >= 0
    return out, dict(
        weapons=weapons,
        items=tx[0][3][:12:2],
        armor=[tx[1][3][i : i + 5] for i in (0, 10)],
        free=free,
    )


if __name__ == "__main__":
    print(make()[1])
