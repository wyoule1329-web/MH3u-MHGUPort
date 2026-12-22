"""Repackage the audited zip in separately extractable subsets."""
from ship import *
ROOT2=Path('Venom2')
OUT=ROOT2/'build'
def release():
    checksum=sha256(PACK.read_bytes()).hexdigest()
    for p in ('audit.log','art.log','build.log'):assert checksum in (OUT/p).read_text()
    assert 'Route and ARM tests passed' in (OUT/'walk.log').read_text()
    assert 'All eight registered Apex IDs excluded' in (OUT/'journal.log').read_text()
    with zipfile.ZipFile(PACK) as z2,zipfile.ZipFile('VenomHunts.zip')as z1:
        assert z2.testzip() is None
        v2={n[len(ROOT):]:z2.read(n)for n in z2.namelist()}
        old={n[len(ROOT):]:z1.read(n)for n in z1.namelist()}
        for tag in ['sd','hd']:
            n=NX+'mhgu_de/micon_'+tag+'.tex'
            old[n]=get(n)
        restore={n:b for n,b in old.items() if v2[n]!=b}
        assert len(v2)==75 and len(old)==29
        loose=set(v2)-set(old)
        assert len(loose)==46 and all('/arc/player/'in n or '/arc/weapon/'in n for n in loose)
    lineup=[PACK];restored={}
    def group(n):
        if n.endswith('em085_13.arc'):return 2
        if n.endswith('ems034_13.arc'):return 3
        if n.endswith('em047_13.arc'):return 4
        if n in loose or '/micon_' in n:return 3
        return 1
    for i in range(1,5):
        part=PACK.with_name(PACK.stem+'-'+str(i)+'.zip')
        entry={k:b for k,b in v2.items()if group(k)==i}
        write(part,entry)
        with zipfile.ZipFile(part)as z:
            for n in z.namelist():
                assert n.startswith(ROOT) and n[len(ROOT):] not in restored
                restored[n[len(ROOT):]]=z.read(n)
        lineup.append(part)
    assert v2==restored
    (OUT/'V2-added-files.txt').write_text(''.join(ROOT+k+'\n'for k in sorted(loose)))
    back=Path('VenomHuntsV2-RestoreV1.zip')
    write(back,restore)
    assert old=={n:restore.get(n,v2[n])for n in v2 if n not in loose}
    lineup.append(back)
    tools=Path('VenomHuntsV2-Tools.zip')
    with zipfile.ZipFile(tools,'w',compression=8)as z:
        for p in sorted([*ROOT2.glob('*.md'),*OUT.glob('*.log'),OUT/'bind.png',OUT/'V2-added-files.txt',*list((ROOT2/'src').glob('*.py')),ROOT2/'src'/'LICENSE',ROOT2/'src'/'requirements.txt']):
            if p.name=='distribute.py':continue
            z.write(p,str(p))
    with zipfile.ZipFile(tools)as z:assert not z.testzip()
    lineup.append(tools)
    for p in lineup:p.chmod(0o644)
    Path('VenomHuntsV2-SHA256.txt').write_text(''.join(sha256(p.read_bytes()).hexdigest()+'  '+p.name+'\n'for p in lineup))
    print('Split reconstruction, checksums, restore overlay and source kit verified.',len(restore),'rollback paths')
if __name__=='__main__':release()
