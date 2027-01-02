"""Test the packaged map with GU's native point query and player area change."""

import json
from pathlib import Path
import sys
import numpy as np

from revision10 import (
    load9,
    MAP,
    PATCH10,
    DELTA10,
    UNDO10,
    R10,
    archive,
    readarc,
    plains,
    prior,
    sha,
    up,
    DECK,
    geometry,
)
from revision9 import DATA, QUEST, ICON, HOST, runtime, pk
from test_r9 import surfaces, heights, clearance, climb
from test_r8 import Arena, B, M, RAM, tests

D = plains.DISPLAY


class Travel(Arena):
    """Emulate the stock ARM travel routines on the installed SIS rows."""

    stage = RAM + 0x80000
    player = RAM + 0x84000
    temp = RAM + 0x87000

    def __init__(self, parts, image):
        super().__init__(parts[runtime.NS], image)
        # Resolve the three manager references in the test VM. The quest
        # check, player lookup, player state and move permission stand in
        # for services outside the travel code. The entry search, volume
        # math, arrival match and writes to transition state run in GU.
        for offset, addr in (
            (0x1838D28, RAM + 0xA000),
            (0x1838D80, self.player),
            (0x1838BB4, self.stage),
        ):
            value = self.u(M + offset)
            self.w(M + offset, M + value)
            self.w(M + value, addr)
        for offset in (0x3A5ED0, 0x2F722C):
            self.c.mem_write(M + offset, runtime.asm(0, "mov r0,#0; bx lr"))
        self.c.mem_write(M + 0x276278, runtime.asm(0, "bx lr"))
        self.w(self.player, self.temp)
        self.w(self.temp + 0x378, self.temp + 0x400)
        self.c.mem_write(self.temp + 0x400, runtime.asm(0, "mov r0,#1; bx lr"))
        self.w(self.stage + 0x48, 5)
        # Run the V3 camp exception in the actual exit loop, relocating
        # only the jumps between main and subsdk1 to the test VM bases.
        ips = parts[runtime.IPS]
        gate = 0x50012C
        entry = ips.index(pk(">IH", gate + 256, 4)) + 6
        assert up("<I", ips, entry) == (0xE28FF78D,)
        assert gate + 8 + 0x2340000 == 0x2715000 + 0x12B134
        self.c.mem_write(M + gate, runtime.asm(M + gate, f"b {B + 0x12B134}"))
        for ptr, target in [(0x1B1234, gate + 8), (0x1B1238, 0x500198)]:
            assert (self.u(B + ptr) - B + 0x2715000) & 0xFFFFFFFF == target
            self.w(B + ptr, M + target)
        # Same test configuration switches as test_gear.verify_map.
        for offset in (0xFA9C, 0xFED0, 0x101C0):
            self.c.mem_write(B + offset, runtime.asm(0, "mov r0,#1; bx lr"))
        descriptor = self.run(B, 0x10D38, [])
        assert (
            descriptor
            and self.u8(descriptor + 4) == 5
            and self.u8(descriptor + 5) == 40
        )
        assert self.run(B, 0xCA120, []) == 0
        print(
            "PASS verified the V3 exit hook and loaded its two return paths for quest 11165."
        )

    def load_map(self, rows):
        for k, t, b in rows:
            if t != 0x65375D5:
                continue
            a = int(k[-8:-6])
            sis = RAM + 0x90000 + a * 0x1000
            self.w(self.stage + 0x388 + a * 4, sis)
            _, ex, arr, _ = plains.chunks(b)
            for count, base, items in (
                (0xB8, sis + 0x100, ex),
                (0xCC, sis + 0x500, arr),
            ):
                assert len(items) < 12
                self.w(sis + count, len(items))
                self.w(sis + count + 12, base)
                for j, (_, row) in enumerate(items):
                    obj = base + 0x40 + j * 0x40
                    self.w(base + 4 * j, obj)
                    assert row[:4] == bytes(4)
                    self.w(obj + 4, 0)
                    self.c.mem_write(obj + 0x10, row[4:16])
                    self.c.mem_write(obj + 0x20, row[16:])

    def query(self, a, pt):
        self.c.mem_write(self.player + 0x40, pk("<3f", *pt))
        self.w(self.temp, 0)
        ok = self.run(M, 0x50028C, [self.stage, a, self.player + 0x40, self.temp])
        row = self.u(self.temp)
        assert ok == int(bool(row))
        return self.u8(row + 0x21) if ok else None

    def move(self, a, pt):
        self.w(self.player + 0x1054, a)
        self.w(self.stage + 0x1A4, 0)
        self.w(self.stage + 0x48, 5 | (a << 8) | (255 << 16))
        self.c.mem_write(self.player + 0x40, pk("<3f", *pt))
        ok = self.run(M, 0x50005C, [self.stage])
        assert self.u(self.stage + 0x1A4) == ok * 2
        dest = self.u8(self.stage + 0x4A)
        assert bool(ok) == (dest != 255)
        return dest if ok else None


