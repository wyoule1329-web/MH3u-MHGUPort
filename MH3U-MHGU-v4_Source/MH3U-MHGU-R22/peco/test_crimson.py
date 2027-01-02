"""Read back the R11 update, run both hunt paths and audit the smithy."""

from crimson import *
from test_routes import B, RAM, M as MAIN, machine, routes, board_test
import test_r8 as tests, test_gear, check
from pathlib import Path
import sys


def packages():
    before = original()
    stats = json.loads((DEST / "build.json").read_text())

    def unpack(p, k):
        with archive(p, stats[k]) as z:
            assert z.testzip() is None and len(z.namelist()) == len(set(z.namelist()))
            return {x: z.read(x) for x in z.namelist()}

    parts = unpack(CUMULATIVE, "sha256")
    update = unpack(UPDATE, "delta")
    restored = unpack(BACKUP, "rollback")
    assert before | update == parts and len(parts) == 85 and len(update) == 44
    assert restored.keys() == SHARED == before.keys() & update.keys()
    assert all(restored[k] == before[k] for k in restored)
    assert all(sha(d) == stats["files"][k]["sha256"] for k, d in parts.items())
    assert len(update.keys() - before.keys()) == 40
    assert all(parts[k] == v for k, v in before.items() if k not in SHARED)
    print(
        "PASS R10 plus update matches cumulative. Four shared replacements, 40 additions, 41 intact R10 files including map, regular actor, quest and gear."
    )
    return before, parts, stats


