"""Per-action collision requests for the seven em004 sweep retimes in v17."""
from arm import assemble,native
from upgrade15 import link
from struct import pack
SWEEP=0x172300
COPY=0x172700
CLEAR=0x172900
STATE=0x251f80
# Bank 2, two half-open windows in the shipped motion's frame coordinates.
# Cafe 47 uses [34,50), [84,108). Cafe 79 uses [24,52), [80,116).
FRONT={1:(38,57,89,107),11:(27,41,70,88),33:(31,42,65,88)}
# The tail has already folded beyond the last capsule in the final
# one or two retimed frames. Stop at the last covered sample.
BACK={2:(19,42,65,84),10:(27,57,71,88),34:(22,44,62,94),35:(22,44,62,94)}
def table():
    rows=[]
    for group,d in enumerate((FRONT,BACK)):
        for i,times in d.items():
            # GU record, leading and return HTS IDs, power, reaction types.
            cfg=(4,29,29,30,50,2,2) if not group else (62,4,14,25,40,1,2)
            rows.append(pack('<12B',i,*times,*cfg))
    return b''.join(rows)+bytes(12)

def sweep():
    # Entry on the existing quest, boss and record-filtered action path.
    # r5=self, r6=record. Keep v16's hatch driver in the chain. A private
    # action latch prevents repeats while a swing is held or in hit stop.
    # Only slot 1 is used. The serial check at the end protects newer hits.
    code=f'''
        push {{r4-r11,ip,lr}}
        mov r9,r6
        ldr r4,ctx
        add r4,pc,r4
        ldr r6,got
        ldr r6,[pc,r6]
        ldr r6,[r6]
        ldr r2,[r9,#0x370]
        cmp r2,#0
        ble invalidate
        movw r2,#0x1054
        ldrb r3,[r5,r2]
        sub r3,r3,#1
        cmp r3,#9
        bhi invalidate
        mov r0,r5
        {native(0xb0a00)}
        mov r8,r0
        lsr r0,r8,#8
        cmp r0,#2
        bne inactive
        uxtb r0,r8
        adr r7,rows
    find:
        ldrb r1,[r7]
        cmp r1,#0
        beq inactive
        cmp r0,r1
        addne r7,r7,#12
        bne find
        movw r0,#0x73e8
        ldrh r10,[r5,r0]
        ldr r0,[r4]
        cmp r0,r5
        ldreq r0,[r4,#4]
        cmpeq r0,r9
        ldreq r0,[r4,#8]
        cmpeq r0,r10
        ldreq r0,[r4,#12]
        cmpeq r0,r8
        beq phase
        bl stop
        str r5,[r4]
        str r9,[r4,#4]
        str r10,[r4,#8]
        str r8,[r4,#12]
        mov r0,#0
        str r0,[r4,#16]
    phase:
        ldr r1,[r5,#0x500]
        cmp r1,#0x43000000
        bhs outside
        vmov s0,r1
        vcvt.u32.f32 s0,s0
        vmov r11,s0
        ldrb r1,[r7,#1]
        cmp r11,r1
        blo outside
        ldrb r1,[r7,#2]
        cmp r11,r1
        movlo r10,#0
        blo active
        ldrb r1,[r7,#3]
        cmp r11,r1
        blo outside
        ldrb r1,[r7,#4]
        cmp r11,r1
        bhs outside
        mov r10,#1
    active:
        sub r11,r1,r11
        mov r1,#1
        lsl r1,r1,r10
        ldr r0,[r4,#16]
        tst r0,r1
        bne done
        orr r0,r0,r1
        str r0,[r4,#16]
        mov r0,#0
        str r0,[r4,#20]
        mov r0,r5
        mov r1,#1
        {native(0x7e048)}
        add r0,r7,r10
        ldrb r1,[r0,#6]
        ldrb r2,[r0,#8]
        ldrb r3,[r0,#10]
        strb r11,[r4,#28]
        strb r1,[r4,#29]
        strb r2,[r4,#30]
        strb r3,[r4,#31]
        str sp,[r4,#32]
        str r9,[r4,#24]
        mov r0,r5
        mov r1,#1
        ldrb r2,[r7,#5]
        mov r3,#0
        {native(0x7dc2c)}
        mov r0,#0
        str r0,[r4,#24]
        str r0,[r4,#32]
        movw r1,#0xa84
        ldrh r0,[r9,r1]
        add r0,r0,#1
        uxth r0,r0
        str r0,[r4,#20]
        b done
    inactive:
        bl stop
    invalidate:
        mov r0,#0
        str r0,[r4,#12]
        str r0,[r4,#20]
        b done
    outside:
        bl stop
    done:
        pop {{r4-r11,ip,lr}}
        b #0x170000
    stop:
        ldr r1,[r4,#20]
        cmp r1,#0
        bxeq lr
        mov r2,#0
        str r2,[r4,#20]
        ldr r0,[r4]
        cmp r0,r5
        ldreq r0,[r4,#4]
        cmpeq r0,r9
        bxne lr
        movw r2,#0xa84
        ldrh r0,[r9,r2]
        sub r1,r1,#1
        cmp r0,r1
        bxne lr
        mov r0,r5
        mov r1,#1
        movw ip,#0xe048
        movt ip,#7
        add ip,ip,r6
        bx ip
    ctx:
        .word 0x55545742
    got:
        .word 0x55545741
    rows:
    '''
    return link(SWEEP,code,[('ldr r6,[pc,r6]',0x55545741,0x1bd454),
                           ('add r4,pc,r4',0x55545742,STATE)])+table()

