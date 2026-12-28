"""Generate the one-file incremental update from the existing v7 mod."""
import argparse, json, zipfile, io
from pathlib import Path
from rage8 import patch, digest, NS, BOSS, V7
from verify8 import verify
from regress8 import exercise

OUTPUT = 'Gigginox-G2-v7-to-v8.zip'

def source(p,member):
    if p.is_dir():
        return (p/member).read_bytes()
    with zipfile.ZipFile(p) as z:
        if z.namelist().count(member)!=1:
            raise ValueError('Expected exactly one '+member)
        return z.read(member)

def main():
    if not __debug__: raise RuntimeError('Run with assertions enabled.')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--v7',type=Path,required=True,help='Installed v7 mod directory or the v6-to-v7 ZIP')
    p.add_argument('--out',type=Path,required=True,help='New output directory')
    args = p.parse_args()
    src = {path:source(args.v7,path) for path in V7}
    if any(digest(b)!=V7[path] for path,b in src.items()):
        raise ValueError('This build requires the released v7 module and boss archive.')
    new = patch(src[NS])
    tmp = io.BytesIO()
    with zipfile.ZipFile(tmp,'w') as z:
        zi=zipfile.ZipInfo(NS)
        zi.create_system=3
        zi.external_attr=0o100644 << 16
        z.writestr(zi,new,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(tmp) as z:
        assert z.testzip() is None and z.namelist()==[NS]
        binary=z.read(NS)
    assert binary==new
    verify(src[NS],binary,src[BOSS])
    exercise(binary)
    data={NS:{'v7':V7[NS],'v8':digest(new)},BOSS:{'unchanged':V7[BOSS]}}
    args.out.mkdir(parents=True,exist_ok=False)
    (args.out/'upgrade.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
    (args.out/OUTPUT).write_bytes(tmp.getvalue())
    print('PASS ZIP CRC and contents. The only file in the incremental update is '+NS+'.')
    print('v8 module SHA-256',digest(binary))

if __name__=='__main__': main()
