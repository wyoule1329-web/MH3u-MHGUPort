"""Offline tests of the actual R20 archives, native quest list, and ARM hooks."""

import inspect
import json
import sys
from pathlib import Path

import check
import highrank as release
import hr_gear as gear
import hr_module as mod
import hr_quests as hr
import loot
import revision19 as r19
from hr_data import HUNTS, QUESTS
from runtime import NS, asm
from scan import (
    NX,
    STAGE,
    catalog,
    emc,
    ext,
    files,
    quest,
    readarc,
    sha,
    stock,
    table,
    up,
)
from test_r3 import load_main
from test_r16 import unzip
from test_r19 import Replay, sequence
from test_routes import RAM, B, F, M, machine
from unicorn.arm_const import UC_ARM_REG_R2


def packages():
    info = json.loads((release.DEST / "build.json").read_text())
    old = {k: gear.source.read(k) for k in gear.source.namelist()}
    full = unzip(release.FULL, info["sha256"])
    delta = unzip(release.UPDATE, info["delta"])
    assert old | delta == full and set(old) & set(delta) == release.SHARED
    assert len(full) == 577 and len(delta) == 484 and len(files | full.keys()) == 6242
    assert set(full) == info["files"].keys()
    for k, d in full.items():
        rec = info["files"][k]
        assert (
            rec["sha256"] == sha(d)
            and rec["size"] == len(d)
            and rec["replace"] == (k in files)
        )
    assert all(k in release.SHARED or full[k] == v for k, v in old.items())
    checker = (release.DEST / "Check-R20.html").read_text()
    assert "/*MANIFEST*/null" not in checker
    assert all(json.dumps(k) + ':"' + sha(v) + '"' in checker for k, v in full.items())
    print(
        "PASS Both installation paths match. Four shared replacements, 480 additions, 93 unchanged R19 files. All 577 checker hashes match."
    )
    return old, full


def boards(old, full):
    sys.path.insert(1, str(STAGE / "hunts/v18"))
    import board_check as bc

    group = table("loc/arc/village/common.arc")["quest_group"]
    headers = {
        int(k[-11:-4]): gear.get(k[len(NX) :])
        for k in stock | files | old.keys()
        if "questData/" in k and k.endswith(".ext")
    }
    assert not headers.keys() & QUESTS.keys()
    for village in [True, False]:
        src = inspect.getsource(bc.simulate).replace(
            "10000<=current<20000",
            "0<current<10000" if village else "10000<=current<20000",
        )
        funcs = {}
        exec(src, bc.__dict__, funcs)  # noqa: S102 - pinned V3 test harness
        go = funcs["simulate"]
        prev = go(old[NS], headers, group)
        new = go(full[NS], headers | {q: full[NX + ext(q)] for q in QUESTS}, group)
        assert len(prev[0]) == 1785 and new[0][:-24] == prev[0]
        assert {q for q, *_ in new[0][-24:]} == set(QUESTS)
        assert prev[1].keys() == new[1].keys()
        for rank, lst in new[1].items():
            assert (
                len(lst) < 255 and [k for k in lst if k not in QUESTS] == prev[1][rank]
            )
            assert sorted(k for k in lst if k in QUESTS) == sorted(
                q for q in QUESTS if (q < 10000) == village and q // 100 % 100 == rank
            )
        print(
            "PASS",
            "Village" if village else "Hub",
            "rebuilt twice. All 12 hunts appear once at the expected stars. All 1785 prior quest group positions retained.",
        )


def drops(buf, pos, allowed, expected=None):
    n = total = 0
    while buf[pos] != 255:
        prob, qty, item = up("<BBH", buf, pos)
        assert prob and qty and item in allowed, (pos, prob, qty, item)
        total += prob
        n += 1
        pos += 4
    assert total == 100 and (expected is None or n == expected)
    return pos + 4


