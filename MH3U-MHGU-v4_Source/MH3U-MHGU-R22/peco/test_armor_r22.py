"""Inspect the packaged R22 files and rerun the High Rank gameplay checks."""

import json
import sys
from pathlib import Path
from struct import unpack_from as read

import armor_r22 as r
import board_r21 as board
import check
import hr_gear as gear
import preview_r22 as render
import test_board_r21 as boards
import test_hr as hr
from hr_data import HUNTS
from runtime import NS
from scan import NX, M, catalog, gmd_strings, one, readarc, sha, table, tm
from test_r16 import unzip


def packages():
    info = json.loads((r.DEST / "build.json").read_text())
    old = unzip(board.FULL, r.DIGEST)
    new = unzip(r.FULL, info["sha256"])
    delta = unzip(r.UPDATE, info["delta"])
    undo = unzip(r.UNDO, info["rollback"])
    assert len(new) == 577 and len(delta) == 47
    assert old | delta == new and new | undo == old
    assert set(undo) == set(delta) == {k for k in old if old[k] != new[k]}
    assert set(delta) - {r.DB} <= {
        NX + r.helmet(g, h.slot + j) for g in "mf" for j in (0, 1) for h in HUNTS
    }
    assert all(
        sha(d) == info["files"][k]["sha256"] and len(d) == info["files"][k]["size"]
        for k, d in new.items()
    )
    assert (
        info["quests"] == json.loads((board.DEST / "build.json").read_text())["quests"]
    )
    print(
        "PASS Update and rollback reproduce all 577 files. Only 46 helmet archives and tundra.bin change. Quest and executable bytes match R21."
    )
    return old, new, info["gear"]


def helmets(old, new):
    allowed = {469 + 20 * i + b for i in range(32) for b in (0, 1, 6, 7)}
    unchanged = []
    for g in "mf":
        # The male clean-shaven option has a single dummy triangle in group 13.
        hair = []
        for j in range(30):
            parts = render.native(g, "hair", j)
            assert bool(parts) != (g == "m" and j == 13)
            hair.append([(u, p[:, 1].max()) for u, p, _, _ in parts])
        for n in sorted(r.PROFILES):
            path = NX + r.helmet(g, n)
            a, b = [readarc(d[path])[1] for d in (old, new)]
            if old[path] == new[path]:
                unchanged.append((g, n))
            assert [(k, t, d if t != r.XFS else None) for k, t, d in a] == [
                (k, t, d if t != r.XFS else None) for k, t, d in b
            ]
            x, y = one(a, r.XFS), one(b, r.XFS)
            assert (
                len(x) == len(y) == 1097
                and {i for i in range(len(x)) if x[i] != y[i]} <= allowed
            )
            donor = r.PROFILES[n][g == "f"]
            ref = one(readarc(gear.get(r.helmet(g, donor)))[1], r.XFS)
            top = tm.parse(one(b, M))["aabb"][5]
            open_top = n in (284, 285, 288, 289) or (
                g == "f" and n in (269, 270, 291, 497, 498, 499, 500)
            )
            for style in range(32):
                ix = 469 + 20 * style
                h, face = read("<H4xH", y, ix)
                assert (h, face) == read("<H4xH", ref, ix)
                if open_top:
                    assert h & 1 and face == 65535
                if g == "m" and n in (296, 294, 295, 519, 520):
                    assert (h, face) == (0xFC00, 0x01FF)
                if g == "m" and n == 297:
                    assert (h, face) == (0xFC00, 0xEDFF)
                if g == "f" and n in (296, 297):
                    assert (h, face) == (0xFC00, 0xEFFF)
                if style < 30:
                    active = [ymax for u, ymax in hair[style] if h & (1 << u)]
                    if open_top:
                        assert bool(active) == bool(hair[style])
                    else:
                        assert all(ymax <= top + 0.01 for ymax in active), (
                            g,
                            n,
                            style,
                            active,
                            top,
                        )
    assert unchanged == [("f", 290), ("f", 517)]
    print(
        "PASS 48 helmets and 1,536 hairstyle visibility records. Helmet meshes, textures, materials and unrelated control bytes are unchanged."
    )
    print(
        "PASS All 30 hair resources per character model checked against the masks. Open crowns retain hair. No enabled hair group extends above a covered helmet’s bounding box in the rest pose."
    )
    armor = [k for k in new if "/player/" in k and k not in gear.source.namelist()]
    assert len(armor) == 240
    for k in armor:
        assert list(check.materials(readarc(new[k])[1])), k
    print("PASS All 240 armor files resolve their texture and material bindings.")


