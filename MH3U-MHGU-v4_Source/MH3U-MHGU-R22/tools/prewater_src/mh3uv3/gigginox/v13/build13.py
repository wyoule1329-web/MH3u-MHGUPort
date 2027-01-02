"""Rebuild the G2 v13 update from an installed v12 folder or two earlier update ZIPs."""
import argparse
import io
import json
import zipfile
from pathlib import Path
from brood13 import NS, BOSS, GIGGI, B12, G12, V12, patch, digest as hx
from test13 import verify
NAME='Gigginox-G2-v12-to-v13.zip'
def get(root,name,expected):
    if root.is_dir():
        data=(root/name).read_bytes()
    else:
        with zipfile.ZipFile(root) as z:
            if z.namelist().count(name)!=1:
                raise ValueError(f'Expected exactly one {name} in {root}')
            data=z.read(name)
    if hx(data)!=expected:
        raise ValueError(f'Unexpected v12 input for {name} in {root}')
    return data

def main():
    if not __debug__:raise SystemExit('Run without -O to enable verification')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--v12',type=Path,required=True,help='Installed v12 folder or v11-to-v12 ZIP')
    p.add_argument('--v11',type=Path,help='v10-to-v11 ZIP containing the v12 small Giggi ARC')
    p.add_argument('--out',type=Path,required=True,help='New output directory')
    a=p.parse_args()
    if a.out.exists():p.error('Use a new output directory')
    old={NS:get(a.v12,NS,V12)}
    boss=get(a.v12,BOSS,B12)
    get(a.v11 or a.v12,GIGGI,G12)
    print('PASS Input SHA-256 values for v12 module, Gigginox and Giggi.')
    new={NS:patch(old[NS])}
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w') as z:
        for path,data in new.items():
            info=zipfile.ZipInfo(path)
            info.create_system=3
            info.external_attr=0o100644<<16
            z.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(buf) as z:
        assert z.namelist()==[NS] and z.testzip() is None
        actual={path:z.read(path) for path in z.namelist()}
        assert actual==new
        print('PASS ZIP CRC and decompression. Only exefs/subsdk1 is present.')
        verify(old[NS],actual[NS],boss)
    hashes={k:{'v12':hx(old[k]),'v13':hx(actual[k])} for k in actual}
    a.out.mkdir(parents=True)
    (a.out/'upgrade.json').write_text(json.dumps(hashes,indent=2)+'\n')
    (a.out/NAME).write_bytes(buf.getvalue())
    print('Update SHA-256',hx(buf.getvalue()))

if __name__=='__main__':main()
