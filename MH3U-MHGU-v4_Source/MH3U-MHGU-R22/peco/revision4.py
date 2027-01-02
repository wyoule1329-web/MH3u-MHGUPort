"""R4 three-file update for the supplied V3 Qurupeco, including the item table."""

import re
from revision3 import *
import efl4u2gu as fx
import combat_r4 as combat

R4 = OUT / "Qurupeco-R4"
UPDATE = R4 / "Qurupeco-G1-R3-to-R4.zip"
FULL = R4 / "Qurupeco-G1-R4-V3-patch.zip"
ITEMS = NX + "mhgu_de/tundra.bin"
BASE3 = "1e72a49877009ad38b69a616eaa2dd2994e65ee28b5459aabdaf25debf78ec1c"
EFL = 0x6D5AE854


# Use only regular Tetsucabra resources bundled in V3's variant archive.
@lru_cache(None)
def tetsu():
    a = readarc(mod("arc/enemy/em066_01.arc"))[1]
    assert a[652][0] == r"shell\em\em066_00_shell13\em066_00_13_hitdata"
    assert a[645][0] == r"shell\em\em066_00_shell01\em066_00_01_hitdata"
    assert a[575][0] == r"effect\pel\em\em066_00u"
    return a


def flint(blob):
    ores = table("loc/arc/resident.arc")["itemData"]
    names = gmd_strings(table("eng/arc/resident_eng.arc")["itemData_eng"])

    def icon(i):
        return ores[24 + 44 * i : 26 + 44 * i]

    assert names[2 * 326] == "Firestone" and names[2 * 2082] == "Bloodstone"
    assert icon(326) == icon(2082) == bytes([9, 1])
    old = next(
        d
        for k, i, n, h, d in catalog.tables(blob)
        if k == r"table\itemData" and i == SCALE
    )
    assert blob.count(old) == 1 and len(old) == 6 * 44
    at = (FLINT - SCALE) * 44
    assert up("<I", old, at)[0] == FLINT and old[at + 16 : at + 18] == bytes([22, 1])
    off = blob.index(old) + at + 16
    return blob[:off] + icon(326) + blob[off + 2 :]


def records(pel, index):
    n, d = fx.pel_lists(pel)[index]
    a = 0
    for _ in range(n):
        b = a + d[a] + 163
        yield up("<H", d, b - 160 + 48)[0], d[a:b]
        a = b
    assert a == len(d)


def name(record):
    return record[1 : 1 + record[0]].decode("ascii")


def effects(old):
    donor = tetsu()[575][2]
    src = dict(records(donor, 2))
    vapor = dict(records(donor, 1))[580]
    a, b, c = [list(records(old, i)) for i in range(3)]
    assert [key for key, rec in c[:3]] == [0, 1, 2]
    assert all(key != combat.BURST for key, rec in c)
    # Motion-driven beak puff. Preserve Qurupeco's head attach and both event IDs.
    for i, (key, rec) in enumerate(b):
        if key in (200, 220):
            assert name(rec).endswith("em008_00_000")
            b[i] = (key, vapor[:-160] + rec[-160:])
    # The previous impact effect is now only posted by the flint action.
    fire = bytearray(c[1][1])
    assert name(fire).endswith("em008_00_002")
    put("<HH", fire, len(fire) - 160 + 48, combat.BURST, 65535)
    fire[-108:] = fx.PEL_TAIL_WORLD
    put("<I", fire, len(fire) - 160 + 0x48, 0xFFFFFFFF)
    fire = bytes(fire)
    c[:3] = [(i, src[i]) for i in range(3)]
    c.insert(3, (combat.BURST, fire))
    assert [i for i, _ in c] == sorted(i for i, _ in c)
    out = old[:8] + b"".join(
        pk("<I", len(group)) + b"".join(v for k, v in group) for group in (a, b, c)
    )
    assert all(list(records(out, i)) == group for i, group in enumerate((a, b, c)))
    return out


