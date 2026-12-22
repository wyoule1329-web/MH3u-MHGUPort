from core import *
def work(b):
 assert s.Sim(b).table()==s.Sim(v9).table()
 x=test7.equipped(b);old=test7.equipped(v9)
 x.stub(s.G+0x3b2174,'str r1,[r4,#4]\n mov r0,#1')
 for q in (11197,11199,11276,11156,11293,11294,11251,11252,11277,11201,11369,0):
  for z in [x,old]:z.put(s.MGR+0xe0,q)
  for k in [85,0x255,0x1022,0x1028,0x100b,0x1031,0x1023,55,42,45,37,47]:
   for z in (x,old):
    z.put(s.R+8,48);z.put(s.R+12,k);z.call(0x17a400)
    z.put(s.R+4,k);z.put(s.R,0);z.call(0x17f300)
   assert x.get(s.R+12)==(0x1d22 if (q,k)==(11197,0x1022)else old.get(s.R+12)),(q,k,hex(x.get(s.R+12)))
   assert x.get(s.R)==(0x122 if (q,k)==(11197,0x1022)else old.get(s.R)),(q,k,x.get(s.R))
  if q in (11197,11199,11276,11277,11251,11252):
   x.put(s.R+8,q);x.put(s.R+4,s.TABLE)
   assert x.call(0x17a100)==1
   need={11197:11201,11199:11102,11276:11102,11277:11102,11251:11405,11252:11301}[q]
   assert x.get(s.TABLE+4)==need
   x.put(s.R+8,100);x.put(s.R,q//100);x.put(s.R+16,q%100)
   x.call(0x17ab00);assert q//100-x.get(s.R+8)==(12 if q==11197 else ref[q][1]),(q,x.get(s.R+8))
 print('Quest registration, spawn IDs, names and rank checks passed')
 x=test7.equipped(b);x.stub(s.M+0x14d300,'mov r0,#0\n pop {r4-r11,pc}')
 x.put(s.R+16,s.TABLE)
 for cat in range(1,8):
  start=GARM[cat-1] if cat<=5 else 600
  if cat<=5:
   a=db().existing('armorCreateA%02d'%(cat-1))
   assert [struct.unpack_from('<HH',y)for y in a[start:start+3]]==[(1380,1381),(1382,1383),(1384,1385)]
  for n in [0,1,2,6,12,1280]:
   data=[struct.pack('<HBBH',start+j//2, j%2,255,201+j) for j in range(n)]
   tar=[r for r in data if f.h(r)-start>1 or cat>5]
   x.put(s.TABLE+92,cat);x.put(s.TABLE+96,n<<16)
   x.u.mem_write(s.TABLE+204,b''.join(data))
   x.call(0x156c0)
   assert x.get(s.TABLE+96)>>16==len(tar)
   assert x.u.mem_read(s.TABLE+204,6*len(tar))==b''.join(tar)
 print('42 forge passes, both classes, 5 parts and non-armor controls OK')
def passboard(b):
 x=test7.equipped(b)
 T=s.TABLE;out=s.A+0x100000;group=s.A+0x50000;entries=group+256
 x.put(s.MGR+0xb4,group);x.put(group+0x6c,entries)
 ids=list(order)+reg
 x.put(group+0x64,len(ids))
 for i,q in enumerate(ids):x.put(entries+12*i+4,q)
 for q in reg:
  if q in ref and 0<q<20000:
   data=getb(q)
   if q==11197:data=data[:18]+b'\x0c'+data[19:]
   x.u.mem_write(s.A+0x80000+q*32,data[4:36])
 x.stub(s.G+0x3ba50c,'mov r0,r1')
 x.stub(s.G+0x39b848,'mov r2,#0\nmovt r2,#0x0808\nadd r0,r2,r0,lsl #5')
 x.stub(s.G+0x3bb318,'''mov ip,#0
   movt ip,#0x0810
   ldr r3,[ip]
   add r3,r3,#1
   str r1,[ip,r3,lsl #2]
   str r3,[ip]''')
 for trial in range(2):
  placed=[];seen={};last=0;x.put(out,0)
  for q in order:
   if q>=20000 or q not in ref:continue
   if trial and (q%5==2 or q%7==1):continue
   x.put(s.R,T);x.put(s.R+4,q);x.put(s.R+8,ref[q][1]);x.put(s.R+12,s.REC);x.put(s.REC+12,ref[q][1]<<16|ref[q][0])
   assert x.call(0x126b0)==0
   for j in range(last+1,x.get(out)+1):
    n=x.get(out+4*j)
    assert n not in seen,(q,n)
    placed.append(n);seen[n]=q
   last=x.get(out);placed.append(q)
   x.put(T+0x38,len(placed))
  print('placed',last,'of',len(seating()),'missing',list((seating().keys()&ref.keys())-seen.keys())[:12])
  for q,a in seating().items():
   if q not in ref:continue
   assert q in seen,(q,a)
   ix=list(order).index(a);nxt=next((k for k in list(order)[ix+1:] if k in placed and (k<10000)==(q<10000)),None)
   assert seen[q]==nxt,(q,a,seen[q],nxt)
  assert [n for n in placed if n in order]==[n for n in order if n in placed]
  if not trial:
   print('Hunt placement',[(q,seen.get(q))for q in [11197,11276,11277,11251,11252,11293,11294,11369]])
   assert placed.index(11197)==placed.index(11223)+1
 return placed
if __name__=='__main__':
 b=build();work(b);passboard(b)
