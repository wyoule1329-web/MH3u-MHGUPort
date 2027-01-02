"""High Rank equipment and materials from the user's MH3U RPX and player archives."""

import zipfile
from collections import defaultdict
from functools import lru_cache

import models
from base import (
    NX,
    OUT,
    catalog,
    files,
    gmd_strings,
    gu,
    mod,
    prior,
    put,
    serialize,
    sha,
    stock,
    table,
)
from equipment import TUNDRA
from hr_data import HUNTS
from scan import messages, pk, rodata, up
from spec import ARM

OLD = OUT / "Qurupeco-R19" / "Qurupeco-R19-Complete-V3-Patch.zip"
assert (
    sha(OLD.read_bytes())
    == "5b059cb1c260dbe1dd57a468b1b63b301b35d9982897786cc1110db8cfb4ed26"
)
source = zipfile.ZipFile(OLD)


def get(p):
    return (
        source.read(NX + p)
        if NX + p in source.namelist()
        else mod(p)
        if NX + p in files
        else gu(p)
    )


def slot(part, index):
    _key, ref, offset = ARM[part]
    start = offset + 24 * (index - 60 - ref)
    return rodata()[start : start + 24]


@lru_cache(None)
def db():
    result = defaultdict(list)
    for p in sorted(files):
        if p.startswith(NX + "mhgu_de/") and p.endswith(".bin"):
            for k, i, n, h, d in catalog.tables(get(p[len(NX) :])):
                result[k].append((i, n, h, d))
    return result


def last(k):
    return max(db()[k], key=lambda x: x[0] + x[1])


def template(k):
    return last("table\\" + k)[3]


@lru_cache(None)
def lang(language="eng"):
    return messages(language)


