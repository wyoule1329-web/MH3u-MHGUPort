"""R4 contact shapes, timing and wing flash. GU 1.4, user V3 module layout."""

from revision3 import *
from dispatch_r3 import call

HELPER = 0x170300
BURST = 880
BITES = {47: (54, 24, 54), 9: (46, 24, 70)}
# clip -> release tick, local center, HDE, HTS, physical fallback HDE.
# Cafe 0x23327a4..27f8, 0x2332c08..2c60, uShell010 0x215bd44.
CLAPS = {224: (24, (0, 80, 230), 68, 34, 65), 227: (46, (25, 120, 175), 69, 35, 64)}


@lru_cache(None)
def flame():
    data = {k: d for k, t, d in w.cafe("arc/shell/shell.arc")}
    src = data[r"shell\010\shl_hitdata"]
    shape = data[r"shell\010\shl_hitsize"]
    n, p = up(">II", shape, 16)
    event = up(">3H", src, 16)
    element = up(">H", src, 28)[0]
    radius = up(">f", shape, p + 12)[0]
    assert n == 2 and event == (4, 10, 50) and element == 5 and radius == 190
    return (*event, element, radius)


def volumes(d):
    n = up("<I", d, 8)[0]
    assert n == 35
    groups = []
    for j in range(n):
        c, p = up("<II", d, 16 + 8 * j)
        groups.append(d[p : p + 48 * c])
    assert not groups.pop()
    # The stretch joint on the throat sac can retract as the skull moves.
    # Keep the two traces independent of it, across the crown and lower bill.
    groups[0] = hit.capsule(3, 3, 76, (0, -10, 20), (0, 4, 169)) + hit.capsule(
        3, 4, 69, (0, -30, 35), (0, 0, 128)
    )
    for release, xyz, row, shape, backup in CLAPS.values():
        assert shape == len(groups)
        groups.append(pk("<3H6xf3f20x", 255, 0, 0, flame()[-1], *xyz))
    groups.append(b"")
    b = bytearray(d[:16]) + bytes(len(groups) * 8)
    put("<I", b, 8, len(groups))
    for i, g in enumerate(groups):
        assert len(g) % 48 == 0 and len(g) <= 5 * 48
        put("<II", b, 16 + 8 * i, len(g) // 48, len(b))
        b += g
    return bytes(b)


def damage(d):
    assert len(d) == 16 + 69 * 32 and up("<H", d, len(d) - 32)[0] == 65535
    b = bytearray(d[:-32])
    # Keep native fallback timings aligned if GU calls the bite outside the
    # private action path. Native slot 1 used tail group 14 on this bite.
    for i in (1, 33):
        p = 16 + 32 * i
        assert up("<2H", b, p) == (46, 18)
        put("<2H", b, p, 54, 24)
        b[p + 25] = 0
    put("<H", b, 18 + 54 * 32, BITES[47][1])
    delay, dur, power, element, radius = flame()
    for release, xyz, row, shape, backup in CLAPS.values():
        assert len(b) == 16 + 32 * row
        # GU physical fire reaction, no status copied from the bite.
        a = bytearray(32)
        put("<4H", a, 0, 0, dur, power, 2)
        a[11] = 50
        put("<H", a, 12, element)
        a[25:30] = bytes((shape, 2, 0, 6, 10))
        b += a
    assert len(b) == 16 + 32 * BITES[9][2]
    b += b[16 + 54 * 32 : 48 + 54 * 32]
    put("<H", b, 18 + 70 * 32, BITES[9][1])
    b += d[-32:]
    put("<I", b, 8, (len(b) - 16) // 32)
    return bytes(b)


def helper(*, scaled=False):
    # Called after the motion and phase guards. r4 actor, r5 record,
    # r6 main, r7 phase, r9 truncated animation tick. Keep r8 intact.
    # Private cursor 0 pending, 1 flash, 2 fire active, 3 done,
    # 4 physical active. Broken flints only take the original blunt path.
    delay, duration, *_ = flame()

    def choose(src):
        release, xyz, row, shape, backup = CLAPS[src]
        weak, short, _ = hit.timing(11 if src == 227 else 12)
        return f"""
        mov r8,#{row}
        mov r10,#{release}
        mov r11,#{weak}
        mov r2,#{weak + short}
        mov r3,#{backup}
        """

    # Quest size and random size roll are combined in the GU actor record.
    # The effect API takes world coordinates while HTS uses local offsets.
    scale_center = (
        """
    vldr s8,[r5,#0x1b0]
    vmul.f32 s2,s2,s8
    vmul.f32 s3,s3,s8
    vmul.f32 s4,s4,s8
    """
        if scaled
        else ""
    )
    txt = f"""
    ldrb r0,[r7,#6]
    cmp r0,#224
    cmpne r0,#227
    movne r0,#0
    bxne lr
    push {{r4-r11,ip,lr}}
    cmp r0,#227
    beq back
    {choose(224)}
    b chosen
    back:
    {choose(227)}
    chosen:
    ldrb r0,[r5,#0x1a2]
    cmp r0,#3
    beq ret
    cmp r0,#4
    beq weak_live
    cmp r0,#0
    bne fire_check
    ldr r1,[r4,#0x110]
    tst r1,#0x280
    beq intact
    tst r1,#0x140
    bne intact
    cmp r9,r11
    blo ret
    cmp r9,r2
    bhs stop
    mov r8,r3
    mov r0,#4
    b open
    weak_live:
    cmp r9,r2
    blo ret
    b stop
    intact:
    cmp r9,r10
    blo ret
    sub r1,r9,r10
    cmp r1,#{delay + duration}
    bhs stop
    bl flash
    mov r0,#1
    strb r0,[r5,#0x1a2]
    fire_check:
    sub r1,r9,r10
    cmp r1,#{delay + duration}
    bhs stop
    cmp r1,#{delay}
    blo ret
    cmp r0,#2
    beq ret
    mov r0,#2
    open:
    strb r0,[r5,#0x1a2]
    mov r0,r4
    mov r1,#0
    {call(0x7E048)}
    mov r0,r4
    mov r1,#0
    mov r2,r8
    mov r3,#0
    {call(0x7DC2C)}
    b ret
    stop:
    mov r0,#3
    strb r0,[r5,#0x1a2]
    mov r0,r4
    mov r1,#0
    {call(0x7E048)}
    ret:
    mov r0,#1
    pop {{r4-r11,ip,pc}}

    flash:
    movw r0,#0xb624
    ldr r0,[r4,r0]
    cmp r0,#0
    bxeq lr
    push {{r4-r11,ip,lr}}
    mov r10,sp
    sub sp,sp,#0x130
    bic sp,sp,#15
    add r11,sp,#32
    mov r0,r11
    {call(0x40B10)}
    ldrh r0,[r5,#0x54]
    vmov s0,r0
    vcvt.f32.u32 s0,s0
    vldr s1,rad
    vmul.f32 s0,s0,s1
    vstr s0,[sp,#16]
    {call(0x13EFDE8)}
    vstr s0,[sp,#20]
    vldr s0,[sp,#16]
    {call(0x13EFDF4)}
    vldr s1,[sp,#20]
    cmp r8,#68
    adreq r0,center1
    adrne r0,center2
    vldr s2,[r0]
    vldr s3,[r0,#4]
    vldr s4,[r0,#8]
    {scale_center}
    vldr s5,[r5,#64]
    vldr s6,[r5,#68]
    vldr s7,[r5,#72]
    vmla.f32 s5,s2,s0
    vmla.f32 s5,s4,s1
    vadd.f32 s6,s6,s3
    vmla.f32 s7,s4,s0
    vmls.f32 s7,s2,s1
    vstr s5,[r11,#0xc0]
    vstr s6,[r11,#0xc4]
    vstr s7,[r11,#0xc8]
    mov r0,#0
    str r0,[r11,#0xcc]
    ldr r0,[r11,#0x1c]
    orr r0,r0,#1
    str r0,[r11,#0x1c]
    str r11,[sp]
    movw r1,#0xb628
    ldr r1,[r4,r1]
    str r1,[sp,#4]
    mov r0,r4
    movw r1,#0xb624
    ldr r1,[r4,r1]
    mov r2,#2
    movw r3,#{BURST}
    {call(0x53B500)}
    mov r0,r11
    {call(0x40B50)}
    mov sp,r10
    pop {{r4-r11,ip,pc}}
    rad:
    .word 0x38c90fdb
    center1:
    """
    code = runtime.asm(HELPER, txt + ".word 1,2,3\ncenter2:\n")
    assert code[-12:] == pk("<III", 1, 2, 3)
    return code[:-12] + pk("<6f", *CLAPS[224][1], *CLAPS[227][1])


def module(d):
    b = bytearray(d)
    off, va, n = up("<III", b, 16)
    assert (off, va) == (256, 0)
    start = off + drive.PC
    old = drive.entry()
    new = drive.entry(
        aliases="cmp r11,#0;cmpne r11,#3;moveq r11,#105",
        per_tick=f"bl #{HELPER};cmp r0,#1;beq handled",
        overrides=BITES,
    )
    assert b[start : start + len(old)] == old and not any(
        b[start + len(old) : start + len(new)]
    )
    b[start : start + len(new)] = new
    h = helper()
    assert HELPER + len(h) <= 0x170800 <= n and not any(
        b[off + HELPER : off + HELPER + len(h)]
    )
    b[off + HELPER : off + HELPER + len(h)] = h
    b[160:192] = hashlib.sha256(b[off : off + n]).digest()
    return bytes(b)
