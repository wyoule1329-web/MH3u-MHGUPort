"""Verify the packaged R6 patch with the supplied MHGU 1.4 executable."""

from revision6 import *
import revision6 as r6
import test_r3 as tests, test_gear as gear
import verify_r3 as v
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM
from unicorn.arm_const import (
    UC_ARM_REG_R0,
    UC_ARM_REG_R1,
    UC_ARM_REG_SP,
    UC_ARM_REG_LR,
    UC_ARM_REG_PC,
)


def effects(rows, b, i):
    d = rows[393 + b][2]
    h = clips(d, "<")[i]
    if not h:
        return []
    p = up("<I", d, h + 8)[0]
    mask, *ids = up("<I32H", d, p)
    count, at = up("<2I", d, p + 324)
    tick = 0
    events = []
    for j in range(count):
        bits, delay = up("<II", d, at + 8 * j)
        events.extend((tick, ids[k]) for k in range(32) if bits & mask & (1 << k))
        tick += delay
    return events


def reactions(path):
    # Stop at GU's reaction playlist consumer. Stub only the subtype reads.
    image = tests.load_main(path)
    c = Uc(UC_ARCH_ARM, UC_MODE_ARM)
    c.mem_map(0, 0x2200000)
    c.mem_write(0, image)
    actor = 0x1900000

    def script(cat, idx, subtype=0):
        c.mem_write(actor + 0x73E0, bytes([cat, idx]))
        c.reg_write(UC_ARM_REG_R0, actor)
        c.reg_write(UC_ARM_REG_SP, 0x2000000)
        c.reg_write(UC_ARM_REG_LR, 0x2010000)
        pc = 0xD52F50
        for k in range(120):
            if pc == 0xA134C:
                break
            if pc in (0x9E97C, 0x9E994, 0x9E9AC):
                c.reg_write(UC_ARM_REG_R0, subtype)
                pc = c.reg_read(UC_ARM_REG_LR)
            assert 0xD52000 <= pc < 0xD53130
            c.emu_start(pc, 0x2010000, count=1)
            pc = c.reg_read(UC_ARM_REG_PC)
        assert pc == 0xA134C
        p = c.reg_read(UC_ARM_REG_R1)
        result = []
        for j in range(20):
            op, arg = up("<II", image, p + 8 * j)
            if op >= 0xFD:
                return result
            result.append(up("<H", image, arg)[0] if op in (0, 1) else -op)
        raise AssertionError("No terminator")

    assert [script(10, 7, i) for i in range(8)] == [
        [0x302],
        [0x367],
        [0x367],
        [0x303, -3, 0x305, 0x307],
        [0x304, -3, 0x306, 0x308],
        [0x366],
        [0x301],
        [0x302],
    ]
    assert script(10, 171) == script(10, 173) == [-10, 0x31C]
    assert (
        script(11, 0) == [0x311, -7]
        and script(11, 7) == [0x314, -7]
        and script(11, 1)[-2:] == [0x30C, -7]
    )
    print(
        "PASS GU 1.4 reaction paths for eight hit subtypes, both get-ups, 171/173, ground, pitfall and aerial deaths"
    )


