"""Produce independently extractable pieces that reproduce all files in the full update."""
import zipfile,hashlib,sys
from pathlib import Path
def publish(folder):
    full=folder/'CoastalVolcanoV1.zip'
    sums=[]
    with zipfile.ZipFile(full) as z:
        assert len(z.namelist())==len(set(z.namelist()))==116 and z.testzip()==None
        weights=[0]*4;parts=[[] for i in weights]
        for e in sorted(z.infolist(),key=lambda e:-e.compress_size):
            j=weights.index(min(weights));parts[j].append(e.filename);weights[j]+=e.compress_size
        seen=set()
        for i,paths in enumerate([z.namelist()]+parts):
            f=folder/f'CoastalVolcanoV1-{i}.zip' if i else full
            if i:
                with zipfile.ZipFile(f,'w') as piece:
                    for name in sorted(paths):
                        info=zipfile.ZipInfo(name);info.external_attr=0o100644<<16
                        piece.writestr(info,z.read(name),compress_type=8,compresslevel=8)
                with zipfile.ZipFile(f) as piece:
                    assert piece.testzip()==None and seen.isdisjoint(piece.namelist())
                    for name in piece.namelist():
                        assert piece.read(name)==z.read(name);seen.add(name)
            f.chmod(0o644)
            sums.append(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.name)
            print(f.name,f.stat().st_size,len(paths),flush=True)
        assert seen==set(z.namelist())
    (folder/'SHA256SUMS.txt').write_text('\n'.join(sums)+'\n')
if __name__=='__main__':publish(Path(sys.argv[1]))