def island_test(arena, rows, *, narga=False):
    for a in island.AREAS:
        ar = arena()
        q, r = ar.q, ar.r
        ar.w(q + 0x1054, a)
        ar.w(r + 0x1054, 6 if narga else (8 if a != 8 else 5))
        ar.frame(q)
        ar.frame(r)
        ar.release(202, 361)
        assert ar.u(ar.state + 12) == a
        ar.frame(r)
        assert bytes(ar.c.mem_read(r + 0x73F3, 4)) == bytes([1, 0, 7, a])
        ar.w(r + 0x1054, a)
        ar.frame(r)
        assert not ar.u(ar.state + 12)
        ar.release(204, 221)
        ar.frame(r)
        assert abs(ar.f(r + 0x30384) - 2.3) < 1e-5
    print("PASS island summons, arrival and ally buffs in all five flying zones")
    ref = RAM + 0x60000
    ar.w(ref + 24, ref + 64)
    total = 0
    rooms = island.AREAS
    guest_rooms = tuple(sorted((*rooms, 6))) if narga else rooms

    # GU keeps common patrols in the stage, so neither actor needs an
    # override for these two patrol indexes. Area 8 uses sky points.
    def on_island(d):
        return [o for o in island.xf.walk(island.xf.parse(d)) if o.get("mMapNo") == 6]

    stage = readarc(gu("loc/arc/stage/map_com/m06.arc"))[1]
    patrols = on_island(next(d for k, t, d in stage if "area_patrol" in k))
    assert {(a, i) for a in guest_rooms for i in [0, 1]} <= {
        (o["mAreaNo"], o["mIndex"]) for o in patrols if o["mAreaDataArray"]["mpArray"]
    }
    points = {
        int(k[-2:]): {
            (d[i + 26], d[i + 12] & 3, up("<H", d, i + 18)[0])
            for i in range(12, len(d), 32)
        }
        for k, t, d in stage
        if d[:3] == b"RPP"
    }
    assert all((0, 0, kind) in points[a] for a in rooms for kind in (0, 2))
    rathian = readarc(gu("arc/enemy/em001_00.arc"))[1]
    for j in (0, 1, 3):
        assert on_island(rathian[538 + j][2]) == on_island(rows[536 + j][2])
    assert rathian[540][2][528:614] == rows[538][2][528:614]
    assert up("<4H", rows[538][2], 528) == (island.MASK, 256, 256, 8)
    print(
        "PASS all five rooms with both sky point types and both common patrols, Crimson routes agree with native island flyer"
    )
    guest_links = rathian[538][2]
    if narga:
        stock = {
            k.split(chr(92))[1]: d
            for k, t, d in readarc(gu("arc/enemy/em037_00.arc"))[1]
            if k.startswith("enemy" + chr(92))
        }
        guest_links = stock["area_link"]
        mask = up("<H", stock["map_info"], 528)[0]
        assert {n for n in range(16) if mask & (1 << n)} == set(guest_rooms)
        assert {o["mAreaNo"] for o in on_island(stock["area_select"])} == set(
            guest_rooms
        )
        print(
            "PASS stock Nargacuga has six island rooms including the Area 6 spawn and all five call destinations"
        )
    for actor, links, rooms in [
        (ar.q, rows[536][2], island.AREAS),
        (ar.r, guest_links, guest_rooms),
    ]:
        ar.w(actor + 0x7618, ref)
        ar.w(actor + 0x73F5, 7)
        obj = next(
            o
            for o in island.xf.walk(island.xf.parse(links))
            if o.get("mMapNo") == 6 and o["mKind"] & 1
        )
        arr = obj["mAreaSelDataArray"]["mpArray"]
        for i, rec in enumerate(arr):
            p = ref + 128 + 32 * i
            ar.w(ref + 64 + 4 * i, p)
            ar.c.mem_write(
                p + 4, bytes([255] + [rec[f"A{k:02}"] for k in range(1, 13)])
            )
        for a in rooms:
            for dest in rooms:
                if a == dest:
                    continue
                distance = arr[a][f"A{dest:02}"]
                for roll in range(16):
                    ar.c.mem_write(MAIN + 0x7CC110, rt.asm(0, f"mov r0,#{roll};bx lr"))
                    ar.c.ctl_remove_cache(MAIN + 0x7CC110, MAIN + 0x7CC118)
                    hop = ar.run(MAIN, 0xB31A0, [actor, a, dest])
                    assert hop in rooms and arr[hop][f"A{dest:02}"] == distance - 1, (
                        a,
                        dest,
                        hop,
                        distance,
                    )
                    total += 1
    assert total == (800 if narga else 640)
    print("PASS", total, "native next-hop decisions over Deserted Island")
    rooms = island.AREAS

    w = ar.w
    w(ar.q + 0x7608, ref)
    w(ref + 0x68, 1)
    w(ref + 0x74, ref + 128)
    w(ref + 128, ref + 256)
    w(ref + 256 + 24, ref + 512)
    count = 0
    for obj in on_island(rows[539][2]):
        a = obj["mAreaNo"]
        opts = obj["mAreaSelDataArray"]["mpArray"]
        w(ref + 256 + 4, 6 | (a << 8))
        w(ref + 256 + 12, len(opts))
        for j, o in enumerate(opts):
            p = ref + 1024 + 32 * j
            w(ref + 512 + 4 * j, p)
            ar.c.mem_write(
                p + 4,
                pk(
                    "<H11B",
                    o["Status"],
                    o["RouteNo"],
                    o["Param"],
                    o["BackArea"],
                    *[o[f"Next{k}Area"] for k in range(1, 5)],
                    *[o[f"Next{k}Rand"] for k in range(1, 5)],
                ),
            )
        for route in (0,):
            ar.c.mem_write(ar.q + 0x301A6, bytes([route]))
            for prev in [255, *rooms, 11]:
                if prev == a:
                    continue
                ar.w(ar.q + 0x73F7, prev)
                selected = ar.run(MAIN, 0xB7B1C, [ar.q, 6, a, 1])
                index = (selected - ref - 1024) // 32
                assert selected == ref + 1024 + 32 * index and 0 <= index < len(opts), (
                    a,
                    prev,
                    hex(selected),
                )
                sel = opts[index]
                assert sel["RouteNo"] == 0
                ok = [
                    (sel[f"Next{i}Area"], sel[f"Next{i}Rand"])
                    for i in range(1, 5)
                    if sel[f"Next{i}Area"] != 255
                ]
                assert sum(weight for room, weight in ok) == 100 and all(
                    room in rooms and a != room for room, weight in ok
                )
                if a == 5 and prev == 255:
                    assert ok == [(2, 100)]
                count += 1
    print(
        "PASS", count, "native area choices including fresh Area 5 departure toward 2"
    )


