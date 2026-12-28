"""Single-file overlay for the PreWater Gigginox/Baleful v5 runtime retained by v8."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from hashlib import sha256
from struct import pack,unpack_from,pack_into
import sys

MODULE='exefs/subsdk1'
BASE='4f3156dc1a5509ca037947185e036271b25998d5bf5f517a51cee282f5c173dc'
CODE='1ab8227d28eb79cbda71797df2def26c25673eec5f10d2183757d7c42853a64f'
OUT=Path('dist/Save-Selection-Gear-v8-to-v9.zip')
# The four calls in the mod's existing read, parse, pack and write adapters.
CALLS={0xfd0:(0x29e30,0x16f000),0xcd0:(0x2a818,0x16f59c),
       0xc88:(0x281a0,0x16f63c),0xf88:(0x28710,0x16f658)}
def digest(d):return sha256(d).hexdigest()
def read(path):
    if path.is_dir():return (path/MODULE).read_bytes()
    if path.name=='subsdk1':return path.read_bytes()
    with ZipFile(path) as f:return f.read(MODULE)
def branch(at,to):
    assert not (to-at)&3
    return pack('<I',0xeb000000|(((to-at-8)//4)&0xffffff))
def verify_nso(b):
    assert b[:4]==b'NSO0' and len(b)==2334664
    for i in range(3):
        off,va,size=unpack_from('<3I',b,16+16*i)
        assert sha256(b[off:off+size]).digest()==b[160+32*i:192+32*i]
def make(old):
    if digest(old)!=BASE:
        raise ValueError("The input must be the unchanged subsdk1 from Baleful v5, still used by v6, v7 and v8.")
    verify_nso(old)
    code=Path(__file__).with_name('preview.bin').read_bytes()
    assert digest(code)==CODE and len(code)<=0x1000
    out=bytearray(old)
    assert not any(out[0x16f100:0x170100])
    out[0x16f100:0x16f100+len(code)]=code
    for site,(orig,entry) in CALLS.items():
        assert out[256+site:260+site]==branch(site,orig)
        out[256+site:260+site]=branch(site,entry)
    # Add one private page after all existing mod state. Existing addresses,
    # imports, module identity, file offsets, data and rodata stay in place.
    assert sum(unpack_from('<3I',old,0x34))==0x252000
    pack_into('<I',out,0x3c,0x187c0)
    assert sum(unpack_from('<3I',out,0x34))==0x253000
    out[160:192]=sha256(out[256:0x184100]).digest()
    verify_nso(out)
    assert out[0x170100:]==old[0x170100:]
    return bytes(out)
def main():
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("python build9.py /path/to/merged-v8-folder")
    old=read(Path(sys.argv[1]))
    new=make(old)
    OUT.parent.mkdir(exist_ok=True)
    info=ZipInfo(MODULE,(2026,12,28,0,0,0))
    info.external_attr=0o100644<<16
    with ZipFile(OUT,'w') as z:z.writestr(info,new,compress_type=ZIP_DEFLATED,compresslevel=9)
    with ZipFile(OUT) as z:
        assert z.namelist()==[MODULE] and z.read(MODULE)==new and z.testzip() is None
    print('PASS  Runtime input, patch bounds, all three segment hashes, ZIP contents and CRC.')
    print('Before',digest(old))
    print('After ',digest(new))
if __name__=='__main__':main()
