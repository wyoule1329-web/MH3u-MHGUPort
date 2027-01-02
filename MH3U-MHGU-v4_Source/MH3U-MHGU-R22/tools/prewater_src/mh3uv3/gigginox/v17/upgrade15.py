"""v15. Hatch from independent quest inhabitants. MHGU 1.4, quest 11162."""
from arm import NS, assemble, native, digest
from struct import unpack_from as up, pack_into as put, pack
from hashlib import sha256
from arcpack import read,build

BOSS='romfs/nativeNX/arc/enemy/em003_12.arc'
GIGGI='romfs/nativeNX/arc/enemy/ems044_12.arc'
QUEST='romfs/nativeNX/loc/arc/quest/q0011162.arc'
V14='d58fea54980a920ad14747f49ba0211bd60ccad058ffbe6a250da971085a6dd1'
INPUTS={NS:V14,QUEST:'b50428379d6e573f1e393a87c552eef85c73a9e4b1159e79003fc94941fa87c1',
        BOSS:'d695ec6e56505522358ea6f6b8fa66f6c1ad93bf39b4db40571df7e7b205996c',
        GIGGI:'a9a435f0bf726d6439cf8535d32fcd147375febb291cc647c7d3594c5a9073d5'}
ACTION,OLD_DRIVER,LAND,FIT=0x175bb4,0x174000,0x174900,0x17ae00
CTX,POOL=0x251f00,0x251e00
DRIVER,TICK,BEFORE,INIT=0x170000,0x170800,0x171000,0x171100
# Ground placements from the project's Tundra small monster lists.
# Fractional X/Z offsets mark these new starts even if the pack group
# is normalized at load. No other quest entry has these coordinates.
SPOTS=[
 [(-400,-1.509,700),(200,4.297,1200),(-1200,-1.553,-300)],
 [(-200,6.016,-200),(500,6.024,-700),(200,6.628,1800)],
 [(800,54,-100),(1200,54,500),(1500,54,300)],
 [(200,14.315,400),(100,14.192,-500),(-400,14.214,400)],
 [(-400,15.127,-100),(-500,15.033,100),(100,14.600,-500)]]
HOME=[[pack('<3f',x+.25,y,z+.75) for x,y,z in room] for room in SPOTS]

def quest(raw):
    assert digest(raw)==INPUTS[QUEST]
    v,rows=read(raw)
    assert v==17 and len(rows)==20
    d=rows[1][2]
    assert len(d)==720 and d[:8]==b'esl\0\x02\0\0\0'
    out=bytearray(d[:64])
    for room,off in enumerate(up('<14I',d,8),1):
        if not off:continue
        assert d[off:off+4]==b'ESD\0' and up('<H',d,off+8)==(2,)
        put('<I',out,4+room*4,len(out))
        p=len(out)
        out+=d[off:off+82]
        if 2<=room<=6:
            put('<H',out,p+8,5)
            for i,xyz in enumerate(HOME[room-2]):
                # Same stock host, initial mode and count as the two
                # working area-6 Giggi. One unique tag per hatch path.
                row=bytearray(d[484:520])
                assert up('<H',row)==(0x102c,) and row[4:6]==bytes((255,6))
                row[4:6]=bytes((7+i,room))
                row[12:24]=xyz
                put('<H',row,28,(39429+i*21845)%65536)
                out+=row
    assert len(out)==1260
    rows[1]=(*rows[1][:2],bytes(out))
    return build(rows,6)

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
    # Run after the v14 visibility / hitzone logic. Latch once per
    # laying motion. Credits remain usable across the move boundary.
    # Only retain actor addresses for comparisons. Current pointers
    # always come from the live callback or enemyAt.
    src=f'''
        push {{r4-r11,ip,lr}}
        mov r9,r6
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
        ldr r0,[r9,#0x370]
        cmp r0,#0
        ble clear
        movw r0,#0x1054
        ldrb r8,[r5,r0]
        movw r0,#0x73e8
        ldrh r10,[r5,r0]
        add r0,r9,#0x100
        ldrh r11,[r0,#0xb6]
        ldr r0,[r4]
        cmp r0,r5
        ldreq r0,[r4,#4]
        cmpeq r0,r9
        ldreq r0,[r4,#8]
        cmpeq r0,r7
        ldreq r0,[r4,#68]
        cmpeq r0,r11
        bne reset
        ldr r0,[r4,#72]
        sub r0,r10,r0
        uxth r0,r0
        cmp r0,#128
        bhi reset
        ldr r0,[r4,#12]
        cmp r0,r8
        beq same
        b new_area
    reset:
        str r5,[r4]
        str r9,[r4,#4]
        str r7,[r4,#8]
        str r11,[r4,#68]
    new_area:
        str r8,[r4,#12]
        mov r0,#0
        str r0,[r4,#16]
        str r0,[r4,#20]
        str r0,[r4,#24]
    same:
        str r10,[r4,#72]
        ldr r0,[r4,#20]
        cmp r0,#0
        subne r0,r0,#1
        str r0,[r4,#20]
        cmp r8,#2
        blo done
        cmp r8,#6
        bhi done
        mov r0,r5
        {native(0xb0a00)}
        movw r1,#0x20c
        cmp r0,r1
        moveq r1,#177
        beq sample
        movw r1,#0x401
        cmp r0,r1
        moveq r1,#219
        beq sample
        mov r0,#0
        str r0,[r4,#16]
        b census
    sample:
        ldr r2,[r4,#16]
        cmp r0,r2
        beq census
        ldr r3,[r5,#0x500]
        vmov s0,r1
        vcvt.f32.u32 s0,s0
        vmov r1,s0
        cmp r3,r1
        blo crossing
        movw r2,#0
        movt r2,#0x4380
        cmp r3,r2
        blo trigger
    crossing:
        movw r2,#0xb624
        ldr r2,[r5,r2]
        cmp r2,#0
        beq census
        mov r10,r0
        mov r0,r5
        mov r1,#0
        mov r2,#0
        vmov s1,r1
        {native(0xb0a24)}
        cmp r0,#0
        beq census
        mov r0,r10
    trigger:
        str r0,[r4,#16]
        mov r0,#120
        str r0,[r4,#20]
        mov r0,#7
        str r0,[r4,#24]
        ldr r0,[r9,#64]
        ldr r1,[r9,#68]
        ldr r2,[r9,#72]
        ldrh r3,[r9,#84]
        str r0,[r4,#48]
        str r1,[r4,#52]
        str r2,[r4,#56]
        str r3,[r4,#60]
    census:
        mov r10,#0
    scan:
        mov r0,r7
        mov r1,r10
        {native(0x5ceb4)}
        cmp r0,#0
        blne #{TICK}
        add r10,r10,#1
        cmp r10,#10
        blo scan
        b done
    clear:
        mov r0,#0
        str r0,[r4]
        str r0,[r4,#16]
        str r0,[r4,#20]
        str r0,[r4,#24]
    done:
        pop {{r4-r11,ip,lr}}
        movw r2,#0xb624
        b #{ACTION+4}
    got:
        .word 0x55545741
    stateptr:
        .word 0x55545742
    '''
    return link(DRIVER,src,[('ldr r6,[pc,r6]',0x55545741,0x1bd454),
                            ('add r4,pc,r4',0x55545742,CTX)])

