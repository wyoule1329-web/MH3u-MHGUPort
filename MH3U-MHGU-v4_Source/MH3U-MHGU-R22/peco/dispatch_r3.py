"""Quest-local combat dispatcher using V3's existing em008 slot-125 callback.

No new IPS sites. Returning 1 bypasses the host action only for private codes
installed by this build. Everything else continues to the V3 handler.
"""

from scan import *
import choices, runtime
from contact_r3 import HIT, timing
from source_r3 import directory, AIR
from runtime import asm

# Entries: (MH3U clip, [MH3U contact indices]). An action can have up to
# four phases. The marker is private to this action's record and reset by GU.
PROGRAMS = [
    ("Tail sweep", [(50, [3]), (50, [3])]),
    ("Bite", [(47, [1])]),
    ("Four pecks", [(222, [6, 7, 8, 9])]),
    ("Rush and skid", [(8, [4]), (64, [])]),
    ("Rush and snap", [(8, [4]), (9, [1])]),
    ("Flint sequence", [(224, [12]), (226, []), (225, [])]),
    ("Retreat and clap", [(227, [11]), (228, [])]),
    ("Song", [(200, []), (202, []), (201, [])]),
    ("Wing display", [(203, []), (204, [])]),
    ("Running display", [(208, [4]), (218, [])]),
    ("Short display", [(200, []), (220, [])]),
    ("Clap follow-up", [(224, [12]), (226, []), (227, [11]), (237, [])]),
    ("Leaping strike", [(209, []), (211, [10]), (210, [])]),
    ("Hop and recover", [(214, []), (215, []), (216, []), (217, [])]),
    ("Spit and retreat", [(235, []), (207, [])]),
    ("Air bite", [(209, []), (54, [5]), (210, [])]),
    ("Air sweep", [(209, []), (56, [2]), (210, [])]),
    ("Triple spit", [(235, [])]),
    ("Double spit", [(206, [])]),
    ("Single spit", [(233, [])]),
]
# Cafe routine 0x23317a8 indexes [235,206,233]. Its release checks at
# +0x1874, +0x18ec and +0x19e0 use 24, 36 and 88 respectively.
SHOTS = {235: [24, 36, 88], 206: [36, 88], 233: [88]}
FIRST = 104
# Ground programs only. Source script 1 is action 7/1, script 69 ends
# in 7/7. The weighted splits below are adaptations for GU's selectors.
PICKS = {
    11: [(35, 17), (35, 18), (30, 19)],
    63: [(75, 17), (25, 19)],
    34: [(100, 15)],
    26: [(100, 16)],
    9: [(100, 16)],
    1: [(100, 0)],
    69: [(75, 2), (25, 1)],
    71: [(65, 0), (35, 3)],
    43: [(60, 3), (25, 4), (15, 9)],
    49: [(55, 4), (30, 3), (15, 9)],
    44: [(50, 6), (30, 11), (20, 5)],
    12: [(55, 12), (15, 13), (15, 15), (15, 16)],
    13: [(50, 12), (50, 5)],
    31: [(55, 7), (45, 8)],
    32: [(60, 8), (40, 10)],
    15: [(65, 7), (35, 10)],
    64: [(100, 11)],
    62: [(60, 6), (40, 14)],
    66: [(100, 13)],
    46: [(65, 5), (35, 11)],
    47: [(60, 11), (40, 6)],
}
PC = 0x16F980
GATE = 0x47CC
NEXT = 0xB6D1C
LIMIT = 0x170000


def scripts(d, decisions):
    ver, g = emc.parse(d)
    assert len(g[1]) == 104 and g[1][42] == g[1][7]
    remap = {}

    def act(j):
        return bytes((0, 7, FIRST + j))

    for src, entries in PICKS.items():
        assert sum(n for n, a in entries) == 100
        remap[src] = len(g[1])
        if len(entries) == 1:
            program = act(entries[0][1])
        else:
            program = (
                bytes((2, 0))
                + b"".join(bytes((2, 1, n)) + act(j) for n, j in entries)
                + bytes((2, 255))
            )
        g[1].append(program + b"\xff")
    assert len(g[1]) < 128
    total = 0
    for row in decisions:
        bank, j = row["bank"], row["choice"]
        entry = bytearray(g[0][bank])
        target = list(choices.PICK.finditer(entry))[j]
        src = list(choices.PICK.finditer(choices.source_scripts(0)[row["source"]]))[j][
            1
        ]
        assert list(src[2::5]) == row["weights"]
        start = target.start(1) + 4
        for i, key in enumerate(src[4::5]):
            assert entry[start + 5 * i] == row["calls"][i]
            if key in remap:
                entry[start + 5 * i] = remap[key]
                row["calls"][i] = remap[key]
                total += 1
        g[0][bank] = bytes(entry)
    assert total > 100
    obj = emc.build(g, ver)
    assert emc.parse(obj) == (ver, g)
    return obj, total


