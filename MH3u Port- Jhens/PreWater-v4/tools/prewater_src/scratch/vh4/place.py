from show import *
import gusdl,land,struct
COM=NX+'loc/arc/stage/map_com/m42.arc'
ENV=NX+'arc/stage/m42d/m42d.arc'
CAMP=NX+'arc/stage/m42d/a00.arc'
def rows(path):return list(arc(v3(path)))
def sis(b):
 print('sis',struct.unpack_from('<4sI3fI',b))
 at=24
 for fmt in ['I3fHHff','I3fBBHff','I3fBBH']:
  count=f.u(b,at);at+=4
  for i in range(count):
   print(struct.unpack_from('<'+fmt,b,at));at+=struct.calcsize('<'+fmt)
 print('tail',b[at:at+60].hex())
if __name__=='__main__':
 for path in [CAMP,ENV,COM,COM.replace('m42','m32')]:
  print('>>',path,len(v3(path)))
  for n,t,b in rows(path):
   if path==COM and 'm05a00' not in n and ('m05a'in n or 'area_' in n or 'map05' in n or 'em0'in n):continue
   if 'm32.'in path and (t!=0x65375d5 or 'a00'not in n):continue
   if t==TEX:continue
   if t==0x65375d5:sis(b)
   if len(n)>80:continue
   print(n,hex(t),len(b),b[:4])
