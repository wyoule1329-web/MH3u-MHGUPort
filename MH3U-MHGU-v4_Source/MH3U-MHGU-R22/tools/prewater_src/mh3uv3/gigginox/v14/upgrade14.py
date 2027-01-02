"""Gigginox G2 v14, for the shipped v13 only. Quest 11162, game version 1.4."""
from arm import NS, assemble, native, digest
from struct import unpack_from as up, pack_into as put, pack
from hashlib import sha256
from arcpack import read,build
import xf
V13='1a03492509045b12f45c9fe7d9fad2c98311d550c63983dd669d0407bebae826'
BOSS='romfs/nativeNX/arc/enemy/em003_12.arc'
B13='62a58a9139179f05941529e018234b1b1e9d048e7d2a60b3be96abe88e67d439'
GIGGI='romfs/nativeNX/arc/enemy/ems044_12.arc'
G13='1daf92f8ed9b5064271f04d2e1cf539f84a75eb02cabfac4353e0e4912de68ba'
INPUTS={NS:V13,BOSS:B13,GIGGI:G13}
ESSENCE=539
ACTION=0x175bb4
OLD_DRIVER=0x17edb0
FIT=0x17ae00
EARLY=0x175b7c
LATE=0x178f1c
VISIBLE=0x173800
DRIVER=0x174000
LAND=0x174900
CTX=0x251f00

def replace(rows,i,d):
    rows[i]=(*rows[i][:2],bytes(d))

def boss(raw):
    assert digest(raw)==B13
    ver,rows=read(raw)
    assert ver==17 and len(rows)==672
    m=bytearray(rows[6][2])
    assert up('<4sH',m)==(b'MOD\0',0xd4)
    group,material,mesh=up('<3I',m,40)
    assert [up('<I',m,group+i*32)[0] for i in range(19)]==[*range(17),100,101]
    # Keep the 19-entry group table sorted. Group 101 has only one
    # disabled legacy mesh. Leave it disabled alongside the other
    # legacy alpha meshes, and give the solid body its own group.
    assert m[group+17*32+4:group+18*32]==m[group+18*32+4:group+19*32]
    put('<I',m,group+17*32,17)
    put('<I',m,group+18*32,100)
    counts=[]
    for j in range(up('<H',m,8)[0]):
        pos=mesh+48*j
        mode,_,word,flags=up('<HHII',m,pos)
        gp=word&4095
        if gp==101:
            assert j==24 and not flags&1
            put('<I',m,pos+4,(word&~4095)|100)
        if gp!=0:continue
        assert flags&1 and mode==0xefff and ((word>>12)&4095)==1
        counts.append(j)
        put('<I',m,pos+4,word|17)
    assert counts==[5,6,14,15,22,23,28]
    replace(rows,6,m)
    # The initial visible set and the runtime guards agree before the
    # first action. All six break/repair rows and both skins are intact.
    d=rows[7][2]
    obj=xf.parse(d)
    first=obj['mPartsVisibleGroupList']['mpArray'][0]['mPartsVisibleInfo']['mpArray']
    assert [(x['パーツ番号'],x['描画']) for x in first]==[(0,1),(100,1),(16,0)]
    first[0]['パーツ番号']=17
    replace(rows,7,xf.build(d,obj))
    return build(rows,6)

def giggi(raw):
    assert digest(raw)==G13
    ver,rows=read(raw)
    assert ver==17 and len(rows)==336
    for j in range(331,336):
        key,kind,data=rows[j]
        assert key.endswith('hagi_s%d_ems044_00'%(j-331)) and len(data)==346
        h=bytearray(data)
        # Private small monster only. Index zero is the unused block.
        # Give even that form a valid single-roll body table.
        assert h[5]==(255 if j==331 else 0) and all(b==255 for b in h[6:26])
        h[5]=0
        h[26:]=pack('<BBH',100,1,ESSENCE)+pack('<BBH',255,255,0)*79
        replace(rows,j,h)
    return build(rows,6)

