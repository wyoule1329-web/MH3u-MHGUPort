"""v16. Bring the three staged Giggi into ordinary native dispatch, MHGU 1.4."""
from arm import NS, assemble, native, digest
from struct import unpack_from as up, pack_into as put, pack
from hashlib import sha256
from arcpack import read,build
from upgrade15 import BOSS,GIGGI,QUEST,CTX,POOL,FIT,LAND,TICK,HOME,link,INPUTS as PREVIOUS

V15='e7267916b30e1374350d3b46c9d49501a523536e10fc817e3a90c77db5a694f0'
INPUTS={NS:V15,QUEST:'e9b94c5f4bc26da0bfc6a7bce8dc1e625d59453bd06cb0c81034e606bc57f745',
        BOSS:PREVIOUS[BOSS],GIGGI:PREVIOUS[GIGGI]}
DISPATCH=0x171044
LOGIC=0x171200
WAKE=0x171900
# Three unique initial headings, distinct from the ordinary residents.
YAW=(0x2481,0x78a3,0xd4c5)

def quest(raw):
    assert digest(raw)==INPUTS[QUEST]
    ver,rows=read(raw)
    assert ver==17 and len(rows)==20
    d=bytearray(rows[1][2])
    assert len(d)==1260 and d[:8]==b'esl\0\x02\0\0\0'
    for area in range(2,7):
        offset=up('<I',d,4+area*4)[0]
        assert d[offset:offset+4]==b'ESD\0' and up('<H',d,offset+8)==(5,)
        for i in range(3):
            p=offset+10+36*(2+i)
            assert d[p:p+6]==pack('<H4B',0x102c,2,205,7+i,area)
            assert d[p+12:p+24]==HOME[area-2][i]
            # Ungrouped like the ordinary area 6 residents.
            d[p+4]=255
            put('<H',d,p+28,YAW[i])
    rows[1]=(*rows[1][:2],bytes(d))
    result=build(rows,6)
    assert read(result)==(ver,rows)
    return result

def logic():
    # Two entries. Observer (boss, post-parts) can stage and place.
    # Dispatch is the ONLY context allowed to call the native end slot.
    # One 16-byte row per room and path: actor, record, spawn id, phase.
    # Phases: 0 waiting, 1 pending wake, 2.. timed AI check, 255 done.
    # The action serial never decides whether to put an actor back.
    src=f'''
        mov r1,#0
        b common
        mov r1,#1
    common:
        push {{r4-r11,ip,lr}}
        mov r6,r1
        mov r5,r0
        bl #{FIT}
        cmp r0,#0
        beq inactive
        mov r8,r0
        movw ip,#0x1428
        ldr r7,[r5,ip]
        ldr r4,stateptr
        add r4,pc,r4
        sub r1,r8,#2
        add r1,r1,r1,lsl #1
        sub r9,r4,#256
        add r9,r9,r1,lsl #4
        adr r10,homes
        add r10,r10,r1,lsl #4
        add ip,r7,#0x100
        ldrh r11,[ip,#0xb6]
        mov r2,#0
    identity:
        add ip,r9,r2,lsl #4
        ldr r0,[ip]
        cmp r0,r5
        bne next_id
        ldr r0,[ip,#4]
        cmp r0,r7
        beq same
        ldr r0,[ip,#8]
        cmp r0,r11
        beq same
    next_id:
        add r2,r2,#1
        cmp r2,#3
        blo identity
        mov r2,#0
    marker:
        add ip,r10,r2,lsl #4
        ldr r0,[r7,#64]
        ldr r1,[ip]
        cmp r0,r1
        ldreq r0,[r7,#72]
        ldreq r1,[ip,#8]
        cmpeq r0,r1
        beq register
        ldrh r0,[r7,#84]
        ldrh r1,[ip,#12]
        cmp r0,r1
        bne next_marker
        vldr s0,[r7,#64]
        vldr s1,[r7,#72]
        vldr s2,[ip]
        vldr s3,[ip,#8]
        vsub.f32 s0,s0,s2
        vsub.f32 s1,s1,s3
        vmul.f32 s0,s0,s0
        vmla.f32 s0,s1,s1
        vldr s2,tolerance
        vcmp.f32 s0,s2
        vmrs APSR_nzcv,fpscr
        bls register
    next_marker:
        add r2,r2,#1
        cmp r2,#3
        blo marker
        b normal
    register:
        add ip,r9,r2,lsl #4
        ldr r0,[ip]
        cmp r0,#0
        beq fresh
        ldr r0,[ip,#4]
        cmp r0,r7
        ldreq r0,[ip,#8]
        cmpeq r0,r11
        beq same
    fresh:
        mov r0,#0
        str r0,[ip,#12]
    same:
        mov r9,ip
        str r5,[r9]
        str r7,[r9,#4]
        str r11,[r9,#8]
        ldr r0,[r9,#12]
        cmp r0,#0
        bne released
        add r10,r10,r2,lsl #4
        mov r0,#0
        str r0,[r7,#16]
        str r0,[r7,#20]
        str r0,[r7,#24]
        str r0,[r7,#92]
        ldm r10,{{r0,r1,r3}}
        add ip,r7,#64
        stm ip,{{r0,r1,r3}}
        ldr r0,[r4,#20]
        cmp r0,#0
        beq wait
        ldr r0,[r4,#12]
        cmp r0,r8
        bne wait
        ldr r0,[r4,#24]
        mov r1,#1
        lsl r1,r1,r2
        tst r0,r1
        beq wait
        bic r0,r0,r1
        str r0,[r4,#24]
        mov r0,#1
        str r0,[r9,#12]
        str r2,[r4,#44]
        mov r11,r6
        ldr r6,got
        ldr r6,[pc,r6]
        ldr r6,[r6]
        mov r0,r5
        bl #{LAND}
        mov r6,r11
    released:
        cmp r6,#1
        beq wake
        b normal
    wake:
        mov r0,r5
        mov r1,r9
        bl #{WAKE}
        b normal
    wait:
        movw r0,#0
        movt r0,#0x3b00
        str r0,[r5,#0x60]
        str r0,[r5,#0x64]
        str r0,[r5,#0x68]
        str r0,[r7,#0x1ac]
        mov r0,#1
        pop {{r4-r11,ip,pc}}
    inactive:
        movw ip,#0xb5f0
        ldrh r0,[r5,ip]
        movw r1,#0x102c
        cmp r0,r1
        movwne r1,#0x1c2c
        cmpne r0,r1
        bne normal
        movw ip,#0x1428
        ldr r7,[r5,ip]
        cmp r7,#0
        beq normal
        ldr r0,[r7,#0x370]
        cmp r0,#0
        bgt normal
        ldr r4,empty_ptr
        add r4,r4,pc
        mov r1,#15
        mov r0,#0
    retire:
        ldr r2,[r4]
        cmp r2,r5
        ldreq r2,[r4,#4]
        cmpeq r2,r7
        streq r0,[r4]
        streq r0,[r4,#12]
        add r4,r4,#16
        subs r1,r1,#1
        bne retire
    normal:
        mov r0,#0
        pop {{r4-r11,ip,pc}}
    got:
        .word 0x55545741
    stateptr:
        .word 0x55545742
    empty_ptr:
        .word 0x55545743
    tolerance:
        .word 0x46800000
    homes:
    '''
    code=link(LOGIC,src,[('add r4,r4,pc',0x55545743,POOL),
                         ('ldr r6,[pc,r6]',0x55545741,0x1bd454),
                         ('add r4,pc,r4',0x55545742,CTX)])
    return code+b''.join(x+pack('<I',YAW[i])for a in HOME for i,x in enumerate(a))

