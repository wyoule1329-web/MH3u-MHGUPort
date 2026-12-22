"""Give the new projectile controllers the GU poison visual resources."""
import struct
from dataw import mon,MOD,TEX,MRL
from particlecheck import pel
import xfs
def entries(b):
    pos=8;groups=[]
    assert b[:8]==b'PEL\0\x0f\0\0\0'
    for _ in range(3):
        count,=struct.unpack_from('<I',b,pos);pos+=4
        rows={}
        for j in range(count):
            k=pos+3+b[pos];slot,=struct.unpack_from('<H',b,k+48)
            assert slot not in rows
            rows[slot]=b[pos:k+160];pos=k+160
        groups.append(rows)
    assert pos==len(b)
    return groups
def packpel(b,src,slots):
    g=entries(b)
    for slot,key in slots.items():
        rec=bytearray(src[key])
        struct.pack_into('<H',rec,rec[0]+3+48,slot)
        g[2][slot]=bytes(rec)
    out=b[:8]+b''.join(struct.pack('<I',len(d))+b''.join(d.values())for d in g)
    assert entries(out)==g
    return out
def decorate(m,rows):
    if m==48:return rows
    archive=mon('em016_00')
    donor=next(b for n,t,b in archive if n=='effect/pel/em/em016_00u')
    src=entries(donor)[2]
    # 0 is the travelling Iodrome glob. 30 and 90 are its splashes.
    # 60 is the lingering pool. Keep each enemy's launch and impact timing.
    slots={25:0,26:30,31:90,61:0}if m==45 else {30:0,31:30,34:90,32:60}
    hit='effect/pel/em/'+('em085_02u'if m==45 else 'em047_00u')
    out=[]
    for n,t,b in rows:
        if n==hit:b=packpel(b,src,slots)
        if m==45 and n.endswith(('_01_ef003','_01_ef004')) and n.startswith('shell/'):
            obj=xfs.parse(b);row=obj['mParamList']['mpArray'][0]
            assert row['listId']==1 and row['uniqueId'] in (30,31)
            row.update(listId=0,uniqueId=31)
            b=xfs.build(b,obj)
        out.append((n,t,b))
    got={(n,t)for n,t,b in out}
    wanted={n for (g,j),(n,r) in pel(donor) if g==2 and j in slots.values()}
    for n,t,b in archive:
        if (n,t) in got:continue
        if n in wanted or n.startswith(('effect/base/em009_00_00','effect/base/cm101_002')):
            out.append((n,t,b));got.add((n,t))
    assert all((n,0x6d5ae854) in got for n in wanted)
    p=dict(pel(next(b for n,t,b in out if n==hit)))
    assert all(p[2,k][0]in wanted for k in slots)
    print(hit,'projectile and hit effects',slots,'extra resources',len(out)-len(rows))
    return out
