"""Check released bytes, joint trajectories, bill weights and swept tail coverage."""

from revision3 import *
from verify_r2 import motion_header
import kinematics as kin, check, numpy as np


def pose(rows, b, i):
    d = lm(rows)[b][1]
    f, l, tr = kin.local(d, clips(d, "<")[i], "<")
    return kin.fk(tm.parse(rows[4][2]), f, tr)


def mesh(m, group):
    return next(s for s in m["mesh_list"] if s["group"] == group)


def vertices(m, group):
    s = mesh(m, group)
    return np.frombuffer(
        m["vb"], "u1", 28 * s["numVertices"], s["streamOff"] + s["vertexStart"] * 28
    ).reshape(-1, 28)


def skin(m, t, group):
    v = vertices(m, group)
    bi = v[:, 16:20]
    wt = np.column_stack(
        (v[:, 6:8].copy().view("<i2") / 32767, v[:, 24:28].copy().view("<f2"))
    )
    wt = np.c_[wt, 1 - wt.sum(axis=1)]
    assert wt.min() > -0.001 and wt.max() <= 1.001
    x = np.column_stack([v[:, :6].copy().view("<i2") / 32767, np.ones(len(v))])
    ib = np.array(m["invbind"]).reshape(-1, 4, 4).transpose(0, 2, 1)
    return np.einsum("fnbij,nj,nb->fni", (t @ ib)[:, bi], x, wt)[:, :, :3]


def capsules(rows, m, t, group=4):
    d = rows[521][2]
    n, p = up("<2I", d, 16 + 8 * group)
    for j in range(n):
        a, b, k, r, *v = up("<3H6xf3f4x3f4x", d, p + j * 48)
        assert k == 2
        u = (t[:, m["remap"][a]] @ [*v[:3], 1])[:, :3]
        end = (t[:, m["remap"][b]] @ [*v[3:], 1])[:, :3]
        yield u, end, r


def separation(x, caps):
    margin = []
    for a, b, r in caps:
        path = (b - a)[:, None]
        y = x - a[:, None]
        side = ((y * path).sum(2) / np.maximum((path * path).sum(2), 1e-8)).clip(0, 1)
        margin.append(np.linalg.norm(y - side[:, :, None] * path, axis=-1) - r)
    return np.min(margin, axis=0)


def contact(rows, old):
    m = tm.parse(rows[4][2])
    shape = rows[521][2]
    damage = rows[520][2]
    count = up("<I", shape, 8)[0]
    end = 16 + 8 * count
    assert count == 35 and up("<I", damage, 8)[0] == len(hit.HIT) + 55
    for j in range(count):
        n, p = up("<2I", shape, 16 + 8 * j)
        assert n <= 5 and p == end
        end += 48 * n
        for q in range(p, end, 48):
            a, b, k = up("<3H", shape, q)
            assert a == 255 or m["remap"][a] < 45
            assert k != 2 or m["remap"][b] < 45
            assert np.isfinite(up("<9f", shape, q + 12)).all()
    assert end == len(shape) and up("<H", damage, len(damage) - 32)[0] == 65535
    assert up("<3H", damage, 16 + 17 * 32) == (46, 22, 40)
    for event, row in hit.HIT.items():
        assert up("<3H", damage, 16 + row * 32) == (0, *hit.timing(event)[1:])
        group = damage[41 + row * 32]
        assert group == hit.PROFILE[event][1] and up("<I", shape, 16 + 8 * group)[0] > 0
    t = pose(rows, 2, 12)[46:68]
    x = np.concatenate([skin(m, t, g) for g in (10, 11, 12)], axis=1)
    assert x.shape == (22, 427, 3)
    before = separation(x, capsules(old, m, t))
    caps = list(capsules(rows, m, t))
    now = separation(x, caps)
    print(
        "Tail in actor space, uncovered vertex samples out of",
        now.size,
        "R2",
        int((before > 0).sum()),
        "R3",
        int((now > 0).sum()),
        "worst signed distance",
        round(float(now.max()), 3),
    )
    assert now.max() <= 0
    # Stress test adjacent samples in place and with two possible yaw signs.
    # These are geometric chords, not a simulation of the hunter.
    for rate in (0, 1.5, -1.5):
        rot = np.tile(np.eye(4), (len(t), 1, 1))
        rot[:, :3, :3] = kin.R.from_euler(
            "y", np.arange(46, 68)[:, None] * rate, degrees=True
        ).as_matrix()
        turn = rot[:, None] @ t
        x = np.concatenate([skin(m, turn, g) for g in (10, 11, 12)], axis=1)
        caps = list(capsules(rows, m, turn))
        total = 0
        for step in (1, 2, 3):
            mid = (x[:-step] + x[step:]) * 0.5
            c0 = [(a[:-step], b[:-step], r) for a, b, r in caps]
            c1 = [(a[step:], b[step:], r) for a, b, r in caps]
            error = np.minimum(separation(mid, c0), separation(mid, c1))
            total += error.size
            assert error.max() <= 0, (rate, step, error.max())
        print(
            "PASS",
            total,
            "tail chord midpoints across 1, 2 or 3 ticks, yaw rate",
            rate,
            "degrees/tick",
        )
    print(
        "PASS 5 capsules across both halves of the tail including distal edges, ticks 46-67"
    )


