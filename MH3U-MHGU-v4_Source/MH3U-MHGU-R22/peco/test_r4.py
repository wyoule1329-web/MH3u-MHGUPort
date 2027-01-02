"""Package-level regression tests on the supplied game and GU shell donors."""

from revision4 import *
import test_r3 as tests, test_gear as gear
import verify_r3 as v
import numpy as np


def check(parts):
    with archive(PATCH, BASE3) as z:
        before = {k: z.read(k) for k in z.namelist()}
    old = readarc(before[ACTOR])[1]
    new = readarc(parts[ACTOR])[1]
    by_id = {e[:2]: e for e in new}
    rows = [by_id[e[:2]] for e in old]
    assert len(by_id) == len(new) == len(rows) + 6
    meta = json.loads((R4 / "build.json").read_text())
    assert set(parts) == set(before) == set(meta["files"])
    assert sha(FULL.read_bytes()) == meta["sha256"]
    assert all(sha(d) == meta["files"][k]["sha256"] for k, d in parts.items())
    changed = {k for k in parts if before[k] != parts[k]}
    with archive(UPDATE, meta["delta"]) as z:
        assert set(z.namelist()) == changed == {ACTOR, runtime.NS, ITEMS}
        assert all(z.read(k) == parts[k] for k in changed)
    assert {i for i, (x, y) in enumerate(zip(rows, old)) if x != y} == {
        386,
        473,
        474,
        505,
        516,
        517,
        520,
        521,
    }
    print(
        "PASS both package hashes, 41 unchanged files, same actor model, script, motions, tail and gear assets"
    )
    d0, d1 = before[ITEMS], parts[ITEMS]
    assert len(d0) == len(d1) and sum(a != b for a, b in zip(d0, d1)) == 1
    data = next(
        d
        for k, i, n, h, d in catalog.tables(d1)
        if k == r"table\itemData" and i == 3316
    )
    assert (
        meta["items"][3] == "Quality Flint"
        and up("<I", data, 132)[0] == 3319
        and data[148:150] == bytes((9, 1))
    )
    print(
        "PASS Quality Flint #3319 uses red ore 9/1. One item-table byte changed. Identical IDs, drop rates, prices and recipes."
    )
    # Validate every projectile, splash and optional neutral wind row.
    for index, (donor, j, n) in {
        473: (652, 0, 2),
        505: (645, 2, 3),
        516: (652, 0, 1),
    }.items():
        h = rows[index][2]
        s = rows[index + 1][2]
        assert len(h) == 16 + 56 * up("<I", h, 8)[0]
        for i in range((len(h) - 16) // 56):
            p = 16 + i * 56
            rec = h[p : p + 56]
            assert rec[12] == 1
            assert rec[25] < up("<I", s, 8)[0]
            if i >= n:
                assert rec == old[index][2][p : p + 56] and rec[4:6] == bytes(2)
                continue
            match = tetsu()[donor][2][16 + 56 * j : 72 + 56 * j]
            assert rec[:25] + rec[26:] == match[:25] + match[26:]
            assert up("<I", rec, 16)[0] == 0x100 and rec[24] == (125 if j else 150)
            count, ptr = up("<II", s, 16 + 8 * rec[25])
            if not j:
                assert count == 1 and up("<f", s, ptr + 12)[0] == 100
    print(
        "PASS all six damaging projectile and splash records match regular Tetsucabra except local shape IDs. Neutral wind unchanged."
    )
    import xf

    pel = rows[386][2]
    code = dict(records(pel, 2))
    assert all(code[i] == dict(records(tetsu()[575][2], 2))[i] for i in range(3))
    assert name(code[880]) == old[365][0]
    assert all(name(dict(records(pel, 1))[i]) == tetsu()[558][0] for i in [200, 220])
    assert not extra_effects(new)
    for e in extra_effects(old):
        assert e == by_id[e[:2]]
    effects = [
        e["uniqueId"]
        for k, t, d in rows
        if t == 0x1EB12C38
        for e in xf.parse(d)["mParamList"]["mpArray"]
        if e["listId"] == 0
    ]
    assert len(effects) == 88 and set(effects) == {0, 1, 2}
    print(
        "PASS all 88 projectile effect references resolve to Tetsucabra, both mouth puffs remapped, six new effect resources present"
    )
    dmg = rows[520][2]
    shapes = rows[521][2]
    assert (
        len(dmg) == 16 + 72 * 32
        and up("<I", dmg, 8)[0] == 72
        and up("<H", dmg, len(dmg) - 32)[0] == 65535
    )
    assert up("<I", shapes, 8)[0] == 37
    last = 16 + 37 * 8
    for g in range(37):
        count, offset = up("<II", shapes, 16 + g * 8)
        assert 0 <= count <= 5 and offset == last
        last += count * 48
        if g in range(1, 34):
            prior = old[521][2]
            n, q = up("<2I", prior, 16 + 8 * g)
            assert count == n and shapes[offset:last] == prior[q : q + n * 48]
    assert last == len(shapes)
    assert combat.flame() == (4, 10, 50, 5, 190.0)
    for row, center in [(68, (0, 80, 230)), (69, (25, 120, 175))]:
        rec = dmg[16 + row * 32 : 48 + row * 32]
        assert (
            up("<3H", rec) == (0, 10, 50)
            and up("<I", rec, 12)[0] == 5
            and rec[25] == row - 34
        )
        n, p = up("<II", shapes, 16 + 8 * rec[25])
        assert n == 1 and up("<3H6xf3f", shapes, p) == (255, 0, 0, 190, *center)
    print(
        "PASS MH3U uShell010 fire power, element, duration and radius, forward and retreat placements. All 33 other contact groups preserved."
    )
    m = tm.parse(rows[4][2])
    for clip, start, end, low in [(47, 54, 78, 67), (9, 46, 70, 55)]:
        code = drive.bindings()[clip]
        t = v.pose(rows, code >> 8, code & 255)
        assert v.skin(m, t, 1)[:, :, 1].min(1).argmin() == low
        t = t[start:end]
        caps = list(v.capsules(rows, m, t, 0))
        points = np.concatenate([v.skin(m, t, g) for g in (1, 2)], axis=1)
        dist = v.separation(points, caps)
        assert dist.max() <= 0
        target = np.array([[[0, 80, z] for z in (300, 350, 400)]])
        proximity = v.separation(target, caps)
        for step in (1, 2, 3):
            for shift in range(step):
                assert np.all(proximity[shift::step].min(axis=0) < 0)
        print(
            "PASS clip",
            clip,
            "tick range",
            start,
            "to",
            end - 1,
            dist.size,
            "intact and broken bill samples inside hitbox, three centerline targets at strides 1 to 3",
        )
    prior, _ = previous()
    v.motions(rows, readarc(prior[ACTOR])[1])
    v.check.prepare()
    v.check.gear_sources(parts)
    return rows


if __name__ == "__main__":
    with zipfile.ZipFile(FULL) as z:
        parts = {k: z.read(k) for k in z.namelist()}
    rows = check(parts)
    tests.simulate(parts, rows, P(sys.argv[1]), r4=True)
    tests.routes(parts[runtime.NS])
    tests.board_test(parts[runtime.NS], parts[NX + ext(Q)])
    for test in (
        gear.verify_map,
        gear.verify_loot,
        gear.verify_history,
        gear.verify_selection,
    ):
        test(parts[runtime.NS])
