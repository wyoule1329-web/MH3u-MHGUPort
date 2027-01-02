"""Add the em051 branch without changing existing IDs, recipes or text."""

from scan import *
import models, spec, equipment, hunt

CQ, CID, CNAME, CNOTE, CICON = 11166, 0xD08, 304, 269, 249
SHARD, WING, VOLT, TRIM = range(3322, 3326)
TABLE = NX + equipment.TUNDRA
ARMOR = (572, 573)
# Weapon class -> MH3U message index, source mesh, vacant GU mesh.
GEAR = {
    1: (106, 43, 67),
    2: (40, 28, 64),
    4: (32, 23, 30),
    8: (52, 21, 50),
    9: (85, 12, 52),
    10: (5, 31, 47),
    12: (19, 30, 43),
}
MATS = {SCALE: SHARD, FEATHER: FEATHER, BEAK: BEAK, FLINT: VOLT, SAC: WING, SCRAP: TRIM}


def gear():
    data = {}
    for gender in "mf":
        for j, dst in enumerate(ARMOR):
            for limb in models.PARTS:
                data[NX + models.armor(gender, dst, limb)] = models.piece(
                    gender, 157 + j, dst, limb, 342 + j
                )
    for n, (_, src, dst) in GEAR.items():
        assert not table("loc/arc/resident.arc")[f"pl_w{n:02}"][12 + 16 * dst]
        data[NX + models.weapon(n, dst)] = models.armament(n, src, dst)
    assert len(data) == 27 and not set(data) & (stock | files)
    return data


