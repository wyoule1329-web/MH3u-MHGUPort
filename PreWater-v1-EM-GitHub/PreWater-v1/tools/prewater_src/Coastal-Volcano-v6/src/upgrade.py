"""Audit the V5 delta by archive and by asset, including round-trip rollback."""
from shore import *
from hashlib import sha256

def index(raw):
    data=list(arc(raw))
    result={(n,t):b for n,t,b in data}
    assert len(result)==len(data)
    return result

def upgrade(folder,path):
    assert port.digest(path)==V5
    files={ROOT+key for key in (COM,ROOM,HUNT)}
    patch=folder/'CoastalVolcanoV6-Patch.zip'
    restore=folder/'RestoreCoastalV5.zip'
    with zipfile.ZipFile(path) as old, zipfile.ZipFile(folder/UPDATE) as new:
        assert new.testzip() is None and old.testzip() is None
        assert new.namelist()==old.namelist() and len(set(new.namelist()))==247
        assert {n for n in new.namelist() if new.read(n)!=old.read(n)}==files
        with zipfile.ZipFile(patch,'w') as out,zipfile.ZipFile(restore,'w') as prev:
            for path in sorted(files):
                name=path[len(ROOT):]
                before=old.read(path);after=new.read(path)
                port.write(out,name,after);port.write(prev,name,before)
                a=index(before);b=index(after)
                assert list(a)==list(b)
                diff={k for k in a if a[k]!=b[k]}
                for n,t in sorted(diff):print(n,hex(t))
                if name==ROOM:
                    assert {n.split('/')[-1]for n,t in diff}=={'m05a06d'} and {t for n,t in diff}=={MOD,MRL}
                elif name==COM:
                    assert len(diff)==9
                    assert {n.split('/')[-1]for n,t in diff}=={'m05a03d-a-w00','m05a03d-a-g00','m05a06d-a-g00','m05a03d-info','m05a06','cv42_001','cv42_007','cv42_009'}
                    for n,t in diff:
                        if n.endswith('m05a03d-info'):
                            i,=[o for o in range(32,32+3*28,28) if a[n,t][o+17]==4]
                            assert a[n,t][:i]==b[n,t][:i] and a[n,t][i+28:]==b[n,t][i+28:]
                        if 'cv42_' in n:assert t==vh.TYPES['area_patrol']
                else:
                    k,=diff
                    assert k[0].startswith('quest/boss/setEmMain/') and a[k][:24]+a[k][28:]==b[k][:24]+b[k][28:]
        with zipfile.ZipFile(patch) as update,zipfile.ZipFile(restore) as undo:
            assert update.testzip() is None and undo.testzip() is None
            assert set(update.namelist())==set(undo.namelist())==files
            for n in new.namelist():
                assert (update if n in files else old).read(n)==new.read(n)
                assert (undo if n in files else new).read(n)==old.read(n)
    print('Verified 244 unchanged files and 3 replacements. Applying V6 to V5 matches the full ZIP. Rollback matches V5.')
    print(patch.name,patch.stat().st_size)
    with (folder/'SHA256SUMS.txt').open('a') as f:
        f.write(sha256(patch.read_bytes()).hexdigest()+'  '+patch.name+'\n')
if __name__=='__main__':upgrade(Path(sys.argv[1]),Path(sys.argv[2]))
