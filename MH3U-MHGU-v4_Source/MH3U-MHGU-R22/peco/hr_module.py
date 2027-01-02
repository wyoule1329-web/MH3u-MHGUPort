"""R19-specific ARM extension. Keep save IDs distinct and reuse the tested monster handlers."""

import ast

from base import STAGE, P, put, read, sha
from hr_data import HUNTS, QUESTS
from hr_gear import items
from hr_quests import ACTORS, CMD, GATES, HOSTS, TARGETS, broken
from loot import HAGI, resid
from runtime import asm

TABLE = 0x145B40
STRIDE = 56
BREAKS = (
    0x144620,
    0x144900,
    0x144D40,
    0x145100,
    0x145480,
    0x171A00,
    0x172DC0,
    0x175700,
    0x175900,
    0x17DA60,
    0x146A00,
    0x146C00,
)
LOOKUP = 0x145E00
ACTIVE = 0x145E80
GET = 0x145F00
GATE = 0x145F80
COLOR = 0x146000
BUI = 0x146080
FIND = 0x146180
STUB = 0x146300


def ips(raw):
    code = (STAGE / "baleful/v01/expansion.py").read_text()
    sites = set(
        ast.literal_eval(code.split("limit_sites=")[1].split("limit={")[0].strip())
    )
    b = bytearray(raw)
    assert b[:5] == b"IPS32" and b[-4:] == b"EEOF"
    p = 5
    while p < len(raw) - 4:
        site, n = read(">IH", raw, p)
        site -= 256
        p += 6
        if site in sites:
            v = read("<I", raw, p)[0]
            assert n == 4 and (v & 4095) in (3324, 3325, 3326)
            put("<I", b, p, v + 28)
            sites.remove(site)
        p += n or 3
    assert p == len(raw) - 4 and not sites
    return bytes(b)


