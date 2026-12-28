"""G2 Tundra Giggi. An actor size correction and two native small-monster calls."""
from arm import NS,assemble,native,digest
from struct import pack_into,unpack_from
from hashlib import sha256

V12='ff2bd8e2d357fed0986aba667eaa0b5f6f840d6eebbab000fc6acf014c02b8c2'
BOSS='romfs/nativeNX/arc/enemy/em003_12.arc'
B12='62a58a9139179f05941529e018234b1b1e9d048e7d2a60b3be96abe88e67d439'
GIGGI='romfs/nativeNX/arc/enemy/ems044_12.arc'
G12='1daf92f8ed9b5064271f04d2e1cf539f84a75eb02cabfac4353e0e4912de68ba'
ACTION=0x175bb4
AFTER=0x178eec
DRIVER=0x17edb0
SMALL=0x17adb0
FIT=SMALL+0x50
NEXT=0x178d80
SCALE=0.78125

def small():
    # Arrive from the post-parts dispatcher after the ordinary handlers.
    # r4 = actor, r5 = prior handler result, r1 = actor ID. The first
    # comparison at AFTER still belongs to v12 (only non-boss IDs arrive).
    start=assemble(SMALL,f'''
        movw r2,#0x102c
        cmp r1,r2
        movwne r2,#0x1c2c
        cmpne r1,r2
        bne #{NEXT}
        bl #0x108c0
        movw r1,#11162
        cmp r0,r1
        bne #{NEXT}
        mov r0,r4
        bl #{FIT}
        b #{NEXT}
    ''')
    # Input r0 = a current actor in quest 11162. Return its area when it
    # is a live Giggi. No pointers are saved. Size is an absolute value,
    # independent of a previous growth multiplier. The three components
    # of the model scale use the same value as the physical scale product.
    code=assemble(FIT,f'''
        movw r2,#0xb5f0
        ldrh r1,[r0,r2]
        movw r2,#0x102c
        cmp r1,r2
        movwne r2,#0x1c2c
        cmpne r1,r2
        bne ignore
        movw r2,#0x1054
        ldrb r3,[r0,r2]
        cmp r3,#2
        blo ignore
        cmp r3,#6
        bhi ignore
        movw r2,#0x1428
        ldr r2,[r0,r2]
        cmp r2,#0
        beq ignore
        ldr r1,[r2,#0x370]
        cmp r1,#0
        ble ignore
        mov r1,#0
        movt r1,#0x3f48
        str r1,[r2,#0x1ac]
        str r1,[r0,#0x60]
        str r1,[r0,#0x64]
        str r1,[r0,#0x68]
        mov r1,#0
        movt r1,#0x3f80
        str r1,[r2,#0x1b0]
        mov r0,r3
        bx lr
    ignore:
        mov r0,#0
        bx lr
    ''')
    assert SMALL+len(start)<=FIT and FIT+len(code)<=0x17b000
    return start.ljust(FIT-SMALL,b'\0')+code

def driver():
    # Existing v12 action callback has verified quest, boss and record.
    # r4 = saved frame, r5 = self, r6 = record. Original dispatch resumes
    # at ACTION+4 including the existing effect-list check. No dependency
    # on the availability, culling or lifetime of that effect list.
    src=f'''
        push {{r4,r5,r6,r7,r8,r9,r10,r11,r12,lr}}
        ldr r6,got
        ldr r6,[pc,r6]
        ldr r6,[r6]
        movw r0,#0x1fe0
        movt r0,#0x185
        ldr r7,[r6,r0]
        cmp r7,#0
        beq finish
        movw r0,#0x1054
        ldrb r8,[r5,r0]
        mov r9,#0
        mov r10,#0
        mov r11,#5
    scan:
        mov r0,r7
        mov r1,r9
        {native(0x5ceb4)}
        cmp r0,#0
        addeq r10,r10,#1
        beq advance
        bl #{FIT}
        cmp r0,r8
        subeq r11,r11,#1
    advance:
        add r9,r9,#1
        cmp r9,#10
        blo scan
        cmp r8,#2
        blo finish
        cmp r8,#6
        bhi finish
        cmp r11,#0
        ble finish
        cmp r10,#0
        beq finish
        movw r0,#0x7420
        ldrb r0,[r5,r0]
        cmp r0,#1
        bne finish
        ldr r4,[sp,#8]
        ldr r0,[r4,#0x370]
        cmp r0,#0
        ble finish
        mov r0,r5
        {native(0xb0a00)}
        movw r1,#0x20c
        cmp r0,r1
        moveq r0,#180
        beq crossing
        movw r1,#0x401
        cmp r0,r1
        bne finish
        mov r0,#222
    crossing:
        vmov s0,r0
        vcvt.f32.u32 s0,s0
        mov r0,r5
        mov r1,#0
        mov r2,#0
        vmov s1,r1
        {native(0xb0a24)}
        cmp r0,#0
        beq finish
        cmp r10,r11
        movgt r10,r11
        cmp r10,#3
        movgt r10,#3
        add r9,r4,#0x100
        ldrh r9,[r9,#0xb6]
        sub sp,sp,#32
    hatch:
        str r8,[sp]
        mov r0,#255
        str r0,[sp,#4]
        str r0,[sp,#20]
        mov r0,#1
        str r0,[sp,#8]
        mov r0,#2
        str r0,[sp,#12]
        mov r0,#9
        str r0,[sp,#16]
        mov r3,#0
        str r3,[sp,#24]
        str r3,[sp,#28]
        mov r0,r7
        mov r1,r9
        movw r2,#0x102c
        {native(0x6a4d8)}
        subs r10,r10,#1
        bne hatch
        add sp,sp,#32
    finish:
        pop {{r4,r5,r6,r7,r8,r9,r10,r11,r12,lr}}
        movw r2,#0xb624
        b #{ACTION+4}
    got:
        .word 0x55545741
    '''
    out=bytearray(assemble(DRIVER,src))
    assert DRIVER+len(out)<=0x17f000
    ref=DRIVER+out.index(assemble(0,'ldr r6,[pc,r6]'))
    assert unpack_from('<I',out,len(out)-4)==(0x55545741,)
    pack_into('<I',out,len(out)-4,0x1bd454-ref-8)
    return bytes(out)

def blocks():
    return [(SMALL,small()),(DRIVER,driver()),(ACTION,assemble(ACTION,f'b #{DRIVER}')),
            (AFTER,assemble(AFTER,f'bne #{SMALL}'))]

def patch(old):
    if digest(old)!=V12:raise ValueError('Expected the original v12 module.')
    assert unpack_from('<3I',old,16)==(256,0,0x184000)
    out=bytearray(old)
    for pc,data in blocks():
        index=pc+256
        expect={ACTION:'movw r2,#0xb624',AFTER:'bne #0x178d80'}
        previous=assemble(pc,expect[pc]) if pc in expect else bytes(len(data))
        assert len(data)==len(previous) and old[index:index+len(data)]==previous
        out[index:index+len(data)]=data
    out[160:192]=sha256(out[256:256+0x184000]).digest()
    return bytes(out)
