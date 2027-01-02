"""Build the MHGU Gigginox pair visual hotfix over the Baleful v2 installation.

Only Python's standard library is needed. Input can be one merged mod folder
or two earlier release ZIPs. The input files are never changed.
"""
from pathlib import Path
from struct import Struct, pack, pack_into, unpack_from as read
import argparse
import hashlib
import json
import zipfile
import zlib

REGULAR = 'romfs/nativeNX/arc/enemy/em003_12.arc'
BALEFUL = 'romfs/nativeNX/arc/enemy/em003_13.arc'
TARGETS = {
    REGULAR: '67e2f914a8f5503acd63849f90c3111a4d80c5620f4f360f3635c8eaac3d8d9a',
    BALEFUL: '69cec6a5a149ae03d4341522e9ec24f743f9b1e9e76d3bdb499d2c0ac15789a2',
}
ARCHIVE = 'Gigginox-and-Baleful-v2-to-v3.zip'
DIR = Struct('<64s4I')
ENTRY = Struct('<15I')
ALBEDO = 0xcd06f371
TYPE = 0xff << 21
MAT = 5
SWITCH = 4


def digest(data):
    return hashlib.sha256(data).hexdigest()


def tag(label):
    return zlib.crc32(label.encode('ascii')) ^ 0xffffffff


def descriptors(blob, row):
    return [read('<3I',blob,row[13]+12*j) for j in range(row[6]&4095)]


def clips(blob, row):
    buf = blob[row[14]:row[14]+row[12]]
    count, = read('<I',buf)
    result = []
    for off in read('<%dI'%count,buf,4):
        frames, flags, cb, name = read('<4I',buf,off)
        tracks = read('<%dI'%((flags&65535)>>2),buf,off+16)
        result.append((frames,flags,name,[buf[t:] for t in tracks]))
    return result


def map_bank(spec):
    """Keep native clip IDs and lengths. Two keys select one map for every tick."""
    bank = bytearray(pack('<I',len(spec)) + bytes(4*len(spec)))
    for j,(frames,flags,name,texture) in enumerate(spec):
        p = len(bank)
        pack_into('<I',bank,4+4*j,p)
        bank.extend(pack('<5I',frames,4|(flags&1),0,name,p+20))
        bank.extend(pack('<IBBH4I',ALBEDO,3,2,0,0,texture,frames,texture))
    return bytes(bank)


def repair(mrl):
    assert read('<4s6I',mrl) == (b'MRL\0',34,8,7,3000192096,28,560)
    rows = [ENTRY.unpack_from(mrl,560+60*i) for i in range(8)]
    main, old = rows[0], rows[SWITCH]
    assert (main[1],old[1]) == (tag('XfBA_A0__m03_blood'),0x833258c1)
    assert (main[6] >> 21 & 255,old[6] >> 21 & 255) == (3,4)
    assert main[2] == old[2] == 832
    assert old[3] == 0xd3b1d18e and old[3]>>12 == tag('BSAddAlpha')&0xfffff
    assert main[3] == rows[2][3] == 0x62b2d186
    assert descriptors(mrl,main)[13][1:] == (4,ALBEDO)
    assert descriptors(mrl,old)[10][1:] == (1,ALBEDO)
    assert descriptors(mrl,old)[13][1:] == (2,0xff5be372)
    assert old[12] == 444 and old[14]+old[12] == len(mrl)
    events = clips(mrl,old)
    assert [(n,f&1,h) for n,f,h,t in events] == [
        (60,0,0xe1716fde), (60,0,0x7d6a1348), (120,1,0x61eb3023)]
    # On this mod's model material 3 carries the calm skin. Its inherited
    # alternative 4 still used additive vein lighting, map 1 (rage) and map
    # 2 (wounds) as if they were Khezu's vein textures. Supply the exact
    # lit material 3 parameters in 4's own storage and keep its type tag.
    # Do not disturb any model name, binding, group or pointer offset.
    updated = bytearray(mrl)
    updated[old[13]:old[13]+old[2]] = mrl[main[13]:main[13]+main[2]]
    # No remaining opacity, diffuse-color or scrolling UV tracks. In case
    # this alternate is live at a rage boundary, expose the same private
    # G2N/G2R clips to the existing name-based controller.
    spec = [(n,f,h,4) for n,f,h,_ in events]
    extra = clips(mrl,main)[5:]
    assert [h for n,f,h,_ in extra] == [tag('G2N'),tag('G2R')]
    for (n,f,h,tracks),tex in zip(extra,(4,1)):
        assert len(tracks)==1 and read('<IBBH4I',tracks[0])==(ALBEDO,3,2,0,0,tex,n,tex)
        spec.append((n,f,h,tex))
    bank = map_bank(spec)
    assert len(bank)<=old[12]
    updated[old[14]:] = bank.ljust(old[12],b'\0')
    new = list(main)
    new[1] = old[1]
    new[6] = (main[6]&~TYPE)|(old[6]&TYPE)
    new[12:] = [len(bank),old[13],old[14]]
    ENTRY.pack_into(updated,560+60*SWITCH,*new)
    assert len(updated)==len(mrl)
    return bytes(updated)