def extra_effects(rows):
    want = {tetsu()[i][0] for i in (158, 159, 558)}
    seen = set()
    while want:
        k = want.pop()
        seen.add(k)
        matches = [e for e in tetsu() if e[0] == k]
        assert matches, k
        for _, ty, d in matches:
            if ty in (EFL, L):
                want.update(
                    {s.decode("ascii") for s in re.findall(rb"effect\\[^\0]+", d)}
                    - seen
                )
    existing = {e[:2] for e in rows}
    return [e for e in tetsu() if e[0] in seen and e[:2] not in existing]


# GU shell tables are 56-byte HDS records, distinct from the 32-byte monster HDE.
# Keep host shape IDs, wind-only contacts, ballistic events and the launch ABI.
PROJECTILES = {473: (652, 0, 2), 505: (645, 2, 3), 516: (652, 0, 1)}


def saliva(index, d):
    source, sub, count = PROJECTILES[index]
    rec = tetsu()[source][2][16 + 56 * sub : 72 + 56 * sub]
    assert (
        up("<H", rec, 12)[0] == 1
        and up("<I", rec, 16)[0] == 0x100
        and rec[24] == (125 if sub else 150)
    )
    out = bytearray(d)
    for n in range(count):
        p = 16 + n * 56
        assert d[p + 12] == 5
        out[p : p + 56] = rec
        out[p + 25] = d[p + 25]
    return bytes(out)


def radius(d):
    shape = tetsu()[653][2]
    r = up("<f", shape, up("<I", shape, 20)[0] + 12)[0]
    assert r == 100
    out = bytearray(d)
    for i in range(up("<I", d, 8)[0]):
        n, p = up("<2I", d, 16 + 8 * i)
        assert n == 1 and up("<H", d, p)[0] == 1001
        put("<f", out, p + 12, r)
    return bytes(out)


def actor(d):
    rows = readarc(d)[1]
    assert rows[386][0] == r"effect\pel\em\em008_00u"
    patches = {
        386: effects,
        474: radius,
        517: radius,
        520: combat.damage,
        521: combat.volumes,
    }
    for j in list(patches) + list(PROJECTILES):
        k, t, buf = rows[j]
        rows[j] = (k, t, patches[j](buf) if j in patches else saliva(j, buf))
    extras = extra_effects(rows)
    assert len(extras) == 6
    rows[386:386] = extras
    assert len(set(e[:2] for e in rows)) == len(rows)
    return arc(rows)


def build():
    with archive(PATCH, BASE3) as z:
        parts = {k: z.read(k) for k in z.namelist()}
    meta = json.loads((R3 / "build.json").read_text())
    assert all(sha(d) == meta["files"][k]["sha256"] for k, d in parts.items())
    updated = {
        ACTOR: actor(parts[ACTOR]),
        runtime.NS: combat.module(parts[runtime.NS]),
        ITEMS: flint(parts[ITEMS]),
    }
    for k, d in updated.items():
        meta["files"][k].update(size=len(d), sha256=sha(d))
    parts.update(updated)
    writezip(UPDATE, updated)
    writezip(FULL, parts)
    meta.update(
        revision=4,
        previous=BASE3,
        delta=sha(UPDATE.read_bytes()),
        sha256=sha(FULL.read_bytes()),
        flint=dict(id=FLINT, icon=9, palette=1),
        bite_aliases=[0, 3],
        bite_windows=combat.BITES,
        intact_claps=combat.CLAPS,
        flame=combat.flame(),
        spit_effects=["em066_00_001", "em066_00_002"],
    )
    (R4 / "build.json").write_text(json.dumps(meta, indent=2) + "\n")
    for path, k in [(UPDATE, "delta"), (FULL, "sha256")]:
        print(path.name, path.stat().st_size, meta[k])


if __name__ == "__main__":
    build()
