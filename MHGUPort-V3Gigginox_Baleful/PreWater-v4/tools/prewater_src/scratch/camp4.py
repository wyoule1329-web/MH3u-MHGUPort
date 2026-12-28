from check4 import *
for i in range(28,40):
 camp=list(arc(read('arc/stage/m%02dd/a00.arc'%i)))
 common=list(arc(read('loc/arc/stage/map_com/m%02d.arc'%i)))
 sis=next(b for n,t,b in common if b[:4]==b'SIS\0' and 'a00' in n)
 names=[n.split('/')[-1] for n,t,b in camp if t==tower.TEX and any(s in n.lower() for s in ('box','tent','camp','bed','item','kyan','tennt','hak','haru','sikyu','koya'))]
 print(i,len(camp),[n.split('/')[-1] for n,t,b in camp if t==tower.MOD],names)
 print('  ',[(struct.unpack_from('<H',sis,j+16)[0],np.round(struct.unpack_from('<3f',sis,j+4)).astype(int).tolist()) for j in range(28,28+28*struct.unpack_from('<I',sis,24)[0],28)][:5])
 if i==34:print([n.split('/')[-1] for n,t,b in camp if t==tower.TEX])
