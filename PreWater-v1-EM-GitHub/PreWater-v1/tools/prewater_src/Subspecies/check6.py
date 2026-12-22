from build6 import *
import io,inspect,migration,fieldcheck,verify3,validate2
from unicorn.arm_const import UC_ARM_REG_C1_C0_2,UC_ARM_REG_FPEXC
def unpack():
 data={}
 for n in packs:
  with zipfile.ZipFile(n)as z6:
   assert not z6.testzip()
   for p in z6.namelist():
    assert p.startswith(ROOT)and p[len(ROOT):]not in data
    data[p[len(ROOT):]]=z6.read(p)
 return data
def arm(files):
 raw=files[f.SUB];iph=files[f.IPS]
 for j in range(3):
  start,_,n=struct.unpack_from('<III',raw,16+16*j);off=0xa0+32*j
  if any(raw[off:off+32]):assert raw[off:off+32]==sha256(raw[start:start+n]).digest()
 assert s.Sim(raw).table()==s.Sim(live(f.SUB)).table()+[(q,65536)for q in FAMILIES]
 x=s.Sim(raw);old=s.Sim(live(f.SUB))
 for z in (x,old):
  z.u.reg_write(UC_ARM_REG_C1_C0_2,0xf00000);z.u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
  z.stub(s.G+0x3b2174,'str r1,[r4,#4]\nldr r0,[r4,#8]')
 ctr=0
 for q in [0,11369,11197,11199,*range(11260,11296),11303,11216,11470,11293,11294]:
  for z in (x,old):z.put(s.MGR+0xe0,q)
  for t,i in [(48,h)for h in [37,45,0x425,0x42d,0x225,85,0x255,47,0x1028,0x1022]]+[(k,j)for k in (49,54,55,56,58)for j in (4,5,6,8)]:
   for z in (x,old):
    z.put(s.R+8,t);z.put(s.R+12,i);z.call(0x17a400)
   want=old.get(s.R+12)
   if q==STEEL:
    if t==48 and i in (45,0x1028):want=0xc2d if i==45 else 0x1d28
    elif t!=48 and i==5:want=42
   if q==GREEN and t==48 and i==37:want=0xc25
   assert x.get(s.R+12)==want,(q,t,i,hex(x.get(s.R+12)),want)
   ctr+=1
  if q not in FAMILIES:continue
  m,h,idx,cell=FAMILIES[q]
  rec=list(arc(files[NX+f"loc/arc/quest/q{q:07}.arc"]))[-1][2]
  x.put(s.R+4,rec[214]);assert x.call(0x1c7e8)==1 and x.get(s.R)-1==196+cell
  x.put(s.R+4,h);assert x.call(0x179000)==1 and x.get(s.R)==idx
  x.put(s.R,s.ACT);x.put(s.ACT+164,s.REC);x.put(s.REC+44,4)
  assert x.call(0x179a00)==1 and x.u.mem_read(x.get(s.R),468)==bonus6(h)
  x.put(s.R,112);x.put(s.R+16,q%100);x.put(s.R+8,0)
  assert x.call(0x17ab00)==0 and 112-x.get(s.R+8)==(13 if q==STEEL else 12)
  x.put(s.R+8,q);x.put(s.R+4,s.ACT+0xa00)
  assert x.call(0x17a100)==1 and x.get(s.ACT+0xa04)==(11301 if q==STEEL else 11201)
 print('Ranks, full table, quest names, unlock, breaks and',ctr,'ARM path checks')
 # Use the previous fixture set plus the two new rows and both HUD cases.
 def rerun(fn,changes,env,*args):
  body=inspect.getsource(fn)
  for a,b in changes:
   assert a in body,a
   body=body.replace(a,b)
  where={**fn.__globals__,**env};exec(body,where);where[fn.__name__](*args)
 rerun(verify3.hud,[('0,39,40','0,32,37,39,40'),('HUNT,PEAK,11201','HUNT,PEAK,11293,11294,11201'),('(PEAK,39):235','(PEAK,39):235,(11293,37):238,(11294,32):239')],{},raw)
 rerun(validate2.exercise,[('161','163'),('160 if','162 if'),('156*16,96','156*16,128'),('4 MH3U','6 MH3U'),('4 monster','6 monster')],{'notes':notes6,'NEW':journal.NEW+[(0xc00+h,h,idx,9,6,cell)for m,h,idx,cell in FAMILIES.values()]},raw,iph)
 rerun(fieldcheck.board,[('(11199,5)','(11293,5),(11294,6),(11199,5)'),('q in [TOUR','q in [11293,TOUR')],{},raw)
 rerun(fieldcheck.lookup,[('0xd55 if q==11276 else actor','0xc2d if q==11293 else actor'),('for i,(q,m) in enumerate(QIDS.items()):','for i,(q,m) in [(5,(11293,9))]:')],{},raw,read,lambda n:live(NX+n))
def paths(files):
 v.FAM[55]=9;assert v.transitions(55)==v.transitions(9)
 bb=io.BytesIO()
 with zipfile.ZipFile(bb,'w')as z:
  z.writestr(ROOT+f.SUB,files[f.SUB]);z.writestr(ROOT+COM,live(COM))
  qp=NX+f'loc/arc/quest/q{STEEL:07}.arc'
  z.writestr(ROOT+qp,files[qp])
 keep=dict(v.QIDS)
 try:
  v.QIDS.clear();v.QIDS[STEEL]=9
  env=dict(vars(migration));exec(inspect.getsource(migration.test).replace('donor,11293','donor,11294,11295'),env)
  env['test'](bb,'Lucent-v5/build/MH3U-Port-Lucent-v5.zip')
 finally:v.QIDS.clear();v.QIDS.update(keep)
def main():
 files=unpack()
 arm(files);paths(files)
if __name__=='__main__':main()
