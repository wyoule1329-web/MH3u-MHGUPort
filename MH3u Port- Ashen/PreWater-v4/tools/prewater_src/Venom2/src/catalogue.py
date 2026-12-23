from fields import *
def itemnames():
    b=next(b for n,t,b in port.arc(Path('scratch/gu/nativeNX/eng/arc/resident_eng.arc').read_bytes()) if n.endswith('itemData_eng'))
    return [s.decode() for s in b[-struct.unpack_from('<I',b,32)[0]:].split(b'\0')][::2]
def threeitems():
    b=next(b for n,t,b in cafe_arc(CAFE/'arc/ID/ID_res_eng.arc') if n.endswith('Item00_eng'))
    return [s.decode('utf8','replace') for s in b[-struct.unpack_from('>I',b,32)[0]:].split(b'\0')]
