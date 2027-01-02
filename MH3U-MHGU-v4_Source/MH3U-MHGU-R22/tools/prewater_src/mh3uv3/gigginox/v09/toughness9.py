"""Gigginox v9. Couple per-actor damage rows to the selected v8 skin."""
import struct, hashlib, zlib
from struct import unpack_from as unpack
from rage8 import assemble, NS, BOSS, V7, digest

V8='61f47152a7eed68fcdbd3000af75fd45835eaec1403c7501438c2f09f0d910b1'
STATUS='625ea3bacf46a78dc68d77818375ea892e80a8745c596142776b7f09ea45cc58'
NORMAL=208
RAGE=304
# The port maps GU rows to 3U rows in this order. Hitzones come from
# bodydata +6. Damage reactions and breaks use a different field at +8.
ORDER=(0,1,3,5,6,4)
CHANGE=(0,1,4)
DATA=0x178f40
CODE=0x180f40
EXIT=0x180ef0

def status_file():
    from wii import cafe, em
    (_,_,record),=cafe(em(4),lambda n,t:n==r'enemy\em004\em_status00')
    if digest(record)!=STATUS: raise ValueError('Unexpected MH3U regular Gigginox status resource')
    return record

def component(boss,idx,suffix):
    name,_,size,ds,offset=unpack('<64s4I',boss,12+80*idx)
    assert name.rstrip(b'\0').endswith(suffix)
    raw=zlib.decompress(boss[offset:offset+size])
    assert len(raw)==ds&0x1fffffff
    return raw

def rows(boss,status):
    if digest(boss)!=V7[BOSS] or digest(status)!=STATUS:
        raise ValueError('Expected the stock v7/v8 Gigginox archive and MH3U em004 status resource')
    tune=component(boss,654,b'_dttune')
    coll=component(boss,651,b'_bodydata')
    count=unpack('<I',coll,8)[0]
    parts=[unpack('<HH',coll,16+i*44+6) for i in range(count)]
    assert [i for i,p in enumerate(parts) if p==(0,6)]==[1,2]
    assert [i for i,p in enumerate(parts) if p==(1,6)]==[3,4]
    assert [i for i,p in enumerate(parts) if p==(4,7)]==[26,27,28]
    normal=[tune[140+10*i:150+10*i] for i in range(8)]
    alt=[tune[220+10*i:230+10*i] for i in range(8)]
    angry=normal.copy()
    for gu,mh in enumerate(ORDER):
        p=NORMAL+10*mh
        a=RAGE+10*mh
        assert normal[gu]==status[p:p+10]
        angry[gu]=status[a:a+10]
        assert angry[gu][3:]==normal[gu][3:]
    assert tuple(i for i in range(8) if angry[i]!=normal[i])==CHANGE
    for i in CHANGE:
        for j in range(3):
            assert (angry[i][j]>normal[i][j])==(i==4)
    return normal,angry,alt

def data_blob(normal,angry):
    # 24 bytes per changed zone. The backup is only used if the native
    # data block vanishes before recovery. No actor pointer survives here.
    return b''.join(struct.pack('<BB10s10sxx',24+4*i,10*i,normal[i],angry[i]) for i in CHANGE)

def controller():
    # Both v8 callbacks already validated quest, actor and record. On either
    # material path (swap or no swap), r9 still holds 1=dark or 3=normal.
    # On the original mask fallback, use the actual selected visibility bit.
    # r4 actor, r5 record. All r4-r10 were saved by the original push.
    text='''
    fallback:
        str r1,[r4,#0x110]
        mov r9,#3
        tst r1,#0x10000
        movne r9,#1
    selected:
        ldr ip,[r5,#0x370]
        cmp ip,#0
        movle r9,#3
        movw ip,#0x75ec
        ldr r4,[r4,ip]
        mov r6,#0
        mov r7,#0
        cmp r4,#0
        ldrne r6,[r4,#0x70]
        ldrne r7,[r4,#0x74]
        add r5,r5,#0x400
        ldr r8,rel
        add r8,pc,r8
        mov r10,#3
    nextrow:
        ldrb r0,[r8]
        ldrb r1,[r8,#1]
        ldr r2,[r5,r0]
        cmp r2,#0x1000
        blo step
        add r3,r8,#12
        add r4,r8,#2
        cmp r9,#1
        bne recover
        cmp r2,r4
        addne ip,r6,r1
        cmpne r2,ip
        addne ip,r7,r1
        cmpne r2,ip
        streq r3,[r5,r0]
        b step
    recover:
        cmp r2,r3
        cmpne r2,r4
        bne step
        cmp r6,#0
        addne r4,r6,r1
        str r4,[r5,r0]
    step:
        add r8,r8,#24
        subs r10,r10,#1
        bne nextrow
        pop {r4,r5,r6,r7,r8,r9,r10,pc}
    rel:
        .word 0x12345678
    '''
    code=bytearray(assemble(CODE,text))
    at=code.index(assemble(0,'add r8,pc,r8'))
    assert code[16:20]==assemble(0,'ldr ip,[r5,#0x370]')
    assert len(code)<=0x181000-CODE
    struct.pack_into('<i',code,len(code)-4,DATA-(CODE+at+8))
    return bytes(code)

def patch9(module,boss,status):
    if digest(module)!=V8: raise ValueError('Input must be the released v8 subsdk1')
    normal,angry,_=rows(boss,status)
    bank=data_blob(normal,angry)
    code=controller()
    b=bytearray(module)
    assert unpack('<3I',b,16)==(256,0,0x184000)
    assert len(bank)==72 and DATA+len(bank)<0x179000
    for p,block in [(DATA,bank),(CODE,code)]:
        assert not any(b[256+p:256+p+len(block)])
        b[256+p:256+p+len(block)]=block
    old=assemble(EXIT,'str r1,[r4,#0x110];pop {r4,r5,r6,r7,r8,r9,r10,pc}')
    new=assemble(EXIT,f'b #{CODE};b #{CODE+16}')
    assert b[256+EXIT:256+EXIT+8]==old and len(new)==8
    b[256+EXIT:256+EXIT+8]=new
    b[160:192]=hashlib.sha256(b[256:0x184100]).digest()
    return bytes(b)
