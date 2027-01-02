"""Qurupeco and Rathian. Use the existing V3 ARM callbacks and native GU part ranks."""

from base import Q, ID, read, put, hashlib
from runtime import asm
from dispatch_r3 import call

# In the unused tail of V3's text trampoline pool. The extra BSS page
# follows the v9 box-preview page. All pointers are relative to the loader.
FRAME, SHOW, END, SING, BUFF, TICK = range(0x144000, 0x145800, 0x400)
STATE = 0x253000
# State words: 0 Peco, 4 Ian (identity checks only), 8 Ian's current room,
# 12 destination, 16 request lifetime, 20 summon cooldown, 24 next song,
# 28 buff cooldown, 32 pending ally song, 36 ally room, 40 delivery timeout.
# Two pairs of timers and old/new rates per recipient at +64 and +96.
# Guest pointers are never dereferenced. Each actor processes its own messages.
SUMMON_WAIT = 4500
BUFF_WAIT = 900
DURATION = 2700
SONG_RELEASE = 360
DISPLAY_RELEASE = 219


def address(at, reg="r8", off=STATE):
    delta = off - at - 16
    return f"movw {reg},#{delta & 65535}; movt {reg},#{(delta >> 16) & 65535}; add {reg},pc,{reg}"


def load_state(reg="r8", off=STATE):
    # PC of add is four bytes past the literal.
    return f"ldr {reg},[pc,#0]; b next_{reg}; .word 0x1234abcd; next_{reg}: add {reg},pc,{reg}"


def frame():
    # 0xadb3c runs before uEnemy updates, including off-camera travel.
    # The stock attack multiplier is read at 1695b8. GU applies defense
    # at 9dd74 / 9d74c. Record +1c on the actor is the native time step.
    return f"""
    push {{r4-r10,lr}}
    mov r10,r0
    ldr r4,[r0]
    cmp r4,#0
    beq done
    movw r1,#0xb5f0
    ldrh r7,[r4,r1]
    cmp r7,#1
    cmpne r7,#8
    movwne r1,#{ID}
    cmpne r7,r1
    bne done
    bl #0x108c0
    movw r1,#{Q}
    cmp r0,r1
    bne done
    movw r1,#0x1428
    ldr r5,[r4,r1]
    cmp r5,#0
    beq done
    {load_state()}
    movw r0,#0x1054
    ldrb r9,[r4,r0]
    cmp r7,#1
    beq guest
    str r4,[r8]
    add r7,r8,#64
    bl #{TICK}
    ldr r0,[r5,#0x370]
    cmp r0,#0
    movle r0,#0
    strle r0,[r8,#12]
    strle r0,[r8,#32]
    ble done
    add r0,r8,#16
    bl count
    moveq r1,#0
    streq r1,[r8,#12]
    add r0,r8,#20
    bl count
    add r0,r8,#28
    bl count
    add r0,r8,#40
    bl count
    moveq r1,#0
    streq r1,[r8,#32]
    b done
    guest:
    str r4,[r8,#4]
    add r7,r8,#96
    bl #{TICK}
    ldr r0,[r5,#0x370]
    cmp r0,#0
    movle r0,#0
    strle r0,[r8,#8]
    strle r0,[r8,#12]
    strle r0,[r8,#32]
    ble done
    str r9,[r8,#8]
    ldr r0,[r8,#32]
    cmp r0,#0
    beq move
    mov r1,#0
    str r1,[r8,#32]
    ldr r1,[r8,#36]
    cmp r1,r9
    bleq #{BUFF}
    move:
    ldr r2,[r8,#12]
    cmp r2,#0
    beq done
    cmp r2,r9
    moveq r0,#0
    streq r0,[r8,#12]
    beq done
    movw r0,#0x7420
    ldrb r0,[r4,r0]
    cmp r0,#0
    beq done
    cmp r9,#10
    bhi done
    mov r1,#1
    movw r0,#0x5de
    tst r0,r1,lsl r9
    beq done
    movw r0,#0x73f0
    add r0,r4,r0
    ldrb r1,[r0]
    ldrb r3,[r0,#3]
    orrs r1,r1,r3
    bne done
    movw r3,#0x7618
    ldr r1,[r4,r3]
    cmp r1,#0
    beq done
    movw r3,#0x1404
    ldr r1,[r4,r3]
    tst r1,#0x08000000
    bne done
    movw ip,#0xfc7f
    movt ip,#0x9fff
    and r1,r1,ip
    str r1,[r4,r3]
    mov r0,r4
    mov r1,#7
    mov r3,#1
    {load_state("r6", 0x1B1000)}
    ldr r6,[r6]
    {call(0xB75B0)}
    done:
    mov r0,r10
    pop {{r4-r10,lr}}
    b #0x172100
    count:
    vldr s0,[r0]
    vldr s1,[r4,#28]
    vsub.f32 s0,s0,s1
    vcmp.f32 s0,#0
    vmrs APSR_nzcv,fpscr
    movle r1,#0
    vmovle s0,r1
    vstr s0,[r0]
    vmov r1,s0
    cmp r1,#0
    bx lr
    """


