from look import *
from catalogue import threeitems,itemnames
import gather
names=threeitems()
for ad in [0xfaaff0,0xfb067c,0xfbc7e8,0xfbcb0c]:dump(ad,2)
for ad in [0xfba38c,0xfba3e8,0xfbaed4,0xfbb258,0xfbbb5c,0xfbbe40,0xfbc7e8,0xfbcb0c]:
 nameset=[]
 for j in range(40):
  pos=u(ad+4*j)-d
  if pos<0xfb8000 or pos>0xfbcd00:break
  row=[]
  for k in range(25):
   w,idx=struct.unpack_from('>HH',e,pos+4*k)
   if w==65535:break
   if w:row.append(names[idx])
  nameset+=row
 print(hex(ad),len(set(nameset)),[s for s in sorted(set(nameset)) if any(y in s for y in ['Ore','crystal','crust','Stone','Charm','Sphr','Shard','Fuc','sphere','Sphere'])], 'missing',set(nameset)-set(itemnames()))
for x in gather.fixed((CAFE/'pop/m005_000004_f_pop.pop').read_bytes()):print(x[0],x[6:])
for i in range(12,12+29*45,45):
 b=(CAFE/'quest/btl/q_11701.quest_btl').read_bytes()[i:i+45]
 print(b[3],b[7],b[8:21].hex(),np.array(struct.unpack_from('>6f',b,21)).round().astype(int))
