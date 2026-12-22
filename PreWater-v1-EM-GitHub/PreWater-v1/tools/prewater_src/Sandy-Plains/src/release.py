"""Rebuild against the last working Lucent release. All overrides are under one mod folder."""
import sys,hashlib
from fields import *
import scene,tour,land,runtime,mapui,check
import port
V5='3b8d22fe7f1abe9a4af14b1308f08350c8da015a9da2692aae92a21eae4aa11f'
TUNDRA=NX+'mhgu_de/tundra.bin'
MODULE='exefs/subsdk1'
UPDATE='Sandy-Plains-G1-update.zip'
RESTORE='Sandy-Plains-restore-v5.zip'
def daylight(a,d):
    # Use the native day lighting in sunlit rooms and the GU Dunes cave
    # lighting in the underground rooms. Retain the resource path by area.
    day=1 if a in (0,1,2,3,4,5) else 7 if a in (6,7,8) else 6
    source=Path(f'scratch/gu/nativeNX/arc/stage/m05d/a{day:02}.arc')
    light=next(b for n,t,b in port.arc(source.read_bytes()) if n.endswith('-f') and t==0x4c0db839)
    assert b'stage' not in light
    return pack([(n,t,light if n.endswith('-f') and t==0x4c0db839 else b) for n,t,b in port.arc(d)])
def main(src,dest,cached=False):
    dest.mkdir(exist_ok=True,parents=True)
    assert port.digest(src)==V5
    with zipfile.ZipFile(src) as base:
        previous=lambda p:base.read(ROOT+p)
        read=lambda p:previous(NX+p)
        out=tour.quest(read)
        zoom,pics=mapui.images()
        out.update(mapui.hud(read,pics))
        out[MODULE]=runtime.patch(previous(MODULE),zoom)
        check.exercise(previous(MODULE),out[MODULE],zoom)
        out[TUNDRA]=tour.labels(previous(TUNDRA))
        for a in range(12):
            path=f'a{a:02}.arc'
            d=(Path('scratch/sp')/path).read_bytes() if cached else scene.scene(a,read)
            out[NX+'arc/stage/m40d/'+path]=daylight(a,d)
        out[NX+'arc/stage/m40d/m40d.arc']=read('arc/stage/m32d/m32d.arc')
        out[NX+'loc/arc/stage/map_com/m40.arc']=land.common(read)
        changed={p for p in out if ROOT+p in base.namelist()}
        assert changed=={TUNDRA,MODULE},changed
        with zipfile.ZipFile(dest/UPDATE,'w') as delta,zipfile.ZipFile(dest/RESTORE,'w') as undo:
            for p,d in sorted(out.items()):
                port.write(delta,p,d)
                if p in changed:port.write(undo,p,previous(p))
        with zipfile.ZipFile(dest/UPDATE) as delta,zipfile.ZipFile(dest/RESTORE) as undo:
            assert delta.testzip()==undo.testzip()==None
            assert all(delta.read(ROOT+p)==b for p,b in out.items())
            assert all(undo.read(ROOT+p)==previous(p) for p in changed)
            print('Update',len(out),'files. Restore',len(changed),'files.')
            (dest/'new-files.txt').write_text('\n'.join(ROOT+p for p in sorted(set(out)-changed))+'\n')
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]),'--reuse-scenes' in sys.argv)
