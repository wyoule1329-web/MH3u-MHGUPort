"""Player travel on the shared Sandy Plains. Keep GU enemy and gathering records."""

import struct
import numpy as np
import sbc
from scan import mod, readarc, rodata, pk, put, up, NX

MAP = NX + "loc/arc/stage/map_com/m40.arc"
# Internal scenery slots and the map numbers shown to a hunter.
DISPLAY = (0, 1, 2, 3, 4, 5, 8, 9, 10, 7, 11, 6)


# The source RPX table includes two returns at the same XZ for the ruined wall.
# Interpret the upper landing first, as a single GU entrance per origin.
def routes():
    d = rodata()
    pointers = 0xFAAD30 - 0xDE4360 - 0x10A000
    off = 0xFAB158 - 0xDE4360 - 0x10A000
    result = {}
    for a in range(12):
        assert up(">I", d, pointers + 4 * a)[0] == off + 0x1010A000
        while d[off] != 255:
            dst, var, flag, x, y, z, r, h, _, _, _, X, Y, Z, yaw = up(
                ">BBH11fI", d, off
            )
            off += 52
            key = (a, dst)
            row = (x, y, z, r, h, X, Y, Z, yaw)
            if key in result:
                assert (
                    key == (10, 9)
                    and result[key] == row[:6] + (300.0,) + row[7:]
                    and Y == 0
                )
            else:
                result[key] = row
        off += 52
    assert len(result) == 39 and off == 0xFABBE8 - 0xDE4360 - 0x10A000
    return result


def chunks(raw):
    assert up("<4sI", raw, 0) == (b"SIS\0", 6)
    o = 24
    for size in [28, 28, 20, 24]:
        n = up("<I", raw, o)[0]
        o += 4
        yield [(j, raw[j : j + size]) for j in range(o, o + n * size, size)]
        o += n * size
    assert o == len(raw)


# Only expand a mouth where a direct approach runs into collision or
# off a walkable face. These keys use the hunter's displayed area numbers.
WIDER = {
    (0, 7): 1190.0,
    (6, 5): 4120.0,
    (6, 7): 4240.0,
}


def exit_zone(pair, row):
    x, y, z, r, h = row[:5]
    if pair == (10, 11):
        # The original trigger needs the sand-fall event, below the solid
        # GU floor. Use the same centre in plan, inside the depression.
        return x, -365.0, z, 540.0, 510.0
    if pair == (11, 10):
        # The return chute bends behind a solid wall. Use its near lip.
        return -5250.0, -150.0, -1170.0, 1000.0, 1800.0
    if pair == (7, 11):
        # Only the upper floor at 300..310 is a valid entrance.
        # Retain the approach axis with a narrower rim. The wider volume
        # caught part of the ramp to Area 2. Keep the last climb available.
        return -2313.0, 280.0, 2409.0, 630.0, 180.0
    if pair == (5, 6):
        # The taller passage shares a shoulder with 5 to 7. Narrow it
        # along the same axis so a single position cannot trigger both.
        return -1489.0, y, 2030.0, 580.0, h
    return x, y, z, WIDER.get(pair, r), h


def portals(raw, room, src, log):
    _, ex, arr, _ = chunks(raw)
    out = bytearray(raw)
    for j, t in ex:
        d = t[17]
        pair = DISPLAY[room], DISPLAY[d]
        row = src[room, d]
        zone = exit_zone(pair, row)
        put("<3f", out, j + 4, *zone[:3])
        put("<2f", out, j + 20, *zone[3:])
        log["%d->%d" % pair] = dict(source=list(row[:5]), installed=list(zone))
    for j, t in arr:
        incoming = t[17]
        if incoming == 255:
            continue
        x, y, z, yaw = src[incoming, room][5:]
        assert up("<H", t, 18)[0] == yaw
        if (incoming, room) == (10, 9):
            assert (x, y, z) == (-1680.0, 300.0, 1630.0)
            # The deck slopes 0.3062 above the nominal height at this XZ.
            put("<3f", out, j + 4, x, y + 5.30619132, z)
        else:
            X, Y, Z = up("<3f", t, 4)
            assert X == x and Z == z
    return bytes(out)


