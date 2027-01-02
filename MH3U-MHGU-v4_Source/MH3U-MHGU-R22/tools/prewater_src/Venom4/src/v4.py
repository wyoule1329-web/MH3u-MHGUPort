"""Incremental update on top of the installed Venom Hunts V3 tree."""
from ship import *
import creatures, gusdl, fields, re
Z=zipfile.ZipFile('VenomHuntsV3.zip')
def v3(n):
    return Z.read(ROOT+n) if ROOT+n in Z.NameToInfo else get(n)

CAMP=NX+'arc/stage/m42d/a00.arc'
WROGGI=NX+'arc/enemy/em085_13.arc'
PURPLE=NX+'arc/enemy/em047_13.arc'
UPDATE=Path('VenomHuntsV4-Update.zip')
RESTORE=Path('VenomHuntsV4-RestoreV3.zip')
PORTS=[470,474,478,480,481,483,484,485,487,489,493,494,541,542,543,544]
ARMOR=[NX+f'arc/player/com/{s}/{q}/{p}.arc' for q in PORTS for s in 'mf' for p in ('wst','leg')]

def hips(data):
    # Mesh palettes are local indices. Change only the semantic bone tag and
    # its inverse lookup. Do not renumber palette entries or move vertices.
    m=mod.parse(data)
    bones=m['bone_list']
    tags=[x['index'] for x in bones]
    j=tags.index(13)
    assert 0 not in tags and bones[j]['parent']==255
    off=m['offsets']['bones']
    remap=off+152*len(tags)
    out=bytearray(data)
    assert out[remap]==255 and out[remap+13]==j
    out[off+24*j]=0
    out[remap]=j
    out[remap+13]=255
    return bytes(out)

def fit(path):
    rows=list(arc(v3(path)))
    assert sum(t==MOD for _,t,b in rows)==1
    return pack([(n,t,hips(b) if t==MOD else b)for n,t,b in rows])

def throat():
    # Only the uninflated and ruptured states are part-break states.
    # Keep the existing Baggi state machine, effects and Great Jaggi binds.
    new=bytearray(creatures.mesh(45))
    geo=mod.parse(new)
    vb=np.frombuffer(geo['vb'],'u1').reshape(-1,28)
    pos=vb[:,:6].copy().view('<i2')/32767*geo['invbind'][0][0]+geo['aabb'][:3]
    # Keep the donor bounds and include the full MH3U throat at rest.
    for j,(tag,x,y,z,r) in enumerate(geo['group_list']):
        if tag not in (1,11):continue
        mesh,=[g for g in geo['mesh_list']if g['group']==tag]
        pts=pos[mesh['vertexStart']:mesh['vertexStart']+mesh['numVertices']]
        reach=np.linalg.norm(pts-[x,y,z],axis=1).max()
        struct.pack_into('<f',new,geo['offsets']['groups']+32*j+28,max(r,reach+16))
    new=bytes(new)
    cafe=next(d for n,t,d in mon(45)if n.endswith('/em_body00'))
    result=[]
    for n,t,b in arc(v3(WROGGI)):
        if t==MOD and n.startswith('enemy/'):
            b=new
        if n=='enemy/body_data/em085_00_bodydata':
            out=bytearray(b)
            for k in range(2):
                o=16+44*k
                tag,other,shape=struct.unpack_from('>3H',cafe,o)
                assert (tag,other,shape)==((3,103)[k],0,0), (tag,other,shape)
                struct.pack_into('<3H',out,o,tag,65535,shape)
                struct.pack_into('<7f',out,o+16,*struct.unpack_from('>7f',cafe,o+16))
            b=bytes(out)
        result.append((n,t,b))
    return pack(result)

def material(b,i):
    return list(struct.unpack_from('<15I',b,f.u(b,24)+60*i))

def boxes(b):
    # MHGU's Volcano tent pass uses a binary alpha cutoff and depth writes.
    src=next(d for n,t,d in arc((gu/'arc/stage/m08d/a00.arc').read_bytes()) if t==MRL and n.endswith('/m08a00d-c00'))
    out=bytearray(b)
    for slot,idx in [(36,40),(39,41)]:
        w=material(src,3)
        old=material(b,slot)
        assert w[2]==old[2]==800 and w[3:5]==[0x62b2d186,0xb81391b9] and w[7]==0x8d908000
        texture=f.u(b,old[13]+124)
        assert f.cstr(b,40+76*(texture-1)).endswith(f'a00_{idx:03}_BM')
        block=bytearray(src[w[13]:w[13]+800])
        offsets=[i+4 for i in range(0,12*(w[6]&4095),12) if f.u(block,i)&15==3]
        assert offsets==[124,268] and f.u(block,268)==0,offsets
        struct.pack_into('<I',block,124,texture)
        w[1]=old[1]
        w[13:]=old[13:]
        struct.pack_into('<15I',out,f.u(b,24)+60*slot,*w)
        out[w[13]:w[13]+800]=block
    return bytes(out)

