"""Rebuild the G2 v16 update from an installed v15 folder or two earlier update ZIPs."""
import argparse
import io
import json
import zipfile
from pathlib import Path
from upgrade16 import NS, BOSS, GIGGI, QUEST, INPUTS, upgrade, digest as hx
from test16 import verify
NAME='Gigginox-G2-v15-to-v16.zip'
def get(root,name,expected):
    if root.is_dir():
        data=(root/name).read_bytes()
    else:
        with zipfile.ZipFile(root) as z:
            if z.namelist().count(name)!=1:
                raise ValueError(f'Expected exactly one {name} in {root}')
            data=z.read(name)
    if hx(data)!=expected:
        raise ValueError(f'Unexpected v15 input for {name} in {root}')
    return data

def main():
    if not __debug__:raise SystemExit('Run without -O to enable verification')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--v15',type=Path,required=True,help='Installed v15 folder or v14-to-v15 ZIP')
    p.add_argument('--monsters',type=Path,help='v13-to-v14 ZIP with both private monster archives')
    p.add_argument('--out',type=Path,required=True,help='New output directory')
    a=p.parse_args()
    if a.out.exists():p.error('Use a new output directory')
    loc={NS:a.v15,BOSS:a.monsters or a.v15,GIGGI:a.monsters or a.v15,QUEST:a.v15}
    old={k:get(loc[k],k,h) for k,h in INPUTS.items()}
    print('PASS Input SHA-256 values for v15 module, quest, Gigginox and Giggi.')
    new=upgrade(old)
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w') as z:
        for path,data in new.items():
            info=zipfile.ZipInfo(path)
            info.create_system=3
            info.external_attr=0o100644<<16
            z.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(buf) as z:
        assert z.namelist()==[NS,QUEST] and z.testzip() is None
        actual={path:z.read(path) for path in z.namelist()}
        assert actual==new
        print('PASS ZIP CRC and decompression. Only the module and the G2 quest archive are present.')
        verify(old,actual)
    hashes={k:{'v15':hx(old[k]),'v16':hx(actual[k])} for k in actual}
    a.out.mkdir(parents=True)
    (a.out/'upgrade.json').write_text(json.dumps(hashes,indent=2)+'\n')
    (a.out/NAME).write_bytes(buf.getvalue())
    print('Update SHA-256',hx(buf.getvalue()))

if __name__=='__main__':main()