def combat(
    parts,
    path,
    *,
    narga=False,
    sparks=False,
    dynamic_sac=False,
    regular_fit=False,
    separate=False,
):
    from revision4 import records, name

    ns = parts[rt.NS]
    old = readarc(parts[OLD])[1]
    new = readarc(parts[ACTOR])[1]
    differences = [j for j, (a, b) in enumerate(zip(old, new)) if a != b]
    expected = [
        0,
        1,
        # R14 repaired Crimson's gloss. In R17 both are decoded from the
        # equivalent BC2 channels in the two source textures.
        *([2] if dynamic_sac and not regular_fit else []),
        4,
        365,
        392,
        526,
        531,
        536,
        537,
        538,
        539,
        540,
        545,
    ]
    if separate:
        assert regular_fit and sparks and dynamic_sac
        expected = sorted(expected + [2, 3, 5, 481, 482, 513, 524, 525])
    assert differences == expected, differences
    assert len(new) >= 546 and new[-1][2].startswith(b"EAN")
    for rows, q, who, element, dur in [
        (new, CQ, CID, 65, [150, 160, 160]),
        (old, Q, ID, 5, [130, 120, 120]),
    ]:
        print("Quest", q, "Thunder" if q == CQ else "Fire")
        effects = dict(records(rows[392][2], 2))
        assert (
            name(effects[880]) == rows[365][0]
            and effects[880][-160:] == dict(records(old[392][2], 2))[880][-160:]
        )
        d = rows[526][2]
        assert [
            i
            for i in range(up("<I", d, 8)[0] - 1)
            if up("<H", d, 16 + i * 32 + 12)[0] not in (0, 1)
        ] == [68, 69]
        assert all(up("<H", d, 16 + 32 * i + 12)[0] == element for i in (68, 69))
        image = tests.tests.load_main(path)

        def arena():
            ar = tests.Arena(ns, image)
            ar.w(RAM + 0xA0E0, q)
            if q == CQ:
                ar.w(ar.q + 0x1054, 5)
                ar.w(ar.r + 0x1054, 6 if narga else 8)
                if narga:
                    ar.w(ar.r + 0xB5F0, 37)
            return ar

        tests.spawn_test(arena(), parts, Q=q, guest_id=37 if q == CQ and narga else 1)
        tests.dispatch_test(arena(), start=5 if q == CQ else 6)
        if q == Q:
            tests.song_test(arena())
        tests.break_test(arena(), rows, points=dur, rest_sac=dynamic_sac and q == CQ)
        if q == Q:
            tests.journey(arena(), rows)
        else:
            island_test(arena, rows, narga=narga)
        (percent,) = up("<H", parts[NX + ext(q)], 109)
        assert percent == (135 if regular_fit and q == Q else 125)
        tests.tests.simulate(
            parts,
            rows[:386] + rows[392:],
            path,
            r4=True,
            r5=tests.r6,
            scale=percent / 100,
            Q=q,
            ID=who,
            element=element,
            forward_cue=28 if sparks and q == CQ else 24,
        )
    print(
        "PASS thunder with active voltstones, physical fallback after breaking both, regular fire intact. R10 projectile and flight banks unchanged."
    )


def routing(before, parts):
    ns = parts[rt.NS]
    board_test(ns, parts[NX + ext(Q)], (before[rt.NS], parts[NX + ext(CQ)]))
    routes(ns)
    routes(ns, Q=CQ, ID=CID, NAME=CNAME, ICON=CICON, roster=171, sheet=b"cpeco")
    c, u, w, call = machine(ns)
    call(0x17FA00, 0x17FA4C)
    for i, id_, name, number in [(170, ID, NAME, NOTE), (171, CID, CNAME, CNOTE)]:
        o = B + 0x250500 + 16 * i
        assert u(o) == name and u(o + 4) & 65535 == id_ and u(o + 8) & 65535 == number
    assert u(o + 20) == 0xFFFFFFFF
    print(
        "PASS both roster records, names, portrait IDs and Notes references are distinct."
    )
    test_gear.verify_map(ns)
    test_gear.verify_loot(ns)
    test_gear.verify_history(ns)
    print("Crimson equipment and rewards")
    test_gear.verify_loot(ns, Q=CQ, ID=CID, breaks=hooks.BREAK, carves=hooks.NEW)
    test_gear.verify_history(ns, Q=CQ, ID=CID, extra=1)
    test_gear.verify_selection(ns, extra=1)
    test_gear.verify_selection(ns, invalid_extra=1)


