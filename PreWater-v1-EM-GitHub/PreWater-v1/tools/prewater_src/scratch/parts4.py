from cinfo4 import *
def comps(idx,p):
 parts=[]
 for t in idx:
  s={tuple(x) for x in p[t].round(1)}
  together=[i for i,(q,r) in enumerate(parts) if q&s]
  c=[t]
  for i in together[::-1]:
   q,r=parts.pop(i);c.extend(r);s|=q
  parts.append((s,c))
 for _,c in sorted(parts,key=lambda x:-len(x[1])):yield np.stack(c)
if __name__=='__main__':
 for n,j,x,name,path,p,v,idx in donor(32):
  if j not in [0,6] or not n.endswith('m05a00d'):continue
  print(j,x['binflip'])
  for t in comps(tri(x,idx),p):
   if len(t)<5:continue
   b=p[t.ravel()]
   print(len(t),b.min(0).astype(int),b.max(0).astype(int))
 f=floor(39)
 for z0 in range(-900,1000,250):
  print(z0,[int(vertical(f,x0,z0).max(initial=-999)) for x0 in range(-3600,-300,300)])
