"""Decode R5, exercise the supplied GU 1.4 routines and compare the prior package."""

from revision5 import *
import test_r3 as tests, test_gear as gear
import verify_r3 as v


def validate_motions(old, actual, meta):
    total = frames = edited = 0
    model = tm.parse(actual[4][2])
    oldmodel = tm.parse(old[4][2])
    data = v.vertices(model, 1)
    assert np.all(data[:, 16:20] == model["remap"][3])
    intact = v.vertices(oldmodel, 1)
    assert (
        np.array_equal(data[:, :6], intact[:, :6])
        and np.array_equal(data[:, 8:16], intact[:, 8:16])
        and np.array_equal(data[:, 20:24], intact[:, 20:24])
    )
    assert np.array_equal(v.vertices(model, 2), v.vertices(oldmodel, 2))
    for b, ((_, d), (_, q)) in enumerate(zip(lm(actual), lm(old), strict=True)):
        assert len(clips(d, "<")) == len(clips(q, "<")) + (b == 2)
        for i, orig in enumerate(clips(q, "<")):
            h = clips(d, "<")[i]
            assert h == orig
            if not orig:
                continue
            f, l, tr = kin.local(d, h, "<")
            f0, l0, before = kin.local(q, h, "<")
            assert (f, l, tr.keys()) == (f0, l0, before.keys())
            total += 1
            frames += f
            diff = {k for k in tr if not np.array_equal(tr[k], before[k])}
            assert bool(diff) == (i in meta["hinge_slots"][b])
            if diff:
                assert diff == {(4, 0)}
                a = before[4, 0].copy()
                a[:, 1:3] = 0
                a /= np.linalg.norm(a, axis=1, keepdims=True)
                assert np.max(1 - abs((a * tr[4, 0]).sum(1))) < 1e-6
                edited += 1
            if (4, 0) in tr:
                assert abs(tr[4, 0][:, 1:3]).max() < 0.00011
            assert all(np.isfinite(t).all() for t in tr.values())
    assert (total, frames, edited) == (222, 33176, 32)
    print(
        "PASS",
        total,
        "prior motion slots and",
        frames,
        "frames. All timings, head, neck, throat and travel channels identical to R4.",
    )
    print(
        "PASS hinge alignment on",
        edited,
        "jaw tracks, all 203 upper bill vertices bound to skull, original positions, UVs and broken bill retained.",
    )
    bank, slot = divmod(fl.LUNGE, 256)
    d = lm(actual)[bank][1]
    f, l, tr = kin.local(d, clips(d, "<")[slot], "<")
    f0, l0, before = kin.local(d, clips(d, "<")[drive.bindings()[224] & 255], "<")
    assert f == f0 == 97 and l == 0xFFFFFFFF
    assert {k for k in tr if not np.array_equal(tr[k], before[k])} == {(255, 4)}
    z = tr[255, 4][:, 2]
    assert np.all(np.diff(z) >= 0) and np.max(abs(z - fl.path())) < 0.03
    assert abs(z[-1] - 254.5) < 0.01 and z[28] > 230
    print(
        "PASS extra motion 2/91 retains MH3U 224 body keys. Forward travel of",
        float(z[-1]),
        "units from the source speed curve.",
    )
    for code in [fl.LUNGE, drive.bindings()[227]]:
        t = v.pose(actual, code >> 8, code & 255)
        l, r = [v.skin(model, t, g).mean(1) for g in (6, 8)]
        gap = np.linalg.norm(l - r, axis=1)
        closest = gap.argmin()
        active = 32 if code == fl.LUNGE else 50
        assert closest == (32 if code == fl.LUNGE else 47)
        assert (
            np.linalg.norm(
                (l[active] + r[active]) / 2
                - np.array((0, 80, 230) if code == fl.LUNGE else (25, 120, 175))
            )
            < 190
        )
        print(
            "PASS wing centers closest at tick",
            closest,
            "and midpoint in fire sphere on tick",
            active,
        )
    rows = actual[:386] + actual[392:]
    for clip, begin in [(47, 54), (9, 46)]:
        code = drive.bindings()[clip]
        t = v.pose(rows, code >> 8, code & 255)[begin : begin + 24]
        dist = v.separation(
            np.concatenate([v.skin(model, t, g) for g in (1, 2)], axis=1),
            v.capsules(rows, model, t, 0),
        )
        assert dist.max() <= 0
        print("PASS", dist.size, "bill samples within the bite volume for clip", clip)


