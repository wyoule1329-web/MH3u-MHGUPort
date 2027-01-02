from ship import *
import migration,fieldcheck
def movement():
    with zipfile.ZipFile(PACK)as z0:
        raw=z0.read(ROOT+f.SUB)
        fetch=lambda n:z0.read(ROOT+NX+n)
        fieldcheck.board(raw)
        v.QIDS[HUNT]=45
        crater.ANCHOR[11]=11102
        fieldcheck.lookup(raw,read,fetch)
        # Add back the unmodified V7 quests for the movement regression.
        subset={n[len(ROOT):]:z0.read(n)for n in z0.namelist() if n in (ROOT+f.SUB,ROOT+COM) or '/arc/quest/' in n}
        for q in v.QIDS:
            if q==HUNT:continue
            p=NX+f'loc/arc/quest/q{q:07}.arc'
            subset[p]=get(p)
    import io
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,'w')as out:
        for n,b in subset.items():out.writestr(ROOT+n,b)
    old=v.timers
    v.timers=lambda get:{**old(get),45:times()}
    migration.test(stream,'Lucent-v5/build/MH3U-Port-Lucent-v5.zip')
if __name__=='__main__':movement()
