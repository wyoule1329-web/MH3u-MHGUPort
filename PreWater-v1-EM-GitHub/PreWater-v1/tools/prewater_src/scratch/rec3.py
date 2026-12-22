from item3 import *
f=dict(font('res'));b=Path('scratch/3u.elf').read_bytes()
a=g3(f['Item00'])
for o in range(0xf2a400,0xf34c00,4):
 v=struct.unpack_from('>12H',b,o)
 if not v[0] in [934,935,936,937,1292,1520] or not 0<v[1]<10:continue
 if (max(v[1:8:2])>12):continue
 if sum(k in [934,935,936,937,1292,1520] for k in v[:8:2])<1:continue
 print(hex(o),'from',struct.unpack_from('>H',b,o-12)[0],'next',v[8],[(k,q) for k,q in zip(v[:8:2],v[1:8:2])])
