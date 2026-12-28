"""Separate the two G2 Gigginox hunts on the exact MHGU 1.4 pair v4 install."""
import hashlib, struct, json, argparse, zipfile, zlib
from pathlib import Path
from arm import assemble, digest
from manifest import HEADER, DIR, key, manifest, resources, dependencies, PATH
from arcpack import read

MODULE='exefs/subsdk1'
REG='romfs/nativeNX/arc/enemy/em003_12.arc'
BAL=REG.replace('_12','_13')
OLD={MODULE:'f2cd57a5cf2603e00ae4d1a145796edb9a92a736b205353cccefb3999a40d511',
     REG:'c45eea6f5fed7c7a8844375e19472bc807945d9632a76a51d8c63529fa4af5a2',
     BAL:'9ebb25ec18efae0810614c4757d8ed46e414d1fe553bd82da837cee23e0ddfd1'}
ZIP='Gigginox-and-Baleful-v4-to-v5.zip'
ACTIVE,REQUEST,FIND,TABLE=0x173280,0x1732e0,0x173360,0x173440
# Quest 11162 and 11163 only. Do not change which quest is posted in town.
# 108c0 returns the quest, leaving r1=main and r2=the sQuest pointer offset.
# If a stale posted ID identifies the other member of this pair during play,
# use sQuest+e0. The hub, missing sQuest and unrelated IDs keep the old rule.
active_code="""
 push {r3,lr}
 bl #0x108c0
 movw r3,#11162
 sub r3,r0,r3
 cmp r3,#1
 pophi {r3,pc}
 ldr r3,[r1,r2]
 cmp r3,#0
 popeq {r3,pc}
 ldr r3,[r3,#0xe0]
 movw r2,#11162
 sub r2,r3,r2
 cmp r2,#1
 movls r0,r3
 movw r2,#0xad90
 movt r2,#0x188
 pop {r3,pc}
"""
# All 3 IDs are possible inputs. Preserve the upper half of the caller's
# saved R1. The actual combat class, spawn prep and objectives remain native.
request_code=f"""
 ldrh r1,[r0,#4]
 cmp r1,#3
 movwne r2,#0xc03
 cmpne r1,r2
 movwne r2,#0xd03
 cmpne r1,r2
 bne #0x178890
 push {{r4,lr}}
 mov r4,r0
 bl #{ACTIVE}
 movw r1,#11162
 sub r2,r0,r1
 cmp r2,#1
 mov r0,r4
 pop {{r4,lr}}
 bhi #0x178890
 movw r1,#0xc03
 add r1,r1,r2,lsl #8
 strh r1,[r0,#4]
 mov r0,#0
 bx lr
"""
def finder(n):
    # File IDs -> native key, then require a full hash AND type match.
    # Match PreWater's route_c calling convention for manager->find.
    # No manager, unknown file or absent key falls through to the original
    # file_id chain with its saved frame untouched. No cached quest or handle.
    return f"""
    ldr r1,[r0,#4]
    sub r1,r1,#1
    movw r2,#0x6cf
    movt r2,#1
    cmp r1,r2
    bhi #0x182500
    push {{r4-r8,lr}}
    mov r4,r0
    bl #{ACTIVE}
    movw r2,#11162
    sub r5,r0,r2
    cmp r5,#1
    bhi passthrough
    mov r6,r1
    movw r1,#0xce0
    movt r1,#0x15a
    add r1,r6,r1
    ldr r2,[r4,#4]
    add r1,r1,r2,lsl #3
    ldr r2,[r1]
    ldr r3,[r1,#4]
    adr r7,delta
    ldr r8,[r7]
    add r7,r7,r8
    mov r8,#{n}
 probe:
    ldr r1,[r7]
    cmp r1,r2
    ldreq r1,[r7,#4]
    cmpeq r1,r3
    beq found
    add r7,r7,#16
    subs r8,r8,#1
    bne probe
 passthrough:
    mov r0,r4
    pop {{r4-r8,lr}}
    b #0x182500
 found:
    movw r1,#0x6a64
    movt r1,#0x212
    ldr r0,[r6,r1]
    cmp r0,#0
    beq passthrough
    ldr r1,[r0]
    ldr r1,[r1,#0x38]
    add r7,r7,#8
    ldr r2,[r7,r5,lsl #2]
    blx r1
    cmp r0,#0
    beq passthrough
    str r0,[r4]
    mov r0,#1
    pop {{r4-r8,pc}}
 delta:
    .word 0x12344321
    """
# Handlers that actually distinguish the two hunts. The hub board, posting
# code, quest descriptors and general PreWater resolver are left in place.
PLAY=(0x171030,0x172bd8,0x172d54,0x172d98,0x1767d4,0x176b54,
      0x17721c,0x1774b8,0x178740,0x17d8a0)