def packages():
    old, _ = load9()
    meta = json.loads((R10 / "build.json").read_text())
    assert meta["revision"] == 10
    with archive(PATCH10, meta["sha256"]) as z:
        new = {k: z.read(k) for k in z.namelist()}
    assert len(new) == 45 and new.keys() == old.keys()
    assert [k for k in new if new[k] != old[k]] == [MAP]
    assert all(sha(d) == meta["files"][k]["sha256"] for k, d in new.items())
    for file, digest, expected in (
        (DELTA10, meta["delta"], new),
        (UNDO10, meta["r10"]["rollback"], old),
    ):
        with archive(file, digest) as z:
            assert z.namelist() == [MAP] and z.read(MAP) == expected[MAP]
    assert readarc(new[QUEST])[1][18][2] == new[DATA]
    assert new[DATA][214:219] == bytes([ICON + 4, 0, 0, 0, 0])
    assert up("<HH", new[DATA], 32) == (HOST, 1)
    print(
        "PASS update and rollback each contain only the shared stage. The other 44 files match R9 including both quest data copies, Qurupeco icon and Rathian spawn."
    )
    return new, readarc(old[MAP])[1], readarc(new[MAP])[1]


def centered(zone, pt):
    p, r, h = zone
    return np.linalg.norm((p - pt)[::2]) <= r and abs(pt[1] - p[1]) <= h / 2


def read_stage(old, rows):
    ground = {}
    walls = {}
    arrivals = {}
    exits = {}
    original = readarc(prior(MAP))[1]
    src = plains.routes()
    assert len(rows) == len(old) == len(original) == 581
    for (k, t, b), (name, kind, b9), (_, _, v3) in zip(rows, old, original):
        assert (name, kind) == (k, t)
        if t == 0x65375D5:
            a = int(k[-8:-6])
            _, ex, ar, _ = plains.chunks(b)
            restored = bytearray(b)
            for (j, tgt), (_, base) in zip(ex, list(plains.chunks(v3))[1], strict=True):
                d = tgt[17]
                expect = DECK if (D[a], D[d]) == (7, 11) else geometry(base)
                assert geometry(tgt) == expect and tgt[16] == 0
                assert (a, d) not in exits
                exits[a, d] = np.array(expect[:3]), *expect[3:]
                restored[j + 4 : j + 16] = b9[j + 4 : j + 16]
                restored[j + 20 : j + 28] = b9[j + 20 : j + 28]
            assert restored == b9
            for _, tgt in ar:
                u = tgt[17]
                p = np.array(up("<3f", tgt, 4))
                if u != 255:
                    assert (
                        tgt[16] == 0
                        and tuple(p[::2]) == src[u, a][5:8:2]
                        and up("<H", tgt, 18)[0] == src[u, a][-1]
                    )
                assert (u, a) not in arrivals
                arrivals[u, a] = p
        else:
            assert b == b9
        if k.endswith(("-a-g00", "-a-w00")):
            a = int(k[-9:-7])
            tri, g, att = surfaces(b)
            if k.endswith("g00"):
                ground[a] = tri[(att[g, 0] & 127) != 0x7B]
            else:
                walls[a] = tri[~np.isin(att[g, 0] & 127, [0x3F, 0x7F, 0x7B])]
                if a == 9:
                    ruin = b
    assert len(exits) == 39 and exits.keys() == src.keys()
    assert set(arrivals) == set(exits) | {(255, 0)}
    assert len(ground) == len(walls) == 12
    assert (
        {D[d] for a, d in exits if a == 4}
        == {D[a] for a, d in exits if d == 4}
        == {1, 3, 5, 6, 8}
    )
    for (a, d), (p, r, h) in exits.items():
        for (i, j), (other, radius, _) in exits.items():
            if i == a and j != d:
                assert np.linalg.norm((p - other)[::2]) > r + radius
    for a in range(12):
        seen = {a}
        for _ in range(12):
            seen |= {d for i, d in exits if i in seen}
        assert len(seen) == 12
    print(
        "PASS 581 stage resources, only exit geometry changed. All 39 MH3U destinations and arrival XZ and facing retained. No overlapping triggers. All 12 rooms connected."
    )
    climb(ruin, ground[9], exits[9, 10], centered)
    return ground, walls, arrivals, exits


