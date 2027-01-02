"""Produce incremental v1 -> v2 and v2 -> v1 downloads. Validate both merges."""
from pathlib import Path
from zipfile import ZipFile
import sys
import port,tower
from port import ROOT,NX

def release(old_folder,new_folder):
    forward=new_folder/'Lucent-v2-update.zip'
    undo=new_folder/'Lucent-v1-rollback.zip'
    with ZipFile(old_folder/'Lucent-overlay.zip') as before,ZipFile(new_folder/'Lucent-overlay.zip') as after:
        v1=port.index(before)
        v2=port.index(after)
        assert v1.keys()<=v2.keys()
        adds=v2.keys()-v1.keys()
        edits={p for p in v1 if before.read(ROOT+p)!=after.read(ROOT+p)}
        assert edits=={'exefs/subsdk1',NX+'arc/enemy/em037_02.arc',tower.STAGE+'a01.arc'}
        assert len(adds)==22 and all('/stage/' in p and '/m39' in p for p in adds)
        with ZipFile(forward,'w') as dst:
            for p in sorted(edits|adds):port.write(dst,p,after.read(ROOT+p))
        with ZipFile(undo,'w') as dst:
            for p in sorted(edits):port.write(dst,p,before.read(ROOT+p))
        (new_folder/'v2-only-paths.txt').write_text('\n'.join(sorted(adds))+'\n')
        print('Changed',len(edits),'files and added',len(adds),'isolated stage assets. All v1 quest files match.')
    with ZipFile(old_folder/'MH3U-Port-Lucent.zip') as before,ZipFile(new_folder/'MH3U-Port-Lucent.zip') as after,ZipFile(forward) as f,ZipFile(undo) as r:
        v1,v2=port.index(before),port.index(after)
        assert set(v1)|set(port.index(f))==set(v2)
        assert set(port.index(r))==edits
        assert set(port.index(f))==edits|adds
        for p in v2:
            a=after.read(ROOT+p)
            b=before.read(ROOT+p) if p in v1 else None
            assert a==(f.read(ROOT+p) if p in edits|adds else b)
            if b is not None:assert b==(r.read(ROOT+p) if p in edits else a)
        print('Incremental install matches all',len(v2),'full-build files. Rollback restores all',len(v1),'original files.')
    with (new_folder/'SHA256SUMS.txt').open('a') as s:
        for p in [forward,undo]:print(port.digest(p),p.name,sep='  ',file=s)
if __name__=='__main__':release(*map(Path,sys.argv[1:]))