def wake():
    # Called only in the live small actor's slot-125 dispatch context.
    # Vtable slot 247 is the class's normal action-end transition. See
    # PreWater module/game.h and the Delex action handlers. The base
    # transition queues a new AI selection. If that request is absent
    # issue thinkRequest(self,0). Retry only while the first idle action
    # serial is unchanged and the AI request remains unconsumed or lost.
    src=f'''
        push {{r4-r8,lr}}
        mov r4,r0
        mov r5,r1
        ldr r7,[r5,#12]
        cmp r7,#255
        beq done
        movw ip,#0x7420
        ldrb r0,[r4,ip]
        cmp r0,#1
        bne done
        movw r8,#0x73e0
        add r8,r4,r8
        ldrb r0,[r8]
        cmp r0,#10
        bhs done
        cmp r7,#1
        bne check
        ldr ip,[r4]
        cmp ip,#0
        beq done
        ldr ip,[ip,#988]
        cmp ip,#0
        beq done
        mov r0,#255
        str r0,[r5,#12]
        mov r0,r4
        blx ip
        ldrh r0,[r8,#8]
        mov r7,#2
        orr r7,r7,r0,lsl #16
        str r7,[r5,#12]
        b request
    check:
        ldrh r1,[r8,#8]
        cmp r1,r7,lsr #16
        bne settled
        cmp r0,#0
        bne settled
        add r7,r7,#1
        str r7,[r5,#12]
        uxth r1,r7
        cmp r1,#50
        bhi settled
        cmp r1,#14
        cmpne r1,#50
        bne done
    request:
        movw ip,#0x72f0
        ldrb r0,[r4,ip]
        cmp r0,#0
        bne done
        ldr r6,got
        ldr r6,[pc,r6]
        ldr r6,[r6]
        mov r0,r4
        mov r1,#0
        {native(0x82510)}
        b done
    settled:
        mov r0,#255
        str r0,[r5,#12]
    done:
        pop {{r4-r8,pc}}
    got:
        .word 0x55545741
    '''
    return link(WAKE,src,[('ldr r6,[pc,r6]',0x55545741,0x1bd454)])

def edits():
    yield TICK,assemble(TICK,'push {r4-r11,ip,lr}'),assemble(TICK,f'b #{LOGIC}')
    yield DISPATCH,assemble(DISPATCH,f'bl #{TICK}'),assemble(DISPATCH,f'bl #{LOGIC+8}')
    for p,fn,limit in ((LOGIC,logic,WAKE),(WAKE,wake,0x171c00)):
        data=fn()
        assert p+len(data)<=limit
        yield p,bytes(len(data)),data

def module(raw):
    assert digest(raw)==V15 and up('<3I',raw,16)==(256,0,0x184000)
    assert POOL+15*16<=CTX and CTX+76<=sum(up('<3I',raw,52))==0x252000
    out=bytearray(raw)
    for p,old,new in edits():
        a=256+p
        assert len(new)==len(old) and out[a:a+len(old)]==old,hex(p)
        out[a:a+len(old)]=new
    out[160:192]=sha256(out[256:256+0x184000]).digest()
    return bytes(out)

def upgrade(data):
    for key,expected in INPUTS.items():
        if digest(data[key])!=expected:raise ValueError(f'Wrong v15 input for {key}')
    return {NS:module(data[NS]),QUEST:quest(data[QUEST])}