def camp():
    rows=[]
    for n,t,b in arc(v3(CAMP)):
        if n.endswith('/m05a00d') and t==MOD:
            m=mod.parse(b)
            out=bytearray(b)
            targets=[i for i,x in enumerate(m['mesh_list'])if x['material']in (36,39)]
            assert targets==[49,52,57]
            for i in targets:
                off=m['offsets']['meshes']+i*48+9
                assert out[off]==6
                out[off]=0
            b=bytes(out)
        if n.endswith('/m05a00d') and t==MRL:b=boxes(b)
        if n.endswith('-a00') and t==gusdl.T_SDL:
            tr,=[x[-1] for x in gusdl.objects(gusdl.parse(b))]
            out=bytearray(b)
            for key in ['Move','Draw']:out[tr[key]['vo']]=0
            b=bytes(out)
        rows.append((n,t,b))
    return pack(rows)

NY='npc/nyanjiro/nyanjiroMap'
ORIG=NY+'05'
PRIVATE=NY+'42'
CAT=0x3488527b
ROUTE=[(-245,310),(-413,618),(-305,965),(-133,1230),(60,1570),(225,2000)]
def courier():
    src=next(b for n,t,b in arc((gu/'loc/arc/npc/qnpc_camp.arc').read_bytes()) if n==ORIG and t==CAT)
    assert len(src)==162
    data=bytearray(src)
    struct.pack_into('<f',data,12,237.)
    for j,(x,z) in enumerate(ROUTE):
        struct.pack_into('<3f',data,30+22*j,x,fields.floor(0,(x,0,z)),z)
    rows=list(arc(v3(COM)))
    assert not any(n==PRIVATE for n,t,b in rows)
    return pack(rows+[(PRIVATE,CAT,bytes(data))])

def crc(n):return zlib.crc32(n.replace('/',chr(92)).encode())^0xffffffff
def load32(reg,num):
    return f'movw {reg},#{num&65535}\nmovt {reg},#{num>>16}\n'
HANDLER=0x180300
FIND=0x1803a0
def scoped():
    # Verify resource type and full path before consulting the active quest.
    # In all other cases (including missing resources) chain to DE unchanged.
    raw=bytearray(v3(f.SUB))
    def emit(at,code,limit):
        b=asm(at,code)
        assert len(b)<=limit-at and not any(raw[256+at:256+at+len(b)])
        raw[256+at:256+at+len(b)]=b
    assert raw[256+0x7ac:256+0x7b0]==asm(0x7ac,'bl 0x110a0')
    raw[256+0x7ac:256+0x7b0]=asm(0x7ac,f'bl {HANDLER}')
    emit(HANDLER,relative('r2',HANDLER,0x15a0ce0-0x2715000)+f"""
    ldr r1,[r0,#4]
    cmp r1,#0
    beq 0x110a0
    {load32('r3',0x106d0)}
    cmp r1,r3
    bhi 0x110a0
    add r2,r2,r1,lsl #3
    ldr r1,[r2,#4]
    {load32('r3',CAT)}
    cmp r3,r1
    bne 0x110a0
    ldr r1,[r2]
    {load32('r2',crc(ORIG))}
    cmp r1,r2
    bne 0x110a0
    push {{r4,lr}}
    mov r4,r0
    bl 0x108c0
    movw r2,#{crater.TOUR}
    cmp r0,r2
    beq {FIND}
    movw r2,#11263
    sub r1,r0,r2
    cmp r1,#13
    bls {FIND}
    mov r0,r4
    pop {{r4,lr}}
    b 0x110a0
    """,FIND)
    emit(FIND,relative('r0',FIND,0x2126a64-0x2715000)+f"""
    ldr r0,[r0]
    cmp r0,#0
    beq fallback
    ldr r1,[r0]
    ldr ip,[r1,#0x38]
    ldr r1,[r4,#4]
    {load32('r2',crc(PRIVATE))}
    {load32('r3',CAT)}
    blx ip
    cmp r0,#0
    beq fallback
    str r0,[r4]
    mov r0,#1
    pop {{r4,pc}}
fallback:
    mov r0,r4
    pop {{r4,lr}}
    b 0x110a0
    """,0x180440)
    for j in range(3):
        start,_,n=struct.unpack_from('<III',raw,16+16*j)
        off=0xa0+32*j
        if any(raw[off:off+32]):raw[off:off+32]=sha256(raw[start:start+n]).digest()
    return bytes(raw)
def build4():
    changes={f.SUB:scoped(),COM:courier(),CAMP:camp(),WROGGI:throat()}
    changes.update({n:fit(n)for n in ARMOR})
    original={n:v3(n)for n in changes}
    assert all(changes[n]!=original[n]for n in changes)
    write(UPDATE,changes)
    write(RESTORE,original)
if __name__=='__main__':build4()
