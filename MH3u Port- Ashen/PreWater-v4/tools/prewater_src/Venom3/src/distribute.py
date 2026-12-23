from ship import *
import assess,walk,saliva,sys
def bundle():
    out=Path('Venom/build')
    assert sha256(PACK.read_bytes()).hexdigest()in(out/'audit.log').read_text()
    assert 'Route and ARM tests passed' in (out/'walk.log').read_text()
    with zipfile.ZipFile(PACK) as z:
        records={n[len(ROOT):]:z.read(n) for n in z.namelist()}
    restore={k:get(k)for k in (f.SUB,f.TUNDRA,f.IPS,COM)}
    write(out/'RestoreCoastalV7.zip',restore)
    added=set(records)-set(restore)
    assert len(added)==23
    (out/'added-files.txt').write_text(''.join(ROOT+k+'\n'for k in sorted(added)))
    packs=[PACK];rebuilt={}
    for j,key in enumerate(['shared','em085_13.arc','ems034_13.arc','em047_13.arc'],1):
        subset={n:b for n,b in records.items() if (n.endswith(key) if j>1 else '/arc/enemy/' not in n)}
        path=Path(f'VenomHunts-{j}.zip')
        write(path,subset);packs.append(path)
        with zipfile.ZipFile(path)as z:
            for n in z.namelist():
                assert n not in rebuilt
                rebuilt[n]=z.read(n)
    assert rebuilt=={ROOT+n:b for n,b in records.items()}
    def listing(files):return ''.join(sha256(p.read_bytes()).hexdigest()+'  '+p.name+'\n'for p in files)
    (out/'SHA256SUMS.txt').write_text(listing(packs+[out/'RestoreCoastalV7.zip']))
    kit=Path('VenomHunts-Tools.zip')
    src=Path('Venom/src').resolve()
    modules={Path(m.__file__).resolve() for m in sys.modules.values() if str(getattr(m,'__file__',None)).startswith(str(src)+'/')}
    with zipfile.ZipFile(kit,'w',compression=8) as z:
        for n in [Path('Venom/README.md'),Path('Venom/BUILD.md'),*sorted(out.iterdir())]:
            z.write(n,n.name)
        for n in sorted(modules|{src/'requirements.txt',src/'LICENSE'}):
            z.write(n,'Venom/src/'+n.name)
    with zipfile.ZipFile(kit)as z:
        assert not z.testzip()
        print('Tools kit',len(z.namelist()),'files',kit.stat().st_size)
    print('All 4 ZIPs reassemble correctly. 27 game files match.')
    Path('VenomHunts-SHA256.txt').write_text(listing(packs+[kit]))
    for p in packs+[kit,Path('VenomHunts-SHA256.txt')]:p.chmod(0o644)
if __name__=='__main__':bundle()
