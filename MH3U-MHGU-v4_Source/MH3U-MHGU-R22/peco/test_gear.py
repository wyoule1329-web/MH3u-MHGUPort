from test_routes import *

CH = RAM + 0x20000


def verify_history(ns, *, gear_only=False, Q=Q, ID=ID, extra=0):
    c, u, w, call = machine(ns)
    w(M + 0x1897F78, CH)
    w(RAM + 0xA0E0, Q)

    def obtained(mode, item):
        return call(0xACA8 + 32 * mode, r0=RAM + 0x50000, r1=item)

    for idx in range(3304, 3322 + extra * 4):
        assert obtained(2, idx) == 0
        obtained(0, idx)
        assert obtained(2, idx) == 1
    for idx in range(3304, 3322 + extra * 4):
        assert obtained(2, idx) == 1
    last = {}
    for k, i, n, h, d in old_tables():
        last[k] = max(last.get(k, 0), i + n)
    seen = 0
    for cat, t, num in [(i + 1, f"armorCreateA{i:02}", 1) for i in range(5)] + [
        (7 + n, f"weaponCreateW{n:02}", 1) for n in rt.LAST
    ]:
        for idx in range(num + extra):
            for off in range(2 if cat <= 5 else 1):
                bit = 4 * (last["table\\" + t] + idx) + off
                c.reg_write(UC_ARM_REG_R2, bit)
                assert call(0x7880, r0=CH, r1=cat) == 1, (cat, bit)
                seen += 1
    assert seen == 17 * (1 + extra)
    print("PASS", seen, "smithy entries and", 18 + 4 * extra, "item history flags")
    if gear_only:
        return
    c, u, w, call = machine(ns)
    w(M + 0x1897F78, CH)
    w(RAM + 0xA0E0, Q)
    c.mem_write(CH, b"A" * 0x3900 + bytes(0xAF8) + b"B" * 0x300)

    def tally(fn, who, n=0):
        c.reg_write(UC_ARM_REG_R2, n)
        pc = B + fn

        def native(cpu, addr, size, extra):
            cpu.emu_stop()

        hook = c.hook_add(UC_HOOK_CODE, native, begin=pc + 32, end=pc + 32)
        c.reg_write(UC_ARM_REG_R0, CH)
        c.reg_write(UC_ARM_REG_R1, who)
        c.reg_write(UC_ARM_REG_LR, RET)
        c.emu_start(pc, RET, count=250000)
        c.hook_del(hook)
        pos = c.reg_read(UC_ARM_REG_PC)
        assert pos in (pc + 32, RET)
        return None if pos != RET else c.reg_read(UC_ARM_REG_R0)

    assert tally(0xAB8, HOST, 1) != None
    assert tally(0x998, ID) == 1 and tally(0x998, HOST) is None
    if extra:
        # Distinct hunt counters must persist across quest changes.
        w(RAM + 0xA0E0, 11165)
        assert tally(0x998, 0xC08) == 0
        for i in range(2):
            assert tally(0xAB8, HOST, 1) is not None
        assert tally(0x998, 0xC08) == 2 and tally(0x998, ID) == 1
        print(
            "PASS distinct hunt counts for Crimson and regular Qurupeco on the same simulated character"
        )
    w(RAM + 0xA0E0, 11106)
    assert tally(0xAB8, HOST, 1) == None and tally(0x998, ID) == 1
    assert (
        bytes(c.mem_read(CH, 0x3900)) == b"A" * 0x3900
        and bytes(c.mem_read(CH + 0x43F8, 0x300)) == b"B" * 0x300
    )
    print("PASS separate Qurupeco hunt counter and simulated save boundary checks")


def verify_map(ns):
    c, u, w, call = machine(ns)
    for pc in (0xFA9C, 0xFED0, 0x101C0):
        c.mem_write(B + pc, rt.asm(0, "mov r0,#1; bx lr"))
    assert call(0x10B18, r0=Q) == call(0x10B18, r0=11288) != 0
    w(RAM + 8, Q)
    call(0x17A300, 0x158980, r1=RAM)
    assert u(F) == 131
    print("PASS Sandy Plains descriptor and location label")
    w(F + 24, 170)
    assert call(0x17FBB0) == 1 and u(F) == 1


def verify_loot(ns, *, Q=Q, ID=ID, breaks=0x173E00, carves=None):
    import loot

    c, u, w, call = machine(ns)
    for q, em, expected in [
        (Q, HOST, breaks),
        (Q, ID, breaks),
        (11162, 3, 0x17BDE0),
        (11163, 3, 0x173000),
    ]:
        w(RAM + 0xA0E0, q)
        w(F + 4, em)
        w(F, RAM + 0x32000)
        w(RAM + 0x320A4, RAM + 0x34000)
        w(RAM + 0x3402C, 4)
        assert call(0x180820) == 1 and u(F) == B + expected, (
            hex(u(F) - B),
            hex(B + expected),
        )
    w(RAM + 0xA0E0, Q)
    idx = 321
    w(M + 0x15A0CE0 + 8 * idx, loot.resid(loot.NATIVE))
    w(M + 0x15A0CE4 + 8 * idx, loot.HAGI)
    w(M + 0x2126A64, RAM + 0x50000)
    w(RAM + 0x50000, RAM + 0x51000)
    w(RAM + 0x51038, M + 0x10000)
    c.mem_write(M + 0x10000, rt.asm(0, "mov r0,r2;bx lr"))
    w(F + 4, idx)
    assert call(0x174C40) == 1 and u(F) == loot.resid(carves or loot.NEW)
    w(RAM + 0xA0E0, 11106)
    call(0x174C40, 0x173360)
    print("PASS results lookup, broken part dispatch, original Kut-Ku and V3 routes")


def verify_selection(ns, extra=0, invalid_extra=0):
    sys.path.insert(0, str(STAGE / "gear/v09"))
    import verify9 as v

    for k, last in rt.LAST.items():
        cases = [
            v.fixture(k, last + extra, 1420 + 2 * extra, key=24),
            v.fixture(k, last + extra, 1421 + 2 * extra, True, key=25),
            v.fixture(k, last + 1 + extra + invalid_extra, 1424, key=26),
        ]
        im, disk = v.files(cases)
        g = v.Game(ns, im, disk).boot()
        for j in (0, 1):
            assert g.slot(j)[0x110:0x241] == cases[j][3][0x110:0x241], (k, j)
        assert g.slot(2) == cases[2][0]
        g.hook("write", R4=v.MGR)
        assert g.image() == im and g.disk == disk
    fixtures = [
        v.fixture(4, 160, 1421, key=24),
        v.fixture(9, 175, 1420, True, key=25),
        v.fixture(2, 187, 1421, key=26),
    ]
    im, disk = v.files(fixtures)
    g = v.Game(ns, im, disk).boot()
    assert g.image() == v.expected(fixtures)
    for j in range(3):
        g.stream("parse", j)
        assert g.slot(j) == fixtures[j][3]
        g.hook("parsed")
        assert g.slot(j) == fixtures[j][0]
    assert g.image() == im and g.disk == disk
    print(
        "PASS synthetic character previews and load/restore, expanded box, invalid ID controls and untouched prior save image"
    )


if __name__ == "__main__":
    ns = rt.module()
    verify_map(ns)
    verify_loot(ns)
    verify_history(ns)
    verify_selection(ns)
