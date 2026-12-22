from table3 import *
from test_runtime import *
import forge
b=forge.module(z.read(ROOT+forge.SUB))
s=Sim(b)
s.put(G+0x1897f78,TABLE)
for k in (1119,3007,3257,3258,3263,3264):
 def do(fn):
  s.put(R,ACT);s.put(R+4,k)
  s.call(fn)
  return s.get(R)
 do(0x14444)
 print(k,do(0x1456c))
 do(0x144d8)
 print(k,do(0x1456c))
with zipfile.ZipFile('MH3U-Port/build/MH3U-Port-fixed.zip') as x:test(x.read(ROOT+forge.SUB),b)