def tables(before):
    db = C.defaultdict(list)
    for p in sorted(files):
        if p.startswith(NX + "mhgu_de/") and p.endswith(".bin"):
            for k, i, n, h, d in catalog.tables(before if p == TABLE else prior(p)):
                db[k].append((i, n, h, d))
    tr, tx = [], []

    def top(k):
        return max(db[k], key=lambda z: z[0] + z[1])

    def last(key):
        return bytearray(top("table" + chr(92) + key)[3])

    def append(key, data):
        k = "table" + chr(92) + key
        i, n, h, _ = top(k)
        assert len(data) % up("<H", h, 26)[0] == 0
        tr.append((k, i + n, h, bytes(data)))
        return i + n

    langs = [messages(key) for key in list(hunt.TEXT)[:5]]
    langs.extend([langs[0]] * 2)

    def text(key, fn):
        i, n, _, _ = top("GMD/" + key)
        values = [
            x.replace("\r\n", "\n").replace("\n", "\r\n")
            for j, m in enumerate(langs)
            for x in fn(m, j)
        ]
        assert len(values) % 7 == 0 and all(
            s.strip() and "\0" not in s and "\ufffd" not in s for s in values
        )
        tx.append((key, i + n, None, values))
        return i + n

    raw = rodata()
    items = last("itemData")
    assert len(items) == 6 * 44
    srcids = (496, 498, 500)
    more = bytearray()
    for j, (slot, price) in enumerate([(0, 2250), (4, 3100), (3, 2900), (5, 30)]):
        d = items[44 * slot : 44 * (slot + 1)]
        put("<I", d, 0, SHARD + j)
        put("<H", d, 7, SHARD + j + 1)
        if j < 3:
            d[17] = raw[0x1178 + 20 * srcids[j] + 5]
        if j == 2:
            d[16] = 9
        put("<II", d, 19, price, 10 * price)
        more += d
    assert append("itemData", more) == SHARD
    assert (
        text(
            "itemData",
            lambda m, j: (
                [m[k][idx] for idx in srcids for k in ("Item00", "ItemDetail")]
                + [
                    "C.Peco Scrap+",
                    "Crimson feather trimmings from\nforging Qurupeco Z gear.",
                ]
            ),
        )
        == 2 * SHARD
    )
    skills = gmd_strings(table("eng/arc/resident_eng.arc")["skillTypeData_eng"])[::2]
    ar = last("armorSeriesData")
    assert len(ar) == 254
    for j, dst in enumerate(ARMOR):
        off = 127 * j
        assert all(raw[o - 58 * 24 + 24 * j + 2] == 157 + j for k, i, o in spec.ARM)
        put("<IH", ar, off, 1422 + j, 1422 + j)
        put("<H", ar, off + 11, dst)
        put("<I", ar, off + 17, 7900)
        put("<5b", ar, off + 23, 0, -1, 4, -4, 1)
        for a in range(5):
            for s, (name, v) in enumerate(
                [("Wide-Range", 3), ("Maestro", 2), ("Thunder Atk", 2), ("Ice Res", -2)]
            ):
                put("<Hb", ar, off + 28 + 15 * a + 3 * s, skills.index(name), v)
    assert append("armorSeriesData", ar) == 1422
    assert (
        text(
            "armorSeriesData",
            lambda m, j: [
                m[key + s][idx + 2 + a]
                for a in (0, 1)
                for s in ("", "_Exp")
                for key, idx, _ in spec.ARM
            ],
        )
        == 14220
    )

    def recipe(key, head):
        prior_row = last(key)
        off = len(head)
        assert len(prior_row) == off + 32
        prior_row[:off] = head
        for x in [0, 4, 8, 12, 20]:
            put("<H", prior_row, off + x, MATS[up("<H", prior_row, off + x)[0]])
        append(key, prior_row)

    for j in range(5):
        recipe(f"armorCreateA{j:02}", pk("<5H", 1422, 1423, 0, 0, 0))
    ups = last("armorProcessA00")
    for j in range(6):
        put("<HH", ups, 38 * j, 1422, 1423)
        put("<H", ups, 38 * j + 13, MATS[up("<H", ups, 38 * j + 13)[0]])
    assert append("armorProcessA00", ups) == 5601
    weapons = []
    for n, (ix, mesh, dst) in GEAR.items():
        key, _, off, _, _ = spec.WEAPONS[n]
        pos = off + ix * (100 if n in (4, 10) else 28)
        assert raw[pos] == mesh
        b, l, m = [f"weapon{n:02}" + k + "Data" for k in ("Base", "Level", "Msg")]
        x, y = last(b), last(l)
        bid = spec.LAST[n] + 1
        lid = up("<I", y)[0] + 1
        assert up("<I", x)[0] == bid - 1 and y[4:6] == bytes([bid - 1, 1])
        put("<IH", x, 0, bid, dst)
        put("<I", x, 12, 67500)
        put("<H", x, len(x) - 14, up("<H", x, len(x) - 14)[0] + 1)
        if n == 4:
            # Use the GU Usurper's Tremor ammunition and recoil profile.
            stocklevel = table("loc/arc/resident.arc")[l][8:]
            y = bytearray(
                next(
                    stocklevel[i : i + 100]
                    for i in range(0, len(stocklevel), 100)
                    if stocklevel[i + 4 : i + 6] == bytes([36, 6])
                )
            )
            put("<H", y, 6, 270)
            element = "Thunder ammo"
        else:
            # Cafe and GU agree on codes 1 and 3. The MH3U horn and
            # bow keep fire, unlike the four melee Voltstone weapons.
            x[17] = raw[pos + (19 if n == 10 else 13)]
            assert x[17] == (1 if n in (10, 12) else 3)
            element = {1: "Fire", 3: "Thunder"}[x[17]]
            if n == 10:
                put("<HHH", y, 6, 265, 0, 30)
            else:
                put("<HBBH", y, 8, 265, 0, 10, {1: 28, 2: 32, 8: 25, 9: 36, 12: 36}[n])
        put("<IBB", y, 0, lid, bid, 1)
        assert (
            append(b, x) == bid
            and append(l, y) == lid
            and append(m, pk("<I", bid)) == bid
        )
        req = "weaponCreateW" + f"{n:02}"
        recipe(req, pk("<HHH", 1, bid, 0))
        append(f"weaponProcessW{n:02}", pk("<HH", bid, 1) + bytes(28))
        assert (
            text(m, lambda lang, j: [lang[key][ix], lang[key + "_Exp"][ix]] * 3)
            == bid * 6
        )
        weapons.append(
            dict(
                name=langs[0][key][ix], class_id=n, model=dst, base=bid, element=element
            )
        )
    assert (
        text(
            "monsterName",
            lambda m, j: [m["Monster"][51] if j < 5 else ["紅彩鳥", "红彩鸟"][j - 5]],
        )
        == CNAME
    )
    assert text("HN_MonsterListMsg", lambda m, j: [m["HNote"][29]]) == CNOTE
    out = serialize.pack(
        before, [("TBLA", serialize.block(tr)), ("TXTA", serialize.block(tx, True))]
    )
    assert list(catalog.sections(out))[:-2] == list(catalog.sections(before))
    for (k, i, n, h, d), (key, base, _, data) in zip(
        list(catalog.tables(out))[-len(tr) - len(tx) :], tr + tx, strict=True
    ):
        assert (k, i, d) == (
            ("GMD/" + key if isinstance(data, list) else key),
            base,
            data,
        )
    free = (
        0x1C0000
        - sum(len(prior(p)) for p in files if p.endswith(".bin"))
        + len(prior(TABLE))
        - len(out)
    )
    assert free > 0
    return out, dict(
        weapons=weapons,
        items=tx[0][3][:8:2],
        armor=[tx[1][3][i : i + 5] for i in (0, 10)],
        free=free,
    )
