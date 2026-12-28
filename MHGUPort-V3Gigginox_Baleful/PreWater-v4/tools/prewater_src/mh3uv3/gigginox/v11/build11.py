"""Rebuild v11 from an installed v10 directory or the earlier update packages."""
import argparse
import io
import json
import zipfile
from pathlib import Path
from giant11 import GIGGI, G10, grow
from skin11 import NS, BOSS10, V10, patch11
from paths4 import hx, build, read, bpath
from verify11 import check_runtime, check_giggi

NAME='Gigginox-G2-v10-to-v11.zip'

def get(root,name,expected):
    if root.is_dir():
        data=(root/name).read_bytes()
    else:
        with zipfile.ZipFile(root) as z:
            if z.namelist().count(name)!=1:
                raise ValueError(f'Expected exactly one {name} in {root}')
            data=z.read(name)
    if hx(data)!=expected:
        raise ValueError(f'Unexpected v10 input for {name} in {root}')
    return data

def main():
    if not __debug__:raise SystemExit('Run without -O to enable verification')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--v10',type=Path,required=True,help='Installed v10 folder or v9-to-v10 ZIP')
    p.add_argument('--v9',type=Path,help='v8-to-v9 ZIP containing subsdk1')
    p.add_argument('--v5',type=Path,help='v4-to-v5 ZIP containing the Giggi ARC')
    p.add_argument('--out',type=Path,required=True,help='New output directory')
    a=p.parse_args()
    if a.out.exists():p.error('Use a new output directory')
    boss=get(a.v10,bpath,BOSS10)
    old={NS:get(a.v9 or a.v10,NS,V10),GIGGI:get(a.v5 or a.v10,GIGGI,G10)}
    print('PASS Matched all three v10 input hashes. The delayed venom bomb and both Gigginox textures stay in the existing boss archive.')
    new={NS:patch11(old[NS]),GIGGI:build(grow(read(old[GIGGI])[1]),6)}
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w') as z:
        for path,data in new.items():
            info=zipfile.ZipInfo(path)
            info.create_system=3
            info.external_attr=0o100644<<16
            z.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(buf) as z:
        assert z.namelist()==[NS,GIGGI] and z.testzip() is None
        actual={path:z.read(path) for path in z.namelist()}
        assert actual==new
        print('PASS ZIP CRC and decompression. Only the module and the private Giggi archive are present.')
        check_runtime(old[NS],actual[NS],boss)
        check_giggi(old[GIGGI],actual[GIGGI])
    hashes={k:{'v10':hx(old[k]),'v11':hx(actual[k])} for k in actual}
    a.out.mkdir(parents=True)
    (a.out/'upgrade.json').write_text(json.dumps(hashes,indent=2)+'\n')
    (a.out/NAME).write_bytes(buf.getvalue())
    print('Update SHA-256',hx(buf.getvalue()))

if __name__=='__main__':main()
