"""Apply V5 on top of the verified V4 map."""
from release import *
import crater,volcanic,expedition
V4='444054af75529477841586e1fb3c7f2cbeffab73cc48749cad48e3d8ff3700d8'
COM=NX+'loc/arc/stage/map_com/m42.arc'
def build(src,sandy,prev,folder):
    assert port.digest(src)==V5 and port.digest(sandy)==V8 and port.digest(prev)==V4
    folder.mkdir(exist_ok=True,parents=True)
    with zipfile.ZipFile(src) as base,zipfile.ZipFile(sandy) as sp,zipfile.ZipFile(prev) as v4:
        read=lambda n:base.read(ROOT+NX+n)
        files={MODULE:crater.patch(v4.read(ROOT+MODULE),read)}
        for q in volcanic.QIDS:
            assert not (expedition.GU/f'q{q:07}.arc').exists()
            files.update(expedition.build(read,q))
        assert len(files)==131
        for z in (base,sp,v4):
            assert {n for n in files if ROOT+n in z.namelist()}=={MODULE}
        files[COM]=volcanic.common(v4.read(ROOT+COM),read)
        with zipfile.ZipFile(folder/UPDATE,'w') as out:
            for n in v4.namelist():
                rel=n[len(ROOT):]
                port.write(out,rel,files.pop(rel) if rel in files else v4.read(n))
            for n in sorted(files):port.write(out,n,files[n])
        with zipfile.ZipFile(folder/'RestoreCoastalV4.zip','w') as undo:
            for k in [MODULE,COM]:port.write(undo,k,v4.read(ROOT+k))
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