def bill(old, rows):
    check.prepare()
    _, m, imgs = next(check.materials(rows[:10]))
    previous = tm.parse(old[4][2])
    allowed = bytearray(len(rows[4][2]))
    for group in (1, 2):
        s = mesh(m, group)
        assert s["material"] == 0 and s["stride"] == 28
        assert group not in check.visible(rows, group == 2) and group in check.visible(
            rows, group != 2
        )
        p = m["offsets"]["vb"] + s["streamOff"] + 28 * s["vertexStart"]
        for q in range(p, p + s["numVertices"] * 28, 28):
            for a, b in [(6, 8), (16, 20), (24, 28)]:
                allowed[q + a : q + b] = bytes([1]) * (b - a)
    assert all(
        a == b or allow
        for a, b, allow in zip(old[4][2], rows[4][2], allowed, strict=True)
    )
    t = pose(rows, 2, 1)
    local = np.linalg.inv(t[:, m["remap"][3]])[:, None] @ t

    def movement(model, g):
        x = skin(model, local, g)
        return np.linalg.norm(x - x[:1], axis=-1).max()

    was, now = movement(previous, 1), movement(m, 1)
    assert now < 0.33 * was and movement(m, 2) < 0.001
    print(
        "PASS bill relative to skull during 2/1, peak displacement",
        round(float(was), 2),
        "to",
        round(float(now), 2),
        "model units. Damaged bill rigid. Jaw, UVs, mesh positions, normals, textures and break switches retained.",
    )


