"""HR13 participation and quest-exclusive item rewards for 11369 on v4."""
from pathlib import Path
from hashlib import sha256
import struct,zipfile,copy
import arcpack,port
from port import ROOT,NX,arc
from runtime import asm,relative,Q
assert Q==11369
BASE='c6fe02e9b89540fb7825df20db2b5deabc0f18a1f824e4e6ce5a0d88aabef9c3'
SUB='exefs/subsdk1'
QUEST=NX+'loc/arc/quest/q0011369.arc'
DATA=NX+'loc/quest/questData/questData_0011369.ext'
LINK=NX+'loc/quest/questLink/questLink_0011369.qdl'
UPDATE='Lucent-v5-update.zip'
ROLLBACK='Lucent-v4-rollback.zip'
FULL='MH3U-Port-Lucent-v5.zip'
SH,DA,RA,FA,TS,MO=range(3258,3264)
MATERIALS=set(range(SH,MO+1))
HR13=12  # questMessage 48 + 12 = "HR 13 and up".
# The GU Link slots are A, B, C, D, subquest. A condition-1 table
# starts with a fixed item. Keep v4's active third row and empty fourth.
POOLS={
 'rem_ln369a':(1,[(SH,1,24),(DA,1,24),(FA,2,14),(RA,1,18),(TS,2,17),(MO,1,3)]),
 'rem_ln369b':(1,[(DA,1,22),(SH,1,28),(RA,1,17),(FA,1,16),(TS,1,15),(MO,1,2)]),
 'rem_ln369c':(3,[(SH,1,30),(DA,1,25),(TS,1,15),(FA,1,15),(RA,1,15)]),
 'rem_ln369s':(1,[(FA,1,38),(RA,1,25),(DA,1,17),(SH,1,8),(TS,1,8),(MO,1,4)])}
SLOTS=('rem_ln369a','rem_ln369b','rem_ln369c','rem_000000','rem_ln369s')
ORIG=('rem_130370','rem_230081','rem_530032','rem_000000','rem_130370')
def rem(record):
    cond,lines=record
    assert len(lines)<=39 and sum(p for k,n,p in lines)==100
    out=bytearray(184)
    struct.pack_into('<fIBB',out,0,1.,1,cond,len(lines))
    for j,(k,n,p) in enumerate(lines):
        assert k in MATERIALS and p and n
        struct.pack_into('<HBB',out,24+4*j,k,n,p)
    out[27+len(lines)*4]=255
    return bytes(out)
def quest(read):
    assert port.sha(read(QUEST))=='cd1917c03112da4b881947d73b06b878e4fb6a95d08a2caac15ebfce828c0d43'
    a=bytearray(read(DATA))
    assert len(a)==369 and struct.unpack_from('<I',a,12)[0]==Q and a[18]==14 and a[26]==8
    a[26]=HR13
    l=bytearray(read(LINK))
    assert len(l)==308
    for j,(old,new) in enumerate(zip(ORIG,SLOTS)):
        p=172+j*20
        assert l[p:p+16].split(b'\0')[0].decode()==old
        struct.pack_into('<16s',l,p,new.encode())
    tables={DATA:bytes(a),LINK:bytes(l)}
    entries=[]
    emitted=False
    for n,t,b in arc(read(QUEST)):
        if n.startswith('quest/rem/'):
            if n.endswith('rem_000000'):
                entries.append((n,t,b))
            elif not emitted:
                entries.extend(('quest/rem/'+k,t,rem(v)) for k,v in POOLS.items())
                emitted=True
            continue
        for path in tables:
            if n==path[len(NX):].rsplit('.',1)[0]:
                assert b==read(path)
                b=tables[path]
        entries.append((n,t,b))
    assert emitted
    tables[QUEST]=arcpack.build([(n.replace('/','\\'),t,b) for n,t,b in entries],6)
    return tables

# Result.arc's capture and part-break pools are shared by monster number.
# Construct a private record using GU's own four G-rank condition groups.
REMAP={1119:SH,1122:DA,1124:TS,1126:TS,1128:RA,1129:RA,1131:FA,1132:FA,1134:SH,1135:MO}
def bui(gu):
    data=(gu/'loc/arc/result.arc').read_bytes()
    assert port.sha(data)=='5a2e00c66486392811ec6e5fa85c37fda6e6c7590b3b15f6103af42ab143f7df'
    b=next(d for n,t,d in arc(data) if n.endswith('/bui_s4'))
    assert len(b)==8+462*struct.unpack_from('<I',b,4)[0]
    record,=[b[o:o+462] for o in range(8,len(b),462) if struct.unpack_from('<H',b,o)[0]==37]
    out=bytearray(468)
    struct.pack_into('<H',out,4,37)
    pos=38
    groups=[p for p in struct.iter_unpack('<BB',record[2:38]) if p[0]]
    assert groups==[(10,6),(20,4),(30,6),(40,3)]
    for j,(condition,count) in enumerate(groups):
        out[6+j]=condition
        out[24+j]=count
        probs=0
        for i in range(count):
            p,n,it=struct.unpack_from('<BBH',record,pos)
            assert n and p and REMAP[it] in MATERIALS
            struct.pack_into('<BBH',out,pos+4,p,n,REMAP[it])
            probs+=p
            pos+=4
        assert probs==100 and record[pos:pos+4]==b'\xff\0\0\0'
        out[pos+4]=255
        pos+=4
    return bytes(out)

CALL=0x3594
DEFAULT=0x15194
HOOK=0x179a00
RECORD=0x179c00
def rewards(raw,gu):
    assert port.sha(raw)=='38a460f16524e1a5499afbcd53c7fa5a5fa9275a336747183d0729c40398e21c'
    assert raw[:4]==b'NSO0' and struct.unpack_from('<3I',raw,12)==(0,256,0)
    assert raw[256+CALL:260+CALL]==asm(CALL,'bl 0x15194')
    table=bui(gu)
    # Existing wrapper provides a pointer to saved r0 (quest) / r1 (monster).
    # Returning 1 hands the record in saved r0 back to the GU caller. Preserve
    # the original path on every other quest, monster or invalid context.
    head=asm(HOOK,f"""
        ldrh r1,[r0,#4]
        cmp r1,#37
        bne {hex(DEFAULT)}
        ldr r2,[r0]
        cmp r2,#0
        beq {hex(DEFAULT)}
        ldr r2,[r2,#0xa4]
        cmp r2,#0
        beq {hex(DEFAULT)}
        ldrb r1,[r2,#44]
        cmp r1,#4
        bne {hex(DEFAULT)}
        push {{r4,lr}}
        mov r4,r0
        bl 0x108c0
        movw r1,#{Q}
        cmp r0,r1
        mov r0,r4
        pop {{r4,lr}}
        bne {hex(DEFAULT)}
    """)
    at=HOOK+len(head)
    code=head+asm(at,relative('r2',at,RECORD)+"""
        str r2,[r0]
        mov r0,#1
        bx lr
    """)
    assert HOOK+len(code)<=RECORD and RECORD+len(table)<=0x184000
    b=bytearray(raw)
    for addr,bs in ((HOOK,code),(RECORD,table)):
        assert not any(b[256+addr:256+addr+len(bs)])
        b[256+addr:256+addr+len(bs)]=bs
    b[256+CALL:260+CALL]=asm(CALL,'bl '+hex(HOOK))
    for j in range(3):
        p,_,n=struct.unpack_from('<III',b,16+16*j)
        off=0xa0+j*32
        if any(b[off:off+32]):b[off:off+32]=sha256(b[p:p+n]).digest()
    assert len(raw)==len(b)
    return bytes(b)
