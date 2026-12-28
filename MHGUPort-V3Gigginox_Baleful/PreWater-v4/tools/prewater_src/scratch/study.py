from three import *
from data import *
def nm(n):return n.split('/')[-1]
if __name__=='__main__':
 for f in ['m25a01','m25a00','m25']:
  c=pull('arc/stage/m25/'+f+'.arc')
  g=get('arc/stage/m34d/'+(f[3:] if len(f)>3 else 'm34d')+'.arc')
  for mode,entries in [('3',arc3(c)),('4',port.arc(g))]:
   print(mode,f)
   for n,t,p in entries:
    if t==0x241f5deb or 'sound' in n:continue
    print(nm(n),p[:4],len(p),hex(t))
 for n,t,p in arc3(pull('arc/enemy/em061.arc')):
  if 'enemy/' in n and t!=0x241f5deb:print(nm(n),p[:4],len(p),hex(t))
