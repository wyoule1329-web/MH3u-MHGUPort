"""Build the two G2 sweep fixes from the working Baleful v3 installation."""
from pathlib import Path
from struct import Struct, pack, pack_into, unpack_from as get
import argparse, json, hashlib, zipfile, zlib

REGULAR = 'romfs/nativeNX/arc/enemy/em003_12.arc'
BALEFUL = 'romfs/nativeNX/arc/enemy/em003_13.arc'
MOD = 'exefs/subsdk1'
BASE = {
 REGULAR:'d3475ae1985b026ab78e4fdcdf23b96a1a556c9aa80b58fe3ac71489b0e493ec',
 BALEFUL:'337c457a6f3313b60ea5e94caca8fafb0e5ce3764cb016193aec56bcebdb0051',
 MOD:'ed507dbbd29148b9846bb81e4bd0d5637546fc756ba5d81f7783e46dd9166b7f',
}
ARCHIVE='Gigginox-and-Baleful-v3-to-v4.zip'
FRONT={1:(38,57,89,107),11:(27,41,70,88),33:(31,42,65,88)}
REAR={2:(19,42,65,84),10:(27,57,71,88),34:(22,44,62,94),35:(22,44,62,94)}
Z=(0,0,0)
DIR=Struct('<64s4I')
TABLE=0x172540+256


def digest(d):
    return hashlib.sha256(d).hexdigest()


def checked(base,key):
    if base.is_dir():
        src=(base/key).read_bytes()
    else:
        with zipfile.ZipFile(base) as z:
            src=z.read(key)
    if digest(src)!=BASE[key]:
        raise ValueError('Expected working Baleful v3 input for '+key)
    return src


def groups(hts):
    assert hts[:4]==b'HTS\0'
    count,=get('<I',hts,8)
    result=[]
    start=16+count*8
    for i in range(count):
        n,p=get('<II',hts,16+i*8)
        assert p==start
        start+=48*n
        result.append(hts[p:start])
    assert start==len(hts)
    return result


def volume(a,b,shape,r,begin=Z,end=Z):
    # Hyper-specific to the contact table in these two em003 variants.
    return pack('<3H6xf3f4x3f4x',a,b,shape,r,*begin,*end)


def contact_tables(hde,hts):
    assert digest(hts)=='89dec0c99158e5d9f99247762e2d6d348c7fcc59e854f985caf45d71ead7b90e'
    assert hde[:4]==b'HDE\0' and get('<I',hde,8)[0] in (66,67)
    shapes=groups(hts)
    assert len(shapes)==32 and not shapes[-1]
    assert shapes[24]==shapes[29] and shapes[4]==shapes[14]
    # Only timed sweep copies may use the widened shapes. Keep the two
    # ordinary users of 29 on its identical twin 24. Group 4 stays stock.
    data=bytearray(hde)
    users=[i for i in range(get('<I',hde,8)[0]) if data[16+i*32+25] in (14,29)]
    assert users==[40,52]
    for i in users:
        assert data[16+i*32+25]==29
        data[16+i*32+25]=24
    # Each end gets a continuous tip radius and a short transverse capsule
    # that travels with the animated rim. No additional damage requests.
    shapes[29]=b''.join((
        volume(3,0,0,205),
        volume(102,3,2,175,(0,0,25),(0,0,50)),
        volume(100,102,2,145),
        volume(3,3,2,139,(-46,0,35),(46,0,35)),
    ))
    shapes[14]=b''.join((
        volume(140,141,2,126,(0,45,-40),(0,10,-15)),
        volume(141,142,2,153,(0,0,-50),(0,0,-30)),
        volume(142,143,2,205),
        volume(143,143,2,142,(-40,0,-40),(40,0,-40)),
    ))
    rebuilt=bytearray(hts[:16+8*len(shapes)])
    for i,block in enumerate(shapes):
        pack_into('<2I',rebuilt,16+8*i,len(block)//48,len(rebuilt))
        rebuilt.extend(block)
    assert groups(rebuilt)==shapes
    return bytes(data),bytes(rebuilt)


def enemy(src):
    assert get('<4sHHI',src)==(b'ARC\0',17,672,0)
    rows=[DIR.unpack_from(src,12+80*i) for i in range(672)]
    compressed=[src[start:start+n] for _,_,n,_,start in rows]
    assert rows[650][0].rstrip(b'\0').endswith(b'_attackdata')
    assert rows[651][0].rstrip(b'\0').endswith(b'_hitsize')
    updates=dict(zip((650,651),contact_tables(*map(zlib.decompress,compressed[650:652]))))
    # Preserve the compressed streams of all 670 unrelated resources.
    out=bytearray(src[:rows[0][4]])
    for i,(path,kind,n,flags,start) in enumerate(rows):
        stream=compressed[i]
        if i in updates:
            stream=zlib.compress(updates[i],9)
            flags=(2<<29)|len(updates[i])
        DIR.pack_into(out,12+80*i,path,kind,len(stream),flags,len(out))
        out.extend(stream)
    return bytes(out)


def routing(src):
    # In the existing action table, change the four lead tail selectors.
    # Keep the hook, the original HDE 62 matching rule, and all executable
    # instructions unchanged. The return was already mapped to group 14.
    out=bytearray(src)
    assert get('<3I',src,16)==(256,0,0x184000)
    assert src[160:192]==hashlib.sha256(src[256:0x184100]).digest()
    for i,(slot,frames) in enumerate({**FRONT,**REAR}.items()):
        p=TABLE+12*i
        expected=(62,4,14,25,40,1,2) if slot in REAR else (4,29,29,30,50,2,2)
        assert get('<12B',src,p)==(slot,*frames,*expected)
        if slot in REAR:
            out[p+6]=14
    out[160:192]=hashlib.sha256(out[256:0x184100]).digest()
    return bytes(out)


def main():
    if not __debug__:
        raise SystemExit('Run without -O so file verification is enabled.')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',type=Path,help='Merged v3 folder or v3 update ZIP')
    p.add_argument('--module',type=Path,help='Working v1 module ZIP if using separate inputs')
    p.add_argument('--out',type=Path,default=Path('dist'))
    args=p.parse_args()
    payload={k:enemy(checked(args.base,k)) for k in (REGULAR,BALEFUL)}
    payload[MOD]=routing(checked(args.module or args.base,MOD))
    args.out.mkdir(parents=True,exist_ok=True)
    out=args.out/ARCHIVE
    assert out.resolve() not in {f.resolve() for f in (args.base,args.module) if f}
    with zipfile.ZipFile(out,'w') as z:
        for key,data in payload.items():
            entry=zipfile.ZipInfo(key,(2026,1,1,0,0,0))
            entry.external_attr=0o100644<<16
            entry.create_system=3
            z.writestr(entry,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None and z.namelist()==list(BASE)
        assert all(z.read(k)==d for k,d in payload.items())
    meta={k:dict(replaces=BASE[k],sha256=digest(v),bytes=len(v)) for k,v in payload.items()}
    (args.out/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n')
    print('PASS installer',digest(out.read_bytes()))


if __name__=='__main__':
    main()
