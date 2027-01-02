"""Verify release bytes, original GU takeoff paths and interpolated leg geometry."""

from revision7 import *
from test_r6 import tests, gear, r6, v
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import (
    UC_ARM_REG_R0,
    UC_ARM_REG_R1,
    UC_ARM_REG_R4,
    UC_ARM_REG_R5,
    UC_ARM_REG_R6,
    UC_ARM_REG_LR,
    UC_ARM_REG_SP,
    UC_ARM_REG_PC,
)


def native_lifts(ns, path):
    # Execute the original em008 branches twice, first in phase 0 then in
    # phase 1 with a completed motion. Stop at the motion request. The
    # state setter, conversion factor, height addition and branch tables
    # all execute inside GU. Supply a dummy targeting vector and actor.
    gu = tests.GU
    c, u, w, _ = tests.machine(ns)
    c.mem_write(gu, tests.load_main(path))
    actor, rec = tests.RAM + 0x20000, tests.RAM + 0x40000
    w(actor + 0x1428, rec)
    end = tests.RAM + 0x9000

    def stub(at, result):
        def cb(c, a, n, ctx):
            c.reg_write(UC_ARM_REG_R0, result)
            c.reg_write(UC_ARM_REG_PC, c.reg_read(UC_ARM_REG_LR))

        c.hook_add(UC_HOOK_CODE, cb, begin=gu + at, end=gu + at)

    stub(0x712A4, rec + 0x1000)
    stub(0xB0A84, 1)
    for pc, slot, air, r in [
        (0xD4C834, 0x118, 0x119, 6),
        (0xD4D068, 0x168, 0x169, 5),
        (0xD51518, 0x168, 0x169, 6),
    ]:
        for scale in [1.0, 1.17, 1.25, 1.35]:
            c.mem_write(rec, bytes(0x1100))
            c.mem_write(rec + 0x1AC, pk("<ff", 1.0, scale))
            for j, wanted in enumerate((slot, air)):
                for reg, val in [
                    (UC_ARM_REG_R4, actor),
                    (UC_ARM_REG_R5, 1),
                    (UC_ARM_REG_R6 if r == 6 else UC_ARM_REG_R5, actor + 0x1428),
                    (UC_ARM_REG_SP, end),
                    (UC_ARM_REG_LR, end),
                ]:
                    c.reg_write(reg, val)
                addr = gu + (0xAFDA4 if wanted == 0x118 else 0xAFF40)
                c.emu_start(gu + pc, addr, count=300)
                assert c.reg_read(UC_ARM_REG_PC) == addr
                assert (
                    c.reg_read(UC_ARM_REG_R1) == wanted
                    and c.reg_read(UC_ARM_REG_R0) == actor
                )
                assert c.mem_read(rec + 0x1A1, 1)[0] == j + 1
                assert c.mem_read(rec + 0x1BA, 1)[0] == j
                y = up("<f", c.mem_read(rec + 0x44, 4))[0]
                assert abs(y - j * scale * TAKEOFF[slot][1]) < 0.001
    print(
        "PASS three GU 1.4 takeoff branches at 100%, 117%, 125% and 135%. Ground mode before playback, scaled 403 or 300 lift on transition."
    )


def interpolate(tr, f):
    ticks = np.arange((f - 1) * 4 + 1) / 4
    left = ticks.astype(int)
    right = np.minimum(left + 1, f - 1)
    return {
        k: src.retime.mix(x[left], x[right], ticks - left, k[1] == 0)
        for k, x in tr.items()
    }


def geometry(m, t, full=False):
    # Use both complete drawn leg meshes and the main trunk independently
    # of the builder's selection of vertices by dominant joint number.
    h = []
    ib = np.array(m["invbind"]).reshape(-1, 4, 4).transpose(0, 2, 1)
    blocks = [
        s for s in m["mesh_list"] if s["group"] != 100 and s["drawMode"] == 0xEFFF
    ]
    for s in blocks if full else [blocks[0], blocks[1], blocks[-1]]:
        n = s["numVertices"]
        p = s["streamOff"] + s["vertexStart"] * 28
        data = np.frombuffer(m["vb"], "u1", n * 28, p).reshape(n, 28)
        points = np.c_[data[:, :6].copy().view("<i2") / 32767, np.ones(n)]
        weights = np.c_[
            data[:, 6:8].copy().view("<i2") / 32767, data[:, 24:28].copy().view("<f2")
        ]
        weights = np.c_[weights, 1 - weights.sum(1)]
        y = np.zeros((len(t), n))
        mat = (t @ ib)[:, :, 1, :]
        for j in range(4):
            y += weights[:, j] * np.einsum(
                "fnk,nk->fn", mat[:, data[:, 16 + j]], points
            )
        h.append(y.min(1))
    return np.stack(h, 1)


