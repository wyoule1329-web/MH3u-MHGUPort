"""Create the v9 to v10 Gigginox ROMFS overlay from verified local files."""
import argparse,io,json,zipfile,os
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1'
from verify10 import verify
from bomb10 import update,read,build,hx,G9,BAS,bpath,BAS_PATH

NAME='Gigginox-G2-v9-to-v10.zip'

def member(path,key):
    if path.is_dir():
        for s in (key,key.removeprefix('romfs/')):
            if (path/s).is_file(): return (path/s).read_bytes()
        raise FileNotFoundError(key)
    if path.suffix.lower()=='.arc':return path.read_bytes()
    with zipfile.ZipFile(path) as z:
        hits=[v for v in z.namelist() if v in (key,key.removeprefix('romfs/'))]
        if len(hits)!=1:raise ValueError('Expected one '+key)
        return z.read(hits[0])

def main():
    if not __debug__:raise RuntimeError('Run Python with assertions enabled.')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--v9',required=True,type=Path,help='Installed v9 mod, em003_12.arc or the v6-to-v7 ROMFS update ZIP')
    p.add_argument('--gu',required=True,type=Path,help='Original MHGU ROMFS folder, ZIP or em004_00.arc')
    p.add_argument('--out',required=True,type=Path,help='New folder')
    args=p.parse_args()
    if args.out.exists():raise FileExistsError('Please select a new output directory.')
    v9=member(args.v9,bpath)
    bas=member(args.gu,BAS_PATH)
    if hx(v9)!=G9 or hx(bas)!=BAS:raise ValueError('Expected the v7-v9 Gigginox and original MHGU Basarios archives.')
    a,rows=read(v9);b,reference=read(bas)
    assert a==b==17
    result=build(update(rows,reference),6)
    dst=io.BytesIO()
    with zipfile.ZipFile(dst,'w') as z:
        zi=zipfile.ZipInfo(bpath)
        zi.create_system=3
        zi.external_attr=0o100644<<16
        z.writestr(zi,result,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
    with zipfile.ZipFile(dst) as z:
        assert z.testzip() is None and z.namelist()==[bpath]
        raw=z.read(bpath)
    version,loaded=read(raw)
    assert raw==result and version==a
    verify(rows,reference,loaded)
    args.out.mkdir(parents=True,exist_ok=False)
    (args.out/NAME).write_bytes(dst.getvalue())
    (args.out/'upgrade.json').write_text(json.dumps({bpath:{'v9':G9,'v10':hx(raw)}},indent=2)+'\n',encoding='utf-8')
    print('PASS ZIP CRC and decompression. Only the private Gigginox archive is present.')
    print('v10 archive SHA-256',hx(raw))
if __name__=='__main__':main()
