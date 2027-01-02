"""Read back the update and test hunter paths, model deformation and the quest."""

from revision9 import *
import test_r8 as prior_tests
import sbc
import sys


def surfaces(data):
    s = sbc.parse(data)
    vertices = np.frombuffer(s["verts"], "<f4").reshape(-1, 4)[:, :3].astype(float)
    idx = np.frombuffer(s["tris"], "<u2").reshape(-1, 16)[:, 6:10].astype(int)
    for part in s["parts"]:
        _, _, f, n, base, num = part["pairs"]
        assert idx[f : f + n, :3].max() < num
        idx[f : f + n, :3] += base
    return (
        vertices[idx[:, :3]],
        idx[:, 3],
        np.frombuffer(s["groups"], "<u4").reshape(-1, 8),
    )


def heights(mesh, x, z):
    a, b, c = mesh.transpose(1, 0, 2)
    b = b - a
    c = c - a
    det = b[:, 0] * c[:, 2] - b[:, 2] * c[:, 0]
    with np.errstate(divide="ignore", invalid="ignore"):
        u = ((x - a[:, 0]) * c[:, 2] - (z - a[:, 2]) * c[:, 0]) / det
        v = ((z - a[:, 2]) * b[:, 0] - (x - a[:, 0]) * b[:, 2]) / det
        y = a[:, 1] + u * b[:, 1] + v * c[:, 1]
        return y[(u >= -1e-6) & (v >= -1e-6) & (u + v <= 1.000001) & (abs(det) > 1e-6)]


def clearance(tri, p):
    # In the horizontal slice at hunter chest height, compute the
    # distance to every active wall segment.
    a = tri
    b = tri[:, [1, 2, 0]]
    y = p[1] + 80
    cross = (a[:, :, 1] > y) != (b[:, :, 1] > y)
    start = a[cross]
    delta = b[cross] - start
    seg = (start + delta * ((y - start[:, 1]) / delta[:, 1])[:, None])[:, ::2].reshape(
        -1, 2, 2
    ) - p[::2]
    v = seg[:, 0]
    w = seg[:, 1] - v
    u = (-(v * w).sum(1) / np.maximum((w * w).sum(1), 1e-8)).clip(0, 1)
    return np.linalg.norm(v + w * u[:, None], axis=1).min(initial=9999)


def inside(zone, point):
    # Legacy R9 assumption only. Use test_r10 for actual GU travel checks.
    p, r, h = zone
    return 0 <= point[1] - p[1] <= h and np.linalg.norm((p - point)[::2]) <= r


def climb(wall, ground, trigger, contains=inside):
    s = sbc.parse(wall)
    assert s["aabb"] == sbc.build_aabbs(s)
    (g,) = s["grids"]
    assert g["raw"] == sbc.build_grid(s, 0, g["nx"], g["nz"])["raw"]
    tr, idx, attr = surfaces(wall)
    assert tuple(attr[1, :3]) == (0x02000001, 30, 0x408)
    assert tuple(attr[9, :3]) == (0x020004F1, 0, 0x10001)
    assert (idx == 1).sum() == (idx == 9).sum() == 20
    front = tr[idx == 1]
    cap = tr[idx == 9]
    for i in range(0, 20, 2):
        start, l, r = front[i]
        assert np.array_equal(front[i + 1, :2], [start, r])
        assert np.array_equal(cap[i, 1:], [l, r])
        assert np.array_equal(cap[i + 1, 1], r)
        assert np.allclose(cap[i, 0] - l, [0, 200, 0]) and np.allclose(
            cap[i + 1, 2] - r, [0, 200, 0]
        )
        n = np.cross(l - start, r - start)
        n /= np.linalg.norm(n)
        assert abs(n[1]) < 0.001
        for f in (0.25, 0.5, 0.75):
            top = l + (r - l) * f
            for dist in (55, 90):
                x, y, z = top + dist * n
                levels = heights(ground, x, z)
                assert any((levels >= -20) & (levels < 50)) and not contains(
                    trigger, np.array([x, 15.0, z])
                )
                x, y, z = top - dist * n
                assert min(abs(heights(ground, x, z) - y), default=9999) < 14, (
                    i,
                    f,
                    dist,
                )
    print(
        "PASS Area 7 ten climb sections and opposing pull-up strips, 60 floor and landing pairs, rebuilt collision grid and bounds"
    )


