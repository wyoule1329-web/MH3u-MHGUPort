"""Overlay for the previously installed Sandy Plains V8 build."""
from fields import *
import molten,sys,scene,tour,land,coast,mapui,markers,port,climate,rooms
V5='3b8d22fe7f1abe9a4af14b1308f08350c8da015a9da2692aae92a21eae4aa11f'
V8='1f56a4f231f4640f39ea02f9cf0055ea419c30d0d3a5c39dab42f5249f285f65'
TUNDRA=NX+'mhgu_de/tundra.bin'
MODULE='exefs/subsdk1'
UPDATE='CoastalVolcanoV7.zip'
RESTORE='RestoreSandyV8.zip'
def build(src,prev,folder,cache,convert=True):
    assert port.digest(src)==V5 and port.digest(prev)==V8
    folder.mkdir(exist_ok=True,parents=True)
    with zipfile.ZipFile(src) as base,zipfile.ZipFile(prev) as z:
        read=lambda n:base.read(ROOT+NX+n)
        old=lambda n:z.read(ROOT+NX+n)
        if convert:rooms.build(base,cache,range(COUNT))
        files=tour.quest(old)
        zoom,pics=mapui.images()
        files[MODULE]=coast.patch(z.read(ROOT+MODULE),zoom)
        files[NX+molten.ALIAS]=molten.build()
        files[TUNDRA]=tour.labels(z.read(ROOT+TUNDRA))
        files[NX+'loc/arc/stage/map_com/m42.arc']=land.common(read)
        files[NX+'arc/stage/m42d/m42d.arc']=climate.shared_scene(read('arc/stage/m32d/m32d.arc'))
        for a in range(COUNT):
            files[NX+f'arc/stage/m42d/a{a:02}.arc']=(cache/f'a{a:02}.arc').read_bytes()
        for n,d in mapui.hud(read,pics).items():
            if '/map_com/' in n:
                before=d
                d=markers.update(d)
                markers.verify(before,d)
            files[n]=d
        assert {k for k in files if ROOT+k in z.namelist() or ROOT+k in base.namelist()}=={MODULE,TUNDRA}
        print('Writing',len(files),'files')
        with zipfile.ZipFile(folder/'CoastalVolcanoV4.zip','w') as out:
            for k in sorted(files):port.write(out,k,files[k])
        with zipfile.ZipFile(folder/RESTORE,'w') as undo:
            for k in [MODULE,TUNDRA]:port.write(undo,k,z.read(ROOT+k))
if __name__=='__main__':build(*map(Path,sys.argv[1:5]),convert='--reuse' not in sys.argv)