def module(raw):
    off, va, size = read("<III", raw, 16)
    assert (off, va, size) == (256, 0, 0x184000)
    assert sha(raw[off : off + size]) == raw[160:192].hex()
    out = bytearray(raw)

    def patch(pc, old, new):
        start = off + pc
        assert len(old) == len(new) and out[start : start + len(old)] == old, (
            hex(pc),
            out[start : start + len(old)].hex(),
            old.hex(),
        )
        out[start : start + len(new)] = new

    def op(pc, was, now):
        patch(pc, asm(pc, was), asm(pc, now))

    def add(pc, code, end):
        d = asm(pc, code) if isinstance(code, str) else code
        assert pc + len(d) <= end, (hex(pc), len(d))
        patch(pc, bytes(len(d)), d)
        return pc + len(d)

    def literal(pc, target):
        site = out.index(P("<I", 0x1234ABCD), off + pc) - off
        put("<I", out, off + site, (target - site) & 0xFFFFFFFF)

    refs, _ = items()
    for i, h in enumerate(HUNTS):
        addr = TABLE + STRIDE * i

        def cmd(tag):
            return resid(f"enemy\\cmd_tbl\\em{tag}_cmdtbl")

        def hag(tag):
            return resid("enemy\\hagi\\hagi_s2_em" + tag)

        native = f"{HOSTS[i]:03}_00"
        row = P(
            "<14I",
            *h.ids,
            h.base,
            *(GATES[q // 100] for q in h.ids),
            HOSTS[i],
            TARGETS[i],
            (BREAKS[i] - addr) & 0xFFFFFFFF,
            hag(native),
            resid("enemy\\hagi\\hr20_" + str(h.base)),
            cmd(native),
            resid("enemy\\cmd_tbl\\hr20_" + str(h.base)),
            int(ACTORS[i][4:]) * 256 + int(ACTORS[i][:3]),
            cmd(ACTORS[i]),
        )
        add(addr, row, LOOKUP)
        add(BREAKS[i], broken(h, [refs[x] for x in h.parts]), BREAKS[i] + 468)
    # Atomically extend the existing group append, after all previous clear bits.
    op(0x17A004, "mov r3,#43", "mov r3,#67")
    add(0x17A092, P("<24H", *QUESTS), 0x17A100)
    op(0x17A00C, "str r0,[r8,r5,lsl #2]", f"b #{COLOR}")
    add(
        COLOR,
        """
        str r0,[r8,r5,lsl #2]
        mov r1,#0
        strb r1,[r4,r5]
        sub r1,fp,#0x400
        sub r1,r1,#0xf8
        push {ip}
        movw ip,#10000
        sub ip,r0,ip
        cmp ip,#1000
        pop {ip}
        movlo r0,#0
        movhs r0,#1
        b #0x17a024
    """,
        BUI,
    )
    # Read-only search by real quest ID. Returns a row pointer in ip or null.
    add(
        LOOKUP,
        f"""
        push {{r1-r3,lr}}
        adr ip,tab
        ldr r1,[ip]
        add ip,ip,r1
        mov r1,#{len(HUNTS)}
    probe:
        ldr r2,[ip]
        cmp r0,r2
        ldrne r3,[ip,#4]
        cmpne r0,r3
        popeq {{r1-r3,pc}}
        add ip,ip,#{STRIDE}
        subs r1,r1,#1
        bne probe
        mov ip,#0
        pop {{r1-r3,pc}}
    tab: .word 0x1234abcd
    """,
        ACTIVE,
    )
    literal(LOOKUP, TABLE)
    # Preserve the caller's main pointer and quest offset. Canonicalization is
    # confined to the mod's actor and map consumers, never the quest record itself.
    add(
        ACTIVE,
        f"""
        push {{r3,r4,ip,lr}}
        mov r4,r0
        bl #{LOOKUP}
        cmp ip,#0
        ldrne r4,[ip,#8]
        ldr r3,[r1,r2]
        cmp r3,#0
        beq done
        ldr r0,[r3,#0xe0]
        cmp r0,r4
        beq done
        bl #{LOOKUP}
        cmp ip,#0
        ldrne r4,[ip,#8]
    done:
        mov r0,r4
        pop {{r3,r4,ip,pc}}
    """,
        GET,
    )
    op(0x108E8, "bxne lr", f"bne #{ACTIVE}")
    op(0x10900, "bx lr", f"b #{ACTIVE}")
    # Raw hunt for reward and command dispatch. No cached handle is retained.
    add(
        GET,
        f"""
        push {{r3,lr}}
        adr r1,g
        ldr r2,[r1]
        ldr r1,[r1,r2]
        movw r2,#0xad90
        movt r2,#0x188
        ldr r0,[r1,r2]
        cmp r0,#0
        ldrne r0,[r0,#0xe0]
        cmp r0,#0
        bne done
        add r3,r1,r2
        ldr r0,[r3,#0xa8]
        cmp r0,#0
        ldrne r0,[r0,#0xd68]
    done:
        pop {{r3,lr}}
        b #{LOOKUP}
    g: .word 0x1234abcd
    """,
        GATE,
    )
    literal(GET, 0x1B1000)
    op(0x12CC, "bl #0x173910", f"bl #{GATE}")
    add(
        GATE,
        f"""
        push {{r0,lr}}
        ldr r0,[r0,#8]
        bl #{LOOKUP}
        cmp ip,#0
        pop {{r0,lr}}
        beq #0x173910
        ldr r1,[r0,#8]
        ldr r2,[ip]
        cmp r1,r2
        ldreq r1,[ip,#12]
        ldrne r1,[ip,#16]
        b #0x17a130
    """,
        COLOR,
    )
    # New materials must be listed independently of G-rank port templates.
    op(0x180820, "b #0x174480", f"b #{BUI}")
    add(
        BUI,
        f"""
        push {{r0,lr}}
        bl #{GET}
        pop {{r0,lr}}
        cmp ip,#0
        beq #0x174480
        ldrh r1,[r0,#4]
        ldr r2,[ip,#20]
        cmp r1,r2
        ldrne r2,[ip,#24]
        cmpne r1,r2
        ldrne r2,[ip,#48]
        cmpne r1,r2
        bne #0x174480
        ldr r2,[r0]
        cmp r2,#0
        beq #0x174480
        ldr r2,[r2,#0xa4]
        cmp r2,#0
        beq #0x174480
        ldrb r2,[r2,#44]
        cmp r2,#2
        bne #0x174480
        ldr r1,[ip,#28]
        add r1,ip,r1
        str r1,[r0]
        mov r0,#1
        bx lr
    """,
        FIND,
    )
    op(0x7AC, "bl #0x174c40", f"bl #{FIND}")
    add(
        FIND,
        f"""
        push {{r4-r8,lr}}
        mov r4,r0
        ldr r5,[r0,#4]
        sub r2,r5,#1
        movw r3,#0x6cf
        movt r3,#1
        cmp r2,r3
        bhi fallback
        bl #{GET}
        cmp ip,#0
        beq fallback
        movw r2,#0xce0
        movt r2,#0x15a
        add r2,r1,r2
        add r2,r2,r5,lsl #3
        ldr r3,[r2,#4]
        ldr r2,[r2]
        movw r6,#{HAGI & 65535}
        movt r6,#{HAGI >> 16}
        cmp r3,r6
        bne cmd
        ldr r6,[ip,#32]
        cmp r2,r6
        bne fallback
        ldr r2,[ip,#36]
        b lookup
    cmd:
        movw r6,#{CMD & 65535}
        movt r6,#{CMD >> 16}
        cmp r3,r6
        bne fallback
        ldr r6,[ip,#40]
        cmp r2,r6
        ldrne r6,[ip,#52]
        cmpne r2,r6
        bne fallback
        ldr r2,[ip,#44]
    lookup:
        movw r6,#0x6a64
        movt r6,#0x212
        ldr r0,[r1,r6]
        cmp r0,#0
        beq fallback
        ldr r1,[r0]
        ldr r1,[r1,#0x38]
        blx r1
        cmp r0,#0
        beq fallback
        str r0,[r4]
        mov r0,#1
        pop {{r4-r8,pc}}
    fallback:
        mov r0,r4
        pop {{r4-r8,lr}}
        b #0x174c40
    """,
        STUB,
    )
    cursor = STUB

    def normalize(site, reg, original, dest, prefix=""):
        nonlocal cursor
        op(site, original, f"b #{cursor}")
        save = "r0,ip,lr" if reg else "ip,lr"
        cursor = add(
            cursor,
            f"""
        {prefix}
        push {{{save}}}
        mov r0,r{reg}
        bl #{LOOKUP}
        cmp ip,#0
        ldrne r{reg},[ip,#8]
        pop {{{save}}}
        b #{dest}
        """,
            0x146A00,
        )

    normalize(0x10B18, 0, "b #0x17a200", 0x17A200)
    normalize(0x10908, 0, "b #0x1766e0", 0x1766E0)
    normalize(0x17CBC0, 7, "ldr r7,[r1,#8]", 0x17CBC4, "ldr r7,[r1,#8]")
    for i, reg in enumerate((0, 7, 0, 1, 5)):
        target = 0x174500 + i * 32
        normalize(0x182000 + i * 32, reg, f"b #{target}", target)
    for site, reg, src in [
        (0x175E0C, 2, 1),
        (0x175F0C, 2, 1),
        *((p, 0, 1) for p in (0x172B10, 0x172B34, 0x172B58, 0x172B7C)),
        (0x14018, 4, 0),
        (0x154A80, 4, 0),
    ]:
        ldr = f"ldr r{reg},[r{src},#0xe0]"
        normalize(site, reg, ldr, site + 4, ldr)
    # Save preview range, item history and both subentries of each new forge pair.
    op(0x16F3CC, "cmp r0,#137", "cmp r0,#161")
    for pc in (0x14448, 0x144DC):
        op(pc, "movw r3,#3324", "movw r3,#3352")
    op(0x14578, "movw r1,#3325", "movw r1,#3353")
    for i in range(5):
        op(0x173C00 + 8 + 36 * i + 16, "cmp ip,#5", "cmp ip,#53")
    out[160:192] = bytes.fromhex(sha(out[off : off + size]))
    return bytes(out)