def module(blob,table):
    b=bytearray(blob)
    assert digest(b)==OLD[MODULE]
    def replace(p,a,c):
        assert len(a)==len(c) and b[p+256:p+256+len(a)]==a,hex(p)
        b[p+256:p+256+len(a)]=c
    def op(p,a,c):replace(p,assemble(p,a),assemble(p,c))
    def inject(p,code,end):
        assert p+len(code)<=end
        replace(p,bytes(len(code)),code)
    op(0x28c,'bl #0x176720',f'bl #{REQUEST}')
    op(0x7ac,'bl #0x182500',f'bl #{FIND}')
    for pc in PLAY:op(pc,'bl #0x108c0',f'bl #{ACTIVE}')
    inject(ACTIVE,assemble(ACTIVE,active_code),REQUEST)
    inject(REQUEST,assemble(REQUEST,request_code),FIND)
    code=assemble(FIND,finder(len(table)))
    assert code.endswith(struct.pack('<I',0x12344321))
    code=code[:-4]+struct.pack('<I',TABLE-(FIND+len(code)-4))
    inject(FIND,code,TABLE)
    inject(TABLE,b''.join(struct.pack('<4I',*r) for r in table),0x173800)
    b[160:192]=hashlib.sha256(b[256:0x184100]).digest()
    return bytes(b)

def read_v4(src):
    if src.is_file():
        with zipfile.ZipFile(src) as z: blobs={k:z.read(k) for k in OLD}
    else:blobs={k:(src/k).read_bytes() for k in OLD}
    for k,blob in blobs.items():
        if digest(blob)!=OLD[k]:raise ValueError(f'Expected the unmodified pair v4 file {k}')
    return blobs

def collisions(a,b):
    assert len(a)==len(b)==672
    shared={i for i,(x,y) in enumerate(zip(a,b)) if x[:2]==y[:2] and x[2]!=y[2]}
    assert len(shared)==31
    # Also move the model alongside its material, the bank and sound list
    # above the nine differing voices, and each shell definition referencing
    # a private hit or particle file. Use whole path strings, never substrings.
    paths={a[i][0] for i in shared}
    while True:
        new={k for rows in (a,b) for k,t,data in rows
             if k not in paths and any(m.group().decode() in paths for m in PATH.finditer(data))}
        if not new:break
        paths.update(new)
    idx=[i for i,(k,t,d) in enumerate(a) if k in paths]
    assert set(idx)-shared=={6,7,64,214,419,450,451,538,549,648},set(idx)-shared
    assert all(a[i][:2]==b[i][:2] for i in idx)
    print('PASS 31 conflicting data entries and 10 associated assets selected in each archive.')
    return idx

def renamed(name,number):
    assert 'em003_00' in name
    return name.replace('em003_00',f'em003_{number}')

def isolate(blob,rows,idx,number):
    paths={rows[i][0]:renamed(rows[i][0],number) for i in idx}
    newkey={key(rows[i][0],rows[i][1]):key(paths[rows[i][0]],rows[i][1]) for i in idx}
    # Retain untouched compressed streams byte-for-byte, even on a host
    # with another zlib version. The resource order and counts stay fixed.
    start=DIR.unpack_from(blob,12)[4]
    out=bytearray(blob[:start])
    for i,(k,t,v) in enumerate(rows):
        ptr=12+i*80
        _,_,size,flags,off=DIR.unpack_from(blob,ptr)
        data=v
        name=paths.get(k,k)
        if i==649:
            ids=manifest(v)
            data=v[:12]+b''.join(struct.pack('<2I',*newkey.get(x,x)) for x in ids)
        elif i in idx:
            data=PATH.sub(lambda m:paths.get(m.group().decode(),m.group().decode()).encode(),v)
        assert len(data)==len(v) and len(name)==len(k)<64
        raw=blob[off:off+size] if data==v else zlib.compress(data,9)
        DIR.pack_into(out,ptr,name.encode(),t,len(raw),flags,len(out))
        out.extend(raw)
    payload=bytes(out)
    files=resources(payload)
    rr=read(payload)[1]
    ids=manifest(rr[649][2])
    assert len(ids)==428 and set(ids)<=files.keys()
    assert not dependencies(files,ids)[1] and not dependencies(files,files)[1]
    assert all(rr[i]==rows[i] for i in range(672) if i not in idx)
    print('PASS',number,'all 672 entries and 428 projectile dependencies resolve.')
    return payload

def build(blobs):
    a,b=[read(blobs[k])[1] for k in (REG,BAL)]
    indices=collisions(a,b)
    table=[]
    for i in indices:
        name,kind,_=a[i]
        table.append((*key(name,kind),*(key(renamed(name,n),kind)[0] for n in (12,13))))
    assert len(set(v[:2] for v in table))==len(table)
    out={MODULE:module(blobs[MODULE],table)}
    for path,rows,n in ((REG,a,12),(BAL,b,13)):
        out[path]=isolate(blobs[path],rows,indices,n)
    return out

def release(out,folder):
    folder.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(folder/ZIP,'w') as z:
        for k,v in out.items():
            info=zipfile.ZipInfo(k,(2026,1,1,0,0,0))
            info.external_attr=0o100644<<16
            z.writestr(info,v,zipfile.ZIP_DEFLATED,compresslevel=6)
    with zipfile.ZipFile(folder/ZIP) as z:
        assert not z.testzip() and set(z.namelist())==set(OLD)
        assert all(z.read(k)==v for k,v in out.items())
    (folder/'manifest.json').write_text(json.dumps({k:dict(replaces=OLD[k],sha256=digest(v),bytes=len(v)) for k,v in out.items()},indent=2)+'\n')
    print('PASS',ZIP,digest((folder/ZIP).read_bytes()))

if __name__=='__main__':
    if not __debug__: raise SystemExit('Run with assertions enabled.')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('v4',type=Path)
    p.add_argument('--out',type=Path,default=Path('dist'))
    opt=p.parse_args()
    release(build(read_v4(opt.v4)),opt.out)