def smithy(old, new, stats):
    base = gear.get(gear.TUNDRA)
    assert (
        list(catalog.sections(new))[:-2]
        == list(catalog.sections(old))[:-2]
        == list(catalog.sections(base))
    )

    def entries(raw):
        return {
            (k, i): (n, h, d)
            for k, i, n, h, d in list(catalog.tables(raw))[
                len(list(catalog.tables(base))) :
            ]
        }

    a, b = entries(old), entries(new)
    series = ("table\\armorSeriesData", 1424)
    name = ("GMD/armorSeriesData", 14240)
    ups = "table\\armorProcessA00"
    assert b.keys() - a.keys() == {(ups, 5673)} and not a.keys() - b.keys()
    for key in a:
        if key[0] != ups and key not in (name, series):
            assert a[key][0::2] == b[key][0::2]
    assert b[series][0] == 24 and b[name][0] == 240
    before, after = a[name][-1], b[name][-1]
    changes = 0
    for i, (src, dst) in enumerate(zip(before, after, strict=True)):
        assert dst == (src if i % 10 >= 5 else src.removeprefix("HR "))
        if i % 10 < 5:
            assert dst and not dst.startswith("HR ")
        changes += src != dst
    assert changes == 210 and len(after) == 1680
    print(
        "PASS Seven language slots, 840 names checked, 210 prefix removals, 840 descriptions preserved. Items, unlock materials and forge recipes match R21."
    )
    resident = table("loc/arc/resident.arc")
    names = gmd_strings(table("eng/arc/resident_eng.arc")["armorSeriesData_eng"])
    src = resident["armorSeriesData"]
    growth = resident["armorBuildData"]
    assert read("<I", growth, 4) == (22,)
    expected = [307, 307, 264, 264, 327, 722, 375, 375, 728, 410, 452, 1357]
    prev, now = a[series][-1], b[series][-1]
    rows = {}
    next_index = 5607
    for (k, i), (n, h, d) in b.items():
        if not k.startswith("GMD/"):
            assert len(d) + 64 <= 4096
        if k != ups:
            continue
        assert i == next_index and n * 38 == len(d) and h[8:28] == a[ups, 5607][1][8:28]
        next_index += n
        for j in range(n):
            row = d[j * 38 : j * 38 + 38]
            x, y, zero, zero2, lvl, sph, num, part, count = read("<6HBHB", row)
            assert y == x + 1 and not zero and not zero2 and not any(row[16:])
            assert x % 2 == 0 and num == count == 1
            assert (x, lvl) not in rows
            rows[x, lvl] = (row, sph, part)
    assert len(rows) == stats["upgrade_pairs"] == 126 and next_index == 5733
    refs, _ = gear.items()
    total = 0
    for ix, hunt in enumerate(HUNTS):
        first = 1424 + 2 * ix
        for j in (0, 1):
            k = 2 * ix + j
            pre = prev[127 * k : 127 * (k + 1)]
            cur = now[127 * k : 127 * (k + 1)]
            assert pre[:104] == cur[:104] and pre[108:] == cur[108:]
            assert read("<I", cur) == (first + j,) and read("<H", cur, 11) == (
                hunt.slot + j,
            )
            ri = expected[ix] + j
            if ri < 1287:
                ref = src[8 + 127 * ri : 8 + 127 * (ri + 1)]
                label = names[10 * ri]
            else:
                [ref] = [
                    raw[127 * (ri - start) : 127 * (ri - start + 1)]
                    for start, n, _, raw in gear.db()[series[0]]
                    if start <= ri < start + n
                ]
                [label] = [
                    raw[10 * ri - start]
                    for start, n, _, raw in gear.db()[name[0]]
                    if start <= 10 * ri < start + n
                ]
            assert cur[104:108] == ref[104:108] and read("<I", ref) == (ri,)
            cap, extra, value, curve = cur[104:108]
            assert (cap, extra) == ((7, 3) if ix in (8, 10, 11) else (8, 4))
            assert curve == (3 if cap == 7 else 2) + 6 * j
            states = [value]
            for level in range(2, cap + extra + 1):
                rec, sph, part = rows[first, level]
                if level <= 7:
                    off = (6 * ix + level - 2) * 38
                    assert rec == a[ups, 5607][-1][off : off + 38]
                else:
                    assert (
                        sph
                        == ([350, 350, 350, 351, 352] if cap == 8 else [352, 352, 352])[
                            level - 8
                        ]
                    )
                assert part == refs[hunt.parts[(level - 2) % 3]]
                inc = growth[8 + 20 * curve + level - 2]
                assert inc > 0
                states.append(states[-1] + inc)
            report = stats["armor"][k]
            assert (
                report["levels"] == states
                and report["armor"] == after[10 * k : 10 * k + 5]
            )
            total += 5 * len(states)
            print(
                f"PASS {after[10 * k]} matches {label} through level {len(states)}   "
                + ", ".join(map(str, states))
            )
    assert total == 1380
    assert (
        stats["free"]
        == 0x1C0000
        - len(new)
        - sum(
            len(gear.prior(k)) for k in gear.files if k.endswith(".bin") and k != r.DB
        )
        > 0
    )
    print(
        f"PASS 120 pieces, {total} defense values including upgrades, 126 paired upgrade recipes in two contiguous blocks. {stats['free']:,} bytes of shared pool remain."
    )