def floor_path(floors, walls, start, points, minimum=60):
    prev = start[1]
    for x, z in points:
        levels = heights(floors, x, z)
        assert len(levels), (x, z)
        y = min(levels, key=lambda h: abs(h - prev))
        p = np.array([x, y, z])
        assert abs(y - prev) < 45, (p, prev)
        assert clearance(walls, p) >= minimum, (p, clearance(walls, p))
        yield p
        prev = y


def simulate(engine, a, point):
    dest = engine.query(a, point)
    assert dest == engine.move(a, point), (a, point, dest)
    return dest


def approaches(engine, ground, walls, arrivals, exits):
    for (u, a), p in arrivals.items():
        y = heights(ground[a], p[0], p[2])
        assert min(abs(y + 5 - p[1]), default=999) < 0.1 and clearance(walls[a], p) > 55
        assert simulate(engine, a, p) is None
        assert all(
            np.linalg.norm((p - q)[::2]) - r > 250
            for (i, j), (q, r, h) in exits.items()
            if i == a
        )
    print(
        "PASS 40 arrivals including camp land above the floor and outside all exits, with over 250 units of horizontal margin."
    )
    # The one-way camp exit and the sand chute do not have a reverse
    # landing on the approach. Use the walkable lip of each.
    lips = {
        (0, 9): np.array([-1120.0, 18.0, 790.0]),
        (10, 8): np.array([-3700.0, -20.0, -1170.0]),
    }
    sample = {}
    n = 0
    for (a, d), (p, r, h) in exits.items():
        start = lips.get((a, d), arrivals.get((d, a)))
        axis = p - start
        axis[1] = 0
        gap = np.linalg.norm(axis) - r
        assert gap > 250
        axis /= np.linalg.norm(axis)
        side = np.array([-axis[2], 0, axis[0]])
        for offset in [-70, -35, 0, 35, 70]:
            line = [
                (start + axis * x + side * offset)[::2]
                for x in np.linspace(0, gap + 115, 32)
            ]
            found = False
            for idx, pt in enumerate(floor_path(ground[a], walls[a], start, line)):
                inside = centered(exits[a, d], pt)
                result = simulate(engine, a, pt)
                assert result == (d if inside else None), (
                    D[a],
                    D[d],
                    offset,
                    idx,
                    pt,
                    result,
                )
                assert not (found and not inside) and not (idx == 0 and inside)
                found = inside
                n += 1
            assert found and r - np.linalg.norm((p - pt)[::2]) > 100
            assert h / 2 - abs(pt[1] - p[1]) > 95
            if not offset:
                sample[a, d] = pt
        # Verify both sides of the top and bottom planes independently of walking height.
        for delta in [-1.0, 1.0]:
            for extra in [-2.0, 2.0]:
                point = p + np.array([0.0, delta * (h / 2 + extra), 0.0])
                assert simulate(engine, a, point) == (d if extra < 0 else None)
    print(
        "PASS both ARM travel routines on",
        n,
        "floor samples across 195/195 approach lines at 39 exits, including 5 lines in each direction through all five Area 4 passages.",
    )
    print(
        "PASS 156 vertical boundary samples, and over 100 units inside each passage with over 95 units to the nearer vertical limit."
    )
    return sample


