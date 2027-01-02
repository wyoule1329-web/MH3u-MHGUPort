"""Read and write MHGU archives in their original resource order.

Container (both games): 'ARC\\0', u16 version, u16 count, u32 0, then count x 0x50 entries
  {char path[64] (backslashes, no extension), u32 type hash, u32 compressed size,
   u32 decompressed size | flags << 29, u32 offset}, then the zlib streams.
GU (0x11): flags = 2 on every entry, all entries zlib-compressed, data starts at the header size rounded up
           to 0x8000 (zero padding), entries stored contiguously in table order.
4U (0x13): flags = 1 (5 on a few), data right after the header (aligned to 0x20); not needed for output.
"""
import os, struct, sys, zlib

GU_VERSION = 0x11
GU_FLAGS = 2
HEADER_ALIGN = 0x8000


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


def build(entries, level=9):
    """entries: [(path, type_hash, data)] -> GU arc bytes."""
    n = len(entries)
    hdr = 0xC + 0x50 * n
    start = (hdr + HEADER_ALIGN - 1) // HEADER_ALIGN * HEADER_ALIGN
    table = bytearray(); blobs = bytearray(); off = start
    for path, th, data in entries:
        name = path.encode('ascii')
        assert len(name) < 64, path
        z = zlib.compress(data, level)
        table += struct.pack('<64s4I', name, th, len(z), len(data) | (GU_FLAGS << 29), off)
        blobs += z; off += len(z)
    out = struct.pack('<4sHHI', b'ARC\0', GU_VERSION, n, 0) + table
    return bytes(out) + b'\0' * (start - len(out)) + bytes(blobs)


