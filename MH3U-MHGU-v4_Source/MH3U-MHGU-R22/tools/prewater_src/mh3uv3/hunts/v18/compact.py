"""Optional slow ZIP compression for space-limited workspaces. Files are unchanged."""
import sys,zlib,zopfli.zlib
from struct import pack
from pathlib import Path
from zipfile import ZipFile

def compact(source,target):
    with ZipFile(source) as z:
        files={k:z.read(k) for k in z.namelist()}
    central=bytearray()
    with open(target,'xb') as out:
        for k,d in files.items():
            name=k.encode('ascii')
            start=out.tell()
            raw=zopfli.zlib.compress(d,numiterations=8)[2:-4]
            assert zlib.decompress(raw,-15)==d
            hdr=pack('<5H3I2H',20,0,8,0,0x5c21,zlib.crc32(d),len(raw),len(d),len(name),0)
            out.write(b'PK\x03\x04'+hdr+name+raw)
            central+=b'PK\x01\x02'+pack('<H',0x314)+hdr+pack('<HHHII',0,0,0,0o100644<<16,start)+name
        offset=out.tell()
        out.write(central)
        out.write(pack('<4s4HIIH',b'PK\x05\x06',0,0,len(files),len(files),len(central),offset,0))
    with ZipFile(target) as z:
        assert z.testzip() is None and {k:z.read(k)for k in z.namelist()}==files
if __name__=='__main__':compact(*map(Path,sys.argv[1:]))