def cross_area4(engine, ground, walls, arrivals, ends):
    # Meet at an open point near the middle. Walk around a pillar to 5.
    paths = {}
    for (d, a), p in arrivals.items():
        if a != 4:
            continue
        points = [p[::2]]
        if d == 5:
            points.append(np.array([-2000.0, 1200.0]))
        points.append(np.array([0.0, 0.0]))
        line = []
        for x, z in zip(points, points[1:]):
            line.extend(np.linspace(x, z, int(np.ceil(np.linalg.norm(z - x) / 32)) + 1))
        paths[d] = list(floor_path(ground[4], walls[4], p, line, 100))
        for pt in paths[d]:
            assert simulate(engine, 4, pt) is None
    # From each adjacent room, enter 4, cross the room and leave at
    # each of the other four mouths. Positions are sampled from the mesh.
    count = 0
    for u in paths:
        for d in paths:
            if u == d:
                continue
            assert simulate(engine, u, ends[u, 4]) == 4
            assert np.allclose(paths[u][-1], paths[d][-1])
            for pt in paths[u] + paths[d][::-1]:
                assert engine.move(4, pt) is None
            line = np.linspace(paths[d][0][::2], ends[4, d][::2], 32)
            for pt in floor_path(ground[4], walls[4], paths[d][0], line):
                selected = engine.move(4, pt)
                if selected is not None:
                    break
            assert selected == d
            assert simulate(engine, d, arrivals[4, d]) is None
            count += 1
    assert count == 20
    print(
        "PASS 20 directed through-routes across Area 4 between 1, 3, 5, 6 and 8 using sampled ground paths. No unintended area changes."
    )


def deck_test(engine, ground, walls):
    for y, start, end in [
        (14, (-950, 1750), (-1360, 1750)),
        (305, (-1550, 1880), (-1680, 1630)),
        (305, (-1680, 1630), (-2000, 2010)),
    ]:
        for pt in floor_path(
            ground[9], walls[9], (0, y), np.linspace(start, end, 41), 50
        ):
            assert abs(pt[1] - y) < 10
            assert simulate(engine, 9, pt) in ([None] if y < 100 else [None, 10])
    assert simulate(engine, 9, pt) == 10
    assert simulate(engine, 9, (-2000, 13, 2010)) is None
    assert simulate(engine, 9, (-2250, 13, 2335)) is None
    print(
        "PASS Area 7 lower approach stays in 7. Upper passage selects 11. Same XZ at ground level stays in 7."
    )


def compare_old(engine, rows, ground, arrivals, ends):
    # Separate the shorter approaches from the independent vertical
    # problem. Measure R9 on its own terrain at its original radius.
    new = {d: simulate(engine, 4, p) for (a, d), p in ends.items() if a == 4}
    assert all(new[d] == d for d in new)
    engine.load_map(rows)
    print(
        "Area 4 comparison at 115 units inside each version's trigger on its centerline"
    )
    print("Exit   R9 top   R9 floor   R9 selected   R10 selected")
    raw = next(b for k, t, b in rows if k.endswith("a04d-info"))
    for _, row in list(plains.chunks(raw))[1]:
        d = row[17]
        x, y, z, r, h = geometry(row)
        start = arrivals[d, 4]
        axis = np.array([x, z]) - start[::2]
        point = np.array([x, z]) - axis / np.linalg.norm(axis) * (r - 115)
        floor = min(heights(ground[4], *point), key=lambda v: abs(v - start[1]))
        dest = simulate(engine, 4, (point[0], floor, point[1]))
        assert (dest == d) == (abs(floor - y) <= h / 2)
        print(
            f"4 -> {D[d]:<3} {y + h / 2:5.1f} {floor:10.1f} {('none' if dest is None else D[dest]):>11} {D[new[d]]:>14}"
        )
    assert all(simulate(engine, 4, p) is None for (a, d), p in ends.items() if a == 4)
    print(
        "PASS the five R10 centerline endpoints in Area 4 miss the old R9 triggers. They select 1, 3, 5, 6 and 8 with R10."
    )


def verify(path):
    parts, r9, rows = packages()
    stage = read_stage(r9, rows)
    engine = Travel(parts, tests.load_main(path))
    engine.load_map(rows)
    ends = approaches(engine, *stage)
    cross_area4(engine, *stage[:3], ends)
    deck_test(engine, *stage[:2])
    compare_old(engine, r9, stage[0], stage[2], ends)


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
