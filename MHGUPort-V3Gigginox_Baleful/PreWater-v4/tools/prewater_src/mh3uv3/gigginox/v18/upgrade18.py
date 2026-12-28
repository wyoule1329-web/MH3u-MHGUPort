"""Gigginox v18, MHGU 1.4, G2 quest 11162. Apply only to the released v17."""
from hashlib import sha256
from struct import unpack_from as up
from arm import NS,assemble,native,digest
from upgrade15 import link
from upgrade17 import GUARD,BOSS,GIGGI,QUEST,INPUTS as OLD

V17='24068701f8c1ee5aadc9144dccacfa53b71af8d29c05da71f132a3f5bd7c5ae2'
INPUTS={NS:V17,BOSS:'971b04c40d35a84803e9862bc9bc8bb176d074914a44a2e74cb2f3fe84369faf',
        GIGGI:OLD[GIGGI],QUEST:OLD[QUEST]}
COMMIT=0x171e00
DRAW=0x171f00
UPDATE=0x172100
PLAYER_AREA=0x4971c
ORIGINAL=0x181700

def commit():
    # At both v12 STRs r4 is self. r3 is still needed as the current
    # material tag. Bit 0 is the old selector. v14 moved its geometry
    # into group 17. In v17, clearing group 16 without setting 17 first
    # could publish a mask containing neither body before the next call.
    # Prefer a loaded slot when only one is available. Both groups use
    # identical vertex and index ranges in the v17 archive.
    return assemble(COMMIT,'''
        push {r2,ip}
        ldr r2,[r4,#0xfc]
        cmp r2,#6
        bne choose
        ldr ip,[r4,#0xf8]
        cmp ip,#0
        beq choose
        ldr r2,[ip]
        ldr ip,[ip,#4]
        cmp r2,#0
        orreq r1,r1,#1
        beq choose
        cmp ip,#0
        biceq r1,r1,#1
    choose:
        tst r1,#1
        bic r1,r1,#0x30000
        orrne r1,r1,#0x20000
        orreq r1,r1,#0x10000
        str r1,[r4,#0x110]
        pop {r2,ip}
        bx lr
    ''')

def draw():
    # Enter in the epilogue of the v17 body/parts/opacity routine. Its
    # saved r4-r6 and lr are still on the stack. Only the uModel draw bit
    # is changed. Do not touch the 0x400 scheduler bit, room or AI.
    # Use GU's local playerArea() just as the project's em092_gong.c does.
    src=f'''
        ldr r0,[r4,#12]
        tst r0,#0x800
        bne finish
        movw r2,#0x1428
        ldr r2,[r4,r2]
        cmp r2,#0
        beq finish
        ldr r2,[r2,#0x370]
        cmp r2,#0
        ble finish
        ldr r2,[r4,#0xfc]
        cmp r2,#6
        bne finish
        ldr r2,[r4,#0xf8]
        cmp r2,#0
        beq finish
        ldr r1,[r4,#0x110]
        tst r1,#0x20000
        ldrne r2,[r2,#4]
        ldreq r2,[r2]
        cmp r2,#0
        beq finish
        movw r5,#0x1054
        ldrb r5,[r4,r5]
        sub r2,r5,#1
        cmp r2,#9
        bhi finish
        ldr r6,got
        ldr r6,[pc,r6]
        ldr r6,[r6]
        {native(PLAYER_AREA)}
        cmp r0,r5
        bne finish
        ldr r0,[r4,#12]
        orr r0,r0,#0x800
        str r0,[r4,#12]
    finish:
        ldr r1,[r4,#0x110]
        pop {{r4,r5,r6,pc}}
    got:
        .word 0x55545741
    '''
    return link(DRAW,src,[('ldr r6,[pc,r6]',0x55545741,0x1bd454)])

def update():
    # Extra check at the regular uEnemy update, even if the action and
    # parts callbacks are skipped. Chain to PreWater's existing frame
    # handler with its original registers and return address. Do not run
    # the combat controller, rebind materials or replay the skin animation.
    return assemble(UPDATE,f'''
        push {{r0-r6,lr}}
        ldr r4,[r0]
        cmp r4,#0
        beq next
        movw r2,#0xb5f0
        ldrh r1,[r4,r2]
        cmp r1,#3
        movwne r2,#0xc03
        cmpne r1,r2
        bne next
        bl #0x108c0
        movw r1,#11162
        cmp r0,r1
        bne next
        movw r2,#0x1428
        ldr r2,[r4,r2]
        cmp r2,#0
        beq next
        ldr r2,[r2,#0x370]
        cmp r2,#0
        ble next
        ldr r2,[r4,#0xfc]
        cmp r2,#6
        bne next
        ldr r2,[r4,#0xf8]
        cmp r2,#0
        beq next
        ldr r1,[r4,#0x110]
        and r2,r1,#0x30000
        cmp r2,#0x10000
        biceq r1,r1,#1
        orrne r1,r1,#1
        bl #{COMMIT}
        mov r0,r4
        bl #{GUARD}
    next:
        pop {{r0-r6,lr}}
        b #{ORIGINAL}
    ''')

def edits():
    from sweeps18 import attacks
    yield from attacks()
    for pc,fn,end in ((COMMIT,commit,DRAW),(DRAW,draw,UPDATE),(UPDATE,update,0x173800)):
        b=fn()
        assert pc+len(b)<=end
        yield pc,bytes(len(b)),b
    for p in (0x180e6c,0x180ee8):
        yield p,assemble(p,'str r1,[r4,#0x110]'),assemble(p,f'bl #{COMMIT}')
    p=0x171d2c
    yield p,assemble(p,'ldr r1,[r4,#0x110]'),assemble(p,f'b #{DRAW}')
    p=0x7d3c
    yield p,assemble(p,f'bl #{ORIGINAL}'),assemble(p,f'bl #{UPDATE}')

def module(raw):
    if digest(raw)!=V17: raise ValueError('Expected the unmodified v17 subsdk1')
    assert up('<3I',raw,16)==(256,0,0x184000)
    buf=bytearray(raw)
    for pc,old,new in edits():
        j=pc+256
        assert len(old)==len(new) and buf[j:j+len(old)]==old,hex(pc)
        buf[j:j+len(old)]=new
    buf[160:192]=sha256(buf[256:256+0x184000]).digest()
    return bytes(buf)
