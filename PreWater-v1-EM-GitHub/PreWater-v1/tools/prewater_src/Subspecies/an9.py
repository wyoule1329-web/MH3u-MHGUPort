from armor9 import *
from look9 import hr
for m,h,src in [(73,55,46),(53,42,5)]:
 key=f'em{h:03}_00';u=hunt.cafe(one(m,'em_cmd00'));g=emc.parse(one(key,'_cmdtbl'))[1]
 print(m,'groups',list(map(len,u)),list(map(len,g)))
 for i,z in enumerate(g):
  for j,v in enumerate(z):
   if b'\x92\x00'in v:
    try: print('select',i,j,len(v),resolve(v)[:46].hex(),len(resolve(v)))
    except:print('fail',i,j)
 for z in (u[0],g[0]):print('selectors',[(i,len(v),v.count(b'\x02\x01'))for i,v in enumerate(z) if len(v)>200])
 for n,t,b in stock(h):
  if n.endswith('dttune'):print('tune',b[138:167].hex())
  if n.endswith('attackdata')or b.startswith(b'HDS\0'):
   st=56 if b.startswith(b'HDS\0')else 32
   print(n.split('/')[-1],f.u(b,8),[(i,b[o+11:o+18].hex())for i,o in enumerate(range(16,len(b),st))if any(b[o+13:o+18]) or st==56][:20])
  if t==DEF:print(n,f.u(b,xfs.defs(b)[2]+33))
  if n.startswith('enemy/area'):
   arr=xfs.parse(b)['RouteFindDataResource']['mpArray']
   print(n.split('/')[1],str(arr)[:95])
 a=one(m,'em_hitdata00');b=one(src,'em_hitdata00');print('hit',len(a),len(b),a[:60].hex(),[(i,j,k)for i,(j,k)in enumerate(zip(a,b))if j!=k][:40])
 print('ai',[(i,j,w[:15].hex())for i,z in enumerate(u)for j,w in enumerate(z) if b'\x2a\x01\x02'in w])
z=list(arc(base(NX+'loc/arc/stage/map_com/m40.arc')))
print([n for n,t,b in z if '032_' in n][:16])
