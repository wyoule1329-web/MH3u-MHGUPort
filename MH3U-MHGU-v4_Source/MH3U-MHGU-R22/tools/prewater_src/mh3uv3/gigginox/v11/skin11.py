"""v11. Use a stable source material for each skin and a model-owned backup."""
from rage8 import START,NS,LOG,digest,assemble,native
from struct import pack,pack_into,unpack_from
from hashlib import sha256

V10='9d4a598b1973c7b6a3a7e3663f364b19c2bd1b4c02a436516afd33a95e166209'
END=0x180f40
NEXT=0x180f50
BACKUP=0x178f88
MSG=b'Gigginox v11 material %u, rage %u\0' 
BOSS10='4bd7c555029e5bfd654e718f4c1bfd650193037f7c77d3609d16c4a90a667ea8'

def routine11():
    # Entry is unchanged from v8. Both callers already filter the actor,
    # quest and null record. r4=self, r5=record, r6=main, r7=dark source,
    # r8=current body, r9=desired kind, r10=material pointer array.
    # Use the known private MOD layout. Runtime material metadata flags
    # are not a reliable way to decide whether to make the swap.
    setup='''
        push {r4,r5,r6,r7,r8,r9,r10,lr}
        mov r4,r0
        mov r5,r1
        ldr r2,[r4,#0xfc]
        cmp r2,#2
        blo fallback
        cmp r2,#16
        bhi fallback
        ldr r10,[r4,#0xf8]
        cmp r10,#0
        beq fallback
        ldr r7,[r10]
        ldr r8,[r10,#4]
        mov r3,#0
        cmp r2,#6
        ldrhs r3,[r10,#20]
        cmp r7,#0
        cmpne r8,#0
        beq fallback
        cmp r3,#0
        moveq r10,#0
        ldr r3,[r7,#0x18]
        ubfx r3,r3,#22,#8
        cmp r3,#3
        ldreq r3,[r8,#0x18]
        ubfxeq r3,r3,#22,#8
        cmpeq r3,#1
        moveq r10,#0
        ldr r6,got
        ldr r6,[pc,r6]
        ldr r6,[r6]
        mov r0,r4
    '''
    # Reuse the v8 level / positive timer decision. v9 consumes the exact
    # same r9 via its selected path, even when the binding is already right.
    choose=f'''
        mov r9,#3
        ldr r2,[r5,#0x370]
        cmp r2,#0
        ble show
        cmp r0,#0
        movne r9,#1
        bne show
        ldrb r2,[r5,#0x518]
        cmp r2,#0
        bne show
        ldr r2,[r5,#0x514]
        cmp r2,#0x800000
        blo show
        movw r3,#0xa000
        movt r3,#0x470c
        cmp r2,r3
        movlo r9,#1
    show:
        ldr r1,[r4,#0x110]
        bic r1,r1,#0x10000
        orr r1,r1,#1
        str r1,[r4,#0x110]
        cmp r10,#0
        beq #{BACKUP}
        cmp r9,#1
        bne normal
    '''
    # Slot 5 is the retired clutch material. No mesh in v10 uses it. The
    # fight's rendered clutch has used tiles on both skins since v6.
    # Retain normal BEFORE replacing slot 1. Slot 0 remains permanently
    # dark, so even a host group reset cannot expose the pale body in rage.
    # Setter releases the old slot and retains its replacement. No private
    # refcounts, global saved addresses or per-frame exchanges are needed.
    switch=f'''
        cmp r8,r7
        beq done
        ldr r1,[r10,#20]
        cmp r1,r8
        beq dark
        mov r0,r4
        mov r1,r8
        mov r2,#5
        {native(0x890ae8)}
        ldr r1,[r10,#20]
        cmp r1,r8
        bne done
    dark:
        mov r1,r7
        b bind
    normal:
        cmp r8,r7
        bne done
        ldr r1,[r10,#20]
        cmp r1,r7
        beq done
    bind:
        mov r0,r4
        mov r2,#1
        {native(0x890ae8)}
        adr r0,message
        mov r1,r9
        ldrb r2,[r5,#0x518]
        bl #0xec2c
    done:
        b #{NEXT}
    fallback:
        ldrb r2,[r5,#0x518]
        ldr r1,[r4,#0x110]
        bic r1,r1,#0x10000
        bic r1,r1,#1
        cmp r2,#1
        orreq r1,r1,#0x10000
        orrne r1,r1,#1
        b #{END}
    got:
        .word 0x55545741
    message:
    '''
    code=bytearray(assemble(START,setup+native(0x8172c)+'\n'+choose+switch))
    pc=START+code.index(assemble(0,'ldr r6,[pc,r6]'))
    assert code[-4:]==pack('<I',0x55545741)
    pack_into('<I',code,len(code)-4,0x1bd454-pc-8)
    code.extend(MSG)
    assert len(code)<=END-START,len(code)
    return bytes(code).ljust(END-START,b'\0')

def alternate():
    # Lean tables may omit the retired resource. Keep the v8 two-material
    # exchange there instead of relying on group bits alone.
    code=assemble(BACKUP,f"""
        cmp r7,r8
        beq #{NEXT}
        ldr r1,[r7,#0x18]
        ubfx r1,r1,#22,#8
        cmp r1,r9
        bne #{NEXT}
        mov r0,r8
        {native(0xb04a90)}
        mov r0,r4
        mov r1,r7
        mov r2,#1
        {native(0x890ae8)}
        mov r0,r4
        mov r1,r8
        mov r2,#0
        {native(0x890ae8)}
        mov r0,r8
        ldr ip,[r0]
        ldr ip,[ip,#0x18]
        blx ip
        b #{NEXT}
    """)
    assert BACKUP+len(code)<=0x179000
    return code

def patch11(original):
    if digest(original)!=V10:raise ValueError('Expected the released v9/v10 module.')
    assert unpack_from('<3I',original,16)==(256,0,0x184000)
    assert original[END+256:NEXT+256]==assemble(END,'str r1,[r4,#0x110];mov r9,#3;tst r1,#0x10000;movne r9,#1')
    out=bytearray(original)
    out[256+START:256+END]=routine11()
    alt=alternate()
    assert not any(out[256+BACKUP:256+BACKUP+len(alt)])
    out[256+BACKUP:256+BACKUP+len(alt)]=alt
    out[160:192]=sha256(out[256:0x184100]).digest()
    return bytes(out)
