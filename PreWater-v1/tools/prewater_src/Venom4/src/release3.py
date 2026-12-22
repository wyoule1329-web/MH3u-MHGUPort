"""Verify exact V2 patch and rollback, split installer, logs and rebuild kit."""
from ship import *
ROOT3=Path('Venom3')
OUT=ROOT3/'build'
def files(p):
    with zipfile.ZipFile(p)as z:
        assert z.testzip() is None
        assert all(n.startswith(ROOT) and '..' not in n for n in z.namelist())
        assert len(z.namelist())==len(set(z.namelist()))
        return {n[len(ROOT):]:z.read(n)for n in z.namelist()}
def release():
    checksum=sha256(PACK.read_bytes()).hexdigest()
    for p in ('audit.log','art.log','build.log','verify.log'):assert checksum in (OUT/p).read_text()
    assert 'Route and ARM tests passed' in (OUT/'walk.log').read_text()
    assert 'All eight registered Apex IDs excluded' in (OUT/'journal.log').read_text()
    v3=files(PACK);old=files('VenomHuntsV2.zip')
    assert set(v3)==set(old) and len(v3)==75
    delta={n:v for n,v in v3.items()if old[n]!=v}
    assert set(delta)=={f.TUNDRA,f.SUB,NX+'arc/enemy/em085_13.arc'}|{NX+f'arc/player/com/{s}/{i}/{p}.arc'for s in 'mf' for i in (543,544)for p in ('helm','body','arm','wst','leg')}
    put=Path('VenomHuntsV3-Update.zip')
    back=Path('VenomHuntsV3-RestoreV2.zip')
    write(put,delta);write(back,{n:old[n]for n in delta})
    assert old|files(put)==v3 and v3|files(back)==old
    (OUT/'changes.txt').write_text(''.join(ROOT+k+'\n'for k in sorted(delta)))
    lineup=[PACK,put,back];restored={}
    def group(n):
        if n.endswith('em085_13.arc'):return 2
        if n.endswith('ems034_13.arc'):return 3
        if n.endswith('em047_13.arc'):return 4
        if any(k in n for k in ('/arc/player/','/arc/weapon/','/micon_')):return 3
        return 1
    for i in range(1,5):
        part=PACK.with_name(PACK.stem+'-'+str(i)+'.zip')
        entry={k:b for k,b in v3.items()if group(k)==i}
        write(part,entry)
        data=files(part)
        assert set(data).isdisjoint(restored)
        restored.update(data)
        lineup.append(part)
    assert v3==restored
    tools=Path('VenomHuntsV3-Tools.zip')
    with zipfile.ZipFile(tools,'w',compression=8)as z:
        for p in sorted([*ROOT3.glob('*.md'),*OUT.glob('*.log'),OUT/'bind.png',OUT/'preview.png',OUT/'changes.txt',*list((ROOT3/'src').glob('*.py')),ROOT3/'src'/'LICENSE',ROOT3/'src'/'requirements.txt']):
            if p.name in ('distribute.py','release.py','release2.py'):continue
            z.write(p,str(p))
    with zipfile.ZipFile(tools)as z:assert not z.testzip()
    lineup.append(tools)
    for p in lineup:p.chmod(0o644)
    sums=Path('VenomHuntsV3-SHA256.txt')
    sums.write_text(''.join(sha256(p.read_bytes()).hexdigest()+'  '+p.name+'\n'for p in lineup))
    sums.chmod(0o644)
    print('Verified the split, update, rollback and source kit.',len(delta),'changed paths.')
if __name__=='__main__':release()
