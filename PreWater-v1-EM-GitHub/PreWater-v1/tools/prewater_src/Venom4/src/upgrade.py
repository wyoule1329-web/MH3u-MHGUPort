"""Audit the V6 delta by archive and by asset, including round-trip rollback."""
from seventh import *
from tower import MOD,MRL
from hashlib import sha256

def index(raw):
    data=list(arc(raw))
    result={(n,t):b for n,t,b in data}
    assert len(result)==len(data)
    return result

def upgrade(folder,path):
    assert port.digest(path)==V6
    files={ROOT+key for key in (COM,ROOM,SHARED)}
    patch=folder/'CoastalVolcanoV7-Patch.zip'
    restore=folder/'RestoreCoastalV6.zip'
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
                if name==SHARED:
                    changed={k for k in a.keys()&b.keys() if a[k]!=b[k]}
                    assert not changed
                    assert all(n.startswith('stage/m18d/') or t==outcrops.SCHED for n,t in a.keys()-b.keys())
                    added=b.keys()-a.keys()
                    assert len(added)==7
                    assert all(n.startswith(('stage/m42d/area05/','stage/m05d/m05a04d/sdl/')) for n,t in added)
                    print('Shared archive',len(a.keys()-b.keys()),'parked resources retired,',len(added),'added')
                    continue
                assert list(a)==list(b)
                diff={k for k in a if a[k]!=b[k]}
                for n,t in sorted(diff):print(n,hex(t))
                if name==ROOM:
                    assert len(diff)==2 and {n.split('/')[-1] for n,t in diff}=={'m05a04d'} and {t for n,t in diff}=={MOD,MRL}
                elif name==COM:
                    assert len(diff)==10
                    assert {n for n,t in diff}==set(PATROLS)|{WAY,'table/stage/kowareObjData/m05d',
                        'stage/m05d/m05a04d/collision/m05a04d-a-w00','stage/m05d/m05a04d/collision/m05a04d-a-w00-shell'}
                    for k in diff:
                        if k[0] not in PATROLS:continue
                        assert k[1]==KIND
                        def other(raw):
                            obj=xfs.parse(raw)
                            item,=[o for o in xfs.walk(obj) if o.get('mAreaNo')==4 and o.get('mMapNo')==5]
                            item['mAreaDataArray']['mpArray']=[]
                            return obj
                        assert other(a[k])==other(b[k])
        with zipfile.ZipFile(patch) as update,zipfile.ZipFile(restore) as undo:
            assert update.testzip() is None and undo.testzip() is None
            assert set(update.namelist())==set(undo.namelist())==files
            for n in new.namelist():
                assert (update if n in files else old).read(n)==new.read(n)
                assert (undo if n in files else new).read(n)==old.read(n)
    print('Verified 244 unchanged files and 3 replacements. Applying V7 to V6 matches the full ZIP. Rollback matches V6.')
    print(patch.name,patch.stat().st_size)
    with (folder/'SHA256SUMS.txt').open('a') as f:
        f.write(sha256(patch.read_bytes()).hexdigest()+'  '+patch.name+'\n')
if __name__=='__main__':upgrade(Path(sys.argv[1]),Path(sys.argv[2]))
