from fields import *
from port import arc
from collections import Counter
base=zipfile.ZipFile('Lucent-v5/build/MH3U-Port-Lucent-v5.zip')
v8=zipfile.ZipFile('SandyPlainsV8.zip')
read=lambda n:base.read(ROOT+NX+n)
prev=lambda n:v8.read(ROOT+NX+n)
if __name__=='__main__':
 import sim,hashlib
 bb=v8.read(ROOT+'exefs/subsdk1')
 print('free',[q for q in range(11160,11200) if q not in dict(sim.Sim(bb).table())])
 print('module',hashlib.sha256(bb).hexdigest(),len(bb),[tuple(hex(v) for v in struct.unpack_from('<4I',bb,16+i*16)) for i in range(3)])
 print('maps',Counter(n.rsplit('/',2)[-2] for n in base.namelist() if 'nativeNX/arc/stage/m' in n and '/a0' in n))
 for f in sorted((CAFE/'arc/ID/map').glob('*')):
  for k,t,b in cafe_arc(f):
   if 'td_map_m05' in k:
    print(f,k);Image.fromarray(cafe_tex(b)).save('scratch/cv/'+k.split('/')[-1]+'.png')
 for a in [0,1,3,5,10]:
  print(a,[n.split('/')[-1] for n,t,b in cafe_arc(CAFE/f'arc/stage/m05/m05a{a:02}.arc') if t==0x58a15856 and n.startswith('stage')][:40])
 b=(CAFE/'quest/btl/q_11701.quest_btl').read_bytes()
 names=next(d for n,t,d in cafe_arc(CAFE/'arc/ID/ID_res_eng.arc') if n.endswith('/Monster_eng'))
 names=names[-struct.unpack_from('>I',names,32)[0]:].split(b'\0')
 print(b[:12].hex())
 print(' '.join(str(b[o+14])+':'+str(b[o+3]) for o in range(12,len(b)-4,45)))
 print({b[o+3]:names[b[o+3]] for o in range(12,len(b)-4,45)})
 for q in [11603,11701]:
  d=(CAFE/f'quest/us/q_{q}.quest').read_bytes()
  pos=d.index(struct.pack('<H',q))
  print(q,d[pos:pos+60].hex())
 for k,t,b in cafe_arc(CAFE/'arc/stage/m05/m05.arc'):
  if 'g00' in k:print(k.split('/')[-1],struct.unpack_from('>HHIII',b,16))