def wall(raw, camp):
    """Use the GU Tundra contact and reverse-facing pull-up strip on the ruin."""
    s = sbc.parse(raw)
    assert sbc.write_gu(s) == raw and (s["nA"], s["nB"], s["nC"], s["nG"]) == (
        1088,
        1106,
        1070,
        9,
    )
    groups = np.frombuffer(s["groups"], "<u4").reshape(-1, 8).copy()
    donor = np.frombuffer(sbc.parse(camp)["groups"], "<u4").reshape(-1, 8)
    assert tuple(donor[4, :3]) == (0x2000001, 30, 0x408)
    assert tuple(donor[8, :3]) == (0x20004F1, 0, 0x10001)
    assert tuple(donor[1, :3]) == (0x201007F, 0, 8)
    groups[1] = donor[4]
    # The small return-facing stops cross the landing at y=200..350.
    # Apply the same lateral mask as the Tundra setup.
    groups[4] = donor[1]
    groups = np.vstack([groups, donor[8]])
    verts = np.frombuffer(s["verts"], "<f4").reshape(-1, 4).tolist()
    tris = list(struct.iter_unpack("<3f4HI4sI", s["tris"]))
    faces = list(struct.iter_unpack("<HH4sH", s["polys"]))
    assert [i for i, t in enumerate(tris) if t[6] == 1] == list(range(58, 78))
    assert all(j == 65535 for i, j, _, g in faces if g == 1)
    lip = {}

    def above(i):
        if i not in lip:
            x, y, z, w = verts[i]
            assert abs(y - 300) < 0.02
            lip[i] = len(verts)
            verts.append([x, y + 200, z, w])
        return lip[i]

    def triangle(i, j, k, g, flags):
        p, q, r = np.array([verts[h][:3] for h in (i, j, k)])
        n = np.cross(q - p, r - p)
        assert np.linalg.norm(n) > 100
        return (*n / np.linalg.norm(n), i, j, k, g, 0, bytes(flags), 0)

    # All ten original lower sections follow a curved rim. Match the
    # winding and edge flags of the native two-triangle GU climb face.
    for off in range(58, 78, 2):
        ref = tris[off]
        ids = set(ref[3:6] + tris[off + 1][3:6])
        l, r = sorted(i for i in ids if verts[i][1] > 0)

        def foot(i):
            (a,) = [
                k
                for k in ids
                if verts[k][1] < 0
                and np.linalg.norm(np.subtract(verts[k][::2], verts[i][::2])) < 0.02
            ]
            return a

        if np.dot(triangle(foot(l), l, r, 1, (0, 0, 2, 0))[:3], ref[:3]) < 0:
            l, r = r, l
        lo, hi = above(l), above(r)
        tris[off] = triangle(foot(l), l, r, 1, (0, 0, 2, 0))
        tris[off + 1] = triangle(foot(l), r, foot(r), 1, (2, 0, 0, 0))
        for t in [
            triangle(lo, l, r, 9, (4, 0, 1, 0)),
            triangle(lo, r, hi, 9, (1, 4, 0, 0)),
        ]:
            assert np.dot(t[:3], ref[:3]) < -0.9999
            faces.append((len(tris), 65535, b"\xff" * 4, 9))
            tris.append(t)
    assert len(lip) == 11
    bounds = np.frombuffer(s["bbox"], "<f4").reshape(2, 4)
    assert (np.array(verts) >= bounds[0]).all() and (np.array(verts) <= bounds[1]).all()
    s.update(
        nA=len(faces),
        nB=len(tris),
        nC=len(verts),
        nG=len(groups),
        groups=groups.tobytes(),
        verts=np.asarray(verts, "<f4").tobytes(),
        tris=b"".join(pk("<3f4HI4sI", *t) for t in tris),
        polys=b"".join(pk("<HH4sH", *p) for p in faces),
    )
    s["parts"][0]["pairs"] = (0, len(faces), 0, len(tris), 0, len(verts))
    s["aabb"] = sbc.build_aabbs(s)
    (grid,) = s["grids"]
    s["grids"] = [sbc.build_grid(s, 0, grid["nx"], grid["nz"])]
    result = sbc.write_gu(s)
    assert sbc.write_gu(sbc.parse(result)) == result
    return result


def updated():
    raw = mod(MAP[len(NX) :])
    rows = readarc(raw)[1]
    camp = next(
        d
        for k, t, d in readarc(mod("loc/arc/stage/map_com/m38.arc"))[1]
        if k.endswith("a00d-a-w00")
    )
    src = routes()
    log = {}
    changes = {}
    for index, (k, t, d) in enumerate(rows):
        if k.endswith("m05a09d-a-w00"):
            changes[index] = wall(d, camp)
        if t == 0x65375D5:
            a = int(k[-8:-6])
            changes[index] = portals(d, a, src, log)
    assert len(changes) == 13 and len(log) == 39
    return repack(raw, rows, changes), log


def repack(raw, rows, changes):
    import zlib

    # Leave unchanged compressed data, flags and the original resource order intact.
    out = bytearray(raw[: up("<I", raw, 88)[0]])
    for j in range(len(rows)):
        p = 80 + 80 * j
        n, size, o = up("<3I", raw, p)
        member = raw[o : o + n]
        if j in changes:
            member = zlib.compress(changes[j], 9)
            size = (size & 0xE0000000) | len(changes[j])
        put("<3I", out, p, len(member), size, len(out))
        out.extend(member)
    assert readarc(out)[1] == [
        (k, t, changes.get(i, d)) for i, (k, t, d) in enumerate(rows)
    ]
    return bytes(out)
