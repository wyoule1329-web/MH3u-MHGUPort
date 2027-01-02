from files import *
import re
for i in [5,8,42]:
 print('Stage',i)
 for a in [None,-1,7]:
  r=get(i,a) if i<40 else list(arc(zipfile.ZipFile('CoastalVolcanoV2.zip').read(ROOT+NX+('loc/arc/stage/map_com/m42.arc' if a==None else 'arc/stage/m42d/'+('m42d' if a==-1 else 'a07')+'.arc'))))
  for n,t,b in r:
   if t in (0x6fcc7ad4,0xc6d4399,0x58072136,0x2543b93e,0x6ff78212):print(n,b[:112].hex(' ',4))
   if a==None and t==sbc.T_SBC and n.endswith('g00'):
    s=sbc.parse(b)
    cnt=np.frombuffer(s['tris'],'<u2').reshape(-1,16)[:,9]
    g=np.frombuffer(s['groups'],'<u4').reshape(-1,8)
    d=Counter(int(k)for k in g[cnt,1]);print(n.split('/')[-1][4:6],','.join(f'{k:x}:{v}' for k,v in d.most_common(11)))
   if not a and t in [0x4aa69872,0x73850d05,0x5a525c16,0x1eb12c38,0x6d5ae854] and (n.endswith('000') or t!=0x1eb12c38) and i!=42:print(n, b[:4],re.findall(b'[a-zA-Z0-9_]{5,}',b)[:2])
print('3u')
for a in range(11):
 tri,g,att=geom(a);print(DISPLAY[a],Counter(map(int,att[g,2])).most_common(8))
