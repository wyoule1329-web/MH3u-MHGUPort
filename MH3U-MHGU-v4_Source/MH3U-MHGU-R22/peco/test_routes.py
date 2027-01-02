"""Exercise V3's ARM code on synthetic UI objects, GU callback stubs and the complete supplied quest lists."""

from base import *
import importlib.util
import hunt
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import *
import runtime as rt


def board_test(ns, header, second=None):
    folder = STAGE / "hunts/v18"
    sys.path.insert(0, str(folder))
    import board_check as bc

    group = table("loc/arc/village/common.arc")["quest_group"]
    assert (
        sha(group) == "d7145de5cd1e20ab6f7021cf70bcb77c2f8f193ba321040fb4c72396709b7fbd"
    )

    def extract(paths, reader):
        return {
            int(Path(p).stem.split("_")[-1]): reader(p[len(NX) :])
            for p in paths
            if p.startswith(NX + "loc/quest/questData/") and p.endswith(".ext")
        }

    old = {**extract(stock, gu), **extract(files, mod)}
    assert Q not in old
    before = bc.simulate(prior(rt.NS), old, group)
    if second:
        old[Q] = header
        before = bc.simulate(second[0], old, group)
        after = bc.simulate(ns, {**old, 11166: second[1]}, group)
        assert after[0][:-1] == before[0] and after[0][-1][0] == 11166
        assert sum(lst.count(11166) for lst in after[1].values()) == 1
        for star, lst in before[1].items():
            assert [i for i in after[1][star] if i != 11166] == lst
        seq = after[1][11]
        pos = seq.index(Q)
        assert seq[pos - 1 : pos + 2] == [11106, Q, 11166], seq
        print(
            "PASS G1 quest board order",
            seq[pos - 1 : pos + 2],
            "with all R10 quest positions retained",
        )
        return
    after = bc.simulate(ns, {**old, Q: header}, group)
    assert after[0][:-1] == before[0] and after[0][-1][0] == Q
    assert sum(lst.count(Q) for lst in after[1].values()) == 1
    pos = after[1][11].index(Q)
    print("G1", pos + 1, after[1][11][pos - 1 : pos + 2])
    assert after[1][11][pos - 1] == 11106
    for star, lst in before[1].items():
        assert [i for i in after[1][star] if i != Q] == lst
    print("PASS two G1 board rebuilds and", len(before[0]), "existing group positions")


B = 0x100000
M = 0x600000
RAM = 0x400000
F = RAM + 0x2000
SP = RAM + 0x8000
RET = RAM + 0x4700


def machine(ns):
    c = Uc(UC_ARCH_ARM, UC_MODE_ARM)
    c.ctl_set_cpu_model(UC_CPU_ARM_CORTEX_A15)
    c.mem_map(B, 0x300000)
    c.mem_map(RAM, 0x100000)
    c.mem_map(M, 0x2200000)
    c.reg_write(UC_ARM_REG_C1_C0_2, 0xF00000)
    c.reg_write(UC_ARM_REG_FPEXC, 0x40000000)
    c.reg_write(UC_ARM_REG_SP, SP)
    for j in range(3):
        o, v, n = read("<III", ns, 16 + 16 * j)
        assert hashlib.sha256(ns[o : o + n]).digest() == ns[160 + j * 32 : 192 + j * 32]
        c.mem_write(B + v, ns[o : o + n])

    def u(a):
        return int.from_bytes(c.mem_read(a, 4), "little")

    def w(a, v):
        c.mem_write(a, P("<I", v))

    dyn = B + 12 + u(B + 16)
    tags = dict(struct.iter_unpack("<II", c.mem_read(dyn, 88)))
    for a, k in struct.iter_unpack("<II", c.mem_read(B + tags[17], tags[18])):
        assert k == 23
        w(B + a, B + u(B + a))
    w(B + 0x1B1000, M)
    w(M + 0x188AD90, RAM + 0xA000)
    w(M + 0x188AE38, RAM + 0xB000)
    c.mem_write(B + 0xEC2C, rt.asm(0, "bx lr"))

    def call(pc, until=None, r0=F, r1=0, ret=RET):
        for reg, val in (
            (UC_ARM_REG_R0, r0),
            (UC_ARM_REG_R1, r1),
            (UC_ARM_REG_LR, ret),
            (UC_ARM_REG_SP, SP),
        ):
            c.reg_write(reg, val)
        end = B + until if until else ret
        c.emu_start(B + pc, end, count=80000)
        assert c.reg_read(UC_ARM_REG_PC) == end, hex(c.reg_read(UC_ARM_REG_PC) - B)
        if until != 0x17FA4C:
            assert c.reg_read(UC_ARM_REG_SP) == SP
        return c.reg_read(UC_ARM_REG_R0)

    return c, u, w, call


