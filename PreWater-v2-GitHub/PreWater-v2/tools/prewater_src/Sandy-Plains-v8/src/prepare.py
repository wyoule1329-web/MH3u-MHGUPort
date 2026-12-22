"""Collect just the routing inputs from the supplied extracted MHGU files."""
from fields import *
from port import arc
import shutil
def prepare():
    gu=Path('scratch/gu/nativeNX')
    out=Path('scratch/sp5')
    out.mkdir(parents=True,exist_ok=True)
    for m in (32,44,56):
        src=gu/f'arc/enemy/em{m:03}_00.arc'
        rows=[r for r in arc(src.read_bytes()) if r[0].split('/')[1] in ('area_link','area_select','area_eat','area_patrol','map_info')]
        assert len(rows)==5
        (out/f'routes{m}.arc').write_bytes(pack(rows))
    for rel in ['arc/enemy/em056_00.arc']+[f'loc/arc/quest/q{q:07}.arc' for q in (11204,11231,11403,11405)]:
        dest=out/'gu/nativeNX'/rel
        dest.parent.mkdir(parents=True,exist_ok=True)
        if not dest.exists() or not dest.samefile(gu/rel):shutil.copyfile(gu/rel,dest)
if __name__=='__main__':prepare()
