"""Read a GU boss archive and its internal shell index."""
import re,struct,zlib
from collections import defaultdict
DIR = struct.Struct('<64sIIII')
PAIR = struct.Struct('<II')
HEADER = struct.Struct('<4sHHI')
PATH = re.compile(rb'(?:effect|enemy|sound|shell)\\[0-9A-Za-z_+\\./-]+')

def key(name, kind):
    return zlib.crc32(name.encode('ascii')) ^ 0xffffffff, kind

def resources(blob):
    magic,ver,n,reserved=HEADER.unpack_from(blob)
    assert (magic,ver,reserved)==(b'ARC\0',17,0)
    p=(12+n*80+32767)&~32767
    out={}
    for i in range(n):
        name,kind,size,flags,offset=DIR.unpack_from(blob,12+80*i)
        name=name.partition(b'\0')[0].decode('ascii')
        assert flags>>29==2 and offset==p and 0<size<=len(blob)-offset
        obj=zlib.decompressobj()
        data=obj.decompress(blob[p:p+size])+obj.flush()
        assert obj.eof and not obj.unused_data and not obj.unconsumed_tail
        assert len(data)==flags&0x1fffffff and key(name,kind) not in out
        out[key(name,kind)]=(i,name,data)
        p+=size
    assert p==len(blob)
    return out

def manifest(data):
    magic,ver,n,pad=HEADER.unpack_from(data)
    assert magic==b'ARCS' and ver==17 and len(data)==12+8*n
    ids=list(PAIR.iter_unpack(data[12:]))
    assert len(set(ids))==n
    return ids

def dependencies(rows, members):
    # Search the path fields in the assets themselves as a second check.
    # A shared base name references both material and model in this archive.
    table=defaultdict(list)
    for k,(_,name,_) in rows.items():
        table[name].append(k)
    count=0
    ext=set()
    for k in members:
        if k not in rows: continue
        for item in PATH.finditer(rows[k][2]):
            name=item.group().decode('ascii')
            assert name in table, (k,name)
            count+=1
            ext.update(table[name])
    return count,ext-set(members)
