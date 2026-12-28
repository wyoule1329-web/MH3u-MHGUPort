from actor import *
from keyeval import unpack
from motion import sample
def measured(rows):
 loops={};speed={}
 for i,(_,d) in enumerate(lm(rows)):
  for j,h in enumerate(clips(d,'<')):
   if not h:continue
   p,n,f,l=up('<4I',d,h)
   change=[];err=[]
   for t in range(p,p+n*36,36):
    typ,k,_,b=d[t:t+4]
    if b==255 or typ in [1,2]:continue
    dt,x=unpack(d,t)
    v=sample(dt,x,np.arange(f),k==0)
    def diff(m,n):
     if k==0:return np.degrees(2*np.arccos(np.minimum(1.,np.abs((m*n).sum(-1)))))
     return np.linalg.norm((m-n)[...,:3],axis=-1)
    if l<f:err.append((float(diff(v[l],v[-1])),b,k))
    a=diff(v[:-1],v[1:])
    if k==0:change.append((round(float(max(a)),1),int(a.argmax()),b))
   speed[i,j]=max(change)
   if err:loops[i,j]=max(err)
 return loops,speed
if __name__=='__main__':
 l,s=measured(read((ROOT/ARC).read_bytes())[1]);print(len(l),len(s),max(l.values()),max(s.values()))