def verify_map(raw):
    old = readarc(mod(plains.MAP[len(NX) :]))[1]
    data = readarc(raw)[1]
    assert len(old) == len(data) and all(i[:2] == j[:2] for i, j in zip(old, data))
    assert len([1 for i, j in zip(old, data) if i != j]) == 13
    src = plains.routes()
    D = plains.DISPLAY
    floors = {}
    walls = {}
    arrivals = {}
    exits = {}
    for (k, t, b), (_, _, orig) in zip(data, old):
        if t == 0x65375D5:
            a = int(k[-8:-6])
            pts, ex, arr, extra = plains.chunks(b)
            assert (
                b[:24] == orig[:24]
                and pts == list(plains.chunks(orig))[0]
                and extra == list(plains.chunks(orig))[3]
            )
            for j, item in ex:
                d = item[17]
                zone = (*up("<3f", item, 4), *up("<2f", item, 20))
                assert zone == plains.exit_zone((D[a], D[d]), src[a, d])
                assert (a, d) not in exits
                exits[a, d] = (np.array(zone[:3]), *zone[3:])
            for j, item in arr:
                u = item[17]
                p = np.array(up("<3f", item, 4))
                assert (u, a) not in arrivals
                if u != 255:
                    assert np.allclose(p[::2], src[u, a][5:8:2])
                    assert up("<H", item, 18)[0] == src[u, a][-1]
                arrivals[u, a] = p
        elif k.endswith("a09d-a-w00"):
            wall = b
        else:
            assert orig == b
        if k.endswith(("-a-g00", "-a-w00")):
            a = int(k[-9:-7])
            tri, g, att = surfaces(b)
            if k.endswith("g00"):
                floors[a] = tri[(att[g, 0] & 127) != 0x7B]
            else:
                walls[a] = tri[~np.isin(att[g, 0] & 127, [0x3F, 0x7F, 0x7B])]
    assert (
        len(exits) == 39
        and set(exits) == set(src)
        and set(arrivals) == set(exits) | {(255, 0)}
    )
    assert len(floors) == len(walls) == 12
    climb(wall, floors[9], exits[9, 10])
    for (u, a), p in arrivals.items():
        ground = heights(floors[a], p[0], p[2])
        assert min(abs(ground + 5 - p[1]), default=999) < 0.1, (D[a], p, ground)
        assert clearance(walls[a], p) > 55, (u, a, p, clearance(walls[a], p))
        assert not any(inside(z, p) for (x, y), z in exits.items() if x == a), (u, a, p)
    print(
        "PASS all 39 player exits and 40 arrivals including camp, original destination XZ and facing, floor clearance, no immediate return"
    )
    for a in range(12):
        reachable = {a}
        for _ in range(12):
            reachable.update(y for x, y in exits if x in reachable)
        assert len(reachable) == 12
    for a, tr in floors.items():
        P = np.unique(
            np.vstack(
                [
                    tr.reshape(-1, 3),
                    tr.mean(1),
                    ((tr + np.roll(tr, 1, axis=1)) / 2).reshape(-1, 3),
                ]
            ),
            axis=0,
        )
        count = np.zeros(len(P))
        for (u, d), (q, r, h) in exits.items():
            if a != u:
                continue
            x, y, z = (P - q).T
            count += (x * x + z * z <= r * r) & (y >= 0) & (y <= h)
        assert count.max() <= 1, (D[a], P[count > 1][:3])
    # Follow the hunter up the east wall and walk from the pull-up
    # landing to the cave. A floor-level pass must never change rooms.
    for y, from_xz, to_xz in [
        (14, (-950, 1750), (-1360, 1750)),
        (305, (-1550, 1880), (-1680, 1630)),
        (305, (-1680, 1630), (-2000, 2010)),
    ]:
        for x, z in np.linspace(from_xz, to_xz, 41):
            floor = min(heights(floors[9], x, z), key=lambda v: abs(v - y))
            pt = np.array([x, floor, z])
            assert abs(floor - y) < 10 and clearance(walls[9], pt) > 50
            if y < 100:
                assert not inside(exits[9, 10], pt)
    assert inside(exits[9, 10], pt) and not inside(
        exits[9, 10], np.array([-2000, 13, 2010])
    )
    exact = sum(
        tuple(p) + (r, h) == src[x, y][:5] for (x, y), (p, r, h) in exits.items()
    )
    assert exact == 32
    print(
        "PASS Area 7 walk-up, upper landing and Area 11 approach. No trigger below. 32 exact MH3U cylinders and seven GU adaptations."
    )
    passed = 0
    for (a, d), (p, r, h) in exits.items():
        start = {
            (0, 9): np.array([-1120.0, 18.0, 790.0]),
            (10, 8): np.array([-3700.0, -20.0, -1170.0]),
        }.get((a, d), arrivals.get((d, a)))
        axis = p - start
        axis[1] = 0
        gap = np.linalg.norm(axis) - r
        axis /= np.linalg.norm(axis)
        assert gap > 200
        left = np.array([-axis[2], 0, axis[0]])

        def approach(offset):
            last = start[1]
            for step in np.linspace(0, gap + 75, 32):
                pt = start + axis * step + left * offset
                floor = heights(floors[a], pt[0], pt[2])
                if not len(floor):
                    return -1
                pt[1] = min(floor, key=lambda x: abs(x - last))
                if abs(pt[1] - last) > 55:
                    return -2
                last = pt[1]
                if clearance(walls[a], pt) < 50:
                    return -3
                if any(
                    inside(z, pt) for (x, y), z in exits.items() if x == a and y != d
                ):
                    return -4
            return int(inside((p, r, h), pt))

        lanes = [approach(i) for i in (-130, -65, 0, 65, 130)]
        assert lanes[2] == 1 and lanes.count(1) >= 3, (D[a], D[d], gap, lanes)
        passed += lanes.count(1)
    print(
        "PASS all 39 central approaches and",
        passed,
        "of 195 sampled lines including shoulder offsets. All 12 rooms connected.",
    )


