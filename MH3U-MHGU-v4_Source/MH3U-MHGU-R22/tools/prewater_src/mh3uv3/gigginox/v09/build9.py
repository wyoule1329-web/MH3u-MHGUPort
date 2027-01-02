"""Rebuild the incremental v8 to v9 Gigginox mod locally."""
import argparse, json, os, io, zipfile
from pathlib import Path
from toughness9 import V8, V7, BOSS, NS, digest, patch9, rows, status_file
from verify9 import verify9

OUTPUT='Gigginox-G2-v8-to-v9.zip'

def source(p,member):
    if p.is_dir(): return (p/member).read_bytes()
    with zipfile.ZipFile(p) as z:
        if z.namelist().count(member)!=1:
            raise ValueError('Expected exactly one '+member)
        return z.read(member)

def main():
    if not __debug__:raise RuntimeError('Run with assertions enabled.')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--v8',type=Path,required=True,help='Installed v8 directory or v7-to-v8 update ZIP')
    parser.add_argument('--v7',type=Path,help='v6-to-v7 update ZIP with em003_12.arc, if --v8 is a ZIP')
    parser.add_argument('--wua',type=Path,required=True,help='Original MH3U Wii U WUA')
    parser.add_argument('--out',type=Path,required=True,help='New output folder')
    args=parser.parse_args()
    if args.out.exists():raise FileExistsError('Choose a new output folder')
    original=source(args.v8,NS)
    boss=source(args.v7 or args.v8,BOSS)
    if digest(original)!=V8 or digest(boss)!=V7[BOSS]:
        raise ValueError('Requires the stock v8 module and unchanged v7 Gigginox archive')
    os.environ['GIGGI_WUA']=str(args.wua.resolve())
    status=status_file()
    new=patch9(original,boss,status)
    tmp=io.BytesIO()
    with zipfile.ZipFile(tmp,'w') as z:
        item=zipfile.ZipInfo(NS)
        item.create_system=3
        item.external_attr=0o100644<<16
        z.writestr(item,new,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(tmp) as z:
        assert z.testzip() is None and z.namelist()==[NS]
        binary=z.read(NS)
    assert new==binary
    verify9(original,binary,boss,status)
    info={NS:{'v8':V8,'v9':digest(binary)},BOSS:{'unchanged':V7[BOSS]}}
    args.out.mkdir(parents=True,exist_ok=False)
    (args.out/'upgrade.json').write_text(json.dumps(info,indent=2)+'\n',encoding='utf-8')
    (args.out/OUTPUT).write_bytes(tmp.getvalue())
    print('PASS ZIP CRC and contents. Only exefs/subsdk1 is included.')
    print('v9 module SHA-256',digest(binary))
if __name__=='__main__':main()