def show():
    # Stock 0xd53efc only tests part 6 and 0x6f5a4 may overwrite the
    # bill on a host status change. Resolve the three pairs *after*
    # both, from the replicated GU break ranks (0x9d428).
    return f"""
    push {{r4-r6,lr}}
    mov r6,r0
    ldr r4,[r0,#16]
    cmp r4,#0
    beq resume
    movw r1,#0xb5f0
    ldrh r1,[r4,r1]
    cmp r1,#8
    movwne r2,#{ID}
    cmpne r1,r2
    bne resume
    bl #0x108c0
    movw r1,#{Q}
    cmp r0,r1
    bne resume
    movw r1,#0x1428
    ldr r5,[r4,r1]
    cmp r5,#0
    beq resume
    ldr r0,[r4,#0x110]
    bic r0,r0,#0x3c0
    bic r0,r0,#0x26
    ldrb r1,[r5,#0x404]
    cmp r1,#3
    orrlo r0,r0,#2
    orrhs r0,r0,#4
    ldrb r1,[r5,#0x3c8]
    cmp r1,#1
    orrlo r0,r0,#64
    orrhs r0,r0,#128
    ldrb r1,[r5,#0x3d4]
    cmp r1,#1
    orrlo r0,r0,#256
    orrhs r0,r0,#512
    str r0,[r4,#0x110]
    resume:
    mov r0,r6
    pop {{r4-r6,lr}}
    b #0x178c00
    """


def cleanup():
    return f"""
    {address(END, "r1")}
    ldr r2,[r0]
    cmp r2,#0
    beq pass
    ldr r3,[r1]
    cmp r2,r3
    beq owner
    ldr r3,[r1,#4]
    cmp r2,r3
    bne pass
    mov r2,#0
    str r2,[r1,#4]
    str r2,[r1,#8]
    str r2,[r1,#12]
    str r2,[r1,#32]
    add r1,r1,#96
    mov r3,#32
    b reset
    owner:
    ldr ip,[r1,#4]
    mov r2,#0
    mov r3,#96
    owner_clear:
    subs r3,r3,#4
    str r2,[r1,r3]
    bne owner_clear
    str ip,[r1,#4]
    b pass
    reset:
    mov r2,#0
    again:
    subs r3,r3,#4
    str r2,[r1,r3]
    bne again
    pass:
    b #0x34a78
    """


def song():
    # Called only for a validated live Qurupeco in quest 11165, after
    # checking the active motion. Cursor +1a2 is free on these two phases.
    return f"""
    ldrb r0,[r7,#6]
    cmp r0,#202
    beq mimic
    cmp r0,#204
    bne #0x170600
    cmp r9,#{DISPLAY_RELEASE}
    b ready
    mimic:
    cmp r9,#{SONG_RELEASE}
    ready:
    blo handled
    ldrb r1,[r5,#0x1a2]
    cmp r1,#0
    bne handled
    mov r1,#1
    strb r1,[r5,#0x1a2]
    push {{r4-r10,lr}}
    {load_state()}
    ldr r1,[r8]
    cmp r1,r4
    bne exit
    movw r1,#0x1054
    ldrb r9,[r4,r1]
    cmp r9,#9
    bhi exit
    movw r1,#0x3dc
    mov r2,#1
    tst r1,r2,lsl r9
    beq exit
    cmp r0,#202
    bne benefit
    ldr r1,[r8,#8]
    cmp r1,#0
    beq benefit
    cmp r9,r1
    beq benefit
    cmp r9,#9
    beq benefit
    ldr r1,[r8,#20]
    cmp r1,#0
    bne benefit
    str r9,[r8,#12]
    vldr s0,ttl
    vstr s0,[r8,#16]
    vldr s0,delay
    vstr s0,[r8,#20]
    b exit
    benefit:
    ldr r0,[r8,#28]
    cmp r0,#0
    bne exit
    ldr r0,[r8,#24]
    add r0,r0,#1
    cmp r0,#3
    movhs r1,#0
    movlo r1,r0
    str r1,[r8,#24]
    vldr s0,wait_time
    vstr s0,[r8,#28]
    ldr r1,[r8,#8]
    cmp r1,r9
    bne alone
    str r0,[r8,#32]
    str r9,[r8,#36]
    vmov.f32 s0,#8.0
    vstr s0,[r8,#40]
    alone:
    add r7,r8,#64
    bl #{BUFF}
    exit:
    pop {{r4-r10,lr}}
    handled:
    mov r0,#1
    bx lr
    ttl: .word {fword(1800)}
    delay: .word {fword(SUMMON_WAIT)}
    wait_time: .word {fword(BUFF_WAIT)}
    """


