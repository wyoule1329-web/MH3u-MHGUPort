from testscene import *
import hunt,emc
new=ZipFile('Lucent-v2/build/Lucent-overlay.zip')
orig=ZipFile('Lucent/build/Lucent-overlay.zip')
if __name__=='__main__':
 print('changes',[(n.split('/')[-1],len(new.read(n))) for n in orig.namelist() if orig.read(n)!=new.read(n)])
 print('arc total',sum(len(list(port.arc(new.read(n)))) for n in new.namelist() if n.endswith('.arc')))
 rows=list(port.arc(new.read(port.ROOT+COMMON)))
 for n,t,d in rows:
  if t!=sbc.T_SBC or 'a01d-a-' not in n or n.endswith(('-shell','-cam')):continue
  s=sbc.parse(d);v=np.frombuffer(s['verts'],'<f4').reshape(-1,4)[:,:3];tri=np.frombuffer(s['tris'],'<u2').reshape(-1,16)[:s['parts'][0]['pairs'][3],6:10]
  if 'w00' in n:
   w=v[tri[:,:3]]
   for y in [10,100,320,700]:
    hits=np.zeros(720,dtype=bool); angles=np.arange(720)*np.pi/360;dx,dz=np.cos(angles),np.sin(angles)
    for p in w:
     if p[:,1].min()>y or p[:,1].max()<y:continue
     a,b=sorted(p,key=lambda v:v[0]+v[2])[::2]
     c=a[0]*dz-a[2]*dx;d=b[0]*dz-b[2]*dx
     hits|=(c*d<=0)&((a[0]+b[0])*dx+(a[2]+b[2])*dz>0)
    print('wall misses',y,(~hits).sum())
