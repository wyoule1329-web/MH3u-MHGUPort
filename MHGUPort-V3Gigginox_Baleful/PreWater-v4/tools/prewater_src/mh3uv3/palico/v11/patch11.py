"""Gear v10 to Palico v11. Build with a clean merged mod and the user's MHGU 1.4 result.arc."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from struct import pack, pack_into, unpack_from as u
from hashlib import sha256
import json, sys, zlib
from keystone import Ks, KS_ARCH_ARM, KS_MODE_ARM

HERE=Path(__file__).resolve().parent
DB=json.loads((HERE/'loot.json').read_text(encoding='utf-8'))
RUNTIME='exefs/subsdk1'
RESULT='romfs/nativeNX/loc/arc/result.arc'
PREFIX='romfs/nativeNX/arc/enemy/'
GREEN='romfs/nativeNX/loc/arc/quest/q0011294.arc'
GREEN_SHA='c7d9c526e2abd4284c2c8dfa521279594852e8e3c97df41262a55590d786a05c'
GREEN_KEY=r'enemy\hagi\p11_11294'
MANTLE=1135
REM=0x5b3c302d
PATCH='Palico-Monster-Materials-v10-to-v11.zip'
ORIGINAL='7dc5ffcd41cb4926dbb4c4403c645e9c758aec12ba1504c45f9dd98332f253d8'
GU='5a2e00c66486392811ec6e5fa85c37fda6e6c7590b3b15f6103af42ab143f7df'
HAGI=0x33a84e14
BEGIN,LOOKUP,ROUTES,ITEMS,END=0x174b00,0x174c40,0x174d80,0x174e60,0x175b1c
ks=Ks(KS_ARCH_ARM,KS_MODE_ARM)
def digest(b):return sha256(b).hexdigest()
def crc(k):return zlib.crc32(k.encode('ascii'))^0xffffffff
def asm(pc,s):return bytes(ks.asm(s,pc)[0])
def rel(pc,dest,reg):
    n=(dest-pc-16)&0xffffffff
    return f'movw {reg},#{n&65535};movt {reg},#{n>>16};add {reg},pc,{reg}'
def validate(b):
    assert len(b)==2334664 and b[:4]==b'NSO0'
    for j in range(3):
        o,a,size=u('<3I',b,16+16*j)
        assert sha256(b[o:o+size]).digest()==b[160+32*j:192+32*j]

def items():
    # Each section has a sorted list of eligible quests and exact old/new pairs.
    data=bytearray()
    for r in DB['rules']:
        qs,parts=r['quests'],r['items']
        assert qs==sorted(set(qs)) and all(0<x<65536 for x in qs)
        assert all(0<s<3316 and 0<t<3316 for s,t in parts)
        data+=pack('<HH',len(qs),len(parts))
        data+=b''.join(pack('<H',v) for v in qs)
        data+=b''.join(pack('<HH',a,b) for a,b in parts)
    return bytes(data)+bytes(4)

# 177190 already runs inside the mod's result frame. r4 points to uUIResult
# and r5 to the active result's quest context. Preserve the portrait wrapper
# and GU's normal/skip handlers. Recheck after population or a page change.
# Main rewards (+5c), field pouch (+64), and appraisal (+7c) are untouched.
def result_code():
    s=f"""
        push {{r4-r6,lr}}
        mov r4,r0
        ldr r6,[r5]
        bl fix
        mov r0,r4
        bl #0x179a80
        push {{r0,r1}}
        bl fix
        pop {{r0,r1}}
        pop {{r4-r6,pc}}
    fix:
        cmp r6,#0
        bxeq lr
        ldr r2,[r4,#0x3c]
        sub r2,r2,#4
        cmp r2,#1
        bxhi lr
        add r2,r4,r2,lsl #3
        ldr r0,[r2,#0x6c]
        ldr r1,[r2,#0x70]
        cmp r0,#0x1000
        bxlo lr
        tst r0,#1
        bxne lr
        cmp r1,#0
        bxeq lr
        cmp r1,#64
        bxhi lr
        push {{r4-r11,ip,lr}}
        mov r4,r0
        mov r5,r1
        adr r7,lit
        ldr r3,[r7]
        add r7,r7,r3
    group:
        ldrh r8,[r7],#2
        ldrh r9,[r7],#2
        cmp r8,#0
        popeq {{r4-r11,ip,pc}}
        add r10,r7,r8,lsl #1
        add r11,r10,r9,lsl #2
    check:
        ldrh r0,[r7],#2
        cmp r6,r0
        beq active
        blo next
        cmp r7,r10
        blo check
    next:
        mov r7,r11
        b group
    active:
        mov r1,r4
        mov r2,r5
    slot:
        ldrh r0,[r1]
        cmp r0,#0
        beq advance
        ldrh r3,[r1,#2]
        cmp r3,#0
        beq advance
        cmp r3,#99
        bhi advance
        mov r7,r10
    test:
        ldrh r3,[r7]
        cmp r0,r3
        ldrheq r3,[r7,#2]
        strheq r3,[r1]
        beq advance
        blo advance
        add r7,r7,#4
        cmp r7,r11
        blo test
    advance:
        add r1,r1,#4
        subs r2,r2,#1
        bne slot
        b next
    lit:
        .word 0x12344321
    """
    d=asm(BEGIN,s)
    assert d.endswith(pack('<I',0x12344321))
    return d[:-4]+pack('<I',ITEMS-(BEGIN+len(d)-4))

# Native hagi key only. The replacement keys reside exclusively in result.arc.
# Do not replace a monster in the field, fabricate an unloaded handle, or
# change a result for the same parent species in another quest.
def lookup_code():
    s=f"""
        ldr r1,[r0,#4]
        sub r2,r1,#1
        movw r3,#0x6cf
        movt r3,#1
        cmp r2,r3
        bhi #0x173360
        push {{r4-r8,lr}}
        mov r4,r0
        adr r2,mref
        ldr r3,[r2]
        ldr r6,[r2,r3]
        cmp r6,#0
        beq miss
        movw ip,#0xce0
        movt ip,#0x15a
        add ip,r6,ip
        add ip,ip,r1,lsl #3
        ldr r3,[ip,#4]
        movw r1,#0x4e14
        movt r1,#0x33a8
        cmp r3,r1
        bne miss
        ldr r5,[ip]
        movw r2,#0xad90
        movt r2,#0x188
        ldr r0,[r6,r2]
        cmp r0,#0
        ldrne r0,[r0,#0xe0]
        cmp r0,#0
        bne live
        adr r2,ctx
        ldr r1,[r2]
        ldr r0,[r2,r1]
        cmp r0,#0
        beq miss
    live:
        adr r7,delta
        ldr r2,[r7]
        add r7,r7,r2
        mov r8,#{len(DB['routes'])}
    loop:
        ldr r2,[r7]
        cmp r2,r0
        ldreq r2,[r7,#4]
        cmpeq r2,r5
        beq found
        add r7,r7,#12
        subs r8,r8,#1
        bne loop
    miss:
        mov r0,r4
        pop {{r4-r8,lr}}
        b #0x173360
    found:
        movw r1,#0x6a64
        movt r1,#0x212
        ldr r0,[r6,r1]
        cmp r0,#0
        beq miss
        ldr r1,[r0]
        ldr r1,[r1,#0x38]
        ldr r2,[r7,#8]
        blx r1
        cmp r0,#0
        beq miss
        str r0,[r4]
        mov r0,#1
        pop {{r4-r8,pc}}
    mref:
        .word 0x11111111
    ctx:
        .word 0x22222222
    delta:
        .word 0x33333333
    """
    d=asm(LOOKUP,s)
    assert d[-12:]==pack('<III',0x11111111,0x22222222,0x33333333)
    first=LOOKUP+len(d)-12
    return d[:-12]+pack('<III',0x1b1000-first,0x2504e4-first-4,ROUTES-first-8)

def runtime(old):
    if digest(old)!=ORIGINAL:raise ValueError('Expected the v9 subsdk1 retained by v10.')
    validate(old)
    out=bytearray(old)
    for pc,prev,new in [(0x177190,0x179a80,BEGIN),(0x7ac,0x173360,LOOKUP)]:
        assert old[pc+256:pc+260]==asm(pc,f'bl #{prev}')
        out[pc+256:pc+260]=asm(pc,f'bl #{new}')
    routes=b''.join(pack('<III',q,crc(key),crc(alt)) for q,key,alt in DB['routes'])
    blocks=[(BEGIN,LOOKUP,result_code()),(LOOKUP,ROUTES,lookup_code()),(ROUTES,ITEMS,routes),(ITEMS,END,items())]
    for a,end,d in blocks:
        assert a+len(d)<=end and not any(old[a+256:end+256]),(hex(a),len(d),end-a)
        out[a+256:a+256+len(d)]=d
    # Green's two original 4% capture/break slots were duplicate Green Shards.
    base=256+0x181200
    assert u('<H',old,base+4)[0]==37 and old[base+24:base+28]==bytes((6,4,6,3))
    for offset in (62,110):
        assert u('<BBH',old,base+offset)==(4,1,3280)
        pack_into('<H',out,base+offset+2,MANTLE)
    out[160:192]=sha256(out[256:0x184100]).digest()
    validate(out)
    return bytes(out)

def directory(buf):
    magic,version,n=u('<4sHH',buf)
    assert (magic,version)==(b'ARC\0',17)
    out={}
    for i in range(n):
        name,t,length,flags,off=u('<64s4I',buf,12+80*i)
        key=name.rstrip(b'\0').decode('ascii'),t
        assert off+length<=len(buf)
        out[key]=(off,length,flags&0x1fffffff)
    return out

def green_quest(old):
    # The final 4% and 3% single shards in A and B. Do not alter their
    # weights or counts. Keep other payloads in their original byte form.
    if digest(old)!=GREEN_SHA:raise ValueError('Unexpected Green Nargacuga quest version.')
    files=directory(old)
    start=min(offs for offs,n,size in files.values())
    cursor=start
    out=bytearray(old[:start])
    keys={(r'quest\rem\rem_s11294a',REM):(6,4),(r'quest\rem\rem_s11294b',REM):(7,3)}
    for i,(key,(off,n,size)) in enumerate(files.items()):
        assert off==cursor
        cursor+=n
        payload=old[off:off+n]
        if key in keys:
            count,odds=keys.pop(key)
            d=bytearray(zlib.decompress(payload))
            pos=24+4*(count-1)
            assert len(d)==size==184 and d[9]==count and sum(d[27:pos+4:4])==100
            assert u('<HBB',d,pos)==(3280,1,odds)
            pack_into('<H',d,pos,MANTLE)
            payload=zlib.compress(d,9)
        pack_into('<I',out,12+80*i+68,len(payload))
        pack_into('<I',out,12+80*i+76,len(out))
        out.extend(payload)
    assert not keys and cursor==len(old)
    return bytes(out)

def for_results(key,raw):
    if key!=GREEN_KEY:return raw
    # Restore the two rare positions in Green's private results table.
    # Its field archive and the real Nargacuga data remain intact.
    d=bytearray(raw)
    for off,chance in [(46,2),(78,1)]:
        assert u('<BBH',d,off)==(chance,1,3280)
        pack_into('<H',d,off+2,MANTLE)
    return bytes(d)

def source_rows(fetch):
    parts={}
    for actor in sorted(set(a['actor']for a in DB['tables'].values())):
        blob=fetch(PREFIX+actor+'.arc')
        entries=directory(blob)
        for name,spec in DB['tables'].items():
            if spec['actor']!=actor:continue
            off,n,size=entries[spec['from'],HAGI]
            data=zlib.decompress(blob[off:off+n])
            if not (size==len(data)==346 and digest(data)==spec['sha']):
                raise ValueError(f'Unexpected loot version for {actor} / {spec["from"]}')
            parts[name]=for_results(name,data)
    return parts

def result_archive(old,parts):
    if digest(old)!=GU:raise ValueError('Expected clean MHGU 1.4 loc/arc/result.arc.')
    out=bytearray(old)
    orig=directory(old)
    start=u('<H',old,6)[0]
    assert start==len(orig)==979
    keys={(crc(n),t)for n,t in orig}
    first=min(off for off,n,size in orig.values())
    assert set(parts)==set(DB['tables'])
    end=start+len(parts)
    assert 12+end*80<=first and not any(old[12+start*80:12+end*80])
    pack_into('<H',out,6,end)
    for i,(k,s) in enumerate(DB['tables'].items(),start):
        d=parts[k]
        assert (crc(k),HAGI) not in keys and k.isascii() and len(k)<64
        assert len(d)==346 and digest(d)==s.get('result_sha',s['sha'])
        keys.add((crc(k),HAGI))
        payload=zlib.compress(d,9)
        pack_into('<64s4I',out,12+80*i,k.encode('ascii'),HAGI,len(payload),0x40000000|len(d),len(out))
        out.extend(payload)
    check=directory(out)
    assert len(check)==end and all(check[k]==v for k,v in orig.items())
    assert out[first:len(old)]==old[first:]
    for k,d in parts.items():
        off,n,size=check[k,HAGI]
        assert zlib.decompress(out[off:off+n])==d
    return bytes(out)

def emit(out,files):
    with ZipFile(out,'w') as z:
        for name,data in files.items():
            obj=ZipInfo(name,(2026,12,28,0,0,0))
            obj.external_attr=0o100644<<16
            z.writestr(obj,data,compress_type=ZIP_DEFLATED,compresslevel=9)
    with ZipFile(out) as z:
        assert z.namelist()==list(files) and z.testzip() is None
        assert all(z.read(k)==d for k,d in files.items())
    print(digest(out.read_bytes()),out.name)

def build(fetch,base,folder):
    if not __debug__:raise RuntimeError("Run with assertions enabled.")
    new=runtime(fetch(RUNTIME))
    res=result_archive(base,source_rows(fetch))
    folder.mkdir(parents=True,exist_ok=True)
    emit(folder/PATCH,{RUNTIME:new,RESULT:res,GREEN:green_quest(fetch(GREEN))})

if __name__=='__main__':
    if len(sys.argv)!=3:raise SystemExit('python patch11.py /path/to/merged-v10 /path/to/original/result.arc')
    folder=Path(sys.argv[1])
    if (folder/RESULT).exists() and digest((folder/RESULT).read_bytes())!=GU:
        raise SystemExit('The mod has its own result.arc. Merge its changes separately.')
    build(lambda name:(folder/name).read_bytes(),Path(sys.argv[2]).read_bytes(),Path('dist'))