def motions(rows, old):
    count = ticks = source_ticks = loops = 0
    model = tm.parse(rows[4][2])
    feet = [model["remap"][i] for i in (18, 23)]
    assigned = set(
        drive.bindings()[idx] for name, steps in drive.PROGRAMS for idx, hits in steps
    )
    for b, (_, d) in enumerate(lm(rows)):
        prior = lm(old)[b][1]
        orig = clips(prior, "<")
        cur = clips(d, "<")
        assert list(map(bool, cur[: len(orig)])) == list(map(bool, orig))
        for i, h in enumerate(cur):
            if not h:
                continue
            f, l, tr = kin.local(d, h, "<")
            assert (
                f > 0
                and (l == 0xFFFFFFFF or l < f)
                and all(np.isfinite(v).all() for v in tr.values())
            )
            for j in range(4):
                off = up("<I", d, h + 52)[0]
                assert up("<II", d, off + 64 + j * 72) == (1, off + 288 + j * 8)
            count += 1
            ticks += f
            mats = kin.fk(model, f, tr)
            assert np.isfinite(mats).all()
            if ((b << 8) + i) in assigned or (
                b == 2 and i in (2, 4, 5, 6, 7, 9, 12, 17, 18, 22, 23, 24)
            ):
                assert mats[:, feet, 1, 3].min() > -1.0, (
                    b,
                    i,
                    mats[:, feet, 1, 3].min(),
                )
            if i < len(orig):
                assert motion_header(prior, orig[i]) == motion_header(d, h)
                if l < f:
                    gap = np.linalg.norm(
                        mats[-1, :, :3, 3] - mats[l, :, :3, 3], axis=-1
                    ).max()
                    assert gap < 0.01, (b, i, gap)
                    loops += 1
    print(
        "PASS",
        loops,
        "GU loop joins and toe height in custom actions and selected ground attacks",
    )
    assert count == 120 + 97 + len(src.AIR)
    print(
        "PASS",
        count,
        "valid motion slots,",
        ticks,
        "decoded frames. Kept all 120 GU slot clocks, travel tracks and event tables.",
    )
    for idx, code in src.directory().items():
        d = lm(pe)[idx // 100][1]
        f, l, tr = kin.local(d, clips(d, ">")[idx % 100], ">")
        data = lm(rows)[code >> 8][1]
        n, loop, actual = kin.local(data, clips(data, "<")[code & 255], "<")
        assert (f, l) == (n, loop) and set(actual) == set(tr) | {(0, 0)}
        assert all(np.array_equal(actual[k], v) for k, v in tr.items()), idx
        source_ticks += f
    print(
        "PASS 97 of 97 MH3U regular Qurupeco clips,",
        source_ticks,
        "source frames. Decoded channel values, duration and loop points match.",
    )
    for name, steps in drive.PROGRAMS:
        for idx, events in steps:
            code = drive.bindings()[idx]
            data = lm(rows)[code >> 8][1]
            assert clips(data, "<")[code & 255]
    data = lm(rows)[2][1]
    f, l, tr = kin.local(data, clips(data, "<")[12], "<")
    d = lm(pe)[0][1]
    assert all(
        np.array_equal(tr[k], v)
        for k, v in kin.local(d, clips(d, ">")[50], ">")[2].items()
        if k[0] != 255
    )
    assert drive.bindings()[222] == src.directory()[222]
    print(
        "PASS swing slot 2/12 uses source 50 body tracks and four-peck sequence uses source 222"
    )


def verify():
    prior, old_meta = previous()
    meta = json.loads((R3 / "build.json").read_text())
    with archive(PATCH, meta["sha256"]) as z, archive(DELTA, meta["delta"]) as d:
        assert not z.testzip() and not d.testzip()
        parts = {k: z.read(k) for k in z.namelist()}
        assert set(prior) == set(parts) == set(meta["files"])
        assert (
            {k for k in parts if prior[k] != parts[k]}
            == set(d.namelist())
            == {ACTOR, runtime.NS}
        )
        assert all(d.read(k) == parts[k] for k in d.namelist())
        assert all(sha(v) == meta["files"][k]["sha256"] for k, v in parts.items())
    from revision import load

    first, _ = load()
    assert {k for k in first if first[k] != prior[k]} == {ACTOR}
    assert set(first) == set(parts)
    print("PASS the same two replacements update either R1 or R2")
    old = readarc(prior[ACTOR])[1]
    rows = readarc(parts[ACTOR])[1]
    assert len(rows) == 540 and [r[:2] for r in rows] == [r[:2] for r in old]
    assert {i for i, r in enumerate(rows) if r != old[i]} == {
        4,
        6,
        7,
        8,
        9,
        520,
        521,
        527,
    }
    assert drive.module(prior[runtime.NS]) == parts[runtime.NS]
    print(
        "PASS both ZIPs and all hashes, 42 unchanged patch files, 540 actor entries, same IPS as R2"
    )
    ver, g = emc.parse(rows[527][2])
    oldg = emc.parse(old[527][2])[1]
    assert len(meta["decisions"]) == 102 and oldg[1] == g[1][:104] and oldg[2:] == g[2:]
    programs = set()
    for row in meta["decisions"]:
        roll = list(choices.PICK.finditer(g[0][row["bank"]]))[row["choice"]][1]
        assert list(roll[2::5]) == row["weights"] and list(roll[4::5]) == row["calls"]
        for i in row["calls"]:
            if i >= 104:
                programs.update(
                    g[1][i][o + 2] - drive.FIRST
                    for o in range(len(g[1][i]) - 2)
                    if g[1][i][o : o + 2] == bytes((0, 7))
                )
    assert programs == set(range(len(drive.PROGRAMS))), programs
    print(
        "PASS all",
        len(programs),
        "programs referenced by AI scripts, 102 parent decision weights preserved",
    )
    contact(rows, old)
    bill(old, rows)
    motions(rows, old)
    check.gear_sources(parts)


if __name__ == "__main__":
    verify()
