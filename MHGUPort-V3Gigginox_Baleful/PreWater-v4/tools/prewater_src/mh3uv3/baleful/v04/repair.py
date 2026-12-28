"""Read v3 material tracks for the optional regression tests."""
from struct import Struct, unpack_from as read
from sweepfix import REGULAR,BALEFUL
import zlib
ENTRY=Struct('<15I')


def tag(label):
    return zlib.crc32(label.encode('ascii')) ^ 0xffffffff


def clips(blob, row):
    buf = blob[row[14]:row[14]+row[12]]
    count, = read('<I',buf)
    result = []
    for off in read('<%dI'%count,buf,4):
        frames, flags, cb, name = read('<4I',buf,off)
        tracks = read('<%dI'%((flags&65535)>>2),buf,off+16)
        result.append((frames,flags,name,[buf[t:] for t in tracks]))
    return result


