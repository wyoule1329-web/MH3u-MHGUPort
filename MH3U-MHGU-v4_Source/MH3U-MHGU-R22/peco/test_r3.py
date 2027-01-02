"""Run the packaged ARM dispatcher and MHGU 1.4 contact routines on synthetic actors."""

import ctypes as ct
from revision3 import *
from test_routes import B, M as GU, RAM, machine, routes, board_test
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import *


def load_main(path):
    b = path.read_bytes()
    assert sha(b) == "b3935415499549adaf4c0e89822831daa175cfd456a7990791c79be3997645ef"
    assert b[64:80].hex() == "fb08f1d20fd1204fe7070672777f869b"
    data = bytearray(0x1850000)
    for j, n in enumerate(up("<3I", b, 96)):
        off, v, size = up("<III", b, 16 + 16 * j)
        buf = ct.create_string_buffer(size)
        assert (
            ct.CDLL("liblz4.so.1").LZ4_decompress_safe(b[off : off + n], buf, n, size)
            == size
        )
        assert hashlib.sha256(buf.raw).digest() == b[160 + j * 32 : 192 + j * 32]
        data[v : v + size] = buf.raw
    print("PASS supplied MHGU main, build ID and three segment hashes")
    return bytes(data)


def simulate(
    parts,
    rows,
    path,
    r4=False,
    r5=None,
    scale=1.0,
    *,
    Q=Q,
    ID=ID,
    element=5,
    forward_cue=24,
):
    ns = parts[runtime.NS]
    c, u, w, call = machine(ns)
    image = load_main(path)
    # Resolve the actual V3 IPS transfer into the module. The unit test
    # remaps this entry point to B since GU and the module use separate bases.
    ips = parts[runtime.IPS]
    gate = 0xD52F50
    assert image[gate : gate + 8] == runtime.asm(gate, "push {r4,lr};mov r4,r0")
    entry = ips.index(pk(">IH", gate + 256, 4)) + 6
    insn = up("<I", ips, entry)[0]
    assert insn >> 12 == 0xE28FF
    shift = ((insn >> 8) & 15) * 2
    delta = ((insn & 255) * 0x100000001 >> shift) & 0xFFFFFFFF
    assert gate + 8 + delta == 0x2715000 + 0x13DF58
    print("PASS IPS entry matches the supplied GU dispatcher and V3 module trampoline")
    c.mem_write(GU, image)
    w(GU + 0x188AD90, RAM + 0xA000)
    assert u(B + 0x1BD454) == B + 0x1B1000, hex(u(B + 0x1BD454))
    A = RAM + 0x20000
    rec = RAM + 0x40000
    vt = RAM + 0x50000
    hde = RAM + 0x60000
    hts = RAM + 0x64000
    obj = RAM + 0x70000
    w(A, vt)
    w(vt + 988, GU + 0x75224)
    w(vt + 20, GU + 0x1300000)
    w(A + 0x1428, rec)
    w(A + 0xB5F0, HOST)
    w(rec + 0x370, 5000)
    w(A + 0x75D4, obj)
    w(obj + 0x64, hde)
    w(obj + 0x68, hde + 16)
    w(A + 0x75DC, hts)
    for dest, index in [(hde, 520), (hts, 521)]:
        c.mem_write(dest, rows[index][2])
    # Manager singleton, runtime type descriptor and contact ID counter.
    for ptr, offset in [(0x168C30, 0x168E90), (0x168DCC, 0x168E94)]:
        dst = GU + ptr + 8 + up("<I", image, offset)[0]
        w(dst, obj + 0x800)
    w(obj + 0x800, obj + 0x1000)
    w(obj + 0x804, 254)

    def putf(p, f):
        c.mem_write(p, pk("<f", f))

    putf(rec + 0x1B0, scale)

    def getf(p):
        return up("<f", c.mem_read(p, 4))[0]

    def on(address, fn):
        def cb(c, a, n, ctx):
            regs = [
                c.reg_read(k)
                for k in (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3)
            ]
            val = fn(*regs)
            if val is not None:
                c.reg_write(UC_ARM_REG_R0, val)
                c.reg_write(UC_ARM_REG_PC, c.reg_read(UC_ARM_REG_LR))

        c.hook_add(UC_HOOK_CODE, cb, begin=address, end=address)

    def motion(a, code, r2, r3):
        assert a == A and c.reg_read(UC_ARM_REG_S0) == (
            0x40C00000 if code == 0x203 else 0x40800000
        )
        moves.append(code)
        w(A + 0x4B4, code)
        putf(A + 0x500, 0.0)
        return 1

    def request(a, slot, num, flags):
        assert a == A and slot == 0 and flags == 0
        requests.append((len(moves) - 1, getf(A + 0x500), num))

    def leave(a, *args):
        assert a == A
        done.append(a)
        return 1

    def turn(a, code, out, r3):
        assert a == A and code == 11
        putf(out, 1.0)
        return 1

    # Stub motion playback, runtime services and AI handoff. Execute the actual
    # GU request, damage lookup, hit structure initializer, clear and yaw code.
    for pc, fn in [
        (0xAFF40, motion),
        (0x75224, leave),
        (0x7DC2C, request),
        (0xBC8B0, lambda *x: 0),
        (0xB0A24, turn),
        (0x1300000, lambda *x: obj + 0x810),
        (0x887648, lambda *x: 0),
        (0x887660, lambda *x: 0),
    ]:
        on(GU + pc, fn)
    # Exercise the same parameter layout as Kut-Ku action 7/26. The
    # projectile manager and live allocator are replaced by capture functions.
    for i, offset in enumerate((0x1838DA0, 0x183CD28, 0x1838B4C, 0x1839284)):
        ptr = obj + 0x4000 + 0x100 * i
        w(GU + offset, ptr)
        for q in range(3):
            w(ptr + 4 * q, 100 * i + q + 41)

    def allocate(n, align, *args):
        assert (n, align) == (48, 16)
        c.mem_write(obj + 0x5000, b"\xab" * 48)
        return obj + 0x5000

    def emit(manager, request, flags, arg):
        assert manager == 41 and flags == arg == 0 and u(A + 0xB5F8) & 255 == 1
        fields = list(up("<12I", c.mem_read(request, 48)))
        fields[-1] &= 0xFFFF00FF  # one padding byte after GU's u8 at 0x2c
        assert tuple(fields) == (
            obj + 0x4108,
            0x73,
            2,
            A,
            241,
            242,
            243,
            0,
            341,
            342,
            343,
            0xFFFF0000,
        ), fields
        shots.append((len(moves) - 1, getf(A + 0x500)))
        return 1

    on(GU + 0x3F94A8, allocate)
    on(GU + 0x48C4F0, emit)
    # Cross-check against the original GU dispatcher. Exercise its 7/26
    # action with a synthetic projectile release, observing parameter bytes.
    from test_routes import RET, SP

    on(GU + 0xB0A30, lambda *x: 1)

    def original(action):
        w(A + 0x73E0, 7 + (action << 8))
        c.reg_write(UC_ARM_REG_SP, SP)
        c.reg_write(UC_ARM_REG_LR, RET)
        c.reg_write(UC_ARM_REG_R0, A)
        c.emu_start(GU + 0xD52F50, RET, count=3000)
        assert c.reg_read(UC_ARM_REG_PC) == RET and c.reg_read(UC_ARM_REG_SP) == SP

    flashes = []
    if r4:
        import math

        def trig(f):
            def op(*args):
                x = up("<f", pk("<I", c.reg_read(UC_ARM_REG_S0)))[0]
                c.reg_write(UC_ARM_REG_S0, up("<I", pk("<f", f(x)))[0])
                return 0

            return op

        w(A + 0xB624, obj + 0x5600)
        w(A + 0xB628, obj + 0x5700)
        for i, x in enumerate([180.0, 25.0, -280.0]):
            putf(rec + 64 + 4 * i, x)

        def post(a, pel, mode, effect):
            sp = c.reg_read(UC_ARM_REG_SP)
            arg = u(sp)
            assert arg % 16 == 0 and (a, pel, mode, effect, u(sp + 4)) == (
                A,
                obj + 0x5600,
                2,
                880,
                obj + 0x5700,
            )
            assert u(arg + 0x1C) & 1
            xyz = up("<4f", c.mem_read(arg + 0xC0, 16))
            flashes.append((len(moves) - 1, getf(A + 0x500), xyz))
            return 0

        on(GU + 0x13EFDE8, trig(math.sin))
        on(GU + 0x13EFDF4, trig(math.cos))
        on(GU + 0x53B500, post)
        if r5:

            def atan2(*args):
                x, z = [
                    up("<f", pk("<I", c.reg_read(k)))[0]
                    for k in (UC_ARM_REG_S0, UC_ARM_REG_S1)
                ]
                c.reg_write(UC_ARM_REG_S0, up("<I", pk("<f", math.atan2(x, z)))[0])
                return 0

            on(GU + 0x13EFD70, atan2)

    moves = []
    requests = []
    shots = []
    done = []
    w(rec + 0x1A0, 0)
    original(26)
    assert moves == [0x203], moves
    putf(A + 0x500, 32.0)
    original(26)
    assert shots == [(0, 32.0)], shots
    print(
        "PASS original MHGU action 7/26 and port use the same 48-byte shell request fields"
    )
    w(rec + 0x1A0, 0)
    w(A + 0xB5F8, 0)
    w(rec + 0x998 + 0x84, 0)
    w(rec + 0x99C, 0)
    skip = []
    on(B + drive.NEXT, lambda *x: skip.append(1) or 0)

    def run(bypass=False):
        try:
            call(0x13DF58, 0x47E0 if bypass else None, r0=A)
        except Exception:
            print(
                "pc/lr",
                *[hex(c.reg_read(k)) for k in (UC_ARM_REG_PC, UC_ARM_REG_LR)],
                "motions",
                moves,
                "requests",
                requests,
            )
            raise

    moves = []
    done = []
    requests = []
    for q, actor, cat, idx, hp in [
        (11106, 8, 7, 104, 5000),
        (Q, 0x108, 7, 104, 5000),
        (Q, 8, 7, 6, 5000),
        (Q, 8, 1, 104, 5000),
        (Q, ID, 7, 104, 0),
        (Q, ID, 7, 124, 5000),
        (Q, 0, 7, 105, 5000),
    ]:
        w(RAM + 0xA0E0, q)
        w(A + 0xB5F0, actor)
        w(rec + 0x370, hp)
        w(A + 0x73E0, cat + (idx << 8))
        run(True)
    assert len(skip) == 7 and not moves and not requests and not done
    print(
        "PASS seven V3 passthrough cases including ordinary Kut-Ku, Blue Kut-Ku and zero HP"
    )
    if r4:
        for q, actor, action in [(11106, 8, 0), (11106, 8, 3), (Q, 0x108, 3)]:
            w(RAM + 0xA0E0, q)
            w(A + 0xB5F0, actor)
            w(A + 0x73E0, 7 + (action << 8))
            run(True)
        assert len(skip) == 10 and not moves
        print("PASS native bites stay with the host in other quests and variants")

    def window(src, h, broken):
        if r4:
            if src == 47:
                return 54, 24, 25, 0, 54
            if src == 9:
                return 46, 24, 25, 0, 70
            if not broken:
                if src == 224:
                    return 28, 10, 50, 34, 68
                if src == 227:
                    return 50, 10, 50, 35, 69
        return *hit.timing(h), hit.PROFILE[h][1], hit.HIT[h]

    checks = events = projectiles = bursts = 0
    bindings = r5.bindings() if r5 else drive.bindings()
    programs = r5.PROGRAMS if r5 else drive.PROGRAMS
    for speed, actor in [(1.0, 8), (2.5, ID)]:
        w(A + 0xB5F0, actor)
        cases = [(j, j + drive.FIRST, False) for j in range(len(programs))]
        if r4:
            cases += [(1, 0, False), (1, 3, False)] + [
                (j, drive.FIRST + j, True) for j in (5, 6, 11)
            ]
        for j, action, broken in cases:
            name, steps = programs[j]
            flashes = []
            w(A + 0x110, 0x280 if broken else 0x140)
            w(A + 0x73E0, 7 + (action << 8))
            w(rec + 0x1A0, 0)
            w(rec + 0x54, 16384 if r4 and j and speed > 1 else 0)
            if r5 and steps[0][0] == 226:
                putf(rec + 0x1D0, 180.0 if speed == 1 else 480.0)
                putf(rec + 0x1D8, 20.0 if speed == 1 else -280.0)
                w(rec + 0x54, 16384 if speed == 1 else 0)
            moves = []
            done = []
            requests = []
            shots = []
            run()
            for phase, (src_id, hits) in enumerate(steps):
                assert moves == [bindings[s] for s, h in steps[: phase + 1]], (
                    name,
                    moves,
                    bindings[src_id],
                )
                d = lm(pe)[src_id // 100][1]
                f, l = up(">II", d, clips(d, ">")[src_id % 100] + 8)
                cap = f - 4 if l < f else f - 1
                if r5:
                    cap = r5.CUTOFF.get(src_id, cap)
                tick = 0.0
                while tick < cap:
                    putf(A + 0x500, tick)
                    for delta in (speed, 0.0):
                        putf(A + 0x1C, delta)
                        run()
                        checks += 1
                        assert len(moves) == phase + 1 and not done
                        active = [
                            h
                            for h in hits
                            if window(src_id, h, broken)[0]
                            <= tick
                            < sum(window(src_id, h, broken)[:2])
                        ]
                        p = rec + 0x998
                        assert bool(c.mem_read(p + 5, 1)[0]) == bool(active), (
                            name,
                            phase,
                            tick,
                            requests,
                            active,
                        )
                        if active:
                            h = active[0]
                            start, dur, power, shape, idx = window(src_id, h, broken)
                            assert (
                                getf(p + 0x5C),
                                getf(p + 0x60),
                                u(p + 0x38) & 65535,
                            ) == (0.0, dur, power)
                            assert u(p + 0x84) == hts and u(p + 0x88) == shape
                            if r4 and src_id in (224, 227):
                                assert u(p + 0x40) == (1 if broken else element)
                            assert u(p + 0x74) == moves[-1]
                    tick += speed
                if r5 and src_id == 226:
                    assert u(rec + 0x54) == (0 if speed == 1 else 16384)
                putf(A + 0x500, tick)
                putf(A + 0x1C, 0.0)
                run()
                assert not c.mem_read(rec + 0x99D, 1)[0]
            expected = [
                (k, window(s, h, broken)[0], window(s, h, broken)[4])
                for k, (s, hs) in enumerate(steps)
                for h in hs
            ]
            assert len(done) == 1 and len(expected) == len(requests)
            for (step, t, h), (a, b, g) in zip(expected, requests):
                assert (step, h) == (a, g) and t <= b < t + speed, (name, t, b)
            emitted = [
                (i, t)
                for i, (s, contacts) in enumerate(steps)
                for t in drive.SHOTS.get(s, [])
            ]
            assert len(shots) == len(emitted)
            for (a, b), (i, t) in zip(shots, emitted):
                assert a == i and t <= b < t + speed
            expect_flashes = [
                (i, forward_cue if s == 224 else 46, s)
                for i, (s, hs) in enumerate(steps)
                if r4 and not broken and s in (224, 227)
            ]
            assert len(expect_flashes) == len(flashes), (name, flashes)
            for (i, t, s), (a, b, xyz) in zip(expect_flashes, flashes):
                x, y, z = (0, 80, 230) if s == 224 else (25, 120, 175)
                if speed > 1:
                    x, z = z, -x
                assert a == i and t <= b < t + speed
                assert all(
                    abs(f - g) < 0.01
                    for f, g in zip(
                        xyz, (180 + x * scale, 25 + y * scale, -280 + z * scale, 0)
                    )
                ), xyz
            bursts += len(flashes)
            projectiles += len(shots)
            events += len(expected)
            if not j:
                assert abs(u(rec + 0x54) - 65536) < 300
                print(
                    "PASS tail motion, two turns and two separate damage requests at",
                    speed,
                    "ticks/update",
                    requests,
                )
    assert len(skip) == (10 if r4 else 7)
    if r4:
        assert bursts == (12 if r5 else 8)
        if r5:
            print(
                "PASS GU turns to face both synthetic targets, double and triple lunges, and retreat. Held frames do not repeat hits."
            )
        print(
            "PASS native 7/0, 7/3 and scripted bites, rush snap, both flint states and",
            bursts,
            "world-space wing discharges at two headings, element flag",
            element,
        )
    print(
        "PASS",
        len(programs),
        "sequences at two speeds,",
        checks,
        "callbacks including held frames,",
        events,
        "GU contact requests and",
        projectiles,
        "projectile commands",
    )
    w(rec + 0x1A0, 0)
    w(A + 0x73E0, 7 + (drive.FIRST << 8))
    done = []
    run()
    putf(A + 0x500, 46)
    run()
    assert c.mem_read(rec + 0x99D, 1)[0]
    w(A + 0x4B4, 1)
    run()
    assert len(done) == 1 and not c.mem_read(rec + 0x99D, 1)[0]
    print("PASS interrupted tail sweep clears contact and returns control")
    if r4:
        for action, tick in [(0, 66), (3, 70), (109, 31), (110, 50)]:
            w(rec + 0x1A0, 0)
            w(A + 0x110, 0x140)
            w(A + 0x73E0, 7 + (action << 8))
            done = []
            run()
            if r5 and action == 109:
                putf(A + 0x500, 46.0)
                run()
            putf(A + 0x500, tick)
            run()
            assert c.mem_read(rec + 0x99D, 1)[0]
            w(A + 0x4B4, 1)
            run()
            assert len(done) == 1 and not c.mem_read(rec + 0x99D, 1)[0]
        print(
            "PASS interrupted native bites and both flint attacks clear on motion change"
        )
    if forward_cue == 28:
        # A missed contact on a late update must not spark mid-recovery.
        for action, early, late in [(109, 27, 33), (110, 45, 51)]:
            for interrupt in (True, False):
                moves, done, requests, shots, flashes = [], [], [], [], []
                w(rec + 0x1A0, 0)
                w(A + 0x110, 0x140)
                w(A + 0x73E0, 7 + (action << 8))
                run()
                if action == 109:
                    putf(A + 0x500, 46)
                    run()
                putf(A + 0x500, early)
                run()
                assert not flashes
                if interrupt:
                    w(A + 0x4B4, 1)
                putf(A + 0x500, late)
                run()
                assert not flashes and bool(c.mem_read(rec + 0x99D, 1)[0]) == (
                    not interrupt
                )
        print(
            "PASS no spark from interrupted or missed claps, active damage still registers after a skipped visual"
        )
    if r5 and 202 in r5.CUTOFF:
        # Simulate a hit changing the motion before the end of the call.
        for tick in (75, 246, 420):
            moves, done, requests, shots, flashes = [], [], [], [], []
            w(rec + 0x1A0, 0)
            w(A + 0x73E0, 7 + (111 << 8))
            run()
            assert moves == [0x201]
            putf(A + 0x500, tick)
            run()
            assert not done and not c.mem_read(rec + 0x99D, 1)[0]
            w(A + 0x4B4, 0x367)
            run()
            assert (
                len(done) == 1
                and moves == [0x201]
                and not requests
                and not shots
                and not flashes
            )
        print(
            "PASS interrupting intake, sustained call or release gives control back without a new attack"
        )


if __name__ == "__main__":
    with zipfile.ZipFile(PATCH) as z:
        parts = {k: z.read(k) for k in z.namelist()}
    simulate(parts, readarc(parts[ACTOR])[1], P(sys.argv[1]))
    routes(parts[runtime.NS])
    board_test(parts[runtime.NS], parts[NX + ext(Q)])
    import test_gear as gear

    for test in (
        gear.verify_map,
        gear.verify_loot,
        gear.verify_history,
        gear.verify_selection,
    ):
        test(parts[runtime.NS])
