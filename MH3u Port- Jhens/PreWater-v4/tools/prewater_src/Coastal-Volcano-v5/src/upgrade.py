"""Audit V4 → V5 and build the incremental install."""
import zipfile,hashlib,sys
from pathlib import Path
from fifth import V4,ROOT,MODULE,COM,port,volcanic as vh
def upgrade(folder,v4):
    full=folder/'CoastalVolcanoV5.zip'
    patch=folder/'CoastalVolcanoV5-Patch.zip'
    assert port.digest(v4)==V4
    with zipfile.ZipFile(v4) as old,zipfile.ZipFile(full) as z:
        a=set(old.namelist());b=set(z.namelist())
        assert a<b and len(a)==len(old.namelist())==117 and len(b)==len(z.namelist())==247
        assert old.testzip() is None and z.testzip() is None
        changed={n for n in a if z.read(n)!=old.read(n)}
        assert changed=={ROOT+MODULE,ROOT+COM}
        assert b-a=={n.replace('0011197',f'{q:07}') for q in vh.QIDS for n in a if '0011197' in n}
        def index(f):
            rows=list(port.arc(f.read(ROOT+COM)))
            result={(name,t):data for name,t,data in rows}
            assert len(rows)==len(result)
            return result
        orig=index(old);updated=index(z)
        diff={n for n in orig if orig[n]!=updated[n]}
        assert diff=={(f'stage/_{kind}/map05/m05a{i:02}',t) for i in range(1,10) for kind,t in [('point_pos',0x450a16e3),('way_point',0x5f36b659)]}
        assert updated.keys()-orig.keys()=={(vh.routepath(m,n),t) for m in vh.SCRIPTS for n,t in vh.TYPES.items()}
        print('115 original files unchanged. Inside m42, 18 point and waypoint records updated, 35 new behavior resources.')
        with zipfile.ZipFile(folder/'RestoreCoastalV4.zip') as restore:
            assert set(restore.namelist())==changed and all(restore.read(n)==old.read(n) for n in changed)
        with zipfile.ZipFile(patch,'w') as dst:
            for n in sorted(changed|(b-a)):
                port.write(dst,n[len(ROOT):],z.read(n))
        with zipfile.ZipFile(patch) as check:
            assert check.testzip() is None and len(check.namelist())==132
            for n in b:
                assert (check if n in check.namelist() else old).read(n)==z.read(n)
        (folder/'new-files.txt').write_text('\n'.join(sorted(b-a))+'\n')
    print(patch.name,patch.stat().st_size,132,'V4 overlay matches all 247 files')
    with (folder/'SHA256SUMS.txt').open('a') as f:
        f.write(hashlib.sha256(patch.read_bytes()).hexdigest()+'  '+patch.name+'\n')
if __name__=='__main__':upgrade(Path(sys.argv[1]),Path(sys.argv[2]))
