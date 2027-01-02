"""Extend the two Peco quests in the supplied V3 ARM module. Offsets are R10-specific."""

from crimson_gear import *
import runtime as rt
import loot, island

asm = rt.asm
NEW = r"enemy\hagi\p11_11166"
BREAK = 0x170D20
NOTES = 0x170B00
CARVES = 0x170C20
CACHED = rt.CACHE + 8


def materials(data):
    # The G-rank direct drops and the generated break records each store
    # item IDs as adjacent low/high bytes. Edit only the known slots.
    b = bytearray(data)
    for slot in (SCALE, SAC, FLINT):
        old = pk("<H", slot)
        assert data.count(old) in (1, 2, 3)
        b = b.replace(old, pk("<H", MATS[slot]))
    return bytes(b)


def module(raw):
    ns = bytearray(raw)

    def patch(pc, before, after):
        assert (
            len(before) == len(after)
            and ns[256 + pc : 256 + pc + len(before)] == before
        ), hex(pc)
        ns[256 + pc : 256 + pc + len(before)] = after

    def op(pc, old, new):
        patch(pc, asm(pc, old), asm(pc, new))

    def place(pc, data, size):
        if isinstance(data, str):
            data = asm(pc, data)
        assert len(data) <= size, (hex(pc), len(data))
        patch(pc, bytes(len(data)), data)

    def was(pc, n):
        return raw[pc + 256 : pc + 256 + n]

    # Extend G1 registration and clear records. Move the adjacent Lao
    # check into a free text block and preserve both branch outcomes.
    op(0x17A004, "mov r3,#42", "mov r3,#43")
    patch(0x17A090, bytes(2), pk("<H", CQ))
    op(0x1538F4, "mov r1,#221", "mov r1,#222")
    op(0x173904, "b #0x183e5c", "b #0x175680")
    data = was(0x183E5C, 48)
    assert data[8:12] == asm(0x183E64, "bl #0x108c0") and data[28:32] == asm(
        0x183E78, "bne #0xe0d8"
    )
    place(
        0x175680,
        data[:8]
        + asm(0x175688, "bl #0x108c0")
        + data[12:28]
        + asm(0x17569C, "bne #0xe0d8")
        + data[32:],
        48,
    )
    patch(0x183E5C, data, pk("<3I", CQ, 11106, 254) + bytes(36))
    # Preserve the original unlock condition and include this hunt in G1.
    op(0x17391C, "bne #0x177f40", "bne #0x1756c0")
    place(0x1756C0, f"movw r2,#{CQ};cmp r1,r2;beq #0x173920;b #0x177f40", 16)
    op(0x173930, "ldr r1,[r0]", "b #0x1756e0")
    place(
        0x1756E0,
        "ldr r1,[r0];cmp r1,#111;ldreq r1,[r0,#16];cmpeq r1,#66;beq #0x173944;ldr r1,[r0];b #0x173934",
        32,
    )
    # Keep R10's five Sandy Plains aliases limited to regular Qurupeco.
    # Select the map-specific accessible area set on release and on delivery.
    for pc, where, reg, save, orig in [
        (0x14414C, 0x174760, 0, "r1-r3,lr", 0x5DE),
        (0x144C68, 0x1747A0, 1, "r0,r2,r3,lr", 0x3DC),
    ]:
        op(pc, f"movw r{reg},#{orig}", f"b #{where}")
        place(
            where,
            f"""push {{{save}}}
         bl #0x108c0
         movw r2,#{CQ}
         cmp r0,r2
         movweq r{reg},#{island.MASK}
         movwne r{reg},#{orig}
         pop {{{save}}}
         b #{pc + 4}""",
            0x40,
        )
    # Leave the host objective alone. Resolve just the requested archive.
    op(0x173998, f"movw r1,#{Q}", "b #0x171600")
    place(
        0x171600,
        f"""movw r1,#{CQ};cmp r0,r1;movwne r1,#{Q};bne #0x17399c
    mov r0,r4;pop {{r4,lr}};movw r1,#{CID};b #0x1739b0""",
        0x30,
    )
    # Name through the extended Notes ID or live actor.
    for pc, where, reg in [(0x1739E4, 0x171630, 2), (0x173A24, 0x171650, 3)]:
        op(pc, f"movw r{reg},#{ID}", f"b #{where}")
        place(
            where,
            f"movw r{reg},#{CID};cmp r1,r{reg};movweq r2,#{CNAME};beq #0x17fc48;movw r{reg},#{ID};b #{pc + 4}",
            32,
        )
    op(0x173A04, f"movw r2,#{Q}", "b #0x171670")
    place(
        0x171670,
        f"""movw r2,#{CQ};cmp r0,r2;movwne r2,#{Q};bne #0x173a08
        mov r0,r4;pop {{r4,lr}};movw r2,#{CNAME};b #0x17fc48""",
        32,
    )
    op(0x1739C4, f"movw r3,#{ID}", "b #0x171690")
    place(0x171690, f"movw r3,#{CID};cmp r1,r3;movwne r3,#{ID};b #0x1739c8", 32)
    # New Notes row, including the terminator, no writes beyond 250fcf.
    end = pk("<4I", 0, 0xFFFFFFFF, 0, 0)
    assert was(0x1801F0, 16) == end
    place(
        NOTES,
        was(0x180100, 240)
        + pk("<IHBBHHBBBB", CNAME, CID, 11, 3, CNOTE, 65535, 3, 1, 1, 0)
        + end,
        272,
    )
    diff = (NOTES - 0x17FA1C) & 0xFFFFFFFF
    op(
        0x17FA0C,
        "movw r1,#0x6e4;movt r1,#0",
        f"movw r1,#{diff & 65535};movt r1,#{diff >> 16}",
    )
    op(0x17FA24, "mov r3,#64", "mov r3,#68")
    op(0x17FA44, "cmp r3,#171", "cmp r3,#172")
    op(0x17FBBC, "cmp r1,#171", "cmp r1,#172")
    patch(0x176CB4, bytes(12), pk("<3H", CQ, HOST, CID) + bytes(6))
    patch(0x177768, bytes(16), pk("<H3B3x", CQ, 8, 8, CICON) + bytes(8))
    # The SD/HD lookup has its own handle pair. Clone the local labels,
    # rebase both relative references and keep the same cell-zero UVs.
    op(0x173A44, f"movw r3,#{ID}", "b #0x1716b0")
    place(
        0x1716B0,
        f"movw r3,#{CID};cmp r2,r3;moveq r0,#{CICON};bxeq lr;movw r3,#{ID};b #0x173a48",
        32,
    )
    op(0x173A60, f"movw r1,#{Q}", "b #0x1716d0")
    place(
        0x1716D0,
        f"""movw r1,#{CQ};cmp r0,r1;movwne r1,#{Q};bne #0x173a64
       pop {{r0-r2,lr}};mov r0,#{CICON};bx lr""",
        32,
    )
    op(0x173A8C, "b #0x178100", "b #0x1716f0")
    place(0x1716F0, f"cmp r1,#{CICON};beq #0x1c0ec;b #0x178100", 16)
    op(0x173AA4, "bne #0x1c33c", "bne #0x171700")
    p = 0x171700 + (0x173B64 - 0x173AA0)
    clone = asm(0x171700, f"cmp r9,#{CICON};bne #0x1c33c") + was(
        0x173AA8, 0x173B64 - 0x173AA8
    )
    clone += pk(
        "<II20s20s",
        CACHED - p,
        0x1B1000 - p,
        b"mhgu_de\\cpeco_sd",
        b"mhgu_de\\cpeco_hd",
    )
    place(0x171700, clone, 0x100)
    # These comparisons gate R10 attacks, guest/call state and part
    # visibility. Preserve the existing primary host and Rathian tests.
    for i, (pc, reg, tmp) in enumerate(
        [(0x144024, 7, 1), (0x144420, 1, 2), (0x16F9A0, 1, 2), (0x174488, 1, 2)]
    ):
        addr = 0x174600 + 32 * i
        op(pc, f"movwne r{tmp},#{ID}", f"b #{addr}")
        place(
            addr,
            f"movwne r{tmp},#{ID};cmpne r{reg},r{tmp};movwne r{tmp},#{CID};cmpne r{reg},r{tmp};b #{pc + 8}",
            32,
        )
    for i, pc in enumerate((0x144034, 0x144430, 0x16F9E0)):
        addr = 0x174680 + 32 * i
        op(pc, f"movw r1,#{Q}", f"b #{addr}")
        place(addr, f"movw r1,#{Q};cmp r0,r1;movwne r1,#{CQ};b #{pc + 4}", 32)
    # Relocate the carve index rather than overwrite V3 Palico rules.
    place(
        CARVES,
        was(0x174D80, 18 * 12)
        + pk("<III", CQ, loot.resid(loot.NATIVE), loot.resid(NEW)),
        0x100,
    )
    patch(0x174D48, pk("<i", 56), pk("<i", CARVES - 0x174D48))
    op(0x174CD8, "mov r8,#18", "mov r8,#19")
    breaks = materials(was(0x173E00, 468))
    place(BREAK, breaks, 468)
    op(0x1744C4, f"movw r1,#{Q}", "b #0x1746e0")
    place(
        0x1746E0,
        f"""movw r1,#{CQ};cmp r0,r1;movwne r1,#{Q};bne #0x1744c8
        mov r0,r4;pop {{r4,lr}};movw r2,#{0x174704 - BREAK};sub r2,pc,r2;b #0x1744e0""",
        0x40,
    )
    # Extend the existing equipment snapshot and item history ranges.
    op(0x16F3CC, "cmp r0,#135", "cmp r0,#137")
    for n, hi in spec.LAST.items():
        patch(0x16F954 + n, bytes([hi]), bytes([hi + 1]))
    for pc in (0x14448, 0x144DC):
        op(pc, "movw r3,#3320", "movw r3,#3324")
    op(0x14578, "movw r1,#3321", "movw r1,#3325")
    op(0x173C00, rt.forge_check(), rt.forge_check(extra=1))
    pos, _, size = up("<III", ns, 16)
    assert pos == 256 and len(raw) == len(ns)
    ns[160:192] = hashlib.sha256(ns[pos : pos + size]).digest()
    return bytes(ns)