def solid():
    # After both skin/hitzone updates. Keep the existing mask choice in
    # bit 0, but draw the primary body with bit 17. Restore alpha on the
    # two body materials only. Descriptor layout follows em024_01.c and
    # tools/mrl.py. CBMaterial.fTransparency is float 3, descriptor 2
    # for these two specific shaders. Never edit a nonmatching record.
    return assemble(VISIBLE,'''
        push {r4,r5,r6,lr}
        mov r4,r0
        ldr r1,[r4,#0x110]
        tst r1,#1
        orrne r1,r1,#0x20000
        biceq r1,r1,#0x20000
        str r1,[r4,#0x110]
        ldr r2,[r4,#0xfc]
        cmp r2,#6
        bne done
        ldr r5,[r4,#0xf8]
        cmp r5,#0
        beq done
        movw r3,#0x1428
        ldr r3,[r4,r3]
        cmp r3,#0
        beq done
        ldr r3,[r3,#0x370]
        cmp r3,#0
        ble done
        mov r6,#2
    mat:
        ldr r2,[r5],#4
        cmp r2,#0
        beq advance
        ldr r3,[r2,#0x94]
        cmp r3,#1
        blo advance
        cmp r3,#32
        bhi advance
        ldr r2,[r2,#0x34]
        cmp r2,#0
        beq advance
        ldr r3,[r2,#24]
        lsr r3,r3,#20
        cmp r3,#0x214
        bne advance
        ldr r2,[r2,#28]
        bic r2,r2,#15
        cmp r2,#0x1000
        blo advance
        ldr r3,[r2,#12]
        mov r0,#0
        movt r0,#0x3f80
        cmp r3,r0
        strne r0,[r2,#12]
    advance:
        subs r6,r6,#1
        bne mat
    done:
        ldr r1,[r4,#0x110]
        pop {r4,r5,r6,pc}
    ''')

def link(pc,source,symbols):
    b=bytearray(assemble(pc,source))
    for pattern,key,dest in symbols:
        pat=assemble(0,pattern)
        assert b.count(pat)==1
        off=b.index(pat)
        marker=pack('<I',key)
        assert b.count(marker)==1
        put('<I',b,b.index(marker),(dest-pc-off-8)&0xffffffff)
    return bytes(b)