def override():
    # PreWater's frenzy_attack hook at 0x7dc98 sees the native working
    # copy at original SP+24 and the owner record at original SP+20.
    # Modify only an exact in-flight request from the sweep routine. Do
    # not edit the shared attack table. A missed match keeps the native
    # physical mouth/tail attack. Continue normal PreWater processing.
    return link(COPY,f'''
        push {{r0-r4,lr}}
        ldr r4,ctx
        add r4,pc,r4
        ldr r1,[r4,#24]
        cmp r1,#0
        beq end
        ldr r2,[r0,#52]
        cmp r1,r2
        bne end
        ldr r2,[r4,#32]
        add r3,r0,#32
        sub r2,r2,r3
        cmp r2,#56
        blo end
        cmp r2,#1024
        bhi end
        add r0,r0,#56
        ldrb r1,[r4,#29]
        cmp r1,#29
        ldreq r2,front
        ldrne r2,back
        ldr r3,[r0]
        cmp r3,r2
        bne end
        cmp r1,#29
        moveq r2,#16
        movne r2,#4
        ldrb r3,[r0,#25]
        cmp r2,r3
        bne end
        ldrb r2,[r4,#28]
        strh r2,[r0,#2]
        ldrb r2,[r4,#30]
        strh r2,[r0,#4]
        ldrb r2,[r4,#31]
        strh r2,[r0,#6]
        strb r1,[r0,#25]
        mov r2,#0
        str r2,[r4,#24]
    end:
        pop {{r0-r4,lr}}
        b #0x323e0
    ctx:
        .word 0x55545742
    front:
        .word 0x00160000
    back:
        .word 0x00180000
    ''',[('add r4,pc,r4',0x55545742,STATE)])

def reset():
    return link(CLEAR,'''
        ldr r1,ctx
        add r1,pc,r1
        mov r2,#0
        mov r3,#9
    loop:
        str r2,[r1],#4
        subs r3,r3,#1
        bne loop
        b #0x2d5c0
    ctx:
        .word 0x55545742
    ''',[('add r1,pc,r1',0x55545742,STATE)])

def attacks():
    for p,fn,end in ((SWEEP,sweep,COPY),(COPY,override,CLEAR),(CLEAR,reset,0x173800)):
        code=fn()
        assert p+len(code)<=end
        yield p,bytes(len(code)),code
    for p,kind,old,new in [(0x175bb4,'b',0x170000,SWEEP),(0x81ac,'bl',0x323e0,COPY),(0x171130,'b',0x2d5c0,CLEAR)]:
        yield p,assemble(p,f'{kind} #{old}'),assemble(p,f'{kind} #{new}')