def frame_data(m, idx):
    s = next(s for s in m["mesh_list"] if s["group"] == idx)
    v = np.frombuffer(
        m["vb"], "u1", 28 * s["numVertices"], s["streamOff"] + s["vertexStart"] * 28
    ).reshape(-1, 28)
    xyzw = np.c_[v[:, :6].copy().view("<i2") / 32767, np.ones(len(v))]
    weights = np.c_[
        v[:, 6:8].copy().view("<i2") / 32767, v[:, 24:28].copy().view("<f2")
    ]
    assert np.isfinite(weights).all() and np.all((weights >= 0) & (weights <= 1))
    weights = np.c_[weights, 1 - weights.sum(1)]
    assert weights.min() > -0.001
    return xyzw, v[:, 16:20], weights, v


def neck_test(old, new):
    import kinematics as kin

    before, after = [tm.parse(r[4][2]) for r in (old, new)]
    assert all(before[k] == after[k] for k in before if k != "vb")
    for idx in (4, 5):
        a, b = frame_data(before, idx)[3], frame_data(after, idx)[3]
        edited = np.where((a != b).any(1))[0]
        assert set(edited) == {abs(i) for pair in FITS for i in pair}
        assert np.array_equal(a[:, 20:24], b[:, 20:24])
    pair, alt = frame_data(after, 4), frame_data(after, 5)
    assert all(np.array_equal(left, right) for left, right in zip(pair[:3], alt[:3]))
    for j in (16, 23):
        s = after["mesh_list"][j]
        points = np.frombuffer(
            after["vb"],
            "u1",
            28 * s["numVertices"],
            s["streamOff"] + s["vertexStart"] * 28,
        ).reshape(-1, 28)
        assert not set(map(tuple, points[:, :6])) & set(map(tuple, a[edited, :6]))
    # Test the direction of five adjacent four-point strips at every
    # stored tick. A negative gap means the two interior rings cross
    # when projected along the line between the fixed outer rings.
    chains = [
        (25, 26, 27, 28),
        (24, 14, 15, 16),
        (23, 8, 6, 4),
        (93, 92, 91, 103),
        (84, 86, 90, 111),
    ]
    ids = np.unique(chains)
    order = np.searchsorted(ids, chains)
    inputs = [frame_data(m, 4) for m in [before, after]]
    bind = np.asarray(after["invbind"]).reshape(-1, 4, 4).transpose(0, 2, 1)
    gaps = [[], []]
    n = 0
    for _, d in lm(new):
        for off in clips(d, "<"):
            if not off:
                continue
            f, _, tr = kin.local(d, off, "<")
            mats = kin.fk(after, f, tr) @ bind
            n += 1
            for j, (p, b, w, v) in enumerate(inputs):
                pts = np.einsum("fnbij,nj,nb->fni", mats[:, b[ids]], p[ids], w[ids])[
                    :, :, :3
                ]
                a0, u, v0, d0 = pts[:, order].transpose(2, 0, 1, 3)
                axis = d0 - a0
                axis /= np.linalg.norm(axis, axis=2)[:, :, None]
                gaps[j].append(((v0 - u) * axis).sum(2))
    prev, now = map(np.concatenate, gaps)
    assert (
        len(now) == 33273
        and (prev < 0).any()
        and np.isfinite(now).all()
        and now.min() > 0
    )
    print(
        "PASS",
        n,
        "clips,",
        len(now),
        "frames. Reversed throat strips fell from",
        int((prev < 0).sum()),
        "to",
        int((now < 0).sum()),
        "over five spans. Minimum projected spacing",
        round(now.min(), 3),
    )
    print(
        "PASS both throat draws corrected, matching UV duplicates, fixed outer vertices and unchanged original atlas, UVs and skeletal tracks"
    )


