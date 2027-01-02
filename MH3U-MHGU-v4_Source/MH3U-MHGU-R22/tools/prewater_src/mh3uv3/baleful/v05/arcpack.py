"""Read MHGU v17 ARC files in their original entry order."""
import struct,zlib
def read(d):
    magic, ver, n = struct.unpack_from('<4sHH', d, 0)
    assert magic == b'ARC\0', magic
    out = []
    for i in range(n):
        name, th, cs, ds, off = struct.unpack_from('<64s4I', d, 0xC + 0x50 * i)
        raw = d[off:off + cs]
        size = ds & 0x1FFFFFFF
        data = zlib.decompress(raw) if (cs != size or raw[:1] == b'\x78') else raw
        assert len(data) == size, (name, len(data), size)
        out.append((name.split(b'\0')[0].decode('ascii'), th, data))
    return ver, out