def items():
    # GMD indexes name/description pairs. The actual numeric ID comes
    # from the item table, with one row per pair of strings.
    by_base = {i: (n, d) for i, n, _, d in db()["table\\itemData"]}
    old = {}
    for i, n, _, d in db()["GMD/itemData"]:
        num, rows = by_base[i // 2]
        assert i % 2 == 0 and n == num * 2
        for j in range(num):
            item = up("<I", rows, j * 44)[0]
            assert item == i // 2 + j
            old[d[2 * j]] = item
    refs = {}
    add = []
    for hunt in HUNTS:
        for x in hunt.parts:
            if x in refs:
                continue
            name = lang()["Item00"][x]
            if name in old:
                refs[x] = old[name]
            else:
                refs[x] = 3326 + len(add)
                add.append(x)
    assert len(add) == 28 and len(set(refs.values())) == len(refs)
    return refs, add


def tables():
    before = get(TUNDRA)
    ids, add = items()
    data = []
    texts = []

    def append(k, raw):
        key = "table\\" + k
        i, n, h, _d = last(key)
        assert len(raw) % up("<H", h, 26)[0] == 0
        data.append((key, i + n, h, bytes(raw)))
        return i + n

    def text(k, strings, base):
        i, n, _, _ = last("GMD/" + k)
        assert i + n == base and all(strings)
        # The shared expansion pool is limited to 1.75 MiB. Reuse each string across languages.
        texts.append((k, base, None, strings * 7))

    body = bytearray()
    names = []
    for x in add:
        b = bytearray(template("itemData")[:44])
        raw = rodata()[0x1178 + 20 * x : 0x1178 + 20 * (x + 1)]
        rare, icon, color = raw[1], raw[4], raw[5]
        assert 3 <= rare <= 6
        put("<I", b, 0, ids[x])
        put("<H", b, 7, ids[x] + 1)
        b[5] = rare
        b[16] = {24: 11, 10: 11, 11: 13, 28: 9, 15: 11, 32: 10, 63: 11}.get(icon, 11)
        b[17] = color
        sell = up(">I", raw, 16)[0]
        assert sell
        put("<II", b, 19, sell, 10 * sell)
        body.extend(b)
        names.extend(
            [
                lang()["Item00"][x],
                lang()["ItemDetail"][x]
                .replace("\r\n", "\n")
                .replace("\n", "\r\n")
                .strip(),
            ]
        )
    assert append("itemData", body) == 3326
    text("itemData", names, 6652)
    skills = gmd_strings(table("eng/arc/resident_eng.arc")["skillTypeData_eng"])[::2]
    mapping = {
        "TeamPlayer": "Team Player",
        "ThunderAtk": "Thunder Atk",
        "ThunderRes": "Thunder Res",
        "Swimming": "Water Res",
    }
    arm = bytearray()
    upgrade = bytearray()
    recipes = [bytearray() for j in ARM]
    report = []
    for which, h in enumerate(HUNTS):
        first = 1424 + which * 2
        mat = [ids[i] for i in h.parts]
        for j in range(2):
            b = bytearray(template("armorSeriesData")[127 * j : 127 * (j + 1)])
            assert len(b) == 127 and up("<I", b)[0] == 1422 + j
            rec = [slot(t, idx + j) for t, idx in enumerate(h.armor)]
            helm = rec[0]
            put("<IH", b, 0, first + j, first + j)
            put("<H", b, 11, h.slot + j)
            put("<I", b, 17, [2500, 3750, 4950, 6700][helm[7] - 3])
            b[23:28] = helm[8:13]
            b[28:103] = bytes(75)
            b[103:108] = bytes([helm[7], 7, 0, helm[0], 3 if not j else 5])
            for t, x in enumerate(rec):
                assert (
                    x[0] == helm[0]
                    and x[2] == h.model + j
                    and x[7] == helm[7]
                    and x[8:13] == helm[8:13]
                    and x[13] <= 3
                )
                b[108 + t] = x[13]
                for a in range(5):
                    typ, pts = up(">Bb", x, 14 + 2 * a)
                    if not typ:
                        continue
                    key = lang()["Skill_Type"][typ]
                    put(
                        "<Hb",
                        b,
                        28 + 15 * t + 3 * a,
                        skills.index(mapping.get(key, key)),
                        pts,
                    )
            arm.extend(b)
            pieces = [
                lang()[k][i + j] for (k, _, _), i in zip(ARM, h.armor, strict=True)
            ]
            report.append(
                {
                    "id": first + j,
                    "class_name": "Gunner" if j else "Blademaster",
                    "model": h.slot + j,
                    "source": h.model + j,
                    "armor": pieces,
                    "defense": helm[0],
                    "slots": list(b[108:113]),
                    "resists": list(up("5b", b, 23)),
                    "rare": helm[7] + 1,
                }
            )
        for part, buf in enumerate(recipes):
            # Put a common High Rank key first. Rare head/tail pieces only appear on selected slots.
            indices = [0, 1, 2, 3 if len(mat) == 4 or part not in (0, 4) else 4]
            need = [2 + (part == 1), 1 + (part == 2), 1 + (part == 3), 1]
            buf += pk("<HH", first, first + 1) + bytes(6)
            for x, n in zip(indices, need, strict=True):
                buf += pk("<HBB", mat[x], n, 2 if not x else 0)
            buf += bytes(16)
        for step, sphere in enumerate([347, 347, 348, 348, 349, 349]):
            upgrade += pk(
                "<HHHHHHBHB",
                first,
                first + 1,
                0,
                0,
                step + 2,
                sphere,
                1,
                mat[step % 3],
                1,
            ) + bytes(22)
    assert append("armorSeriesData", arm) == 1424
    # Match the five languages shipped with MH3U. GU's two additional
    # language positions use the English text for these new records.
    localized = []
    for code in ("eng", "fre", "ger", "ita", "spa", "eng", "eng"):
        text_db = lang(code)
        for h in HUNTS:
            for j in range(2):
                for suffix in ("", "_Exp"):
                    for (k, _, _), i in zip(ARM, h.armor, strict=True):
                        tx = (
                            text_db[k + suffix][i + j]
                            if not suffix
                            else lang()[k + suffix][i + j]
                        )
                        if not suffix and h.base in (11156, 11158, 11299):
                            tx = "HR " + tx
                        localized.append(
                            tx.strip().replace("\r\n", "\n").replace("\n", "\r\n")
                        )
    assert len(localized) == 240 * 7 and all(localized)
    assert last("GMD/armorSeriesData")[0] + last("GMD/armorSeriesData")[1] == 14240
    texts.append(("armorSeriesData", 14240, None, localized))
    for i, buf in enumerate(recipes):
        assert append(f"armorCreateA{i:02}", buf) == (629, 619, 603, 582, 613)[i]
    assert append("armorProcessA00", upgrade) == 5607
    out = serialize.pack(
        before,
        [("TBLA", serialize.block(data)), ("TXTA", serialize.block(texts, True))],
    )
    free = (
        0x1C0000
        - sum(len(prior(p)) for p in files if p.endswith(".bin") and p != NX + TUNDRA)
        - len(out)
    )
    assert free > 0, free
    return out, {
        "free": free,
        "armor": report,
        "items": {ids[x]: lang()["Item00"][x] for x in ids},
        "added": add,
    }


def build_armor():
    native = table("loc/arc/resident.arc")["armorSeriesData"]
    used = {up("<H", native, 8 + 127 * i + 11)[0] for i in range(1287)}
    used.update(
        up("<H", d, 127 * j + 11)[0]
        for i, n, _, d in db()["table\\armorSeriesData"]
        for j in range(n)
    )
    blobs = {}
    for h in HUNTS:
        for j in (0, 1):
            assert h.slot + j not in used
            used.add(h.slot + j)
            for g in "mf":
                for part in models.PARTS:
                    path = NX + models.armor(g, h.slot + j, part)
                    assert (
                        path not in files
                        and path not in stock
                        and path not in source.namelist()
                    )
                    blobs[path] = models.piece(
                        g, h.model + j, h.slot + j, part, 342 + j
                    )
    assert len(blobs) == 240
    return blobs


if __name__ == "__main__":
    patch, stats = tables()
    print(len(patch), stats["free"])
    print(len(build_armor()))
