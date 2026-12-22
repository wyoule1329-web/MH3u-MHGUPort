from refs import *
v.FAM[45]=45;v.SCRIPTS[45]=(0,5)
try:print(v.links(45),v.transitions(45))
except Exception as e:print(str(e)[:185])
print('loops',v.points(45)[1])
for m in ('em016_00','ems011_00','em047_00',45,56):
 rows=mon(m)
 print(m,[(n.split('/')[-1],hex(t),len(b))for n,t,b in rows if (n.startswith('enemy/') and ('attack' in n or 'shell' in n or 'hagi_s4' in n)) or 'shell/' in n and len(b)<2000][:12])
 for n,t,b in rows:
  if t==0x70bb64ba:
   print(n,len(b),b[:16].hex())
   for i in range((len(b)-8)//40):
    print(i,b[8+i*40:48+i*40].hex())
for q in [11276,11277,11195,11196]:
 print(q, [a for a in json.load(open('sources/3.index.json')) if f'{q:07}' in a][:2],sum(any(f'{q:07}' in a for a in t.namelist())for t in z))
