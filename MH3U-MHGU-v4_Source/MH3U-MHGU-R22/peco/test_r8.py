"""Read the packed R8 archives and run their ARM routines on synthetic GU objects."""

from revision8 import *
from test_r7 import tests, gear, r6, native_lifts
from test_routes import B, M, SP, F, RAM, RET
from unicorn.arm_const import *
from itertools import product
import sys


class Arena:
    def __init__(self, ns, image):
        self.c, self.u, self.w, self.call = tests.machine(ns)
        c = self.c
        c.mem_write(M, image)
        self.q, self.r = RAM + 0x10000, RAM + 0x20000
        self.state = B + calls.STATE
        for who, em, room in [(self.q, 8, 6), (self.r, 1, 3)]:
            self.w(who + 0xB5F0, em)
            self.w(who + 0x1054, room)
            self.w(who + 0x7420, 1)
            self.w(who + 0x1428, who + 0x30000)
            self.w(who + 0x7618, RAM + 0x60000)
            self.f(who + 28, 1.0)
            self.f(who + 0x30384, 2.0)
            self.f(who + 0x30388, 0.75)
            self.w(who + 0x30370, 2900)
            self.w(who + 0x30374, 4000)
        self.w(RAM + 0xA0E0, Q)
        self.w(M + 0x188AD90, RAM + 0xA000)
        self.w(M + 0x188AE38, 0)
        for off in (0x172100, 0x178C00, 0x34A78):
            c.mem_write(B + off, runtime.asm(0, "mov r0,#0;bx lr"))

    def f(self, p, val=None):
        if val is not None:
            self.c.mem_write(p, pk("<f", val))
        return up("<f", self.c.mem_read(p, 4))[0]

    def u8(self, p):
        return self.c.mem_read(p, 1)[0]

    def run(self, base, pc, regs, stop=RET):
        c = self.c
        for i, arg in enumerate(regs):
            c.reg_write(UC_ARM_REG_R0 + i, arg)
        c.reg_write(UC_ARM_REG_SP, SP)
        c.reg_write(UC_ARM_REG_LR, RET)
        try:
            c.emu_start(base + pc, stop, count=10000)
        except Exception:
            print("execution stopped", hex(c.reg_read(UC_ARM_REG_PC) - base))
            raise
        assert c.reg_read(UC_ARM_REG_PC) == stop and c.reg_read(UC_ARM_REG_SP) == SP
        return c.reg_read(UC_ARM_REG_R0)

    def frame(self, who):
        self.w(F, who)
        self.call(0x7D3C, 0x7D40)

    def release(self, tag, tick, reset=True):
        rec = self.q + 0x30000
        if reset:
            self.w(rec + 0x1A2, 0)
        self.w(F + 6, tag)
        assert self.run(B, calls.SING, [0, 0, 0, 0, self.q, rec, M, F, 1, tick]) == 1

    def shows(self, who):
        self.w(F + 16, who)
        self.call(0x82DC, 0x82E0)
        return self.u(who + 0x110)