def controller():
    # r4 = address of transient state. r5 boss, r6 main, r7 manager,
    # r8 room, r9 slot, r10 free, r11 live in room. No stale actor or
    # record values are ever dereferenced. First three words are identity
    # checks. +12 area, +16 motion latch, +20 remaining checks, +24 slots
    # in use before hatch, +28 missing, +32 requests left this pass,
    # +36 wait, +40 passes left, +44 path index, +48 origin, +60 yaw,
    # +64 current newborn slots, +68 record unit, +72 previous action.
    src=f'''
        push {{r4,r5,r6,r7,r8,r9,r10,r11,r12,lr}}
        sub sp,sp,#48
        ldr r4,stateptr
        add r4,pc,r4
        ldr r6,got
        ldr r6,[pc,r6]
        ldr r6,[r6]
        movw r0,#0x1fe0
        movt r0,#0x185
        ldr r7,[r6,r0]
        cmp r7,#0
        beq clear
        movw r0,#0x1054
        ldrb r8,[r5,r0]
        ldr r1,[sp,#56]
        ldr r0,[r4]
        cmp r0,r5
        ldreq r0,[r4,#4]
        cmpeq r0,r1
        ldreq r0,[r4,#8]
        cmpeq r0,r7
        ldreq r0,[r4,#12]
        cmpeq r0,r8
        add r0,r1,#0x100
        ldrh r2,[r0,#0xb6]
        ldreq r0,[r4,#68]
        cmpeq r0,r2
        bne reset
        movw r0,#0x73e8
        ldrh r2,[r5,r0]
        ldr r0,[r4,#72]
        sub r0,r2,r0
        uxth r0,r0
        cmp r0,#32
        bls known
        add r0,r1,#0x100
        ldrh r2,[r0,#0xb6]
    reset:
        str r5,[r4]
        str r1,[r4,#4]
        str r7,[r4,#8]
        str r8,[r4,#12]
        str r2,[r4,#68]
        mov r0,#0
        str r0,[r4,#16]
        str r0,[r4,#20]
        str r0,[r4,#64]
        movw r0,#0x73e8
        ldrh r2,[r5,r0]
    known:
        str r2,[r4,#72]
        movw r0,#0x7420
        ldrb r0,[r5,r0]
        cmp r0,#1
        bne no_owner
        cmp r8,#2
        blo no_owner
        cmp r8,#6
        bhi no_owner
        ldr r0,[r1,#0x370]
        cmp r0,#0
        bgt census
    no_owner:
        mov r0,#0
        str r0,[r4,#20]
        str r0,[r4,#64]
    census:
        mov r9,#0
        mov r10,#0
        mov r11,#0
        mov r0,#0
        str r0,[sp,#32]
    scan:
        mov r0,r7
        mov r1,r9
        {native(0x5ceb4)}
        str r0,[sp,#36]
        mov r1,#1
        lsl r1,r1,r9
        str r1,[sp,#40]
        cmp r0,#0
        beq vacant
        ldr r2,[sp,#32]
        orr r2,r2,r1
        str r2,[sp,#32]
        bl #{FIT}
        cmp r0,r8
        bne invalid
        add r11,r11,#1
        ldr r0,[r4,#20]
        cmp r0,#0
        beq advance
        ldr r0,[r4,#28]
        cmp r0,#0
        beq advance
        ldr r1,[sp,#40]
        ldr r2,[r4,#24]
        tst r2,r1
        bne advance
        orr r2,r2,r1
        str r2,[r4,#24]
        ldr r2,[r4,#64]
        orr r2,r2,r1
        str r2,[r4,#64]
        sub r0,r0,#1
        str r0,[r4,#28]
        ldr r0,[sp,#36]
        movw r2,#0x7420
        ldrb r2,[r0,r2]
        cmp r2,#1
        bleq #{LAND}
        b advance
    invalid:
        ldr r1,[sp,#40]
        ldr r2,[r4,#64]
        bic r2,r2,r1
        str r2,[r4,#64]
        b advance
    vacant:
        add r10,r10,#1
        ldr r2,[r4,#20]
        cmp r2,#0
        beq advance
        ldr r2,[r4,#64]
        tst r2,r1
        beq advance
        bic r2,r2,r1
        str r2,[r4,#64]
        ldr r2,[r4,#24]
        bic r2,r2,r1
        str r2,[r4,#24]
        ldr r2,[r4,#28]
        cmp r2,#3
        addlo r2,r2,#1
        str r2,[r4,#28]
    advance:
        add r9,r9,#1
        cmp r9,#10
        blo scan
        movw r0,#0x7420
        ldrb r0,[r5,r0]
        cmp r0,#1
        bne clear
        cmp r8,#2
        blo clear
        cmp r8,#6
        bhi clear
        ldr r9,[sp,#56]
        ldr r0,[r9,#0x370]
        cmp r0,#0
        ble clear
        mov r0,r5
        {native(0xb0a00)}
        movw r2,#0x20c
        cmp r0,r2
        moveq r1,#166
        moveq r2,#192
        beq sample
        movw r2,#0x401
        cmp r0,r2
        moveq r1,#208
        moveq r2,#234
        beq sample
        mov r0,#0
        str r0,[r4,#16]
        b service
    sample:
        ldr r3,[r4,#72]
        orr r0,r0,r3,lsl #16
        ldr r3,[r4,#16]
        cmp r3,r0
        beq service
        ldr r3,[r5,#0x500]
        vmov s0,r1
        vcvt.f32.u32 s0,s0
        vmov r1,s0
        cmp r3,r1
        blo service
        vmov s0,r2
        vcvt.f32.u32 s0,s0
        vmov r2,s0
        cmp r3,r2
        bhs service
        str r0,[r4,#16]
        cmp r11,#5
        bge service
        rsb r0,r11,#5
        cmp r0,#3
        movgt r0,#3
        str r0,[r4,#28]
        ldr r0,[sp,#32]
        str r0,[r4,#24]
        mov r0,#120
        str r0,[r4,#20]
        mov r0,#0
        str r0,[r4,#32]
        str r0,[r4,#36]
        str r0,[r4,#44]
        str r0,[r4,#64]
        mov r0,#3
        str r0,[r4,#40]
        ldr r0,[r9,#64]
        ldr r1,[r9,#68]
        ldr r2,[r9,#72]
        ldrh r3,[r9,#84]
        str r0,[r4,#48]
        str r1,[r4,#52]
        str r2,[r4,#56]
        str r3,[r4,#60]
    service:
        ldr r0,[r4,#20]
        cmp r0,#0
        beq finish
        sub r0,r0,#1
        str r0,[r4,#20]
        ldr r0,[r4,#36]
        cmp r0,#0
        subne r0,r0,#1
        strne r0,[r4,#36]
        bne finish
        ldr r0,[r4,#28]
        cmp r0,#0
        beq finish
        cmp r11,#5
        bge finish
        cmp r10,#0
        beq finish
        ldr r1,[r4,#32]
        cmp r1,#0
        bne request
        ldr r2,[r4,#40]
        cmp r2,#0
        beq finish
        sub r2,r2,#1
        str r2,[r4,#40]
        mov r1,r0
    request:
        sub r1,r1,#1
        str r1,[r4,#32]
        cmp r1,#0
        moveq r2,#29
        movne r2,#3
        str r2,[r4,#36]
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
        ldr r1,[r4,#68]
        movw r2,#0x102c
        {native(0x6a4d8)}
        b finish
    clear:
        mov r0,#0
        str r0,[r4]
        str r0,[r4,#16]
        str r0,[r4,#20]
        str r0,[r4,#64]
    finish:
        add sp,sp,#48
        pop {{r4,r5,r6,r7,r8,r9,r10,r11,r12,lr}}
        movw r2,#0xb624
        b #{ACTION+4}
    got:
        .word 0x55545741
    stateptr:
        .word 0x55545742
    '''
    return link(DRIVER,src,[('ldr r6,[pc,r6]',0x55545741,0x1bd454),
                            ('add r4,pc,r4',0x55545742,CTX)])

