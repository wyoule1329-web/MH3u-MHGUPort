"""Append a quest and a Qurupeco hunt through the existing PreWater V3 dispatch.
Everything is relative to V3 Hunts v18. Never load this against stock Definitive.
"""

from base import *
from spec import LAST
from keystone import Ks, KS_ARCH_ARM, KS_MODE_ARM

ks = Ks(KS_ARCH_ARM, KS_MODE_ARM)


def asm(pc, s):
    return bytes(ks.asm(s, pc)[0])


NS = "exefs/subsdk1"
IPS = "exefs/FB08F1D20FD1204FE7070672777F869B.ips"
CACHE = 0x250FE0  # after expanded Notes terminator, before 251000's index list


def module(*, gear_only=False):
    b = bytearray(prior(NS))
    assert sha(b) == "a4e6abef033b34b9db1835f0fd369fbcf67609fc4418acd7a42508c3041b5376"

    def patch(pc, old, new):
        p = pc + 256
        assert len(old) == len(new) and b[p : p + len(old)] == old, hex(pc)
        b[p : p + len(old)] = new

    def op(pc, old, new):
        patch(pc, asm(pc, old), asm(pc, new))

    def code(pc, s, cap):
        d = asm(pc, s)
        assert len(d) <= cap, (hex(pc), len(d), cap)
        patch(pc, bytes(len(d)), d)

    if not gear_only:
        hunt_hooks(b, patch, op, code)
    # Keep the v9 character-select snapshot filter aligned with the new ID ranges.
    op(0x16F3CC, "cmp r0,#133", "cmp r0,#135")
    for idx, hi in LAST.items():
        lo = hi - 1
        patch(0x16F954 + idx, bytes([lo]), bytes([hi]))
    # Extra smithy recipes are discoverable like the last V3 recipes.
    for pc in (0x14448, 0x144DC):
        op(pc, "movw r3,#3314", "movw r3,#3320")
    op(0x14578, "movw r1,#3315", "movw r1,#3321")
    op(0x179880, "ldr r1,[r0,#4]", "b #0x173c00")
    code(0x173C00, forge_check(), 0x280)
    if not gear_only:
        import loot

        loot.hooks(patch, op, code)
    # Preserve read-only data, data, build identifiers, and lengths. Check all NSO segment digests.
    for j in range(3):
        pos, va, n = read("<III", b, 16 + 16 * j)
        h = hashlib.sha256(b[pos : pos + n]).digest()
        if j == 0:
            b[160:192] = h
        else:
            assert bytes(b[160 + j * 32 : 192 + j * 32]) == h
    return bytes(b)


