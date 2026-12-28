"""Rebuild the G2 v18 update from an installed v17 folder or three earlier update ZIPs."""
import argparse
import io
import json
import zipfile
from pathlib import Path
from upgrade18 import NS, BOSS, GIGGI, QUEST, INPUTS, module, digest as hx
from test18 import verify
NAME='Gigginox-G2-v17-to-v18.zip'
def get(root,name,expected):
    if root.is_dir():
        data=(root/name).read_bytes()
    else:
        with zipfile.ZipFile(root) as z:
            if z.namelist().count(name)!=1:
                raise ValueError(f'Expected exactly one {name} in {root}')
            data=z.read(name)
    if hx(data)!=expected:
        raise ValueError(f'Unexpected v17 input for {name} in {root}')
    return data

def main():
    if not __debug__:raise SystemExit('Run without -O to enable verification')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--v17',type=Path,required=True,help='Installed v17 folder or v16-to-v17 ZIP')
    p.add_argument('--quest',type=Path,help='v15-to-v16 ZIP with the G2 quest')
    p.add_argument('--small',type=Path,help='v13-to-v14 ZIP with the live Giggi')
    p.add_argument('--out',type=Path,required=True,help='New output directory')
    a=p.parse_args()
    if a.out.exists():p.error('Use a new output directory')
    loc={NS:a.v17,BOSS:a.v17,GIGGI:a.small or a.v17,QUEST:a.quest or a.v17}
    old={k:get(loc[k],k,h) for k,h in INPUTS.items()}
    print('PASS Input SHA-256 values for v17 module, quest, Gigginox and Giggi.')
    new={NS:module(old[NS])}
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
        verify(old,actual[NS])
    hashes={k:{'v17':hx(old[k]),'v18':hx(actual[k])} for k in actual}
    a.out.mkdir(parents=True)
    (a.out/'upgrade.json').write_text(json.dumps(hashes,indent=2)+'\n')
    (a.out/NAME).write_bytes(buf.getvalue())
    print('Update SHA-256',hx(buf.getvalue()))

if __name__=='__main__':main()