def routes(ns, *, Q=Q, ID=ID, NAME=NAME, ICON=ICON, roster=170, sheet=b"peco"):
    c, u, w, call = machine(ns)
    for q, em, expect in [
        (Q, HOST, ID),
        (11106, HOST, HOST),
        (11416, 27, 27),
        (11417, 27, 27),
        (11162, 3, 0xC03),
        (11163, 3, 0xD03),
        (11253, 12, 0x10C),
    ]:
        w(RAM + 0xA0E0, q)
        w(F + 4, 0x56780000 | em)
        call(0x28C, 0xE0D8 if em == HOST and q != Q else 0x290)
        assert u(F + 4) == 0x56780000 | expect, (q, u(F + 4))
    for q, star in [(Q, 11), (11162, 12), (11163, 12), (11160, 14), (11253, 13)]:
        w(F, q // 100)
        w(F + 16, q % 100)
        call(0x1878, 0x187C)
        assert q // 100 - u(F + 8) == star
    w(RAM + 0xA0E0, Q)
    w(F + 4, HOST)
    assert call(0x1D78, 0x1D7C) == 1 and u(F) == NAME
    w(F + 4, ID)
    assert call(0x17FC00) == 1 and u(F) == NAME
    assert call(0x17FCAC, r1=ID) == ICON
    call(0x17FE80, 0x176780)
    assert u(F + 4) == HOST
    call(0x17FA00, 0x17FA4C)
    assert (
        u(B + 0x251000 + roster * 4) == roster and u(B + 0x250500 + roster * 16) == NAME
    )
    for val in (0, 1):
        w(F + 8, Q)
        w(F + 4, RAM)
        w(RAM, 23)
        c.mem_write(M + 0x3B2174, rt.asm(0, f"mov r0,#{val};bx lr"))
        c.ctl_remove_cache(M + 0x3B2174, M + 0x3B2180)
        assert call(0x12CC, 0x12D0) == 1 and u(RAM) == val
    call(0x10B18, 0x17A214, r0=Q)
    assert c.reg_read(UC_ARM_REG_R0) == (Q if Q == 11166 else 11199)
    print("PASS unlock, rank, actor routing, old hosts, name, icon, Notes, map alias")
    for n in (512, 1024):
        c, u, w, call = machine(ns)
        w(F + 4, ICON + 4)
        call(0x7C34, 0x7C38)
        assert u(F + 4) == 0 and call(0x7BEC, 0x7BF0) == 1 and u(F) == ICON + 1
        ui, objs, array, obj, sprites, spr, ids, gui, entry, ref, atlas, mgr, vt = [
            RAM + 0x10000 + 0x1000 * j for j in range(13)
        ]
        for a, v in [
            (ui + 0x24, objs),
            (objs + 0x298, 1),
            (objs + 0xF8, array),
            (array, obj),
            (obj + 0xD8, sprites),
            (sprites, spr),
            (spr + 0x78, gui),
            (entry + 0x28, ref),
            (ref + 0xDC, n),
            (ref + 0xE0, n),
            (atlas + 0xDC, n),
            (atlas + 0xE0, n),
            (atlas + 0xD0, 1),
            (M + 0x2126A64, mgr),
            (mgr, vt),
            (vt + 0x30, M + 0x10000),
        ]:
            w(a, v)
        for site, val in [(M + 0xB80FD0, entry), (M + 0x10000, atlas)]:
            c.mem_write(
                site, rt.asm(0, f"movw r0,#{val & 65535};movt r0,#{val >> 16};bx lr")
            )
        gotten = []

        def getter(cpu, pc, size, data):
            val = cpu.reg_read(UC_ARM_REG_R2)
            gotten.append(bytes(cpu.mem_read(val, 20)).split(b"\0")[0])

        c.hook_add(UC_HOOK_CODE, getter, begin=M + 0x10000, end=M + 0x10000)
        for pair in [(24, 25), (2, 7)]:
            c.mem_write(F, P("<4I", ui, 0, 0, ICON))
            w(F + 0x48, ids)
            c.mem_write(ids, P("<2I", *pair))
            call(0x7BA4, 0x7BA8)
            assert u(F + 12) == 196 and u(u(spr + 0x104) + 0x28) == atlas
        assert gotten == [
            b"mhgu_de\\" + sheet + b"_" + (b"sd" if n == 512 else b"hd")
        ], gotten
        if sheet == b"cpeco":
            # Simulate the preceding board row loading in the same UI.
            # Then switch back. A cache collision would leave the wrong bird.
            other = atlas + 0x4000
            w(other + 0xDC, n)
            w(other + 0xE0, n)
            w(other + 0xD0, 1)
            site = M + 0x10000
            c.mem_write(
                site,
                rt.asm(0, f"movw r0,#{other & 65535};movt r0,#{other >> 16};bx lr"),
            )
            c.ctl_remove_cache(site, site + 12)
            for icon, expected in ((248, other), (249, atlas), (248, other)):
                c.mem_write(F, P("<4I", ui, 0, 0, icon))
                call(0x7BA4, 0x7BA8)
                assert u(u(spr + 0x104) + 0x28) == expected
            assert len(gotten) == 2 and gotten[1] == gotten[0].replace(
                b"cpeco", b"peco"
            )
            print(
                "PASS",
                n,
                "px alternating regular and Crimson portraits with separate caches",
            )
        print("PASS", n, "px sheet, board and list, one cache load")


if __name__ == "__main__":
    ns = rt.module()
    board_test(ns, hunt.questfiles()[NX + ext(Q)])
    routes(ns)