def hunt_hooks(b, patch, op, code):
    # Preserve every old clear bit. Move the displaced Lao comparison past the new board row.
    op(0x17A004, "mov r3,#41", "mov r3,#42")
    patch(0x17A08E, bytes(2), P("<H", Q))
    op(0x1538F4, "mov r1,#220", "mov r1,#221")
    op(0x172948, "b #0x183e58", "b #0x173900")
    code(0x173900, "bne #0xe0d8; b #0x183e5c", 8)
    patch(0x183E50, bytes(8) + asm(0x183E58, "bne #0xe0d8"), P("<3I", Q, 11106, 254))
    # Use the same availability check as the V3 G1 Sandy Plains harvest tour.
    op(0x12CC, "bl #0x177f40", "bl #0x173910")
    code(
        0x173910,
        f"ldr r1,[r0,#8];movw r2,#{Q};cmp r1,r2;bne #0x177f40;movw r1,#11102;b #0x17a130",
        0x20,
    )
    op(0x1878, "bl #0x17ab00", "bl #0x173930")
    code(
        0x173930,
        f"""ldr r1,[r0];cmp r1,#{Q // 100};ldreq r1,[r0,#16];cmpeq r1,#{Q % 100}
    bne #0x17ab00;mov r1,#{Q // 100 - 11};b #0x182a4c""",
        0x20,
    )
    # Route stage, display label, environmental effects, movement and point
    # selection through the existing Sandy Plains path. Keep the live ID.
    for i, (tmp, reg) in enumerate([(2, 0), (3, 7), (1, 0), (2, 1), (2, 5)]):
        pc = 0x182000 + i * 32
        host = 0x176640 + i * 32
        dst = 0x174500 + i * 32
        op(pc, f"b #{host}", f"b #{dst}")
        effect = f"movweq r{reg},#11199" if i < 4 else "beq #0x17c010"
        code(dst, f"movw r{tmp},#{Q};cmp r{reg},r{tmp};{effect};b #{host}", 0x20)
    # Change the archive request, not the engine class or the quest's objective.
    op(0x28C, "bl #0x1732e0", "bl #0x173980")
    code(
        0x173980,
        f"""ldrh r1,[r0,#4];cmp r1,#{HOST};bne #0x1732e0
    push {{r4,lr}};mov r4,r0;bl #0x108c0;movw r1,#{Q};cmp r0,r1
    mov r0,r4;pop {{r4,lr}};bne #0x1732e0;movw r1,#{ID};strh r1,[r0,#4];mov r0,#0;bx lr""",
        0x40,
    )
    # All private records terminate separately, as in the Ashen and Baleful modules.
    end = P("<4I", 0, 0xFFFFFFFF, 0, 0)
    patch(
        0x1801E0,
        end + bytes(16),
        P("<IHBBHHBBBB", NAME, ID, 11, 3, NOTE, 65535, 3, 1, 1, 0) + end,
    )
    op(0x17FA24, "mov r3,#60", "mov r3,#64")
    op(0x17FA44, "cmp r3,#170", "cmp r3,#171")
    op(0x17FBBC, "cmp r1,#170", "cmp r1,#171")
    patch(0x176CAE, bytes(12), P("<3H", Q, HOST, ID) + bytes(6))
    patch(0x177760, bytes(16), P("<H3B3x", Q, 8, 8, ICON) + bytes(8))
    op(0x17FE80, "b #0x176780", "b #0x1739c0")
    code(
        0x1739C0,
        f"""ldrh r1,[r0,#4];movw r3,#{ID};cmp r1,r3
    moveq r1,#{HOST};strheq r1,[r0,#4];b #0x176780""",
        0x20,
    )
    op(0x1D78, "bl #0x176b40", "bl #0x1739e0")
    code(
        0x1739E0,
        f"""ldrh r1,[r0,#4];movw r2,#{ID};cmp r1,r2;beq yes
    cmp r1,#{HOST};bne #0x176b40;push {{r4,lr}};mov r4,r0;bl #0x108c0
    movw r2,#{Q};cmp r0,r2;mov r0,r4;pop {{r4,lr}};bne #0x176b40
 yes: movw r2,#{NAME};b #0x17fc48""",
        0x40,
    )
    op(0x17FC00, "b #0x1767c0", "b #0x173a20")
    code(
        0x173A20,
        f"ldrh r1,[r0,#4];movw r3,#{ID};cmp r1,r3;movweq r2,#{NAME};beq #0x17fc48;b #0x1767c0",
        0x20,
    )
    op(0x17FCAC, "b #0x177540", "b #0x173a40")
    code(
        0x173A40,
        f"""uxth r2,r1;movw r3,#{ID};cmp r2,r3;beq yes;cmp r2,#{HOST}
    bne #0x177540;push {{r0-r2,lr}};bl #0x108c0;movw r1,#{Q};cmp r0,r1
    pop {{r0-r2,lr}};bne #0x177540
 yes: mov r0,#{ICON};bx lr""",
        0x40,
    )
    # A second sheet, same UV footprint as cell zero. No V3 portrait is repurposed.
    op(0x7BA4, "bl #0x178100", "bl #0x173a80")
    code(0x173A80, f"ldr r1,[r0,#12];cmp r1,#{ICON};beq #0x1c0ec;b #0x178100", 0x20)
    op(0x1C260, "bl #0x1c33c", "bl #0x173aa0")
    code(
        0x173AA0,
        f"""
    cmp r9,#{ICON}
    bne #0x1c33c
    mov r9,#196
    str r9,[r7,#12]
    push {{r4-r6,lr}}
    ldr r4,[r1,#0xdc]
    ldr r2,[r1,#0xe0]
    cmp r4,r2
    bne miss
    adr r5,ptrs
    ldr r3,[r5]
    add r6,r5,r3
    cmp r4,#512
    adreq r2,sd
    beq hit
    cmp r4,#1024
    bne miss
    adr r2,hd
    add r6,r6,#4
 hit:
    ldr r0,[r6]
    cmp r0,#0
    bne valid
    ldr r3,[r5,#4]
    ldr r3,[r5,r3]
    movw r0,#0x6a64
    movt r0,#0x212
    ldr r0,[r3,r0]
    cmp r0,#0
    beq miss
    movw r1,#0x55d0
    movt r1,#0x212
    add r1,r3,r1
    ldr ip,[r0]
    ldr ip,[ip,#0x30]
    mov r3,#1
    blx ip
    cmp r0,#0
    beq miss
    str r0,[r6]
 valid:
    ldr r2,[r0,#0xdc]
    cmp r2,r4
    ldreq r2,[r0,#0xe0]
    cmpeq r2,r4
    bne miss
    ldr r2,[r0,#0xd0]
    cmp r2,#0
    popne {{r4-r6,pc}}
 miss:
    mov r0,#0
    pop {{r4-r6,pc}}
 ptrs:
    .word 0x11223344
    .word 0x55667788
 sd:
    .word 0xaaaaaaaa
    .space 16
 hd:
    .word 0xbbbbbbbb
    .space 16
 """,
        0x140,
    )

    def literal(v):
        return b.index(P("<I", v), 256 + 0x173AA0, 256 + 0x173BE0) - 256

    p = literal(0x11223344)
    patch(p, P("<II", 0x11223344, 0x55667788), P("<II", CACHE - p, 0x1B1000 - p))
    for word, s in ((0xAAAAAAAA, "sd"), (0xBBBBBBBB, "hd")):
        patch(
            literal(word),
            P("<I", word) + bytes(16),
            ("mhgu_de\\peco_" + s).encode().ljust(20, b"\0"),
        )


