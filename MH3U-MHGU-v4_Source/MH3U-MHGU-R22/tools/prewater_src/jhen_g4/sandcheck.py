"""V6. Check cooked colour keys and run the resource selector in both load orders."""
from siegecheck import *
import sand as s
from actor import tex,ROOT
from mod import v,read,up
from catalog import sections
from collections import Counter
import re
def get(k):return read((ROOT/k).read_bytes() if (ROOT/k).exists() else v(k))[1]
day=get(s.DAH);regular=get(s.JHEN);holy=get(s.HARC)
dayfish=read(v(s.DELEX))[1];fish=get(s.DELEX)
dah=(648,649,1072,10345,10676,10677,11150,11151)
def visual():
 assert not (ROOT/s.DAH).exists()
 assert all((k,t,z)==regular[i] for i,(k,t,z) in enumerate(day) if k.startswith('effect'))
 assert len(dayfish)==499 and len(fish)==508 and fish[:499]==dayfish
 assert [i for i in range(46) if i>=15 and i<23 and day[i]!=regular[i]]==[]
 for i in (13,16,22):
  for rows in (day,regular,holy):
   r,g,b=tex.decode(rows[i][2])[:,:,:3].mean((0,1))
   assert (r>g>b if rows is not holy else b>g>r)
 print('PASS daytime colour balance for both sand ribbons, wakes and rocks. All regular Jhen effects match Dah’ren. Original 499 Delex resources match the base in order and content.')
 def check(rows,src,sel,pelidx,nightidx,label):
  names={k:(t,z)for k,t,z in rows if z[:4]==b'EFL\0'}
  used=Counter()
  old=list(s.records(src[pelidx][2]));new=list(s.records(rows[nightidx][2]))
  assert len(old)==len(new)==(44 if label=='Delex' else 170)
  for (a,k,o,n),(aa,kk,oo,nn) in zip(old,new):
   assert (a,o,n)==(aa,oo,nn)
   assert s.private(s.night_key(k))==kk and kk in names
   assert src[pelidx][2][o:o+160]==rows[nightidx][2][oo:oo+160]
   used[kk]+=1
  total=curves=units=0
  for i in sel:
   k,t,raw=src[i]
   k=s.private(s.night_key(k))
   assert k in names and names[k][0]==t
   if i!=76:assert used[k]>0
   z=names[k][1]
   orig=raw.replace(b'em046',b'eh085')
   assert len(z)==len(orig)
   unchanged=bytearray(z)
   for typ,start,end in s.efl_units(orig):
    units+=1
    for off in s.rgb_fields(orig[start:end]):
     p=start+off
     original=orig[p:p+3];rgb=z[p:p+3]
     assert original!=rgb and rgb[0]<rgb[1]<rgb[2],(label,k,off,original,rgb)
     unchanged[p:p+3]=original
     total+=1
     if off>=80:curves+=1
   assert bytes(unchanged)==orig
   for dep in set(re.findall(rb'effect\\base[ -~]+',z)):
    assert any(path==dep.decode() for path,_,_ in rows),(label,k,dep)
  print('PASS',label,len(sel),'sand effect files,',units,'units,',total,'RGB entries including',curves,'animated values. No change to opacity, timing or particle paths outside sand.')
 check(holy,day,s.SIEGE,s.HP,s.HP,'Hallowed')
 check(fish,dayfish,s.FISH,s.DP,-1,'Delex')

def test_resources(order):
 resources={}
 for rows in order:
  for k,t,z in rows:
   ident=(s.key(k),t)
   assert resources.setdefault(ident,z)==z,(k,t)
 c=machine()
 c.mem_map(main+0x2126000,4096)
 mgr=mem+0x14000;vt=mgr+0x80;find=mem+0x15000
 w(c,main+0x2126a64,mgr);w(c,mgr,vt);w(c,vt+0x38,find)
 c.mem_write(find,asm(0,'mov r0,#0x800;bx lr'))
 c.mem_write(base+0xf140,asm(0,'sub r0,r0,#33;cmp r0,#1;movls r0,#1;movhi r0,#0;bx lr'))
 c.mem_write(base+0x112c0,asm(0,'mov r0,#0;bx lr'))
 packs=[]
 for owner,file in [(33,'dahren_mohran'),(34,'delex')]:
  address=mem+0x18000 if owner==33 else mem+0x90000
  path='mhgu_de/'+file+'.bin'
  z=(ROOT/path).read_bytes() if (ROOT/path).exists() else v(path)
  assert len(z)<0x70000
  c.mem_write(address,z);w(c,base+0x1bde04+4*owner,address)
  filedata=dict(sections(z))['FILE']
  start,count=up('<II',filedata)
  packs.append((start,count,filedata))
 assert [p[:2]for p in packs]==[(0x10f00,60),(0x11040,30)]
 def lookup(slot):
  w(c,fr+4,slot);c.reg_write(UC_ARM_REG_R0,fr);c.reg_write(UC_ARM_REG_SP,sp)
  assert stop(c,base+0x7ac,[find,base+0x7b0])==find
  pair=(c.reg_read(UC_ARM_REG_R2),c.reg_read(UC_ARM_REG_R3))
  stop(c,find,[base+0x7b0])
  assert c.reg_read(UC_ARM_REG_SP)==sp and u(c,fr)==0x800
  return pair
 cases=[(11161,0),(11160,0),(11161,0),(11150,0),(11161,11160),(11160,11161),(0,11161),(11161,11150),(0,0),(11103,0)]
 for q in dah:cases.extend([(11161,q),(q,0)])
 for live,posted in cases:
  quest(c,live,posted)
  night=(posted or live)==11161
  for baseid,ix,expected in [(0x10f00,9,(holy if night else day)[46]),(0x11040,8,fish[-1 if night else 19])]:
   pair=lookup(baseid+ix)
   assert pair==(s.key(expected[0]),expected[1]),(live,posted,baseid,pair)
   assert resources[pair]==expected[2]
  if (live,posted)in [(11161,0),(11160,0),(11150,0)]:
   for j in range(30):
    if j==8:continue
    assert lookup(0x11040+j)==up('<II',packs[1][2],212+8*j)
   assert lookup(0x10f08)==up('<II',packs[0][2],212+8*8)
 return len(cases)
if __name__=='__main__':
 visual()
 count=test_resources([day,regular,holy,fish])+test_resources([fish,holy,regular,day])
 print('PASS',count,'quest and load-order scenarios. Delex and siege night banks only on 11161. Verified 11160 and all eight Dah’ren quests, posted quest priority, night to day transitions, and unrelated file requests.')