def check_poses(old, actual, meta):
    model = tm.parse(actual[4][2])
    plans = sequences()
    mirror = {tuple(item[:2]): item[2] for item in meta["motion_slots"]}
    assert {
        k: mirror[k] for k in ((3, 28), (3, 102), (3, 103), (3, 17), (3, 20), (3, 12))
    } == {
        (3, 28): [108],
        (3, 102): [100],
        (3, 103): [101],
        (3, 17): [125],
        (3, 20): [130],
        (3, 12): [114],
    }
    count = frames = 0
    changed = set()
    for b, ((_, d), (_, q)) in enumerate(zip(lm(actual), lm(old), strict=True)):
        assert clips(d, "<") == clips(q, "<")
        for i, h in enumerate(clips(d, "<")):
            if not h:
                continue
            assert v.motion_header(d, h) == v.motion_header(q, h)
            f, loop, tr = kin.local(d, h, "<")
            n, l, prev = kin.local(q, h, "<")
            assert (f, loop, tr.keys()) == (n, l, prev.keys())
            count += 1
            frames += n
            diffs = {k for k in tr if not np.array_equal(tr[k], prev[k])}
            if not diffs:
                continue
            changed.add((b, i))
            assert (b, i) in plans and (255, 4) not in diffs
            assert np.abs(tr[4, 0][:, 1:3]).max() < 0.0001
            if loop < f:
                for (j, k), x in tr.items():
                    if j != 255:
                        assert np.allclose(x[loop], x[-1], atol=0.002), (b, i, j, k)
            t = kin.fk(model, f, tr)
            assert np.isfinite(t).all()
            pos = t[:, [model["remap"][j] for j in (3, 7, 11, 13, 18, 23)]][:, :, :3, 3]
            # No long still holds, and no feet below the reference floor.
            assert (
                min(np.ptp(pos[j : j + 30], axis=0).max() for j in range(f - 29)) > 25
            )
            assert pos[:, -2:, 1].min() > 0.5, (b, i, pos[:, -2:, 1].min())
            head = pos[:, 0, 1]
            if b == 3:
                assert head[-1] > 340 and pos[:, 3, 1].min() > 100
                assert np.max(abs(head[-1] - 345)) < 2
            elif (b, i) in ((0, 101), (2, 1)):
                assert np.ptp(head) > 275 and np.ptp(tr[131, 1], axis=0).max() > 125
                assert mirror[b, i] == [200, 202, 201]
            else:
                bill = v.skin(model, t, 1)[:, :, 1].min(1)
                cues = effects(actual, b, i)
                soil = [
                    tick
                    for tick, code in cues
                    if code in (60, 61, 62, 63, 64, 230, 231)
                ]
                assert soil and all(abs(bill[j]) < 100 for j in soil), (
                    b,
                    i,
                    soil,
                    bill[soil],
                )
                if i in (17, 18):
                    assert np.ptp(head[170:351]) > 140
                if i == 40:
                    assert head[39] > 495 and head[119] < 125
                print(
                    f"PASS motion {b}/{i} checked bill height on {len(soil)} ground cues"
                )
    assert changed == set(plans) and len(changed) == 10
    assert all(
        (code >> 8, code & 255) not in changed for code in src.directory().values()
    )
    print(
        "PASS",
        count,
        "motions and",
        frames,
        "decoded ticks. All headers, travel, event data and 97 original takes preserved.",
    )
    print(
        "PASS ten revised motions, no sustained holds, feet above reference floor, jaw hinge intact and loop poses joined"
    )
    print(
        "PASS three nonlethal reactions return to standing, both knockdown chains and terminal motions unchanged"
    )
    print(
        "PASS throat movement, 200/202/201 sequence in both the display and the full call"
    )
    # Confirm the supported GU bindings include actual routes to 7/111.
    g = emc.parse(actual[533][2])[1]
    actions = {i for i, code in enumerate(g[1]) if b"\x00\x07\x6f" in code}
    assert actions == {117, 119}
    refs = [
        (j, x[1])
        for j in fl.BANKS
        for q in fl.ROLL.finditer(g[0][j])
        for p, x in fl.options(q)
        if len(x) == 2 and x[0] == 20 and x[1] in actions
    ]
    assert len(refs) == 20 and {i for j, i in refs} == actions
    assert [
        j
        for j, (_, moves) in enumerate(PROGRAMS)
        if any(tag == 202 for tag, _ in moves)
    ] == [7]
    assert bindings()[202] == 0x201 and CUTOFF[202] == 452
    assert up("<II", actual[8][2], clips(actual[8][2], "<")[1] + 8) == (453, 0xFFFFFFFF)
    print(
        "PASS 20 script references to song choices, single non-looping 453-tick motion with no damage request"
    )


def verify():
    prior, prev = load5()
    meta = json.loads((R6 / "build.json").read_text())
    assert meta["previous"] == BASE5
    with archive(PATCH6, meta["sha256"]) as z:
        parts = {k: z.read(k) for k in z.namelist()}
    keys = {ACTOR, runtime.NS, DATA, QUEST}
    assert set(parts) == set(prior) == set(meta["files"])
    assert {k for k in parts if prior[k] != parts[k]} == keys
    with archive(DELTA6, meta["delta"]) as z:
        assert set(z.namelist()) == keys and all(z.read(k) == parts[k] for k in keys)
    assert all(sha(d) == meta["files"][k]["sha256"] for k, d in parts.items())
    ns = parts[runtime.NS]
    assert (
        len(ns) == len(prior[runtime.NS])
        and ns[160:192] == hashlib.sha256(ns[256 : 256 + up("<I", ns, 24)[0]]).digest()
    )
    old = readarc(prior[ACTOR])[1]
    actual = readarc(parts[ACTOR])[1]
    assert len(old) == len(actual) == 546 and all(
        a[:2] == b[:2] for a, b in zip(old, actual)
    )
    assert {i for i, (a, b) in enumerate(zip(old, actual)) if a != b} == {6, 8, 9}
    print(
        "PASS two packages, all 44 file hashes and module text digest. 40 overlay files and 543 actor entries unchanged."
    )
    header = parts[DATA]
    assert (
        len(header) == 369
        and header == prior[DATA][:109] + pk("<H", 125) + prior[DATA][111:]
    )
    quest0 = readarc(prior[QUEST])[1]
    quest0[17] = (*quest0[17][:2], header)
    assert readarc(parts[QUEST])[1] == quest0
    print(
        "PASS base size 125% in both quest records. Size variation, stats, rewards, spawn and all other quest fields preserved."
    )
    check_poses(old, actual, meta)
    path = P(sys.argv[1])
    reactions(path)
    rows = actual[:386] + actual[392:]
    for factor in [1.25, 1.17]:
        tests.simulate(parts, rows, path, r4=True, r5=r6, scale=factor)
        print(f"PASS flint offsets at {factor:.2f}x actor scale")
    tests.routes(ns)
    tests.board_test(ns, header)
    for test in (
        gear.verify_map,
        gear.verify_loot,
        gear.verify_history,
        gear.verify_selection,
    ):
        test(ns)


if __name__ == "__main__":
    verify()
