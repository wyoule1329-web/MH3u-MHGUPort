"""Gigginox G2 v12. Reuse the v8 two-way exchange and drive the actual albedo track."""
import hashlib
from struct import unpack_from as get, pack_into as put, pack
from zlib import crc32
from arm import START,NS,assemble,native,digest
V11='b722eadde76b5f4a4aa0fdc2f17f891b99cb982a2064032dd6af8e7ffc8a1f46'
BOSS='romfs/nativeNX/arc/enemy/em003_12.arc'
BOSS11='4bd7c555029e5bfd654e718f4c1bfd650193037f7c77d3609d16c4a90a667ea8'
END=0x180f40
NEXT=0x180f50
TRACK=0x178f88
ALBEDO=0xcd06f371
CALM=b'G2N'
RAGE=b'G2R'
LOG12=b'Gigginox v12 albedo %u, rage %u\0'

def namehash(s):
    return crc32(s)^0xffffffff

def animate(mrl):
    # The ordinary body and intact glands are rendered by m03. Its old
    # animation set has 5 constant-white clips. Replace them in their
    # existing allocation and keep the same first 5 action IDs.
    data=bytearray(mrl)
    off,=get('<I',data,24)
    row=get('<15I',data,off)
    assert row[1]==namehash(b'XfBA_A0__m03_blood')
    assert get('<II',data,row[13]+13*12+4)==(4,ALBEDO)
    assert get('<II',data,get('<I',data,off+120+52)[0]+13*12+4)==(1,ALBEDO)
    size,where=row[12],row[14]
    assert size==444 and get('<I',data,where)==(5,)
    seq=[]
    # MHGU one-based map numbers 1 (dark) and 4 (normal).
    for i,tex in enumerate((4,1,1,4,4)):
        pos=where+get('<I',data,where+4+4*i)[0]
        frames,flags,_,key=get('<4I',data,pos)
        seq.append((key,frames,flags&1,tex))
    assert [x[0] for x in seq[:3]]==[namehash(k) for k in (b'Angry_End',b'Angry_Start',b'Angry_Repeat')]
    # Private loops on the last playback slot. One stable texture for
    # every frame, including frame zero, independent of the host clip.
    seq.extend([(namehash(CALM),60,1,4),(namehash(RAGE),60,1,1)])
    buf=bytearray(4+4*len(seq))
    put('<I',buf,0,len(seq))
    for i,(key,frames,loop,tex) in enumerate(seq):
        p=len(buf)
        put('<I',buf,4+4*i,p)
        buf+=pack('<5I',frames,4|loop,0,key,p+20)
        buf+=pack('<IBBH4I',ALBEDO,3,2,0,0,tex,frames,tex)
    assert len(buf)<=size
    data[where:where+size]=buf.ljust(size,b'\0')
    put('<I',data,off+48,len(buf))
    return data

def update(rows):
    out=rows.copy()
    name,kind,d=rows[5]
    m=animate(d)
    # Keep the same image bytes. Avoid a collision with a cached em003_00
    # body map when the user has just fought or previewed normal Khezu.
    for index,suffix in ((0,'_gg12_dark_BM'),(3,'_gg12_calm_BM')):
        old,typ,raw=rows[index]
        key=name+suffix
        assert len(key)<64 and not any(k==key for k,_,_ in rows)
        assert [i for i,(_,_,v) in enumerate(rows) if old.encode()+b'\0' in v]==[5]
        a=get('<I',m,20)[0]+index*76+12
        assert m[a:a+64].rstrip(b'\0')==old.encode()
        put('<64s',m,a,key.encode())
        out[index]=(key,typ,raw)
    out[5]=(name,kind,bytes(m))
    return out

def make_code():
    # Entry and the v9 hitzone tail are unchanged. Only these two v11
    # regions are reused. No writes to the retired clutch material.
    src=f'''
        push {{r4,r5,r6,r7,r8,r9,r10,lr}}
        mov r4,r0
        mov r5,r1
        ldr r6,got
        ldr r6,[pc,r6]
        ldr r6,[r6]
        {native(0x8172c)}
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
        ldr r2,[r4,#0xfc]
        cmp r2,#2
        blo bare
        cmp r2,#16
        bhi bare
        ldr r10,[r4,#0xf8]
        cmp r10,#0
        beq bare
        ldr r7,[r10]
        ldr r8,[r10,#4]
        cmp r7,#0
        cmpne r8,#0
        beq mask
        ldr r0,[r7,#0x18]
        ldr r3,[r8,#0x18]
        ubfx r0,r0,#22,#8
        ubfx r3,r3,#22,#8
        cmp r0,#1
        cmpeq r3,#3
        beq pair
        cmp r0,#3
        cmpeq r3,#1
        beq pair
        ldr r2,[r7,#0x74]
        cmp r2,#0
        beq mask
        bic r1,r1,#1
        orr r1,r1,#0x10000
        b mask
    pair:
        str r1,[r4,#0x110]
        cmp r3,r9
        beq track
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
        b track
    bare:
        mov r10,#0
    mask:
        cmp r9,#1
        biceq r1,r1,#1
        orreq r1,r1,#0x10000
        str r1,[r4,#0x110]
        cmp r10,#0
        beq #{NEXT}
    track:
        ldr r10,[r4,#0xf8]
        ldr r7,[r4,#0xfc]
        add r7,r10,r7,lsl #2
        b #{TRACK}
    notify:
        adr r0,message
        mov r1,r9
        ldrb r2,[r5,#0x518]
        bl #0xec2c
        b #{NEXT}
    got:
        .word 0x55545741
    message:
    '''
    code=bytearray(assemble(START,src))
    pc=START+code.index(assemble(0,'ldr r6,[pc,r6]'))
    assert code[-4:]==pack('<I',0x55545741)
    put('<I',code,len(code)-4,0x1bd454-pc-8)
    notify=START+len(code)-24
    assert code[-24:-20]==assemble(notify,'add r0,pc,#16')
    code.extend(LOG12)
    assert len(code)<=END-START,len(code)
    # Locate the private animation by name, even if material order or
    # actor-side type tags differ. The frame counter runs freely between
    # changes. An expired/cleared slot is restarted on the next update.
    scan=assemble(TRACK,f'''
    scan:
        ldr r8,[r10],#4
        cmp r8,#0
        ldrne r0,[r8,#0x74]
        cmpne r0,#0
        beq step
        cmp r9,#1
        adreq r1,dark
        adrne r1,pale
        {native(0xb0bb0c)}
        cmp r0,#0
        blt step
        ldrh r1,[r8,#0x68]
        cmp r0,r1
        beq #{NEXT}
        mov r2,r0
        mov r0,r8
        mov r1,#3
        {native(0xb0cab0)}
        b #{notify}
    step:
        cmp r10,r7
        blo scan
        b #{NEXT}
    dark:
        .asciz "{RAGE.decode()}"
    pale:
        .asciz "{CALM.decode()}"
    ''')
    assert TRACK+len(scan)<=0x179000,len(scan)
    return bytes(code).ljust(END-START,b'\0'),scan.ljust(0x179000-TRACK,b'\0')

def patch(module):
    if digest(module)!=V11:raise ValueError('Expected the v11 module')
    out=bytearray(module)
    assert get('<3I',module,16)==(256,0,0x184000)
    core,scan=make_code()
    out[256+START:256+END]=core
    out[256+TRACK:256+0x179000]=scan
    out[160:192]=hashlib.sha256(out[256:256+0x184000]).digest()
    return bytes(out)