def landing():
    # A new, live Giggi in a formerly vacant slot. The three paths use
    # the posed mesh centers at ticks 177 and 219 at nominal boss size.
    # The ray is the same local terrain query used by the existing hatch
    # and gas effects. Leave the game's position alone if it misses.
    asm=assemble(LAND,f'''
        push {{r4,r5,r6,r7,r8,lr}}
        sub sp,sp,#160
        movw r1,#0x1428
        ldr r5,[r0,r1]
        ldr r0,[r4,#44]
        cmp r0,#3
        movhs r0,#0
        adr r7,paths
        add r7,r7,r0,lsl #3
        add r0,r0,#1
        str r0,[r4,#44]
        movw ip,#0x70e0
        movt ip,#0x212
        ldr r0,[r6,ip]
        cmp r0,#0
        beq end
        str r0,[sp,#24]
        ldr r0,[r4,#60]
        vmov s0,r0
        vcvt.f32.u32 s0,s0
        vldr s1,angle
        vmul.f32 s0,s0,s1
        vstr s0,[sp,#16]
        {native(0x13efde8)}
        vstr s0,[sp,#20]
        vldr s0,[sp,#16]
        {native(0x13efdf4)}
        vldr s1,[sp,#20]
        vldr s2,[r7]
        vldr s3,[r7,#4]
        vldr s4,[r4,#48]
        vldr s5,[r4,#56]
        vmla.f32 s4,s0,s2
        vmla.f32 s4,s1,s3
        vmla.f32 s5,s0,s3
        vmls.f32 s5,s1,s2
        vstr s4,[sp,#48]
        vstr s4,[sp,#64]
        vstr s5,[sp,#56]
        vstr s5,[sp,#72]
        vldr s0,[r4,#52]
        vldr s1,span
        vadd.f32 s2,s0,s1
        vsub.f32 s3,s0,s1
        vstr s2,[sp,#52]
        vstr s3,[sp,#68]
        mov r1,#0
        str r1,[sp,#36]
        str r1,[sp,#60]
        str r1,[sp,#76]
        add r1,sp,#36
        str r1,[sp]
        add r1,sp,#80
        str r1,[sp,#4]
        mov r1,#64
        str r1,[sp,#8]
        ldr r0,[sp,#24]
        add r1,sp,#48
        add r2,sp,#64
        mov r3,r8
        {native(0x183ad0)}
        ldrb r0,[sp,#36]
        cmp r0,#0
        beq end
        vldr s1,[sp,#52]
        vldr s2,[sp,#68]
        vcmp.f32 s0,s1
        vmrs APSR_nzcv,fpscr
        bhi end
        vcmp.f32 s0,s2
        vmrs APSR_nzcv,fpscr
        blo end
        ldr r0,[sp,#48]
        ldr r1,[sp,#56]
        str r0,[r5,#64]
        vstr s0,[r5,#68]
        str r1,[r5,#72]
    end:
        add sp,sp,#160
        pop {{r4,r5,r6,r7,r8,pc}}
    angle:
        .word 0x38c90fdb
    span:
        .word 0x43960000
    paths:
    ''')
    return asm+pack('<6f',67,794,579,349,-591,316)

def edits():
    # Two calls just after v12's existing skin decisions and one redirect
    # from the existing v13 frame callback. Keep the v13 size code as is.
    for p,actor in [(EARLY,'r5'),(LATE,'r4')]:
        original=assemble(p,f'ldr r1,[{actor},#0x110]; b #{p+16}; nop')
        yield p,original,assemble(p,f'mov r0,{actor}; bl #{VISIBLE}; b #{p+16}')
    yield ACTION,assemble(ACTION,f'b #{OLD_DRIVER}'),assemble(ACTION,f'b #{DRIVER}')
    for p,fn,limit in [(VISIBLE,solid,DRIVER),(DRIVER,controller,LAND),(LAND,landing,0x175b20)]:
        data=fn()
        assert p+len(data)<=limit
        yield p,bytes(len(data)),data

def module(raw):
    assert digest(raw)==V13 and up('<3I',raw,16)==(256,0,0x184000)
    assert 0x251e00<=CTX and CTX+76<=sum(up('<3I',raw,52))==0x252000
    out=bytearray(raw)
    for p,old,new in edits():
        a=256+p
        assert len(new)==len(old) and out[a:a+len(old)]==old,hex(p)
        out[a:a+len(old)]=new
    out[160:192]=sha256(out[256:256+0x184000]).digest()
    return bytes(out)

def upgrade(data):
    for key,expected in INPUTS.items():
        if digest(data[key])!=expected:raise ValueError(f'Wrong v13 input for {key}')
    return {NS:module(data[NS]),BOSS:boss(data[BOSS]),GIGGI:giggi(data[GIGGI])}
