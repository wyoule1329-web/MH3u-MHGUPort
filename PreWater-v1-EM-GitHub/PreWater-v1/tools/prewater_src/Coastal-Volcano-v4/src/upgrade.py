"""Make a three-file upgrade for the exact V3 archive."""
import zipfile,hashlib,sys
from pathlib import Path
def upgrade(folder,v3):
    full=folder/'CoastalVolcanoV4.zip'
    patch=folder/'CoastalVolcanoV4-Patch.zip'
    expected={'exefs/subsdk1','romfs/nativeNX/arc/stage/m42d/a07.arc','romfs/nativeNX/arc/enemy/ems040_13.arc'}
    assert hashlib.sha256(v3.read_bytes()).hexdigest()=='abe6ec308d5acb0f955d3f27faab2850a5c18e19ed8b2f70c96d5f7690c462d7'
    with zipfile.ZipFile(v3) as old,zipfile.ZipFile(full) as z:
        assert set(z.namelist())>set(old.namelist()) and len(z.namelist())==len(old.namelist())+1==117 and old.testzip() is None
        changed=[n for n in z.namelist() if n not in old.namelist() or z.read(n)!=old.read(n)]
        assert {n.split('/',1)[1] for n in changed}==expected
        with zipfile.ZipFile(patch,'w') as dst:
            for n in changed:
                info=zipfile.ZipInfo(n);info.external_attr=0o100644<<16
                dst.writestr(info,z.read(n),compress_type=8,compresslevel=8)
        with zipfile.ZipFile(patch) as check:
            assert check.testzip() is None
            for n in z.namelist():
                assert (check if n in check.namelist() else old).read(n)==z.read(n)
    print(patch.name,patch.stat().st_size,len(changed),'V3 overlay matches all 117 files')
    with (folder/'SHA256SUMS.txt').open('a') as f:
        f.write(hashlib.sha256(patch.read_bytes()).hexdigest()+'  '+patch.name+'\n')
if __name__=='__main__':upgrade(Path(sys.argv[1]),Path(sys.argv[2]))