def rolls(old, actual, meta):
    va, a = emc.parse(old[533][2])
    vb, b = emc.parse(actual[533][2])
    assert va == vb and a[1:] == b[1:]
    entryids = set()
    tally = {}
    for i, (x, y) in enumerate(zip(a[0], b[0], strict=True)):
        if x == y:
            continue
        assert fl.ROLL.sub(b"", x) == fl.ROLL.sub(b"", y)
        for m0, m1 in zip(fl.ROLL.finditer(x), fl.ROLL.finditer(y), strict=True):
            if m0[0] == m1[0]:
                continue
            n, p = fl.options(m0), fl.options(m1)
            assert [q[1] for q in n] == [q[1] for q in p[:-1]]
            chance, code = p[-1]
            assert code[:2] == b"\0\x07" and code[2] in (109, 110, 115)
            assert chance in (12, 20)
            tally[i, m0.start()] = (code[2], chance)
            # Enumerate every possible result of a percent roll in this block.
            choices = [cmd for weight, cmd in p for _ in range(weight)]
            assert len(choices) == 100 and choices.count(code) == chance
            entryids.add(code[2])
    assert tally == {
        (q["bank"], q["offset"]): (q["action"], q["weight"])
        for q in meta["ground_rolls"]
    }
    assert entryids == fl.DIRECT and len(tally) == 105
    assert sum(a["mixed"] for a in meta["ground_rolls"]) == 46
    print(
        "PASS 10,500 outcomes across 105 edited selectors, including 46 mixed rolls. Every old branch retained and each roll totals 100."
    )
    print(
        "PASS direct double, triple and retreat actions present, other command groups unchanged."
    )


def assets(old, actual, parts, prior):
    meta = json.loads((R5 / "build.json").read_text())
    assert meta["sha256"] == sha(PATCH5.read_bytes()) and {
        k for k in parts if parts[k] != prior[k]
    } == {ACTOR, runtime.NS}
    assert all(sha(d) == meta["files"][k]["sha256"] for k, d in parts.items())
    with archive(DELTA5, meta["delta"]) as z:
        assert set(z.namelist()) == {ACTOR, runtime.NS} and all(
            z.read(k) == parts[k] for k in z.namelist()
        )
    assert all(x[:2] == y[:2] for x, y in zip(old, actual))
    assert {i for i, (x, y) in enumerate(zip(old, actual)) if x != y} == {
        4,
        6,
        7,
        8,
        9,
        392,
        480,
        512,
        523,
        533,
    }
    print(
        "PASS both ZIPs and 44 file hashes. 42 unchanged overlay files, including Quality Flint, gear and quest. 536 unchanged actor entries."
    )
    for group in (0, 1, 2):
        for (i, before), (j, after) in zip(
            records(old[392][2], group), records(actual[392][2], group), strict=True
        ):
            assert i == j
            if group != 2 or i not in (0, 1, 2):
                assert before == after
                continue
            assert before[:-128] == after[:-128] and before[-116:] == after[-116:]
            assert np.allclose(
                np.array(up("<3f", before, len(before) - 128)) * 0.6,
                up("<3f", after, len(after) - 128),
            )
    for j in (480, 512, 523):
        d = actual[j][2]
        for i in range(up("<I", d, 8)[0]):
            p = up("<I", d, 20 + i * 8)[0] + 12
            assert abs(up("<f", d, p)[0] - 0.6 * up("<f", old[j][2], p)[0]) < 0.001
            if j != 512:
                assert up("<f", d, p) == (60.0,)
    print(
        "PASS spit and splash at 60% visual and collision scale, direct radius 60, unchanged stamina data and fire effect."
    )
    rolls(old, actual, meta)
    validate_motions(old, actual, meta)


def verify():
    prior, prev = load4()
    with zipfile.ZipFile(PATCH5) as z:
        parts = {k: z.read(k) for k in z.namelist()}
    actual = readarc(parts[ACTOR])[1]
    old = readarc(prior[ACTOR])[1]
    assert len(actual) == len(old) == 546
    assets(old, actual, parts, prior)
    rows = actual[:386] + actual[392:]
    tests.simulate(parts, rows, P(sys.argv[1]), r4=True, r5=fl)
    tests.routes(parts[runtime.NS])
    tests.board_test(parts[runtime.NS], parts[NX + ext(Q)])
    for test in (
        gear.verify_map,
        gear.verify_loot,
        gear.verify_history,
        gear.verify_selection,
    ):
        test(parts[runtime.NS])


if __name__ == "__main__":
    verify()
