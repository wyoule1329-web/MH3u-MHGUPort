from fields import *
from port import arc
import terrain,tower,scene,mod,sbc
from collections import Counter
z=zipfile.ZipFile('CoastalVolcanoV5.zip')
def fmt(p):return ','.join(str(round(f,1)) for f in np.array(p).tolist())
def ranges(x):return fmt(x.min(0))+' to '+fmt(x.max(0))
if __name__=='__main__':
 for u in (3,4,6):
  for row in routes(ELF.read_bytes()):
   if row[0]==u:print('3U',row)
  for row in paths(ELF.read_bytes()):
   if row[0]==u:print('V5',row)
  tri,ids,attr=geom(u)
  for i,g in enumerate(attr):
   vs=tri[ids==i].reshape(-1,3)
   if len(vs):print(u,i, [hex(v) for v in g[:5]],len(vs),ranges(vs),Counter(vs[:,1].round()).most_common(2))
 rows,_=terrain.layers(6)
 for i,(_,n,p,bl,v,nm,uv,c,ix) in enumerate(rows):
  if '_SP' in n:continue
  print(i,n,p.split('/')[-1], bl,len(v),ranges(v),c[:,3].min(),c[:,3].max())
 print('3u other',[(n.rsplit('/',1)[-1],hex(t)) for n,t,d in stage(6) if t!=tower.TEX])
 print('3u tex',[n.rsplit('/',1)[-1] for n,t,d in stage(6) if t==tower.TEX])
 print('gu',[(n.split('/')[-1],hex(t)) for n,t,d in arc(z.read(ROOT+NX+'arc/stage/m42d/a06.arc'))if t!=tower.TEX])
