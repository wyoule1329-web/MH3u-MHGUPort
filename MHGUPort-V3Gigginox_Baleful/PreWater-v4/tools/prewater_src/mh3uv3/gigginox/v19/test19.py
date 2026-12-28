"""Check the v19 overlay against the supplied v18 build without installing it."""
import argparse, zipfile, json
from pathlib import Path
from build19 import BOSS,UPDATE,resources,manifest,dependencies,verify,digest,ARCS

GIGGI='romfs/nativeNX/arc/enemy/ems044_12.arc'
QUEST='romfs/nativeNX/loc/arc/quest/q0011162.arc'
REQUIRED={'exefs/subsdk1':'e8c74fd8a50e86ab88ee6bd7aa5549a7fbadd24681be7410285e98222ceb9809',
          QUEST:'4d416cb194f45f3e4a7f160cbd64fef94dbf10521de2caffcde6cf8a8b717767',
          GIGGI:'a9a435f0bf726d6439cf8535d32fcd147375febb291cc647c7d3594c5a9073d5'}
def check_quest(base):
    r=resources((base/QUEST).read_bytes())
    by_name={(typ,k.split('\\')[-1]):data for (_,typ),(_,k,data) in r.items()}
    assert len(r)==len(by_name)==20
    qdl=next(data for _,k,data in r.values() if k.endswith('questLink_0011162'))
    assert len(qdl)==308
    for a in range(8,len(qdl),20):
        typ=int.from_bytes(qdl[a:a+4],'little')
        n=qdl[a+4:a+20].split(b'\0')[0].decode('ascii')
        if a==288:n='questPlus_'+n
        assert (typ,n) in by_name
    loose=0
    for (_,kind),(_,k,d) in r.items():
        if k.startswith('quest'):continue
        suffix={0xe0bb1c:'.qdl',0x242bb29a:'.gmd',0x1bbfd18e:'.ext'}[kind]
        assert (base/'romfs/nativeNX'/(k.replace('\\','/')+suffix)).read_bytes()==d,k
        loose+=1
    assert loose==9
    print('PASS All 15 quest links resolve and all nine loose quest files match their packed copies.')

def main():
    if not __debug__: raise SystemExit('Enable assertions for this test.')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--v18',type=Path,required=True)
    p.add_argument('--release',type=Path,required=True)
    a=p.parse_args()
    for rel,h in REQUIRED.items():
        assert digest((a.v18/rel).read_bytes())==h,rel
    with zipfile.ZipFile(a.release/UPDATE) as z:
        assert z.namelist()==[BOSS] and z.testzip() is None
        old=(a.v18/BOSS).read_bytes()
        new=z.read(BOSS)
    assert {BOSS:{'v18':digest(old),'v19':digest(new)}}==json.loads((a.release/'upgrade.json').read_text())
    verify(old,new)
    check_quest(a.v18)
    r=resources((a.v18/GIGGI).read_bytes())
    [small]=[data for (_,t),(_,k,data) in r.items() if t==ARCS]
    keys=manifest(small)
    assert len(keys)==23 and not set(keys)-r.keys()
    assert not dependencies(r,keys)[1]
    n,extra=dependencies(r,r)
    assert not extra
    print(f'PASS All 23 Giggi shell keys and {n} detected resource paths resolve locally.')
    print('PASS Expected v18 module, Giggi, boss and Tundra quest inputs. Only the boss archive is in the ZIP.')
if __name__=='__main__':main()