def poses(old, actual):
    model = tm.parse(actual[4][2])
    changed = set()
    count = frames = 0
    for b, ((_, d), (_, q)) in enumerate(zip(lm(actual), lm(old), strict=True)):
        assert clips(d, "<") == clips(q, "<")
        for i, h in enumerate(clips(d, "<")):
            if not h:
                continue
            assert v.motion_header(d, h) == v.motion_header(q, h)
            f, l, tr = kin.local(d, h, "<")
            f0, l0, prev = kin.local(q, h, "<")
            assert (f, l, tr.keys()) == (f0, l0, prev.keys())
            frames += f
            count += 1
            diff = {k for k in tr if not np.array_equal(tr[k], prev[k])}
            if not diff:
                continue
            code = 256 * b + i
            changed.add(code)
            if code in SUPPORT:
                assert diff == {(0, 1)}
                delta = tr[0, 1] - prev[0, 1]
                assert np.abs(delta[:, [0, 2]]).max() < 0.005
                assert delta[:, 1].min() > -0.04
                if code in (0x256, 0x257):
                    assert np.max(abs(delta[12:, :3])) < 0.04
                    assert hit.timing(10)[0] == 32
            else:
                assert code in TAKEOFF and (255, 4) not in diff
                assert np.abs(tr[4, 0][:, 1:3]).max() < 0.0001
                nxt, y, _, _ = TAKEOFF[code]
                target = v.pose(actual, nxt >> 8, nxt & 255)[0].copy()
                target[:, 1, 3] += y
                dist = np.linalg.norm(
                    kin.fk(model, f, tr)[-1, :, :3, 3] - target[:, :3, 3], axis=1
                )
                assert dist.max() < 0.01
                base = geometry(model, kin.fk(model, f, prev))
                assert base[0].max() < 0 and np.allclose(
                    base[0],
                    {
                        0x118: [-292.58, -302.18, -135.68],
                        0x168: [-313.95, -254.01, -149.70],
                    }[code],
                    atol=0.02,
                )
                print(
                    f"PASS {b}/{i} to {nxt >> 8}/{nxt & 255} largest joint discontinuity {dist.max():.5f} units. R6 lowest starting point {base[0].min():.1f}."
                )
            t = kin.fk(model, (f - 1) * 4 + 1, interpolate(tr, f))
            ground = geometry(model, t) + SUPPORT.get(code, 0)
            if code in TAKEOFF or code in (0x119, 0x169):
                all_parts = geometry(model, t, full=True) + SUPPORT.get(code, 0)
                assert all_parts.shape[1] >= 16 and all_parts.min() > 0, (
                    b,
                    i,
                    all_parts.min(0),
                )
                print(
                    f"PASS {b}/{i} all draws including wings, tail and broken variants clear. Minimum {all_parts.min():.2f}"
                )
            assert np.isfinite(t).all() and ground.min() > 0, (b, i, ground.min(0))
            print(
                f"PASS {b}/{i} minimum leg and torso clearance {ground.min():.2f} at quarter-tick resolution"
            )
    assert changed == TAKEOFF.keys() | SUPPORT.keys()
    assert changed.isdisjoint(src.directory().values()) and count == 223
    print(
        "PASS",
        count,
        "motions and",
        frames,
        "ticks. All original takes, event blocks, movement, durations and loop points preserved.",
    )
    print(
        "PASS both windups corrected, seven vertical adjustments. Leap corrections end before the damage window."
    )


def verify(path):
    prior, _ = load6()
    meta = json.loads((R7 / "build.json").read_text())
    assert meta["previous"] == BASE6
    with archive(PATCH7, meta["sha256"]) as z:
        parts = {k: z.read(k) for k in z.namelist()}
    with archive(DELTA7, meta["delta"]) as z:
        assert z.namelist() == [ACTOR] and z.read(ACTOR) == parts[ACTOR]
    assert set(parts) == set(prior) and {k for k in parts if parts[k] != prior[k]} == {
        ACTOR
    }
    assert all(sha(d) == meta["files"][k]["sha256"] for k, d in parts.items())
    actual = readarc(parts[ACTOR])[1]
    old = readarc(prior[ACTOR])[1]
    assert len(actual) == len(old) == 546 and all(
        a[:2] == b[:2] for a, b in zip(old, actual)
    )
    assert {i for i, (a, b) in enumerate(zip(old, actual)) if a != b} == {7, 8}
    assert up("<H", parts[DATA], 109) == (125,)
    print(
        "PASS both packages, 44 file hashes, unchanged R6 module, quest at 125%, gear, model, AI, hits and effects."
    )
    native_lifts(parts[runtime.NS], path)
    poses(old, actual)
    tests.simulate(parts, actual[:386] + actual[392:], path, r4=True, r5=r6, scale=1.25)
    tests.routes(parts[runtime.NS])
    tests.board_test(parts[runtime.NS], parts[DATA])
    for test in (
        gear.verify_map,
        gear.verify_loot,
        gear.verify_history,
        gear.verify_selection,
    ):
        test(parts[runtime.NS])


if __name__ == "__main__":
    verify(P(sys.argv[1]))
