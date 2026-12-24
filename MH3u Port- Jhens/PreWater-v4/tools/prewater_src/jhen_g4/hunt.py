from actor import *
from loot import remap
from hooks import qid
def titles(h=False):
 d=next(d for k,t,d in w.cafe('arc/quest/us/quest00.arc')if k.endswith('11823' if h else '01712'))
 assert d[:4]==b'QTDS'
 def group(p):
  arr=[]
  for j in range(5):
   n=up('<I',d,p)[0];p+=4;arr.append(d[p:p+n].decode());p+=n
  return arr,p
 title,p=group(8);main,p=group(p+2)
 if h:return title+['砂海的盛宴','砂海的盛宴'],main+['討伐靈山龍或將其擊退','讨伐灵山龙或将其击退']
 return title+['大沙漠的轟鳴','大沙漠的轰鸣'],main+['討伐峯山龍或將其擊退','讨伐峯山龙或将其击退']
def makequest(qid=11160):
 h=qid==11161
 assert ext(qid) not in vs and ext(qid) not in gs and quest(qid) not in vs and quest(qid) not in gs
 def ren(k):return k.replace('11150',str(qid)).replace('1150',str(qid)[1:]).replace('m60206',('h' if h else 'j')+str(qid))
 title,main=titles(h)
 rows=[]
 for i,(k,t,d) in enumerate(arc(11150)):
  k=ren(k)
  if i in (5,6):d=remap(d,24,h)
  if i==9:
   d=ren(d.decode('latin1')).encode('latin1');save(k.replace(chr(92),'/')+'.qdl',d)
  if 10<=i<=16:
   j=i-10;old=gmd(d)
   old=[s.replace("Dah'ren","Jhen").replace('D.Mohran','J. Mohran').replace('D. Mohran','J. Mohran').replace('豪山','峯山') for s in old]
   old[0]=title[j];old[4]=main[j]
   if j==0:old[2]='Two tusks broke the surface,\r\nthen the whole dune moved!\r\nGet the crew on the ballistae.\r\nSave the gong for the charge\r\nand keep that ship afloat!'
   if h and j==0:
    old[6]="Wound H. Jhen Mohran's blowhole"
    old[2]="The crew saw crystals riding\r\nthe dunes under the moon.\r\nIt's a Hallowed Jhen Mohran!\r\nMan the ballistae and keep\r\nour ship in one piece!"
   blob=b''.join(s.encode()+bytes(1)for s in old)
   d=d[:32]+pk('<I',len(blob))+d[36:58].replace(b'11150',str(qid).encode())+blob
   assert len(gmd(d))==7
   save(k.replace(chr(92),'/')+'.gmd',d)
  if i==17:
   d=bytearray(d.replace(b'11150',str(qid).encode()));d[12:16]=pk('<I',qid)
   assert d[214]==223 and d[18]==14 and d[100]==12
   d[214]=249 if h else 220;d=bytes(d);save(ext(qid),d)
  rows.append((k,t,d))
 savearc(quest(qid),rows)
 print(title)
if __name__=='__main__':makequest();makequest(11161)