def song_test(ar):
    c, q, r, S = ar.c, ar.q, ar.r, ar.state
    ar.frame(q)
    ar.frame(r)
    assert [ar.u(S + o) for o in (0, 4, 8)] == [q, r, 3]
    for tag, tick in [(202, calls.SONG_RELEASE), (204, calls.DISPLAY_RELEASE)]:
        ar.release(tag, tick - 1)
        assert not any(c.mem_read(S + 12, 116))
    ar.release(202, 361)
    assert ar.u(S + 12) == 6 and ar.f(S + 20) == calls.SUMMON_WAIT
    ar.release(202, 362, False)
    assert ar.u(S + 24) == 0
    for addr in (0x73F0, 0x73F3):
        ar.w(r + addr, 1)
        ar.frame(r)
        assert not ar.u8(r + 0x73F6)
        ar.w(r + addr, 0)
    ar.w(r + 0x7420, 0)
    ar.frame(r)
    assert not ar.u8(r + 0x73F6)
    ar.w(r + 0x7420, 1)
    ar.frame(r)
    assert bytes(c.mem_read(r + 0x73F3, 4)) == bytes([1, 0, 7, 6])
    ar.w(r + 0x1054, 6)
    ar.frame(r)
    assert not ar.u(S + 12)
    print(
        "PASS interrupted calls, release once across skipped tick, controller and travel guards, native GU destination request 3 to 6, arrival clears request"
    )
    Qr, Rr = q + 0x30000, r + 0x30000
    for j in range(3):
        ar.w(S + 28, 0)
        ar.release(204 if j != 1 else 202, 221 if j != 1 else 365)
        assert ar.u(S + 32) == j + 1
        ar.frame(r)
        assert ar.u(S + 32) == 0
        ar.release(204, 240)
        for actor in [Qr, Rr]:
            assert abs(ar.f(actor + 0x384) - 2.3) < 1e-5
            assert abs(ar.f(actor + 0x388) - (0.75 if j == 0 else 0.6375)) < 1e-5
            assert ar.u(actor + 0x370) == (3100 if j == 2 else 2900)
    ar.f(r + 28, 0)
    before = ar.f(S + 96)
    ar.frame(r)
    assert ar.f(S + 96) == before
    for who in [q, r]:
        ar.f(who + 28, 1.5)
        for i in range(calls.DURATION * 2 // 3):
            ar.frame(who)
        assert ar.f(who + 0x30384) == 2 and ar.f(who + 0x30388) == 0.75
    print(
        "PASS separate attack and defense boosts, cooldown and pause, no stacking, same-room healing, expiry and exact rate restoration"
    )
    ar.w(q + 0x1054, 9)
    ar.w(S + 20, 0)
    ar.release(202, 400)
    assert not ar.u(S + 12) and not ar.u(S + 32) and abs(ar.f(Qr + 0x384) - 2.3) < 1e-6
    ar.w(S + 28, 0)
    ar.w(q + 0x1054, 6)
    ar.release(204, 220)
    ar.w(r + 0x1054, 7)
    ar.frame(r)
    assert ar.f(Rr + 0x388) == 0.75
    ar.w(S + 28, 0)
    ar.w(Qr + 0x370, 3999)
    ar.release(204, 220)
    assert ar.u(Qr + 0x370) == 4000
    ar.w(Rr + 0x370, 0)
    ar.frame(r)
    assert not ar.u(S + 8)
    ar.w(q + 0x1054, 6)
    ar.w(S + 28, 0)
    ar.release(202, 365)
    assert not ar.u(S + 12) and not ar.u(Rr + 0x370)
    ar.w(F, r)
    ar.call(0x84BC, 0x84C0)
    assert ar.u(S) == q and ar.u(S + 4) == 0
    ar.w(F, q)
    ar.call(0x84BC, 0x84C0)
    assert not any(c.mem_read(S, 128))
    ar.w(RAM + 0xA0E0, 11106)
    ar.frame(q)
    ar.frame(r)
    assert not any(c.mem_read(S, 128))
    print(
        "PASS Area 9 falls back to buff, room rechecked for delivery, HP cap, dead guest, destructor and unrelated quest"
    )


def dispatch_test(ar, start=6):
    # Use the installed dispatcher and phase table. Only motion ID lookup
    # and the playback-complete query are supplied by this harness.
    c, q, r, S = ar.c, ar.q, ar.r, ar.state
    ar.frame(q)
    ar.frame(r)
    ar.w(F, q)
    c.mem_write(M + 0xB0A00, runtime.asm(0, "ldr r0,[r0,#0x4b4];bx lr"))
    c.mem_write(M + 0xB0A84, runtime.asm(0, "mov r0,#0;bx lr"))
    for action, tag, release, step in [
        (111, 202, calls.SONG_RELEASE, 1),
        (112, 204, calls.DISPLAY_RELEASE, 2),
    ]:
        ar.w(q + 0x73E0, 7 + (action << 8))
        ar.w(q + 0x4B4, r6.bindings()[tag])
        c.mem_write(q + 0x301A1, bytes([step, 0, action - 103]))
        before = bytes(c.mem_read(S, 128))
        for tick in [release - 1, release, release, release + 2]:
            ar.f(q + 0x500, tick)
            assert ar.run(B, drive.PC, [F]) == 1
            assert ar.u8(q + 0x301A2) == int(tick >= release)
            if tick < release:
                assert before == bytes(c.mem_read(S, 128))
            elif action == 111:
                assert ar.u(S + 12) == start and not ar.u(S + 24)
            else:
                assert ar.u(S + 24) == 1 and ar.u(S + 32) == 1
        if action == 111:
            ar.w(r + 0x1054, start)
            ar.frame(r)
            ar.w(F, q)
    ar.frame(r)
    assert abs(ar.f(r + 0x30384) - 2.3) < 1e-5
    ar.w(F, q)
    ar.call(0x84BC, 0x84C0)
    assert not ar.u(S) and ar.u(S + 4) == r and ar.f(S + 96) > 0
    ar.f(r + 28, calls.DURATION)
    ar.frame(r)
    assert ar.f(r + 0x30384) == 2
    ar.w(F, r)
    ar.call(0x84BC, 0x84C0)
    assert not any(c.mem_read(S, 128))
    print(
        "PASS both songs through the packaged combat dispatcher, held frames, Qurupeco removed first, remaining buff expires, state clears"
    )


def break_test(ar, rows, points=(130, 120, 120), *, rest_sac=False):
    c, q = ar.c, ar.q
    rec = q + 0x30000
    assert [up("<H", rows[531][2], 60 + 10 * i)[0] for i in (6, 1, 2)] == list(points)
    b = rows[532][2]
    assert len(b) == 188 and b[8] == 3
    ar.w(q + 0x75F0, RAM + 0x62000)
    ar.w(RAM + 0x62000 + 0x64, RAM + 0x63000)
    ar.w(RAM + 0x62000 + 0x8C, b[8])
    c.mem_write(RAM + 0x63000, b[77:89])
    ar.w(q, RAM + 0x65000)
    ar.w(RAM + 0x65000 + 0x24C, M + 0x10000)
    ar.w(M + 0x1838D28, M + 0x188AD90)
    for pc, cmd in [
        (0x10000, "bx lr"),
        (0x3A8D68, "mov r0,#11; bx lr"),
        (0xA44E8, "bx lr"),
        (0x49964, "bx lr"),
    ]:
        c.mem_write(M + pc, runtime.asm(0, cmd))
    for h, l, r in product(range(4), range(2), range(2)):
        ar.w(rec + 0x5CBE, 0)
        for i, v in [(6, h), (1, l), (2, r)]:
            ar.w(rec + 0x3BC + 12 * i, v)
            assert ar.run(M, 0x9D428, [q, i]) == v
        for i in (6, 1, 2):
            ar.run(M, 0x99F98, [q, i])
        expect = (2 if h == 3 else 0) | (4 if l and r else 0)
        assert ar.u8(rec + 0x5CBE) == expect, (h, l, r, ar.u8(rec + 0x5CBE))
        want = (4 if h == 3 else 2) | (128 if l else 64) | (512 if r else 256)
        for old in (0xFFFFFFFF, 0x1C19, 0x295):
            ar.w(q + 0x110, old)
            expected = (old & ~0x3E6) | want
            if rest_sac:
                expected |= 0x10
            assert ar.shows(q) == expected
    ar.w(RAM + 0xA0E0, 11106)
    ar.w(q + 0x110, 0x1337)
    assert ar.shows(q) == 0x1337
    print(
        "PASS all sixteen rank combinations, native GU part checks and reward flags, separate beak and two flints, original Kut-Ku bypass"
    )


def inputs(path):
    meta = json.loads((R8 / "build.json").read_text())
    with archive(PATCH8, meta["sha256"]) as z:
        parts = {k: z.read(k) for k in z.namelist()}
    return parts, readarc(parts[ACTOR])[1], tests.load_main(path)


def mapdata(raw):
    return [v for v in xf.walk(xf.parse(raw)) if v.get("mMapNo") == 5]


def spawn_test(ar, parts, Q=Q, guest_id=1):
    QUEST, DATA = NX + quest(Q), NX + ext(Q)
    # GU's loader expands each packed 13-byte .ext row to 14 bytes
    # and each 24-byte setEmMain record to 28 bytes including its count.
    manager, quest_data, link = RAM + 0x70000, RAM + 0x72000, RAM + 0x73000
    ar.w(manager + 0xA4, quest_data)
    ar.w(quest_data + 8, Q)
    bosses = readarc(parts[QUEST])[1]
    if guest_id == 37:
        assert Q in (752, 10462, 11166) and bosses[1] == next(
            x for x in readarc(gu(quest(11470)))[1] if x[0].endswith("b_m06em037_00")
        )
    elif Q == 11166:
        assert bosses[1] == next(
            x for x in readarc(gu(quest(11357)))[1] if x[0].endswith("b_m06em001_00")
        )
    else:
        assert bosses[1] == readarc(mod(quest(11290)))[1][0]
    for j in range(5):
        ref = link + j * 256
        raw = bosses[min(j, 2)][2]
        obj = ref + 128
        ar.w(ref + 0x64, 1)
        ar.w(ref + 0x6C, obj)
        ar.c.mem_write(obj, raw[4:])
        assert ar.run(M, 0x39D45C, [ref, 0]) == obj
        ar.w(manager + 0x13DC + 4 * j, obj)
        ar.c.mem_write(
            quest_data + 100 + 14 * j, parts[DATA][100 + 13 * j : 113 + 13 * j]
        )
    ar.run(M, 0x3AADCC, [manager])
    start, guest = (
        (5, 6 if guest_id == 37 else 8) if Q in (752, 10462, 11166) else (6, 3)
    )
    guest_name = "Nargacuga" if guest_id == 37 else "Rathian"
    for j, (species, area) in enumerate(
        [(8, start), (guest_id, guest), (0, 0), (0, 0), (0, 0)]
    ):
        spawn = manager + 0x1324 + 36 * j
        assert ar.u(spawn) & 65535 == species and ar.u8(spawn + 5) == area
        if species:
            assert ar.c.mem_read(spawn + 12, 12) == bosses[j][2][20:32]
            who = [ar.q, ar.r][j]
            ar.run(M, 0x3AA0D8, [0, 0, 0, 0, 0, 0, 0, who, j, manager], M + 0x3AA0F4)
            assert ar.u8(who + 0x301A6) == 0
    print(
        f"PASS native GU spawn setup, target in {start}, {guest_name} in {guest}, three empty slots"
    )


def journey(ar, rows):
    stage = readarc(mod("loc/arc/stage/map_com/m40.arc"))[1]
    guest = {
        k.split("\\")[1]: (k, t, d) for k, t, d in stage if k.endswith("em001_00_m32")
    }
    assert up("<H", guest["map_info"][2], 442) == (0x5DE,)
    # Resolve both the original and redirected Rathian file ids as in
    # Sandy-Plains-v8, using the current module's real quest descriptor.
    mgr, table, actor = RAM + 0x70000, RAM + 0x72000, RAM + 0x75000
    ar.w(M + 0x188CA48, actor)
    ar.w(actor + 0x48, 5)
    ar.w(M + 0x2126A64, mgr)
    ar.w(mgr, table)
    ar.w(table + 0x38, M + 0x10100)
    ar.c.mem_write(
        M + 0x10100, runtime.asm(0, "str r2,[r0,#4];str r3,[r0,#8];mov r0,#1;bx lr")
    )
    for off in (0xFA9C, 0x101C0, 0xFED0, 0x2DEB0, 0x32AD8, 0x151FB4, 0x150868):
        ar.c.mem_write(
            B + off,
            runtime.asm(0, "mov r0,#%d;bx lr" % int(off in (0xFA9C, 0x101C0, 0xFED0))),
        )
    for ids in [(30696, 30698, 30699), (69134, 69136, 69137)]:
        for fid, kind in zip(ids, ["area_link", "map_info", "area_select"]):
            k, t, d = guest[kind]
            ar.w(F, 0)
            ar.w(F + 4, fid)
            assert ar.call(0x110A0) == 1 and ar.u(F) == 1
            assert (
                ar.u(mgr + 4) == (zlib.crc32(k.encode()) ^ 0xFFFFFFFF)
                and ar.u(mgr + 8) == t
            )
    print(
        "PASS loaded all three V3 Sandy Plains movement resources for regular Rathian"
    )
    # Translate the XFS pointers to the runtime objects consumed by b31a0.
    # Run the original router including all values of its 4-bit tie breaker.
    raw = guest["area_link"][2]
    ref = RAM + 0x60000
    ar.w(ref + 24, ref + 64)
    total = 0
    markers = {
        int(k[-2:]): {
            (d[i + 26], d[i + 12] & 3, up("<H", d, i + 18)[0])
            for i in range(12, len(d), 32)
        }
        for k, t, d in stage
        if d[:3] == b"RPP"
    }
    for actor, links, rooms in [
        (ar.q, rows[536][2], habitat.zones),
        (ar.r, raw, [1, 2, 3, 4, 6, 7, 8, 10]),
    ]:
        ar.w(actor + 0x7618, ref)
        ar.w(actor + 0x73F5, 7)
        obj = next(o for o in mapdata(links) if o["mKind"] & 1)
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
                    ar.c.mem_write(
                        M + 0x7CC110, runtime.asm(0, f"mov r0,#{roll};bx lr")
                    )
                    ar.c.ctl_remove_cache(M + 0x7CC110, M + 0x7CC118)
                    hop = ar.run(M, 0xB31A0, [actor, a, dest])
                    assert hop in rooms and arr[hop][f"A{dest:02}"] == distance - 1, (
                        a,
                        dest,
                        hop,
                        distance,
                    )
                    assert all(
                        (hop, 1, v) in markers[a] and (a, 2, v) in markers[hop]
                        for v in (0, 2)
                    ), (a, hop, dest)
                    total += 1
    print(
        "PASS",
        total,
        "native next-hop decisions over both habitats with paired stage markers",
    )
    # XFS area_select. Confirm GU chooses the intended back-area row.
    w = ar.w
    w(ar.q + 0x7608, ref)
    w(ref + 0x68, 1)
    w(ref + 0x74, ref + 128)
    w(ref + 128, ref + 256)
    w(ref + 256 + 24, ref + 512)
    count = 0
    for obj in mapdata(rows[539][2]):
        a = obj["mAreaNo"]
        opts = obj["mAreaSelDataArray"]["mpArray"]
        w(ref + 256 + 4, 5 | (a << 8))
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
        for route in (0, 1, 2, 3, 4):
            ar.c.mem_write(ar.q + 0x301A6, bytes([route]))
            for prev in [255, *habitat.zones, 11]:
                if prev == a:
                    continue
                ar.w(ar.q + 0x73F7, prev)
                selected = ar.run(M, 0xB7B1C, [ar.q, 5, a, 1])
                active = route if route in (2, 3) else 0
                o = max(
                    (
                        o
                        for o in opts
                        if o["RouteNo"] == active
                        and (not o["Status"] or o["BackArea"] == prev)
                    ),
                    key=lambda r: r["Status"],
                )
                assert selected == ref + 1024 + 32 * opts.index(o), (
                    a,
                    prev,
                    route,
                    hex(selected),
                    opts.index(o),
                )
                count += 1
    assert up("<3H", rows[538][2], 442) == (0x3DC, 512, 512)
    print(
        "PASS",
        count,
        "native room and previous-area selections, including the fresh Area 6 choice",
    )


def check_pack(parts, rows):
    old, meta = load7()
    desc = json.loads((R8 / "build.json").read_text())
    assert desc["previous"] == BASE7 and set(parts) == set(old)
    assert all(sha(b) == desc["files"][k]["sha256"] for k, b in parts.items())
    with archive(DELTA8, desc["delta"]) as z:
        assert {k: z.read(k) for k in z.namelist()} == {
            k: b for k, b in parts.items() if b != old[k]
        }
        assert set(z.namelist()) == {ACTOR, runtime.NS, DATA, LINK, QUEST}
    original = readarc(old[ACTOR])[1]
    assert len(original) == len(rows) and [
        i for i, pair in enumerate(zip(original, rows)) if pair[0] != pair[1]
    ] == [5, 531, 532, 533, 538, 539, 540]
    assert all(x[:2] == y[:2] for x, y in zip(original, rows))
    q = readarc(parts[QUEST])[1]
    assert parts[LINK] == q[10][2] and parts[DATA] == q[18][2]
    for i in range(2):
        b = parts[LINK][8 + 20 * i : 28 + 20 * i]
        assert pk("<I16s", q[i][1], q[i][0].split("\\")[-1].encode()) == b
        assert up("<I", q[i][2], 12)[0] == [6, 3][i]
    assert (
        parts[DATA][:113] == old[DATA][:113]
        and parts[DATA][126:215] == old[DATA][126:215]
        and parts[DATA][216:] == old[DATA][216:]
    )
    assert (
        up("<H", parts[DATA], 113)[0] == 1
        and parts[DATA][215] == 1
        and up("<H", parts[DATA], 109)[0] == 125
    )
    print(
        "PASS R7 overlay hashes, five changed files, paired resources, 125% Qurupeco only target, roaming Rathian, unchanged motion and attack data"
    )
    a = emc.parse(original[533][2])[1]
    b = emc.parse(rows[533][2])[1]
    assert a[1:] == b[1:]
    new = 0
    for bank in fl.BANKS:
        prev = list(fl.ROLL.finditer(a[0][bank]))
        now = list(fl.ROLL.finditer(b[0][bank]))
        assert len(prev) == len(now)
        for x, y in zip(prev, now):
            if x[0] == y[0]:
                continue
            before, after = fl.options(x), fl.options(y)
            assert after[-1] == (6, bytes([0, 7, 111])) and [k for _, k in before] == [
                k for _, k in after[:-1]
            ]
            assert all(
                a == b
                for a, b in zip(before, after)
                if len(a[1]) == 3 and a[1][-1] in fl.DIRECT
            )
            new += 1
    assert new == len(desc["r8"]["extra_song_rolls"])
    print(
        "PASS",
        new,
        "additional call rolls retaining previous actions and direct flint weights",
    )
    draws = tm.parse(rows[4][2])
    groups = {mesh["group"]: mesh for mesh in draws["mesh_list"]}
    uvs = {}
    for i in [1, 2, 6, 7, 8, 9]:
        s = groups[i]
        v = np.frombuffer(
            draws["vb"],
            "u1",
            28 * s["numVertices"],
            s["streamOff"] + 28 * s["vertexStart"],
        ).reshape(-1, 28)
        uv = v[:, 20:24].copy().view("<f2").astype(float)
        assert np.isfinite(uv).all() and uv.min() >= 0 and uv.max() <= 1
        if i <= 2:
            assert np.all(v[:, 16:20] == draws["remap"][3])
        uvs[i] = set(map(tuple, uv))
    for x in (1, 6, 8):
        assert uvs[x + 1] - uvs[x]
    assert np.array_equal(tex.decode(rows[0][2]), tex.decode(gx.gu(pe[0][2])))
    print(
        "PASS intact and damaged bill rig, three texture-region changes, unchanged Wii U color blocks"
    )
    patrols = mapdata(rows[540][2])
    for area, positions, order in habitat.positions():
        for idx in (0, 1):
            path = next(
                o for o in patrols if o["mAreaNo"] == area and o["mIndex"] == idx
            )["mAreaDataArray"]["mpArray"]
            actual = np.array(
                [up("<3f", p["mPointPos"].to_bytes(12, "little")) for p in path]
            )
            assert np.allclose(actual, positions[order])
    print(
        "PASS all seven MH3U patrol loops through 31 ordered steps with terrain-adjusted heights"
    )


def verify(path):
    parts, rows, img = inputs(path)
    ns = parts[runtime.NS]
    check_pack(parts, rows)
    spawn_test(Arena(ns, img), parts)
    journey(Arena(ns, img), rows)
    dispatch_test(Arena(ns, img))
    song_test(Arena(ns, img))
    break_test(Arena(ns, img), rows)
    native_lifts(ns, path)
    tests.simulate(parts, rows[:386] + rows[392:], path, r4=True, r5=r6, scale=1.25)
    tests.routes(ns)
    tests.board_test(ns, parts[DATA])
    for test in (
        gear.verify_map,
        gear.verify_loot,
        gear.verify_history,
        gear.verify_selection,
    ):
        test(ns)


if __name__ == "__main__":
    verify(P(sys.argv[1]))