def verify(path):
    desc = json.loads((R9 / "build.json").read_text())
    old, _ = load8()
    with archive(PATCH9, desc["sha256"]) as z:
        new = {k: z.read(k) for k in z.namelist()}
    expected = {ACTOR, plains.MAP, QUEST, DATA}
    assert set(new) == set(old) | {plains.MAP}
    assert all(sha(b) == desc["files"][k]["sha256"] for k, b in new.items())
    with archive(DELTA9, desc["delta"]) as z:
        assert set(z.namelist()) == expected
        assert old | {k: z.read(k) for k in z.namelist()} == new
    assert [i for i, (a, b) in enumerate(zip(old[DATA], new[DATA])) if a != b] == [215]
    assert new[DATA][214:219] == bytes([ICON + 4, 0, 0, 0, 0])
    assert new[DATA][100:165] == old[DATA][100:165] and up("<H", new[DATA], 113) == (1,)
    assert up("<HH", new[DATA], 32) == (HOST, 1)
    q = readarc(old[QUEST])[1]
    q[18] = (*q[18][:2], new[DATA])
    assert readarc(new[QUEST])[1] == q
    print(
        "PASS four replacement files. Only Qurupeco appears in the quest icon fields. Both quest copies agree, Rathian spawn and quest objective unchanged."
    )
    rows = readarc(new[ACTOR])[1]
    earlier = readarc(old[ACTOR])[1]
    assert len(rows) == len(earlier) and [
        j for j, r in enumerate(rows) if r != earlier[j]
    ] == [4]
    verify_map(new[plains.MAP])
    neck_test(earlier, rows)
    t = prior_tests
    ns = new[runtime.NS]
    img = t.tests.load_main(path)
    t.spawn_test(t.Arena(ns, img), new)
    t.dispatch_test(t.Arena(ns, img))
    t.song_test(t.Arena(ns, img))
    t.break_test(t.Arena(ns, img), rows)
    t.native_lifts(ns, path)
    t.tests.simulate(new, rows[:386] + rows[392:], path, r4=True, r5=t.r6, scale=1.25)
    t.tests.routes(ns)
    t.tests.board_test(ns, new[DATA])


if __name__ == "__main__":
    verify(P(sys.argv[1]))
