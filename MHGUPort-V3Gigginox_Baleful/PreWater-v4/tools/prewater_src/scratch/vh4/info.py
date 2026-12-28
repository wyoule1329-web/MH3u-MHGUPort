from show import *
import re,collections
if __name__=='__main__':
 checks=collections.Counter()
 for name in dict.fromkeys(Merge().namelist()+Z.namelist()):
  if not re.search(r'/arc/player/com/[mf]/\d+/(leg|wst|body).arc$',name):continue
  for n,t,b in arc(v3(name[len(ROOT):])):
   if t!=MOD:continue
   m=mod.parse(b)
   k=[i['index']for i in m['bone_list']]
   checks[name.split('/')[-1],0 in k,13 in k]+=1
   if 13 in k and not any(q in n for q in ('541','542','543','544')):print(n)
 print(checks)
