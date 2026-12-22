from shore import *
def xyz(b):
    s=sbc.parse(b)
    attr=np.frombuffer(s['groups'],'<u4').reshape(-1,8)
    i=np.frombuffer(s['tris'],'<u2').reshape(-1,16)[:,6:10]
    vs=np.frombuffer(s['verts'],'<f4').reshape(-1,4)[:,:3]
    return vs[i[:,:3]].astype(float),i[:,3],attr
def get(name):return next(b for n,t,b in arc(z.read(ROOT+COM)) if n.endswith(name))
def clearance(points,p):
    seg=points[:,[0,1,2]];tail=points[:,[1,2,0]]
    u=(seg[:,:,1]>p[1]+80)!=(tail[:,:,1]>p[1]+80)
    k=seg[u];v=tail[u]-k
    coords=(k+v*((p[1]+80-k[:,1])/v[:,1])[:,None])[:,::2].reshape(-1,2,2)-p[::2]
    b=coords[:,0];e=coords[:,1]-b
    dist=np.linalg.norm(b+e*np.clip(-(b*e).sum(1)/np.maximum(.00001,(e*e).sum(1)),0,1)[:,None],axis=1)
    return min(dist,default=999)
z=zipfile.ZipFile('Coastal-Volcano-v6/build/CoastalVolcanoV6.zip')
g,gi,gg=xyz(get('03d-a-g00'))
w,wi,wg=xyz(get('03d-a-w00'))
t=g[((gg[gi,0]&255)!=0x7b)]
start=np.array([8236.,96.,3160.])
p=np.array([8935.,400.,350.])
r=2100
axis=p-start;axis[1]=0
gap=np.linalg.norm(axis)-r
axis/=np.linalg.norm(axis)
side=np.array([-axis[2],0.,axis[0]])
for off in [-50,0,50,100,150]:
 minclr=[1e4]*len(wg);last=start[1]
 for distance in np.arange(0,gap+225,5):
  q=start+axis*distance+side*off
  ys=vertical(t,q[0],q[2])
  if not len(ys):print('nofloor',q);break
  q[1]=max(ys)
  c=[clearance(w[wi==k],q)for k in range(len(wg))]
  minclr=np.minimum(minclr,c)
  if abs(q[1]-last)>60:print(off, 'jump',q.round(),round(q[1]-last),'at',distance,'dist',np.linalg.norm((q-p)[::2]).round())
  last=q[1]
  if np.linalg.norm((q-p)[::2])<r and q[1]>p[1] and distance>gap+119:
   print('enter',off,q.round(),distance,minclr.round());break
