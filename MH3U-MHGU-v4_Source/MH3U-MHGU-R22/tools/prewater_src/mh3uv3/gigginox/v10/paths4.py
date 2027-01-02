"""Shared binary I/O for the G2 overlay."""
import os,zipfile,hashlib
from pathlib import Path
from struct import pack,unpack_from as up,pack_into as wr
from arcpack import read,build
bpath='romfs/nativeNX/arc/enemy/em003_12.arc'
def change(rows,at,b):
 rows[at]=(*rows[at][:2],bytes(b))
def hx(b):return hashlib.sha256(b).hexdigest()
