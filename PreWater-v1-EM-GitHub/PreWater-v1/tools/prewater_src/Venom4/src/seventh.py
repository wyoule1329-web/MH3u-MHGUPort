"""Upgrade the three Area 5 archives in Coastal Volcano V6."""
from fields import *
from release import V5,UPDATE
from port import arc
import sys,sbc,rooms,outcrops,patrol5,volcanic,xfs,copy

V6='dc8899ed4c617340d987480a75af7e1d5bfc84316f7e8a1b7c5178d2cd8e1bd9'
ROOM=NX+'arc/stage/m42d/a04.arc'
SHARED=NX+'arc/stage/m42d/m42d.arc'
COM=NX+'loc/arc/stage/map_com/m42.arc'
WAY='stage/_way_point/map05/m05a04'
KIND=volcanic.TYPES['area_patrol']
PATROLS={volcanic.routepath(m,'area_patrol'):m for m in patrol5.PLAN}

def reroute(b,m):
    root=xfs.parse(b)
    obj,=[o for o in xfs.walk(root) if o.get('mMapNo')==5 and o.get('mAreaNo')==4]
    points=volcanic.arr(obj,'mAreaDataArray')
    assert points and all({**e,'mPointPos':0}=={**points[0],'mPointPos':0} for e in points)
    out=[]
    for p in volcanic.patrol(m,4):
        e=copy.deepcopy(points[0])
        e['mPointPos']=int.from_bytes(struct.pack('<3f',*p),'little')
        out.append(e)
    obj['mAreaDataArray']['mpArray']=out
    res=xfs.build(b,root)
    assert xfs.build(res,xfs.parse(res))==res
    return res

def common(src):
    gu=Path('scratch/gu/nativeNX/loc/arc/stage/map_com/m05.arc')
    donor=next(b for n,t,b in arc(gu.read_bytes()) if n.endswith('a07d-a-w00') and t==sbc.T_SBC)
    rows=[]
    for n,t,b in arc(src):
        if t==outcrops.KOD:
            assert len(b)==8
            b=outcrops.kod(b)
        elif t==sbc.T_SBC and n.endswith(('a04d-a-w00','a04d-a-w00-shell')):
            b=outcrops.split(b,True,n.endswith('-shell'),donor)
        elif n==WAY:b=patrol5.network(b)
        elif n in PATROLS:
            assert t==KIND
            b=reroute(b,PATROLS[n])
        rows.append((n,t,b))
    return pack(rows)

def build(base,prev,folder,cache):
    assert port.digest(base)==V5 and port.digest(prev)==V6
    cache.mkdir(parents=True,exist_ok=True)
    folder.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(base) as src,zipfile.ZipFile(prev) as before:
        old=lambda n:src.read(ROOT+NX+n)
        files={ROOT+ROOM:rooms.room(4,old,cache),
               ROOT+SHARED:outcrops.shared(before.read(ROOT+SHARED),old),
               ROOT+COM:common(before.read(ROOT+COM))}
        assert files.keys()<=set(before.namelist())
        with zipfile.ZipFile(folder/UPDATE,'w') as z:
            for n in before.namelist():
                assert n.startswith(ROOT)
                port.write(z,n[len(ROOT):],files[n] if n in files else before.read(n))
    print(UPDATE,port.digest(folder/UPDATE))
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