def integrity(parts, *, narga=False):
    rows = readarc(parts[NX + quest(CQ)])[1]
    d = parts[NX + ext(CQ)]
    assert (
        rows[-1][2] == d and d[20] == 6 and d[214:220] == bytes([CICON + 4]) + bytes(5)
    )
    assert (
        up("<I", d, 12)[0] == CQ
        and rows[0][2][12] == 5
        and rows[1][2][12] == (6 if narga else 8)
    )
    for i in (0, 1, 3, 6, 7, 8):
        assert rows[i][0].split(chr(92))[-1].encode() + bytes(1) in rows[10][2]
    for i, (k, t, b) in enumerate(rows[10:]):
        path = (
            NX
            + k.replace(chr(92), "/")
            + (".qdl" if i == 0 else ".ext" if i == 8 else ".gmd")
        )
        assert b == parts[path]
        if 0 < i < 8:
            title, _, _, goal = TEXT[k[-3:]]
            assert title.encode() in b and goal.encode() in b
    assert all(parts[k] == v for k, v in bird.portraits(5, 0, "cpeco").items())
    print(
        "PASS Deserted Island, Crimson-only board, actual and loose quest records in seven languages and MH3U icon at both sizes"
    )
    d = rows[6][2]
    rewards = {up("<H", d, 24 + 4 * i)[0] for i in range(d[9])}
    assert (
        rewards == {SHARD, VOLT, WING, FEATHER, BEAK}
        and sum(d[27 : 27 + 4 * d[9] : 4]) == 100
    )
    field = readarc(parts[ACTOR])[1][545][2]
    assert readarc(parts[RESULT])[1][-1] == (hooks.NEW, loot.HAGI, field)
    drop = parts[rt.NS][256 + hooks.BREAK : 256 + hooks.BREAK + 468]
    for data in (field, drop):
        assert all(pk("<H", x) in data for x in rewards)
        assert all(pk("<H", x) not in data for x in (FLINT, SAC, SCALE))
    tables = {k: (i, n, d) for k, i, n, h, d in catalog.tables(parts[TABLE])}
    assert tables["GMD/monsterName"][2][0] == "Crimson Qurupeco" and tables[
        "GMD/HN_MonsterListMsg"
    ][2][0].startswith("A subspecies")
    assert tables["GMD/itemData"][2][:8:2] == [
        "C.Peco Shard",
        "C.Peco Fellwing",
        "High Voltstone",
        "C.Peco Scrap+",
    ]
    tab = lambda k: tables["table" + chr(92) + k]
    for k in range(5):
        data = tab(f"armorCreateA{k:02}")[2]
        assert up("<HH", data) == (1422, 1423)
    data = tab("armorProcessA00")[2]
    for j in range(6):
        assert up("<HH", data, j * 38) == (1422, 1423)
    for n, (_, src, dst) in GEAR.items():
        i, _, b = tab(f"weapon{n:02}BaseData")
        assert i == spec.LAST[n] + 1 and up("<IH", b) == (i, dst)
        assert tab(f"weapon{n:02}LevelData")[2][4:6] == bytes([i, 1])
        assert up("<HH", tab(f"weaponCreateW{n:02}")[2]) == (1, i)
    for k in [f"armorCreateA{a:02}" for a in range(5)] + [
        f"weaponCreateW{n:02}" for n in GEAR
    ]:
        data = tab(k)[2][-32:]
        assert up("<H", data, 20) == (TRIM,)
        assert {up("<H", data, x)[0] for x in range(0, 16, 4)} <= rewards
    print(
        "PASS target rewards, result and field carves, break drops, four item names, ten armor pieces and upgrades, seven weapon levels and forge ingredients"
    )


def visuals(before, parts):
    from view import geo

    check.prepare()
    count = mats = 0
    for k in sorted(parts.keys() - before.keys()):
        if not k.startswith(NX + "arc/"):
            continue
        rows = readarc(parts[k])[1]
        for name, model, imgs in check.materials(rows[:6] if k == ACTOR else rows):
            shapes = geo(model, models.regear.transforms(model), imgs)
            assert shapes and all(np.isfinite(p).all() for p, im, cut in shapes)
            mats += len(imgs)
            count += 1
    rows = readarc(parts[ACTOR])[1]
    source = w.cafe(w.em(51))
    assert np.array_equal(tex.decode(rows[0][2]), tex.decode(gx.gu(source[0][2])))
    assert rows[531][2][140:220] == source[8][2][208:288]
    for b in (False, True):
        check.visible(rows, b)
    assert count == 31
    print(
        "PASS",
        count,
        "models,",
        mats,
        "material bindings, body albedo and hitzones match MH3U em051, intact and broken groups",
    )
    check.gear_sources(
        parts,
        ARMOR,
        157,
        {n: (None, None, None, src, dst) for n, (_, src, dst) in GEAR.items()},
    )


if __name__ == "__main__":
    prev, parts, stats = packages()
    routing(prev, parts)
    integrity(parts)
    visuals(prev, parts)
    combat(parts, Path(sys.argv[1]))
