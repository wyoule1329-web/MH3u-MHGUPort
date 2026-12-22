"""Apply the V7 changes to the confirmed working V6 installation archive."""
import sys,hashlib,zipfile,os
from pathlib import Path
from fields import *
from port import arc
import markers,patrol8,hills,surface,extras,check,runtime,mapui,sbc
from release import V5,TUNDRA,MODULE,UPDATE,RESTORE
V6='93bfb30f628361f2d5a262141f65723dcfed3d389fca0fc52e62a25b26284653'
COM='loc/arc/stage/map_com/m40.arc'
SCENE='arc/stage/m40d/m40d.arc'
def common(d,old):
    donors={n[-3:]:b for n,t,b in arc(old('loc/arc/stage/map_com/m32.arc')) if t==sbc.T_SBC and n.endswith(('w00','g00')) and 'a05d' in n}
    out=[];changes=[]
    for n,t,b in arc(d):
        start=b
        if t==hills.KOD:b=hills.kod(b)
        elif t==sbc.T_SBC and 'a06d-a-' in n and not n.endswith('cam'):
            b=hills.split(b,'w00' in n,n.endswith('shell'),donors['w00' if 'w00' in n else 'g00'])
        elif t==0x5f36b659 and n.endswith('a06'):b=patrol8.network(b)
        elif t==0x947f3c8:b=patrol8.reroute(n,b)
        if b!=start:changes.append(n)
        out.append((n,t,b))
    print('Common changes',changes)
    assert len(changes)==10
    return pack(out)
def build(src,prev,folder):
    assert port.digest(src)==V5 and port.digest(prev)==V6
    folder.mkdir(exist_ok=True,parents=True)
    with zipfile.ZipFile(src) as base,zipfile.ZipFile(prev) as z:
        old=lambda n:base.read(ROOT+NX+n)
        read=lambda n:z.read(ROOT+NX+n)
        extras.hydrate(list(arc(old('loc/arc/stage/map_com/m32.arc'))))
        zoom=mapui.images()[0]
        original=base.read(ROOT+MODULE)
        result={MODULE:runtime.patch(original,zoom)}
        check.exercise(original,result[MODULE],zoom)
        for l in LANGS:
            key=f'{l}/arc/stage/map_com/m40_{l}.arc'
            result[NX+key]=markers.update(read(key))
            markers.verify(read(key),result[NX+key])
        result[NX+SCENE]=hills.shared(read(SCENE),old)
        result[NX+COM]=common(read(COM),old)
        for a in range(12):
            path=f'arc/stage/m40d/a{a:02}.arc'
            result[NX+path]=surface.room(a,read(path),old)
        assert len(result)==22 and all(ROOT+n in z.namelist() for n in result)
        with zipfile.ZipFile(folder/UPDATE,'w') as out:
            for n in z.namelist():
                rel=n[len(ROOT):]
                port.write(out,rel,result[rel] if rel in result else z.read(n))
        with zipfile.ZipFile(folder/RESTORE,'w') as undo:
            for n in (MODULE,TUNDRA):port.write(undo,n,base.read(ROOT+n))
        with zipfile.ZipFile(folder/UPDATE) as out:
            assert out.testzip() is None
            changed=[n for n in z.namelist() if out.read(n)!=z.read(n)]
            assert sorted(changed)==sorted(ROOT+n for n in result)
            print('Update',len(out.namelist()),'paths with',len(changed),'overrides relative to V6.')
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
