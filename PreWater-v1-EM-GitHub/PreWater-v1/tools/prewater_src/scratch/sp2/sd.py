from fields import *
import re
for a in (0,1,3,4,7,9):
 for n,t,b in stage(a):
  if t==0x4c0db839 and (n.endswith('-f') or b'c00' in b or b'k00' in b or b'k01' in b or b'c01' in b or b'a00' in b):
   print(a,n.split('/')[-1],len(b),b[:24].hex(' ',4),[x[-21:] for x in re.findall(b'[A-Za-z_0-9\\\\-]{3,}',b) if b'\\' in x][:7])
