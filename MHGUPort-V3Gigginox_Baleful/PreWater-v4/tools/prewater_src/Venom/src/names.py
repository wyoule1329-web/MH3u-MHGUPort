"""Append the two new display labels to the last custom map's resident text table."""
import struct
TUNDRA='romfs/nativeNX/mhgu_de/tundra.bin'
MOON=['Tower (Night)','Tour (nuit)','Turm (Nacht)','Torre (notte)','Torre (noche)','塔（夜）','塔（夜）']
LUCENT=['Lucent Nargacuga','Nargacuga sélénite','Mondlicht-Nargacuga','Nargacuga iridescente','Nargacuga lunar','月迅龍','月迅龙']

def labels(raw):
    assert raw[:8]==b'MH4P\x02\0\x01\0'
    assert struct.unpack_from('<4sII',raw,32)==(b'TXTA',44,76)
    s=raw[44:]
    assert struct.unpack_from('<5I',s)==(1,48,129,1,20)
    old=[s[o:].split(b'\0')[0].decode() for o in struct.unpack_from('<7I',s,20)]
    # Seven languages, rows stored in language-major order as in portdata.py.
    table=bytearray(36+4*21)
    def string(v):
        o=len(table)
        table.extend(v.encode()+b'\0')
        return o
    struct.pack_into('<I',table,0,2)
    struct.pack_into('<4I',table,4,string('questMessage'),129,2,36)
    struct.pack_into('<4I',table,20,string('monsterName'),288,1,92)
    for i in range(7):
        struct.pack_into('<II',table,36+i*8,string(old[i]),string(MOON[i]))
        struct.pack_into('<I',table,92+i*4,string(LUCENT[i]))
    table.extend(b'\0'*(-len(table)%4))
    return raw[:40]+struct.pack('<I',len(table))+table