def parse_game_records(full, image):
    """Call the GU readers selected by each table header on zeroed objects."""
    from struct import pack

    import test_routes as env

    cpu, u, w, call = env.machine(full[NS])
    cpu.mem_write(env.M, image)
    reader = env.RAM + 0x20000
    buf = reader + 0x100
    obj = reader + 0x2200
    vt = env.M + 0x1787AD8
    # Relocate the buffered-reader function pointers for the test load base.
    for j in range(16):
        addr = vt + 4 * j
        assert 0x826000 <= u(addr) < 0x828000
        w(addr, env.M + u(addr))
    sizes = []
    count = 0
    offset = len(list(catalog.tables(gear.get(gear.TUNDRA))))
    for key, first, n, h, d in list(catalog.tables(full[r.DB]))[offset:]:
        if not key.startswith("table\\armor"):
            continue
        parse, mem, size = read("<IHH", h, 20)
        cpu.mem_write(buf, d + bytes(64))
        cpu.mem_write(reader, pack("<6I", vt, 0, buf, 0, len(d) + 64, len(d) + 64))
        for j in range(n):
            cpu.mem_write(obj, bytes(mem))
            call(env.M - env.B + parse, r0=obj, r1=reader)
            assert u(reader + 12) == (j + 1) * size
            row = d[j * size : (j + 1) * size]
            live = bytes(cpu.mem_read(obj, mem))
            if key.endswith("SeriesData"):
                assert live[4:8] == row[:4] and live[116:120] == row[104:108]
            else:
                assert live[4:14] == row[:10]
                stride = 3 if size == 38 else 4
                for k in range(4):
                    src = 10 + k * stride
                    assert live[14 + 2 * k : 16 + 2 * k] == row[src : src + 2]
                    assert live[22 + k] == row[src + 2]
            count += 1
        if key.endswith("ProcessA00"):
            sizes.append((first, n, u(reader + 12)))
    assert count == 210 and sizes == [(5607, 66, 2508), (5673, 60, 2280)]
    print(
        "PASS MHGU 1.4 ARM parsers consumed 24 series, 60 forge recipes and both upgrade blocks in full. Decoded defenses and recipe fields agree with the ZIP."
    )


if __name__ == "__main__":
    old, full, stats = packages()
    check.prepare()
    helmets(old, full)
    smithy(old[r.DB], full[r.DB], stats)
    hr.save_checks(full[NS])
    start = unzip(board.INPUT, board.DIGEST)
    boards.awards(start, full, *boards.compare(start, full))
    path = Path(sys.argv[1])
    image = hr.load_main(path)
    parse_game_records(full, image)
    hr.archives(full, stars=boards.EXPECTED)
    hr.runtime(full, image, stars=boards.EXPECTED)
    hr.sequence(image, hr.r19.load18()[0], full)
    hr.peco(full, image, path)
