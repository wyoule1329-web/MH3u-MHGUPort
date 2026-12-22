from fix7 import *
import xfs
v2=zipfile.ZipFile('SteelGreen-V2-Update.zip').read(ROOT+f.SUB)
def cur(h):
 return list(arc(zipfile.ZipFile(packs[1 if h==45 else 2]).read(ROOT+actorfile(h))))
def stock(h):
 return mon(f'em{h:03}_00')
def printdiff(h):
 src=stock(h); dst=cur(h)
 for (n,t,b),(n2,t2,x) in zip(src,dst):
  assert n2==n and t==t2
  if b!=x:
   print(n,len(b),len(x), ([(i,b[i],x[i]) for i in range(len(b)) if b[i]!=x[i]][:14] if len(b)<1000 and len(b)==len(x) else ''))
  if t==0x73850d05:print(n,len(b),b[:56].hex(),b[-48:].hex())
  if t==0x4aa69872 and n.startswith('shell/'):
   obj=xfs.defs(b)[1]
   print(n,str(obj)[:300])
if __name__=='__main__':
 for h in (45,37):printdiff(h)
