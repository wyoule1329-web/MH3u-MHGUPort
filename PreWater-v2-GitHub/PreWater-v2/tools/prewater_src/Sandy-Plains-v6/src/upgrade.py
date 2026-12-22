"""Package only the active files changed since the installed V5 update."""
import hashlib,sys,zipfile
from pathlib import Path
import port
from fields import NX,ROOT
def build(before,folder):
    full=folder/'SandyPlainsV6.zip'
    delta=folder/'SandyPlainsV5-to-V6.zip'
    assert hashlib.sha256(before.read_bytes()).hexdigest()=='32e22b6de51812d4e766469f60a5208e8d7fd672f0990d217db8893648786a6a'
    with zipfile.ZipFile(before) as old,zipfile.ZipFile(full) as new:
        unused={ROOT+NX+f'arc/stage/m41d/a{a:02}.arc' for a in (6,7,8)}
        assert set(old.namelist())-set(new.namelist())==unused
        assert not new.testzip() and len(set(new.namelist()))==len(new.namelist())==267
        changed={n for n in new.namelist() if new.read(n)!=old.read(n)}
        assert len(changed)==10 and ROOT+'exefs/subsdk1' in changed
        assert all('11285' in n or n.endswith(('/m40.arc','/subsdk1')) for n in changed)
        with zipfile.ZipFile(delta,'w') as out:
            for n in sorted(changed):
                assert n.startswith(ROOT)
                port.write(out,n[len(ROOT):],new.read(n))
        with zipfile.ZipFile(delta) as patch:
            assert not patch.testzip() and set(patch.namelist())==changed
            for n in new.namelist():
                assert (patch if n in changed else old).read(n)==new.read(n)
        print('Upgrade matches all 267 active files. Three unused scene archives can remain in place.')
    for f in (delta,full):
        f.chmod(0o644)
        print(f.name,f.stat().st_size,hashlib.sha256(f.read_bytes()).hexdigest())
if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]))