def forge_check(extra=0):
    last = {}
    for k, i, n, h, d in old_tables():
        last[k] = max(last.get(k, 0), i + n)
    tests = []
    for kind, k, num in [(a + 1, f"armorCreateA{a:02}", 2) for a in range(5)] + [
        (7 + n, f"weaponCreateW{n:02}", 1) for n in LAST
    ]:
        # The original R10 armor check included a spare pair. R11 fills
        # that pair, so only weapon categories need a wider range.
        if kind > 5:
            num += extra
        start = 4 * last["table\\" + k]
        tests.append(f"""cmp r1,#{kind};bne next{kind};movw r2,#{start};sub ip,r3,r2
    cmp ip,#{4 * (num - 1) + (kind <= 5)};bhi orig;tst ip,#{2 if kind <= 5 else 3};beq #0x1798b8;b orig
 next{kind}: """)
    return "ldr r1,[r0,#4];ldr r3,[r0,#8];" + "\n".join(tests) + "\n orig: b #0x179884"


def ips(*, gear_only=False, crimson=False):
    # Follow PreWater's limit-site list, including the separate two-at-a-time Notes bound.
    s = (STAGE / "baleful/v01/expansion.py").read_text(encoding="utf8")
    import ast

    sites = ast.literal_eval(s.split("limit_sites=")[1].split("limit={")[0].strip())
    bounds = {a: 3314 for a in sites}
    bounds.update({a: 3315 for a in (0x6FD0E0, 0x383F14, 0x383F78)})
    bounds.update({a: 3316 for a in (0x744394, 0x383F38, 0x383F88, 0x383F9C, 0x383FD8)})
    notes = {0x55FF3C, 0x5246BC, 0x524750, 0x55FF84, 0x5B0CB8}
    d = bytearray(prior(IPS))
    assert d[:5] == b"IPS32" and d[-4:] == b"EEOF"
    p = 5
    while p < len(d) - 4:
        addr, n = read(">IH", d, p)
        p += 6
        a = addr - 256
        if a in bounds:
            v = read("<I", d, p)[0]
            assert n == 4 and v & 4095 == bounds.pop(a)
            put("<I", d, p, v + (10 if crimson else 6))
        if a in notes:
            notes.remove(a)
            assert n == 4 and d[p] == 170
            if crimson:
                d[p] = 172
            elif not gear_only and a != 0x55FF3C:
                d[p] = 171
        p += n or 3
    assert not bounds and not notes and p + 4 == len(d)
    return bytes(d)


if __name__ == "__main__":
    print(len(module()), len(ips()))