def bindings():
    return {
        **directory(),
        50: 0x20C,
        **{
            i: 0x200
            + len(clips(lm(ku)[2][1], "<"))
            + len([k for k in directory() if k >= 200])
            + j
            for j, i in enumerate(AIR)
        },
    }


def table(overrides=None, *, programs=PROGRAMS, motions=None, cutoffs=None):
    rows = []
    lookup = bindings() if motions is None else motions
    offsets = bytearray(32)
    assert len(programs) <= len(offsets)
    for index, (name, steps) in enumerate(programs):
        offsets[index] = 2 + len(rows)
        for j, (src, hits) in enumerate(steps):
            d = lm(pe)[src // 100][1]
            f, l = up(">II", d, clips(d, ">")[src % 100] + 8)
            # Explicit exit on the last update of a one-cycle phase. Avoid
            # dependence on a motion-end flag for a source that loops.
            cap = f - 4 if l < f else f - 1
            cap = (cutoffs or {}).get(src, cap)
            assert all(timing(h)[0] < cap for h in hits)
            durations = {timing(h)[1] for h in hits}
            assert len(durations) <= 1
            events = [(timing(h)[0], HIT[h]) for h in hits]
            if overrides and src in overrides:
                start, duration, damage = overrides[src]
                assert len(events) == 1 and start + duration <= cap
                events = [(start, damage)]
                durations = {duration}
            if src in SHOTS:
                assert not hits
                events = [(tick, 255) for tick in SHOTS[src]]
            assert len(events) <= 4 and all(t < cap for t, i in events)
            buf = pk(
                "<HHBBBB",
                lookup[src],
                cap,
                j + 1 == len(steps),
                len(events),
                src,
                next(iter(durations), 0),
            )
            buf += b"".join(pk("<BB", *ev) for ev in events)
            rows.append(buf.ljust(16, b"\0"))
    return bytes(offsets) + b"".join(rows)


def call(offset):
    return f"movw ip,#{offset & 65535};movt ip,#{offset >> 16};add ip,ip,r6;blx ip"


def entry(
    *,
    aliases="",
    per_tick="",
    overrides=None,
    programs=PROGRAMS,
    motions=None,
    cutoffs=None,
):
    # Existing wrapper at 0x47c0 preserves r0-r5, ip, lr and d0-d7.
    # rec+1a1 is one-based phase, +1a2 is the next hit index. +1a3
    # stores the action tag to handle transition/startup changes.
    # The high bit of the next-hit cursor marks an open contact. Clear it
    # at the source end tick or on interruption. Flags on GU's side can
    # expire independently if the player's collision already consumed it.
    # Only source 50 uses the host's 0x770a0 yaw update (0x8000/120).
    # spit uses GU 7/26's type 0x73, shell 2 and the game's default vectors.
    # Use the same allocator and command queue as main+0xd4fa48..0xd4fb88.
    txt = f"""
    push {{r4-r11,ip,lr}}
    mov r10,r0
    ldr r4,[r0]
    cmp r4,#0
    beq pass
    movw r1,#0xb5f0
    ldrh r1,[r4,r1]
    cmp r1,#8
    movwne r2,#{ID}
    cmpne r1,r2
    bne pass
    movw r1,#0x73e0
    ldrh r1,[r4,r1]
    uxtb r2,r1
    cmp r2,#7
    bne pass
    lsr r11,r1,#8
    {aliases}
    sub r11,r11,#{FIRST}
    cmp r11,#{len(programs)}
    bhs pass
    bl #0x108c0
    movw r1,#{Q}
    cmp r0,r1
    bne pass
    movw r1,#0x1428
    ldr r5,[r4,r1]
    cmp r5,#0
    beq pass
    ldr r1,[r5,#0x370]
    cmp r1,#0
    ble pass
    ldr r6,got
    ldr r6,[pc,r6]
    ldr r6,[r6]
    adr r7,programs
    ldrb r0,[r7,r11]
    add r7,r7,r0,lsl #4
    add r11,r11,#1
    ldrb r8,[r5,#0x1a1]
    cmp r8,#0
    beq first
    ldrb r0,[r5,#0x1a3]
    cmp r0,r11
    bne first
    cmp r8,#{max(len(steps) for _, steps in programs)}
    bhi finish
    sub r0,r8,#1
    add r7,r7,r0,lsl #4
    mov r0,r4
    {call(0xB0A00)}
    ldrh r1,[r7]
    cmp r0,r1
    bne finish
    ldr r1,[r4,#0x500]
    cmp r1,#0x44000000
    bhs finish
    vmov s0,r1
    vcvt.u32.f32 s0,s0
    vmov r9,s0
    cmp r11,#1
    bne no_turn
    mov r0,r4
    mov r1,#0x8000
    mov r2,#0
    vmov s0,r2
    movt r2,#0x42f0
    vmov s1,r2
    {call(0x770A0)}
    no_turn:
    ldrh r1,[r7,#2]
    cmp r9,r1
    bhs advance
    mov r0,r4
    {call(0xB0A84)}
    cmp r0,#0
    bne advance
    {per_tick}
    ldrb r0,[r5,#0x1a2]
    tst r0,#128
    beq check_hit
    bic r8,r0,#128
    add r1,r7,r8,lsl #1
    ldrb r2,[r1,#6]
    ldrb r1,[r7,#7]
    add r2,r2,r1
    cmp r9,r2
    blo handled
    strb r8,[r5,#0x1a2]
    bl clear
    mov r0,r8
    check_hit:
    ldrb r1,[r7,#5]
    cmp r0,r1
    bhs handled
    add r1,r7,r0,lsl #1
    ldrb r2,[r1,#8]
    cmp r9,r2
    blo handled
    ldrb r8,[r1,#9]
    cmp r8,#255
    add r0,r0,#1
    orrne r0,r0,#128
    strb r0,[r5,#0x1a2]
    beq spit
    bl clear
    mov r0,r4
    mov r1,#0
    mov r2,r8
    mov r3,#0
    {call(0x7DC2C)}
    b handled
    spit:
    movw r1,#0xb5f8
    mov r0,#1
    strb r0,[r4,r1]
    mov r0,#48
    mov r1,#16
    {call(0x3F94A8)}
    cmp r0,#0
    beq handled
    mov r1,r0
    movw r8,#0x8000
    movt r8,#0x183
    add r8,r8,r6
    ldr r0,[r8,#0xda0]
    ldr r9,[r0]
    movw r0,#0x4d28
    ldr r0,[r8,r0]
    add r0,r0,#8
    str r0,[r1]
    mov r0,#0x73
    str r0,[r1,#4]
    mov r0,#2
    str r0,[r1,#8]
    str r4,[r1,#12]
    ldr r0,[r8,#0xb4c]
    ldm r0,{{r2,r3,ip}}
    add r0,r1,#16
    stm r0,{{r2,r3,ip}}
    mov r0,#0
    str r0,[r1,#28]
    movw r0,#0x1284
    ldr r0,[r8,r0]
    ldm r0,{{r2,r3,ip}}
    add r0,r1,#32
    stm r0,{{r2,r3,ip}}
    mov r2,#0
    mov r3,#0
    movw r0,#65535
    str r2,[r1,#44]
    strh r0,[r1,#46]
    mov r0,r9
    {call(0x48C4F0)}
    b handled
    first:
    mov r8,#1
    mov r0,r4
    {call(0x7BDD4)}
    mov r0,r4
    mov r1,#0
    {call(0xBC8B0)}
    b start
    advance:
    ldrb r1,[r7,#4]
    cmp r1,#0
    bne finish
    add r8,r8,#1
    add r7,r7,#16
    start:
    bl clear
    strb r8,[r5,#0x1a1]
    mov r0,#0
    strb r0,[r5,#0x1a2]
    strb r11,[r5,#0x1a3]
    mov r0,r4
    ldrh r1,[r7]
    vmov.f32 s0,#4.0
    mov r2,#0
    vmov s1,r2
    {call(0xAFF40)}
    b handled
    finish:
    bl clear
    mov r0,r4
    ldr ip,[r4]
    ldr ip,[ip,#988]
    blx ip
    handled:
    mov r0,#1
    pop {{r4-r11,ip,pc}}
    clear:
    mov r0,r4
    mov r1,#0
    movw ip,#0xe048
    movt ip,#7
    add ip,ip,r6
    bx ip
    pass:
    mov r0,r10
    pop {{r4-r11,ip,lr}}
    b #{NEXT}
    got:
    .word 0x55545741
    programs:
    """
    out = bytearray(asm(PC, txt))
    pat = asm(0, "ldr r6,[pc,r6]")
    assert out.count(pat) == 1 and out[-4:] == pk("<I", 0x55545741)
    put("<I", out, len(out) - 4, 0x1BD454 - PC - out.index(pat) - 8)
    out += table(overrides, programs=programs, motions=motions, cutoffs=cutoffs)
    assert PC + len(out) <= LIMIT, len(out)
    return bytes(out)


def module(raw):
    z = bytearray(raw)
    assert z[256 + 0x13DF58 : 260 + 0x13DF58] == asm(0x13DF58, "b #0x47c0")
    assert z[256 + GATE : 260 + GATE] == asm(GATE, f"bl #{NEXT}")
    z[256 + GATE : 260 + GATE] = asm(GATE, f"bl #{PC}")
    data = entry()
    assert not any(z[256 + PC : 256 + PC + len(data)])
    z[256 + PC : 256 + PC + len(data)] = data
    pos, va, n = up("<III", z, 16)
    assert pos == 256 and va == 0 and PC + len(data) <= n
    z[160:192] = hashlib.sha256(z[pos : pos + n]).digest()
    return bytes(z)
