"""Make a four-file upgrade for the exact V2 archive."""
import zipfile,hashlib,sys
from pathlib import Path
def upgrade(folder,v2):
    full=folder/'CoastalVolcanoV3.zip'
    patch=folder/'CoastalVolcanoV3-Patch.zip'
    expected={'exefs/subsdk1',*('romfs/nativeNX/arc/stage/m42d/'+a+'.arc' for a in ('a00','a07','m42d'))}
    assert hashlib.sha256(v2.read_bytes()).hexdigest()=='6ce564185e8f2e281f7f17188a583acfca14e9fc182efa03f15cbe756c36d1ff'
    with zipfile.ZipFile(v2) as old,zipfile.ZipFile(full) as z:
        assert set(z.namelist())==set(old.namelist()) and old.testzip() is None
        changed=[n for n in z.namelist() if z.read(n)!=old.read(n)]
        assert {n.split('/',1)[1] for n in changed}==expected
        with zipfile.ZipFile(patch,'w') as dst:
            for n in changed:
                info=zipfile.ZipInfo(n);info.external_attr=0o100644<<16
                dst.writestr(info,z.read(n),compress_type=8,compresslevel=8)
        with zipfile.ZipFile(patch) as check:
            assert check.testzip() is None
            for n in z.namelist():
                assert (check if n in check.namelist() else old).read(n)==z.read(n)
    print(patch.name,patch.stat().st_size,len(changed),'V2 overlay matches all 116 files')
    with (folder/'SHA256SUMS.txt').open('a') as f:
        f.write(hashlib.sha256(patch.read_bytes()).hexdigest()+'  '+patch.name+'\n')
if __name__=='__main__':upgrade(Path(sys.argv[1]),Path(sys.argv[2]))