def tick():
    # Shared by the quest's dispatch, boss observer, and post-parts hook.
    # A room has exactly one record per reserved group. The small
    # record's group is +5ce4. Also match unique initial X/Z pairs for
    # hosts that clear that field. Never retain or follow an old pointer.
    # State for each (area, path) = actor, record, unit, released|serial.
    src=f'''
        push {{r4-r11,ip,lr}}
        mov r5,r0
        bl #{FIT}
        cmp r0,#0
        bne eligible
        ldr r4,empty_ptr
        add r4,r4,pc
        mov r1,#15
    retire:
        ldr r2,[r4]
        cmp r2,r5
        streq r0,[r4]
        add r4,r4,#16
        subs r1,r1,#1
        bne retire
        b normal
    eligible:
        mov r8,r0
        movw r1,#0x1428
        ldr r7,[r5,r1]
        ldr r4,stateptr
        add r4,pc,r4
        sub r1,r8,#2
        add r1,r1,r1,lsl #1
        sub r9,r4,#256
        add r9,r9,r1,lsl #4
        adr r10,homes
        add r10,r10,r1,lsl #3
        add r10,r10,r1,lsl #2
        add ip,r7,#0x100
        ldrh r11,[ip,#0xb6]
        movw ip,#0x73e8
        ldrh r6,[r5,ip]
        mov r2,#0
    identity:
        add ip,r9,r2,lsl #4
        ldr r0,[ip]
        cmp r0,r5
        ldreq r0,[ip,#4]
        cmpeq r0,r7
        ldreq r0,[ip,#8]
        cmpeq r0,r11
        beq known
        add r2,r2,#1
        cmp r2,#3
        blo identity
        b classify
    known:
        ldr r0,[ip,#12]
        tst r0,#0x10000
        beq found
        sub r1,r6,r0
        uxth r1,r1
        cmp r1,#512
        bhi forget
        orr r6,r6,#0x10000
        str r6,[ip,#12]
        b normal
    forget:
        mov r0,#0
        str r0,[ip]
    classify:
        ldr r0,[r7,#64]
        ldr r1,[r7,#72]
        mov r2,#0
    marker:
        add ip,r10,r2,lsl #3
        ldr r3,[ip,r2,lsl #2]
        cmp r3,r0
        addeq ip,ip,#8
        ldreq r3,[ip,r2,lsl #2]
        cmpeq r3,r1
        beq register
        add r2,r2,#1
        cmp r2,#3
        blo marker
        movw ip,#0x5ce4
        ldrb r2,[r7,ip]
        sub r2,r2,#7
        cmp r2,#2
        bhi normal
    register:
        add ip,r9,r2,lsl #4
        str r5,[ip]
        str r7,[ip,#4]
        str r11,[ip,#8]
        str r6,[ip,#12]
    found:
        add r10,r10,r2,lsl #3
        add r10,r10,r2,lsl #2
        mov r0,#0
        str r0,[r7,#16]
        str r0,[r7,#20]
        str r0,[r7,#24]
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
        orr r6,r6,#0x10000
        str r6,[ip,#12]
        str r2,[r4,#44]
        ldm r10,{{r0,r1,r2}}
        add r3,r7,#64
        stm r3,{{r0,r1,r2}}
        ldr r6,got
        ldr r6,[pc,r6]
        ldr r6,[r6]
        mov r0,r5
        bl #{LAND}
        b normal
    wait:
        ldr r0,[r10]
        movw r1,#0
        movt r1,#0xc416
        ldr r2,[r10,#8]
        add r3,r7,#64
        stm r3,{{r0,r1,r2}}
        movw r0,#0
        movt r0,#0x3b00
        str r0,[r5,#0x60]
        str r0,[r5,#0x64]
        str r0,[r5,#0x68]
        str r0,[r7,#0x1ac]
        mov r0,#1
        pop {{r4-r11,ip,pc}}
    normal:
        mov r0,#0
        pop {{r4-r11,ip,pc}}
    got:
        .word 0x55545741
    stateptr:
        .word 0x55545742
    empty_ptr:
        .word 0x55545743
    homes:
    '''
    return link(TICK,src,[('add r4,r4,pc',0x55545743,POOL),('ldr r6,[pc,r6]',0x55545741,0x1bd454),
                          ('add r4,pc,r4',0x55545742,CTX)])+b''.join(sum(HOME,[]))

