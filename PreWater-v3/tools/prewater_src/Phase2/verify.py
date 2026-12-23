"""Isolated tests for the port's quest handlers, tallies, sprites and archive layout."""
from test import *
from portraits import pictures

def paths(b):
 new,old=setup(b),setup(core)
 assert new.table()==old.table()
 cases=0
 for q in [0,11156,11196,11197,11198,11199,11369,11299,*range(11250,11297)]:
  for x in (old,new):x.put(MGR+0xe0,q)
  for k in (0x1022,0x100b,0x255,0xd55,0x1d22,85,47,37,45,55,42,0x1028,0x1031):
   output=[]
   for x in (old,new):
    x.put(R+8,48);x.put(R+12,k);x.call(0x17a400)
    x.put(R+4,k);x.put(R,0);v=x.call(0x17f300)
    output.append((x.get(R+12),x.get(R),v))
   if k==0x1022 and q in CV:assert output[1]==(0x1d22,290,1),(q,k,output)
   else:assert output[1]==output[0],(q,k,output)
   cases+=1
  for kind in [49,54,55,56,58]:
   for m in [3,5,8]:
    for x in (old,new):
     x.put(R+8,kind);x.put(R+12,m);x.call(0x17a400)
    assert new.get(R+12)==old.get(R+12)
    cases+=1
 print(cases,'actor, name and stage comparisons. Verified every Coastal Volcano quest and negative controls.')

def records(b):
 x=setup(b)
 user=A+0x90000
 x.put(G+0x1897f78,user)
 def call(i,who,value,q):
  x.put(R,user+0x72c);x.put(R+4,who);x.put(R+8,value)
  x.put(R+28,G+0x38da64 if i>=3 else 0)
  x.put(MGR+0xe0,q)
  assert x.call(0x17d740+20*i)==1,(i,who,value,q)
  return x.get(R)
 def read(key):
  return tuple(call(i,key,k,0)for i,k in [(0,0),(1,0),(2,0),(3,0),(3,1)])
 for i,q in enumerate(CV):
  call(4,0x1022,1,q)
  assert read(0x1d22)==(i+1,i+1,0,0,0),q
 expected={}
 for i,(q,host,key,cell) in enumerate(BOSSES[4:]):
  if key==0xd55:
   x.u.mem_write(M+0x1b1cb0+4,b'\x28')
   host=0x1068
  assert read(key)==(0,)*5
  call(4,host,i+1,q)
  call(5,host,1,q)
  assert call(6,host,110+i,q)==1 and call(7,host,90-i,q)==1
  assert call(6,host,108+i,q)==0 and call(7,host,91-i,q)==0
  assert call(3,host,1,q)==110+i and call(3,host,0,q)==90-i
  expected[key]=(i+2,i+1,1,90-i,110+i)
  assert all(read(k)==v for k,v in expected.items())
  assert read(0x1d22)==(16,16,0,0,0)
 call(4,0x1068,1,11156)
 assert read(0xd55)==expected[0xd55] and read(0x255)[1]==1
 print('Simulated 16 small Wroggi hunts and independent variant kills, captures, largest and smallest records. Great Baggi stayed separate.')

def verify_archives(payload):
 for q in CV:
  n=qarc(q)
  rows=list(arc(payload[n] if n in payload else get(n)))
  orig=list(arc(get(n)))
  assert len(rows)==len(orig)
  count=0
  for (key,t,d),(key0,t0,d0)in zip(rows,orig):
   assert (key,t)==(key0,t0)
   if key==spawn(q)[0]:
    assert d==spawn(11276)[1]
    assert [j for j in range(len(d))if d[j]!=d0[j]]==([74,110] if q in ADD else [])
   elif '/questData_' in key and key[-3:] in ('eng','fre','ger','ita','spa','chT','chS'):
    f=NX+key+'.gmd'
    assert d==(payload[f] if q in ADD else get(f))
    assert any(s.encode() in d for s in ['Wroggi','毒狗龍','毒狗龙'])
    assert not any(s.encode() in d for s in ['Ioprey','紅速龍','红速龙'])
    count+=1
   else:assert d==d0
  assert count==7
 for m in [40,42]:
  src=list(arc(get(mp(m))))
  target=list(arc(payload[mp(m)]))
  assert len(src)==len(target)
  changed=[n for (n,t,d),new in zip(src,target) if (n,t,d)!=new]
  assert len(changed)==1 and changed[0].endswith('m05a00d-cam')
  data=next(d for n,t,d in target if n==changed[0])
  assert xfs.parse(data)['mDataArray']['mpArray']==[]
  assert xfs.build(data,xfs.parse(data))==data
  print(m,len(src)-1,'unchanged map entries. Camp has zero pan triggers.')
 print('112 quest language records checked inside and outside ARCs. Boss spawns, rewards and rank data intact.')
def check(payload):
 b=payload[CORE]
 verify_archives(payload)
 paths(b);records(b)
 return results(b,payload,registry(b,payload))
if __name__=='__main__':
 p={CORE:module(),**quests(),**pictures(),**maps()}
 check(p)
