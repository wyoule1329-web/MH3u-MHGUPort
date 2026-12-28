"""Rebuild the G2 v12 update from an installed v11 folder or two earlier update ZIPs."""
import argparse
import io
import json
import zipfile
from pathlib import Path
from skin12 import NS, BOSS, V11, BOSS11, update, patch, digest as hx
from arcpack import read, build
from verify12 import verify
NAME='Gigginox-G2-v11-to-v12.zip'
def get(root,name,expected):
    if root.is_dir():
        data=(root/name).read_bytes()
    else:
        with zipfile.ZipFile(root) as z:
            if z.namelist().count(name)!=1:
                raise ValueError(f'Expected exactly one {name} in {root}')
            data=z.read(name)
    if hx(data)!=expected:
        raise ValueError(f'Unexpected v11 input for {name} in {root}')
    return data

def main():
    if not __debug__:raise SystemExit('Run without -O to enable verification')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--v11',type=Path,required=True,help='Installed v11 folder or v10-to-v11 ZIP')
    p.add_argument('--v10',type=Path,help='v9-to-v10 ZIP containing the current boss ARC')
    p.add_argument('--out',type=Path,required=True,help='New output directory')
    a=p.parse_args()
    if a.out.exists():p.error('Use a new output directory')
    old={NS:get(a.v11,NS,V11),BOSS:get(a.v10 or a.v11,BOSS,BOSS11)}
    new={NS:patch(old[NS]),BOSS:build(update(read(old[BOSS])[1]),6)}
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w') as z:
        for path,data in new.items():
            info=zipfile.ZipInfo(path)
            info.create_system=3
            info.external_attr=0o100644<<16
            z.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(buf) as z:
        assert z.namelist()==[NS,BOSS] and z.testzip() is None
        actual={path:z.read(path) for path in z.namelist()}
        assert actual==new
        print('PASS ZIP CRC and decompression. Only the module and the private Gigginox archive are present.')
        verify(old[NS],actual[NS],old[BOSS],actual[BOSS])
    hashes={k:{'v11':hx(old[k]),'v12':hx(actual[k])} for k in actual}
    a.out.mkdir(parents=True)
    (a.out/'upgrade.json').write_text(json.dumps(hashes,indent=2)+'\n')
    (a.out/NAME).write_bytes(buf.getvalue())
    print('Update SHA-256',hx(buf.getvalue()))

if __name__=='__main__':main()