def before():
    # PreWater's frenzy_act on MHGU 1.4. Its MID_EXIT skips slot 125.
    # A waiting reserve has no attack. Routes every other dispatch to
    # the existing handler. Does not depend on Gigginox being updated
    # before or after the quest's small monsters.
    return assemble(BEFORE,f'''
        ldr r1,[r0,#16]
        cmp r1,#0
        beq chain
        movw r2,#0xb5f0
        ldrh r2,[r1,r2]
        movw r3,#0x102c
        cmp r2,r3
        movwne r3,#0x1c2c
        cmpne r2,r3
        bne chain
        push {{r4,lr}}
        mov r4,r0
        bl #0x108c0
        movw r1,#11162
        cmp r0,r1
        bne resume
        ldr r0,[r4,#16]
        bl #{TICK}
        cmp r0,#0
        popne {{r4,pc}}
    resume:
        mov r0,r4
        pop {{r4,lr}}
    chain:
        b #0x3064c
    ''')

def init():
    # This is the every-quest callback used by wystone_quest_start.
    # Reset only our own transient table and controller before chaining.
    return link(INIT,'''
        ldr r1,poolptr
        add r1,pc,r1
        mov r2,#0
        mov r3,#60
    erase:
        str r2,[r1],#4
        subs r3,r3,#1
        bne erase
        add r1,r1,#16
        mov r3,#19
    reset:
        str r2,[r1],#4
        subs r3,r3,#1
        bne reset
        b #0x2d5c0
    poolptr:
        .word 0x55545743
    ''',[('add r1,pc,r1',0x55545743,POOL)])

def edits():
    yield 0x8594,assemble(0x8594,'bl #0x2d5c0'),assemble(0x8594,f'bl #{INIT}')
    yield ACTION,assemble(ACTION,f'b #{OLD_DRIVER}'),assemble(ACTION,f'b #{DRIVER}')
    yield 0x7d84,assemble(0x7d84,'bl #0x3064c'),assemble(0x7d84,f'bl #{BEFORE}')
    yield 0x17add8,assemble(0x17add8,f'bl #{FIT}'),assemble(0x17add8,f'bl #{TICK}')
    for p,fn,limit in [(DRIVER,controller,TICK),(TICK,tick,BEFORE),(BEFORE,before,INIT),(INIT,init,0x171200)]:
        data=fn()
        assert p+len(data)<=limit
        yield p,bytes(len(data)),data

def module(raw):
    assert digest(raw)==V14 and up('<3I',raw,16)==(256,0,0x184000)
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
        if digest(data[key])!=expected:raise ValueError(f'Wrong v14 input for {key}')
    return {NS:module(data[NS]),QUEST:quest(data[QUEST])}
