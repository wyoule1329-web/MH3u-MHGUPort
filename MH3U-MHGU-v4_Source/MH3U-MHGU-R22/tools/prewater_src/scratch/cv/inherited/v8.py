"""Replace the V7 3-D room visuals only. Run from the project root."""
from pathlib import Path
import json,sys,zipfile
from release import V5,ROOT,NX,UPDATE,MODULE,TUNDRA,RESTORE
import port,terrain
V7='8febf530fdc69163060a129fa14879edde94ae2044a5312641577cbf7c13e971'
def path(a):return ROOT+NX+f'arc/stage/m40d/a{a:02}.arc'
def build(src,prev,folder):
    assert port.digest(prev)==V7 and port.digest(src)==V5
    folder.mkdir(exist_ok=True,parents=True)
    joins={}
    with zipfile.ZipFile(src) as base,zipfile.ZipFile(prev) as z:
        old=lambda n:base.read(ROOT+NX+n)
        assert z.testzip() is None
        with zipfile.ZipFile(folder/UPDATE,'w') as out:
            scenes={path(a):a for a in range(12)}
            for n in z.namelist():
                assert n.startswith(ROOT)
                d=z.read(n)
                if n in scenes:
                    a=scenes[n]
                    d,edges=terrain.room(a,d,old)
                    joins[a]=[(mat,other,u.tobytes().hex(),v.tobytes().hex()) for mat,other,u,v in edges]
                port.write(out,n[len(ROOT):],d)
        with zipfile.ZipFile(folder/RESTORE,'w') as undo:
            for n in (MODULE,TUNDRA):port.write(undo,n,base.read(ROOT+n))
    (folder/'boundaries.json').write_text(json.dumps(joins))
    print('Source edge correspondences',sum(map(len,joins.values())))
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
