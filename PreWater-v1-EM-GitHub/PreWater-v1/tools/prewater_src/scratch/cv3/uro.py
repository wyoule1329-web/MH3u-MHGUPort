from files import *
import re
rows=list(arc((gu/'arc/enemy/ems040_00.arc').read_bytes()))
if __name__=='__main__':
 print(len(rows))
 for t,count in Counter(t for n,t,b in rows).most_common():
  sub=[(n,b) for n,T,b in rows if t==T]
  n,b=sub[0]
  print(hex(t),count,n,len(b),b[:4])
  if t in (0x5a525c16,0x6d5ae854):
   for n,d in sub[:6]:print(n,re.findall(rb'[A-Za-z0-9_\\]{6,}',d)[:10])
