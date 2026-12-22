from code9 import *
import test7,test8
def rerun(fn,changes,env,*args):
 body=inspect.getsource(fn)
 for a,b in changes:
  assert a in body,a
  body=body.replace(a,b)
 where={**fn.__globals__,**env};exec(body,where);where[fn.__name__](*args)
def check9(b,ips):
 assert s.Sim(b).table()==s.Sim(mod3).table()+[(q,65536)for q in NEW]
 x=test7.equipped(b);old=test7.equipped(mod3)
 n=0
 for q in [0,11156,11199,11201,11304,11404,11235,11369,11197,*range(11250,11296)]:
  for z in (x,old):z.put(s.MGR+0xe0,q)
  for t,i in [(48,h)for h in [37,45,42,55,0x42a,0x437,0x425,0x42d,0x225,85,0x255,0xd55,47,0x1028,0x1022]]+[(k,j)for k in (49,54,55,56,58)for j in (4,5,6,8)]:
   for z in (x,old):
    z.put(s.R+8,t);z.put(s.R+12,i);z.call(0x17a400)
   want=old.get(s.R+12)
   if q in NEW:
    if t==48 and i==NEW[q][1]:want=i+0xc00
    if t!=48 and i==5:want=40
   if q==11156 and t==48 and i in (85,0xd55):want=0x255
   assert x.get(s.R+12)==want,(q,t,i,hex(x.get(s.R+12)),hex(want))
   n+=1
  if q in NEW or q==11277:
   rank={11251:14,11252:13,11277:11}[q]
   x.put(s.R,112);x.put(s.R+16,q%100);x.put(s.R+8,0)
   assert x.call(0x17ab00)==0 and 112-x.get(s.R+8)==rank
  if q not in NEW:continue
  m,h,idx,cell=NEW[q]
  x.put(s.R+4,h);assert x.call(0x179000)==1 and x.get(s.R)==idx
  x.put(s.R,s.ACT);x.put(s.ACT+164,s.REC);x.put(s.REC+44,4)
  assert x.call(0x179a00)==1 and x.u.mem_read(x.get(s.R),468)==bonus6(h)
  assert x.call(0x17a800)==11199
 print(n,'path comparisons passed')
 test7.gate(b);test7.board(b)
 rerun(test7.gate,[('trial(STEEL','trial(SAND'),('trial(11268,11303)==(0,1,11301)','trial(11277,11102)==(1,1,11102) and trial(RUST,11405)==(1,1,11405)')],{'RUST':RUST,'SAND':SAND},b)
 for anchor,rank,q in [(11304,13,11252),(11404,14,11251),(11102,11,11277)]:
  files=purple() if q==11277 else hunt9(q)
  rerun(test7.board,[("v6(NX+'loc/quest/questData/questData_0011293.ext')","files[NX+'loc/quest/questData/questData_0011293.ext']"),('11304,13','11312,13'),('11303',str(anchor)),('11293',str(q)),('star==13','star=='+str(rank)),(',13,',','+str(rank)+','),('12<<16','10<<16'),('13<<16',str(rank)+'<<16')],{'files':files},b)
 rerun(verify3.hud,[('0,39,40','0,31,32,36,37,39,40,41,42,123,124,125'),('HUNT,PEAK,11201','HUNT,PEAK,11251,11252,11293,11294,11156,11201'),('(PEAK,39):235','(PEAK,39):235,(11293,36):238,(11294,31):239,(11251,42):240,(11252,123):241,(11252,125):241'),('(PEAK,39,235)]','(PEAK,39,235),(11251,42,240),(11252,123,241)]')],{},b)
 rerun(validate2.exercise,[('161','165'),('160 if','164 if'),('156*16,96','156*16,160'),('4 MH3U','8 MH3U'),('4 monster','8 monster')],{'notes':notes9,'NEW':journal.NEW+[(0xc00+h,h,idx,9,6,cell)for m,h,idx,cell in {**FAMILIES,**NEW}.values()]},b,ips)
 rerun(fieldcheck.board,[('(11199,5)','(11251,5),(11252,5),(11199,5)')],{},b)
 rerun(test8.run,[('RAM+20','RAM+32'),('RAM+24','RAM+36'),('210,98,35','210,98,35,57,77,107'),('range(5)','range(8)'),('HOSTS[82-h]','HOSTS[82-h if h in (45,37) else 97-h]'),('%5;other','%8;other'),('for i in range(8):','active(11251,55);frame();assert x.get(sh)==6\n active(11252,42);frame();assert x.get(sh)==8\n for i in range(8):')],{'FAMS8':FAMS8,'HOSTS':HOSTS,'KIND':KIND},b)
 x=test7.equipped(b);a=s.A;mgr=a+0x60000
 x.u.mem_map((s.G+0x2126a64)&~4095,4096)
 x.put(s.G+0x2126a64,mgr);x.put(mgr,mgr+0x80);x.put(mgr+0x80+0x38,a+0x62000)
 x.stub(a+0x62000,'str r3,[r0,#4]\nmov r0,r2');x.stub(s.M+0x180300,'mov r0,#0')
 for q in (11156,11276,11156,0,11251,11276,11277,11156):
  x.put(s.MGR+0xe0,q)
  for fid,crc,t in wrog9()[1]:
   x.put(s.R+4,fid);x.put(s.R,0)
   assert x.call(0x182500)==int(q==11276)
   assert x.get(s.R)==(crc if q==11276 else 0)
   if q==11276:assert x.get(mgr+4)==t
 print('Baggi and Wroggi lookup sequence passed')
 for j,(n,t) in enumerate([('enemy/body_data/em085_00_bodydata',0x1ac7b52d),('enemy/dt_tune/em085_00_dttune',0x48e8ac29)]):
  fid=32749+j
  for q in (11156,11276,11156,11277,11251):
   for ty in (t,0):
    x.put(s.MGR+0xe0,q);x.put(s.G+FID+fid*8,hashpath(n));x.put(s.G+FID+fid*8+4,ty)
    x.put(s.R+4,fid);x.put(s.R,0);ok=q==11276 and ty==t
    assert x.call(0x182500)==int(ok)
    assert x.get(s.R)==(hashpath(n.replace('em085_00','em085_13')) if ok else 0)
 print('Wroggi native resources and unrelated quest fallback passed')
if __name__=='__main__':check9(module9(),ips9())