def fword(x):
    from struct import pack

    return int.from_bytes(pack("<f", x), "little")


def benefit():
    # r0=type, r4=self, r5=rec, r7=two 12-byte slots. Refresh in
    # place. If the engine changed the base, do not restore stale data.
    return f"""
    cmp r0,#3
    beq heal
    cmp r0,#1
    vldreq s0,attack
    vldrne s0,defense
    addne r7,r7,#12
    add r1,r5,#0x380
    addeq r1,r1,#4
    addne r1,r1,#8
    ldr r2,[r1]
    cmp r2,#0
    bxle lr
    ldr r3,[r7]
    cmp r3,#0
    beq apply_rate
    ldr r3,[r7,#8]
    cmp r2,r3
    beq refresh
    apply_rate:
    str r2,[r7,#4]
    vmov s1,r2
    vmul.f32 s0,s0,s1
    vstr s0,[r1]
    vstr s0,[r7,#8]
    refresh:
    vldr s0,duration
    vstr s0,[r7]
    bx lr
    heal:
    ldr r1,[r5,#0x374]
    ldr r2,[r5,#0x370]
    cmp r2,#0
    bxle lr
    cmp r1,r2
    bxle lr
    movw r3,#0xcccc
    movt r3,#0xcccc
    add r3,r3,#1
    umull r0,r3,r1,r3
    add r2,r2,r3,lsr #4
    cmp r2,r1
    movhi r2,r1
    str r2,[r5,#0x370]
    bx lr
    duration: .word {fword(DURATION)}
    attack: .word {fword(1.15)}
    defense: .word {fword(0.85)}
    """


def timers():
    return """
    add r0,r5,#0x380
    add r0,r0,#4
    mov r1,r7
    mov r2,#2
    vldr s1,[r4,#28]
    loop:
    ldr r3,[r1]
    cmp r3,#0
    beq next
    vmov s0,r3
    vsub.f32 s0,s0,s1
    vcmp.f32 s0,#0
    vmrs APSR_nzcv,fpscr
    vstrgt s0,[r1]
    bgt next
    ldr r3,[r1,#8]
    ldr ip,[r0]
    cmp ip,r3
    ldreq r3,[r1,#4]
    streq r3,[r0]
    mov r3,#0
    str r3,[r1]
    next:
    add r1,r1,#12
    add r0,r0,#4
    subs r2,r2,#1
    bne loop
    bx lr
    """


def module(raw):
    out = bytearray(raw)
    off, va, n = read("<3I", raw, 16)
    assert (off, va, n) == (256, 0, 0x184000)
    assert sum(read("<3I", raw, 52)) == STATE
    put("<I", out, 60, read("<I", raw, 60)[0] + 4096)
    for p, old, new in [
        (0x7D3C, 0x172100, FRAME),
        (0x82DC, 0x178C00, SHOW),
        (0x84BC, 0x34A78, END),
        (0x16FADC, 0x170600, SING),
    ]:
        assert raw[p + off : p + off + 4] == asm(p, f"bl #{old}")
        out[p + off : p + off + 4] = asm(p, f"bl #{new}")
    for at, body in [
        (FRAME, frame()),
        (SHOW, show()),
        (END, cleanup()),
        (SING, song()),
        (BUFF, benefit()),
        (TICK, timers()),
    ]:
        buf = bytearray(asm(at, body))
        for target in {FRAME: [STATE, 0x1B1000], SING: [STATE]}.get(at, []):
            k = buf.index(bytes.fromhex("cdab3412"))
            put("<I", buf, k, target - at - k - 12)
        assert len(buf) <= 1024 and not any(out[at + off : at + off + len(buf)])
        out[at + off : at + off + len(buf)] = buf
    out[160:192] = hashlib.sha256(out[off : off + n]).digest()
    return bytes(out)
