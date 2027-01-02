"""Shared I/O for a small overlay on the released v4 files."""
from pathlib import Path
from struct import pack,unpack_from as up,pack_into as wr
import os,zipfile,hashlib
from arcpack import read,build
src=Path("prior")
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
namespath='romfs/nativeNX/mhgu_de/tundra.bin'
