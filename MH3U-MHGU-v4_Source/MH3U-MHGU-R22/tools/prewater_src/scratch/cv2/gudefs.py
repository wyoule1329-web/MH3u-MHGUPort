from magma import *
for a in [6,9]:
 rows=get(a)
 for n,i,nm,path,w,b,an in mats(rows):
  if n.endswith('d') and ((a==9 and i in (12,13,33)) or (a==6 and i in (0,23))):
   print(a,i,[(j,struct.unpack_from('<I',b,j+4)[0]) for j in range(0,204,12) if b[j]&15==3],np.frombuffer(an[56:],'<f4')[-5:].round(1),[hex(a) for a in w[3:8]])
 s=gs.parse(lights(rows))
 print([name for _,name,_,t in gs.objects(s)])
 print('scheduler',len(s['ents']),s['frames'],[(v['name'],v['kind']) for v in s['ents'] if v['times'] and len(v['times'])>1][:15])
