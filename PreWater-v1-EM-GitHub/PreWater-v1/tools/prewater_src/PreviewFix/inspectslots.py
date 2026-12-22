from wbase import *
from validate_weapons import tables
from functools import lru_cache
@lru_cache(None)
def weaponlist():
 return {int(n[-2:]):b for n,t,b in arc((gu/'loc/arc/resident.arc').read_bytes())if '/pwl/pl_w'in n}
def pw(k,m):
 b=weaponlist()[k]
 return b[8+16*m:24+16*m]
K=sorted(weaponlist())
allpaths=set(json.load(open('sources/3.index.json')))|set(cat['files'])
def avail(k):
 b=weaponlist()[k]
 records=tables().existing('weapon%02dBaseData'%k)
 used={f.h(r,4)for r in records}
 disk={int(i[1])for n in allpaths if(i:=re.search(r'arc/weapon/w%02d/(\d{3}).arc'%k,n))}
 vacant=[m for m in range(1,f.u(b,4))if m not in used|disk]
 return vacant,used,disk
def lucents():
 for tag,body in f.sections(snapshot(f.TUNDRA)):
  if tag!=b'TXTA':continue
  for key,start,langs in f.labels(body):
   if not re.match('weapon..MsgData$',key) or not langs[0][0].startswith('Eclipse'):continue
   k=int(key[6:8]);ids=range(start//6,(start+len(langs[0]))//6)
   r=tables().existing('weapon%02dBaseData'%k)
   yield k,ids,f.h(r[ids[0]],4),langs[0][::6]
if __name__=='__main__':
 for k in K:
  v,u,d=avail(k)
  cap=f.u(weaponlist()[k],4)
  print(k,cap,'free',v,'unused file',sorted(d-u)[:10],'missing',sorted(u-d)[:10],'overflow',sorted(m for m in u if m>=cap))
 for k,ids,id,langs in lucents():
  print(k,id,langs,pw(k,id).hex())
@lru_cache(None)
def strings():
 a={}
 for k in K:
  typ=f'weapon{k:02}MsgData'
  v=tables().stock[typ+'_eng']
  for j,s in enumerate(v[-f.u(v,32):].split(b'\0')[::6]):a[k,j]=s.decode(errors='replace')
 for p in cat['files']:
  if not p.endswith('.bin') or '/mhgu_de/'not in p:continue
  for tag,body in f.sections(snapshot(p)):
   if tag==b'TXTA':
    for key,start,langs in f.labels(body):
     if re.match('weapon..MsgData$',key):
      for j,s in enumerate(langs[0][::6]):a[int(key[6:8]),start//6+j]=s
 return a
def overview():
 for k in K:
  vacant,used,disk=avail(k)
  typ=f'weapon{k:02}BaseData'
  base=tables().existing(typ);n=f.u(tables().stock[typ],4)
  for i,b in enumerate(base):
   m=f.h(b,4)
   if m and m not in disk:print('missing',k,i,m,f.h(b,6),n,strings().get((k,i)))
  print(k,'free profiles',[(r.hex()[:12],n) for r,n in Counter(pw(k,m) for m in vacant).most_common(5)])
 for src,path in weapons():
  k=int(path[-10:-8]);m=int(path[-7:-4]);base=tables().existing(f'weapon{k:02}BaseData')
  i=next(i for i,b in enumerate(base) if f.h(b,4)==m)
  snd=f.h(base[i],6)
  print(path[-11:],strings()[k,i],m,pw(k,m)[:6].hex(),snd,pw(k,snd)[:6].hex())