def archives(full, *, stars=None):
    ids, _ = gear.items()
    result = readarc(full[NX + hr.RESULT])[1]
    assert result[:-12] == hr.resultrows()
    for q, h in QUESTS.items():
        allowed = {ids[x] for x in h.parts}
        rows = readarc(full[NX + quest(q)])[1]
        members = {k.split("\\")[-1]: d for k, t, d in rows[:-2]}
        assert len(members) == len(rows) - 2
        dl = members[f"questLink_{q:07}"]
        deps = [dl[x : x + 16].split(bytes(1))[0].decode() for x in range(12, 308, 20)]
        deps[-1] = "questPlus_" + deps[-1]
        assert set(deps) <= members.keys(), (q, set(deps) - members.keys())
        data = members[f"questData_{q:07}"]
        assert (
            up("<I", data, 12) == (q,)
            and data[18:20] == bytes([stars[q] if stars else q // 100 % 100, 3])
            and data[46:49] == bytes([2] * 3)
        )
        assert (
            data[20] == gear.get(ext(h.base))[20]
            and data[100] == hr.HOSTS[HUNTS.index(h)]
        )
        assert members[f"questData_{q:07}_eng"][58:].split(bytes(1))[
            0
        ].decode() == hr.title(h, q)
        loose = [
            d
            for p, d in full.items()
            if f"_{q:07}" in p and p.endswith((".qdl", ".ext", ".gmd"))
        ]
        assert len(loose) == 9 and all(d in members.values() for d in loose)
        seen = set()
        for name in set(deps[8:13]) - {"rem_000000"}:
            val = members[name]
            p = 24
            for x in range(8, 24, 2):
                if not val[x]:
                    break
                prob = 0
                for _ in range(val[x + 1]):
                    item, qty, chance = up("<HBB", val, p)
                    p += 4
                    assert qty and chance and item in allowed | {347, 348, 349, 414}
                    prob += chance
                    seen.add(item)
                assert prob == 100 and up("<HBB", val, p) == (0, 0, 255)
                p += 4
        assert allowed <= seen, (q, allowed - seen)
        assert rows[-2] in result[-12:]
        d = rows[-2][2]
        p = 26
        while p < len(d) and d[p] not in (0, 255):
            p = drops(d, p, allowed)
        assert p > 26 and set(d[p:]) <= {0, 255}
        d = full[NS][256 + mod.BREAKS[HUNTS.index(h)] :][:468]
        p = 42
        for k in range(hr.BREAK_GROUPS[HUNTS.index(h)]):
            assert d[6 + k] and d[24 + k]
            p = drops(d, p, allowed, d[24 + k])
        assert not any(d[p:])
        ver, groups = emc.parse(rows[-1][2])
        assert emc.build(groups, ver) == rows[-1][2]
        if h.base in (11165, 11166):
            assert all(b"\x00\x07\x73" not in s for bank in groups[:2] for s in bank)
    print(
        "PASS 24 archives, 216 matching loose files and all 360 quest link references. Every target material drops. Every tested reward, carve and break pool sums to 100."
    )


def runtime(full, image, *, stars=None):
    ns = full[NS]
    keys = {up("<II", image, 0x15A0CE0 + 8 * i): i for i in range(1, 0x106D1)}
    game = Replay(ns, image)
    c, u, w, call = machine(ns)
    for site in (0xFA9C, 0xFED0, 0x101C0):
        c.mem_write(B + site, asm(0, "mov r0,#1; bx lr"))
    for q, h in QUESTS.items():
        i = HUNTS.index(h)
        game.quest(q, 0)
        w(RAM + 0xA0E0, q)
        assert call(0x108C0) == h.base
        w(F + 8, 49)
        w(F + 12, full[NX + ext(q)][20])
        call(0x17A400)
        assert u(F + 12) == [40, 6, 38, 42, 4, 38, 38, 38, 40, 42, 6, 33][i], (
            q,
            u(F + 12),
        )
        w(F + 8, 48)
        w(F + 12, hr.HOSTS[i])
        call(0x17A400)
        routed = u(F + 12)
        if i in [5, 10, 11]:
            routed = hr.TARGETS[i]
        assert game.request(routed) == int(hr.ACTORS[i][:3]) + 256 * int(
            hr.ACTORS[i][4:]
        ), q
        w(F + 8, q)
        w(F + 4, RAM)
        for flag in (0, 1):
            tier = stars[q] + (100 if q >= 10000 else 0) if stars else q // 100
            gate = hr.GATES[tier]
            c.mem_write(
                M + 0x3B2174,
                asm(0, f"movw r0,#{gate};cmp r0,r1;moveq r0,#{flag};movne r0,#5;bx lr"),
            )
            c.ctl_remove_cache(M + 0x3B2174, M + 0x3B2190)
            w(RAM, 2)
            assert call(0x12CC, 0x12D0) == 1 and u(RAM) == flag
        rows = readarc(full[NX + quest(q)])[1]
        game.load(rows[-2:])
        name = f"em{hr.HOSTS[i]:03}_00"
        for path, t, row in [
            (rf"enemy\hagi\hagi_s2_{name}", loot.HAGI, rows[-2]),
            (rf"enemy\cmd_tbl\{name}_cmdtbl", hr.CMD, rows[-1]),
        ]:
            assert game.find(keys[loot.resid(path), t]) == row
        game.write(F + 4, hr.TARGETS[i])
        game.write(F, RAM + 0x32000)
        game.write(RAM + 0x320A4, RAM + 0x34000)
        game.write(RAM + 0x3402C, 2)
        assert game.call(0x180820) == 1 and game.read(F) == B + mod.BREAKS[i]
        print(
            "PASS",
            q,
            h.name,
            "map, actor, progression flags, commands, carves and breaks",
        )
    assert len(game.log) == 48


def gear_checks(full):
    ns = full[NS]
    c, _u, w, call = machine(ns)
    ch = RAM + 0x20000
    w(M + 0x1897F78, ch)
    for mode in [0, 1]:
        for item in range(3304, 3354):
            assert call(0xACE8, r0=RAM + 0x50000, r1=item) == mode, item
            if not mode:
                call(0xACA8, r0=RAM + 0x50000, r1=item)
    db = {k: (i, n, d) for k, i, n, hdr, d in catalog.tables(full[NX + gear.TUNDRA])}
    refs, add = gear.items()
    catalog_names = {
        i // 2 + j: d[2 * j]
        for i, n, _, d in gear.db()["GMD/itemData"]
        for j in range(n // 2)
    }
    i, n, strings = db["GMD/itemData"]
    catalog_names.update({i // 2 + j: strings[2 * j] for j in range(n // 2)})
    assert len(refs) == 50 and len(set(refs.values())) == 50
    assert all(
        catalog_names[item] == gear.lang()["Item00"][x] and item < 3354
        for x, item in refs.items()
    )
    print(
        "PASS 50 distinct materials resolve to their MH3U names in the installed tables."
    )
    start, n, items = db["table\\itemData"]
    assert (start, n) == (3326, 28)
    for j, x in enumerate(add):
        assert (
            up("<I", items, j * 44) == (3326 + j,)
            and items[44 * j + 5] == gear.rodata()[0x1178 + 20 * x + 1]
        )
    start, n, arm = db["table\\armorSeriesData"]
    assert (start, n) == (1424, 24)
    for part in range(5):
        start, n, recipes = db[f"table\\armorCreateA{part:02}"]
        assert n == 12
        for i, h in enumerate(HUNTS):
            allowed = {refs[x] for x in h.parts}
            base = 1424 + 2 * i
            assert up("<HH", recipes, 42 * i) == (base, base + 1)
            for s in range(4):
                item, count, flag = up("<HBB", recipes, 42 * i + 10 + 4 * s)
                assert item in allowed and count and flag == (2 if s == 0 else 0)
            for j in (0, 1):
                bit = 4 * (start + i) + j
                c.reg_write(UC_ARM_REG_R2, bit)
                assert call(0x7880, r0=ch, r1=part + 1) == 1, (part, bit)
                data = arm[(2 * i + j) * 127 :][:127]
                x = gear.slot(part, h.armor[part] + j)
                assert (
                    up("<H", data, 11) == (h.slot + j,)
                    and data[106] == x[0]
                    and data[23:28] == x[8:13]
                    and data[108 + part] == x[13]
                    and data[103] == x[7]
                )
                assert data[104] == 7
                for k in range(5):
                    assert data[30 + 15 * part + 3 * k] == x[15 + 2 * k]
    start, n, ups = db["table\\armorProcessA00"]
    assert n == 72
    for i in range(72):
        h = HUNTS[i // 6]
        x, y, _, _, level, sphere, amount, key, count = up("<HHHHHHBHB", ups, i * 38)
        assert (x, y, level) == (1424 + 2 * (i // 6), 1425 + 2 * (i // 6), 2 + i % 6)
        assert (
            amount
            and count
            and sphere in [347, 348, 349]
            and key in {refs[b] for b in h.parts}
        )
    print(
        "PASS 50 item history bits, 120 smithy entries, 72 paired upgrades. Defense, rarity, resistance, slots and skill points match the supplied MH3U armor records."
    )
    models = [k for k in full if "/player/" in k and k not in gear.source.namelist()]
    assert len(models) == 240
    for k in models:
        assert list(check.materials(readarc(full[k])[1])), k
    print("PASS 240 armor archives with resolved material bindings.")
    save_checks(ns)


def save_checks(ns):
    sys.path.insert(0, str(STAGE / "gear/v09"))
    import verify9 as v

    for i in range(1424, 1448, 2):
        cases = [
            v.fixture(4, 160, i, key=24),
            v.fixture(9, 175, i + 1, True, key=25),
            v.fixture(2, 187, 1448, key=26),
        ]
        im, disk = v.files(cases)
        g = v.Game(ns, im, disk).boot()
        for j in range(2):
            assert g.slot(j)[0x110:0x241] == cases[j][3][0x110:0x241], (i, j)
        for j in range(1, 6):
            offset = v.piece(j)
            assert g.slot(2)[offset : offset + 36] == cases[2][0][offset : offset + 36]
        g.hook("write", R4=v.MGR)
        assert g.image() == im and g.disk == disk
        for j in (0, 1):
            g.stream("parse", j)
            assert g.slot(j) == cases[j][3]
            g.hook("parsed")
            assert g.slot(j) == cases[j][0]
        assert g.image() == im and g.disk == disk
    print(
        "PASS 24 new armor series in synthetic save previews and writes. First invalid series rejected."
    )


def peco(full, image, path):
    import test_crimson as other
    import test_r8 as t

    for i, h in enumerate(HUNTS[:2]):
        rows = readarc(full[r19.ACTORS[i]])[1]
        for q in h.ids:
            print("High Rank combat fixture", q, h.name)

            def arena(q=q, i=i):
                ar = t.Arena(full[NS], image)
                ar.w(RAM + 0xA0E0, q)
                if i:
                    ar.w(ar.q + 0x1054, 5)
                    ar.w(ar.r + 0x1054, 6)
                    ar.w(ar.r + 0xB5F0, 37)
                return ar

            t.spawn_test(arena(), full, Q=q, guest_id=37 if i else 1)
            t.dispatch_test(arena(), start=5 if i else 6)
            if i:
                other.island_test(arena, rows, narga=True)
            else:
                t.song_test(arena())
            t.break_test(
                arena(),
                rows,
                points=[150, 160, 160] if i else [130, 120, 120],
                rest_sac=bool(i),
            )
            percent = up("<H", full[NX + ext(q)], 109)[0]
            assert percent == (125 if i else 135)
            t.tests.simulate(
                full,
                rows[:386] + rows[392:],
                path,
                r4=True,
                r5=t.r6,
                scale=percent / 100,
                Q=q,
                ID=0xD08 if i else 0xC08,
                element=65 if i else 5,
                forward_cue=28 if i else 24,
            )


if __name__ == "__main__":
    old, full = packages()
    check.prepare()
    image = load_main(Path(sys.argv[1]))
    boards(old, full)
    archives(full)
    runtime(full, image)
    gear_checks(full)
    sequence(image, r19.load18()[0], full)
    peco(full, image, Path(sys.argv[1]))
