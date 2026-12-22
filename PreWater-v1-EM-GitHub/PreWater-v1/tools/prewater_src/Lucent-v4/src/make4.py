"""Build v4 directly on the player-confirmed v3 release."""
from pathlib import Path
import zipfile,sys
import port,package,repair,test4
from port import ROOT
BASE='56c3d8409bf7cf2bdae71ccdccf675fb2c681877f14c0ad543f1bb8eba9b3811'
PATCH='Lucent-v4-update.zip'
UNDO='Lucent-v3-rollback.zip'
FULL='MH3U-Port-Lucent-v4.zip'
def main(v3,gu,cafe,out):
    assert port.digest(v3)==BASE
    out.mkdir(exist_ok=True,parents=True)
    with zipfile.ZipFile(v3) as src:
        old=lambda k:src.read(ROOT+k)
        changes=repair.update(old,gu,cafe)
        assert set(changes)=={repair.CAMP,repair.ARENA,repair.COMMON,repair.EM}
        with zipfile.ZipFile(out/PATCH,'w') as overlay,zipfile.ZipFile(out/UNDO,'w') as undo:
            for k,v in sorted(changes.items()):
                assert old(k)!=v
                port.write(overlay,k,v)
                port.write(undo,k,old(k))
        with zipfile.ZipFile(out/PATCH) as overlay,zipfile.ZipFile(out/UNDO) as undo:
            assert set(overlay.namelist())==set(undo.namelist())=={ROOT+n for n in changes}
            for k,v in changes.items():
                assert overlay.read(ROOT+k)==v and undo.read(ROOT+k)==old(k)
            def read(k):return overlay.read(ROOT+k) if k in changes else old(k)
            test4.run(read,old)
            print('Overlay and rollback verified. Packing full mod.')
            with zipfile.ZipFile(out/FULL,'w') as dest:
                for file in src.infolist():
                    n=file.filename
                    source=overlay if n in overlay.NameToInfo else src
                    package.copy_entry(source,dest,source.getinfo(n))
            with zipfile.ZipFile(out/FULL) as dest:
                assert src.namelist()==dest.namelist()
                for k in src.namelist():
                    assert k.startswith(ROOT) and dest.read(k)==read(k[len(ROOT):])
                print(len(src.namelist()),'entries checked, 4 asset archives updated. All remaining files match v3.')
    sums=''.join(port.digest(out/p)+'  '+p+'\n' for p in [PATCH,UNDO,FULL])
    (out/'SHA256SUMS.txt').write_text(sums)
    print(sums)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