def patch_arc(blob):
    """Retain all other zlib streams verbatim, including the shell manifest."""
    assert read('<4sHHI',blob) == (b'ARC\0',17,672,0)
    p = 12 + MAT*80
    name,kind,sz,flags,off = DIR.unpack_from(blob,p)
    assert name.rstrip(b'\0') == rb'enemy\em003\em003_00\mod\em003_00'
    assert kind==0x2749c8a8 and flags==(2<<29)|9212
    old = zlib.decompress(blob[off:off+sz])
    data = repair(old)
    new = zlib.compress(data,9)
    final = bytearray(blob[:off]+new+blob[off+sz:])
    pack_into('<I',final,p+68,len(new))
    for j in range(MAT+1,672):
        q = 12+80*j+76
        pack_into('<I',final,q,read('<I',blob,q)[0]+len(new)-sz)
    return bytes(final)


def source(path,key):
    if path.is_dir():
        raw = (path/key).read_bytes()
    else:
        with zipfile.ZipFile(path) as z:
            raw = z.read(key)
    if digest(raw) != TARGETS[key]:
        raise ValueError('Wrong base version for '+key)
    return raw


def main():
    if not __debug__:
        raise SystemExit('Use Python with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path,help='Merged Baleful v2 folder or regular v19 ZIP')
    parser.add_argument('--baleful',type=Path,help='Baleful v2 ZIP if using separate inputs')
    parser.add_argument('--out',type=Path,default=Path('dist'))
    args = parser.parse_args()
    data = {k:patch_arc(source(args.baleful if k==BALEFUL and args.baleful else args.base,k))
            for k in TARGETS}
    args.out.mkdir(parents=True, exist_ok=True)
    file = args.out/ARCHIVE
    if file.resolve() in {f.resolve() for f in (args.base,args.baleful) if f}:
        raise ValueError('Choose another output directory')
    with zipfile.ZipFile(file,'w') as z:
        for k,v in data.items():
            info = zipfile.ZipInfo(k,(2026,1,1,0,0,0))
            info.external_attr = 0o100644<<16
            info.create_system = 3
            z.writestr(info,v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(file) as z:
        assert z.testzip() is None and z.namelist()==list(data)
        assert all(z.read(k)==v for k,v in data.items())
    doc = {k:dict(sha256=digest(v),bytes=len(v),replaces=TARGETS[k]) for k,v in data.items()}
    (args.out/'manifest.json').write_text(json.dumps(doc,indent=2)+'\n')
    print('Checked',file,digest(file.read_bytes()))


if __name__ == '__main__':
    main()
