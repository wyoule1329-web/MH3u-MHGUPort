"""Shared I/O for a small overlay on the released v3 files."""
from pathlib import Path
from struct import pack,unpack_from as up,pack_into as wr
import os,zipfile,hashlib
from arcpack import read,build
src=Path(os.environ.get('V3_ROOT','prior'))
base=Path('Patch')
qpath='romfs/nativeNX/loc/arc/quest/q0011162.arc'
bpath='romfs/nativeNX/arc/enemy/em003_12.arc'
gpath='romfs/nativeNX/arc/enemy/ems044_12.arc'
ns='exefs/subsdk1'
def emit(k,d):
 p=base/k;p.parent.mkdir(parents=True,exist_ok=True)
 p.write_bytes(d)
def save(k,r):
 blob=build(r,6)
 assert read(blob)[1]==r
 emit(k,blob)
def change(rows,at,b):
 rows[at]=(*rows[at][:2],bytes(b))
def hx(b):return hashlib.sha256(b).hexdigest()
def load():
 assert hx((src/bpath).read_bytes())=='ea2110f201403868b441eac6d77ee2f7b07277b08461adc4e96a37c1056e2855'
 return read((src/bpath).read_bytes())[1]
namespath='romfs/nativeNX/mhgu_de/tundra.bin'
