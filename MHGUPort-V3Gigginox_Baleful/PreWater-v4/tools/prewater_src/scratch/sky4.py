from check4 import *
def scene(i):
 a=list(cafe_arc(Path('scratch/3u/arc/stage/m25/m25a0%d.arc'%i)))
 m=tower.source(a,tower.MOD)
 o=struct.unpack_from('>I',m,48)[0]
 names=[m[o+128*j:o+128*(j+1)].split(b'\0')[0].decode() for j in range(struct.unpack_from('>H',m,10)[0])]
 for row in tower.meshes(m,tower.materials(tower.source(a,tower.MRL),not i),not i):
  yield names.index(row[1]),row
if __name__=='__main__':
 for j,(sky,name,path,blend,p,n,uv,col,idx) in sorted(scene(1),key=lambda x:x[0]):
  if not sky and j!=15:continue
  print(j,path.split('-')[-1],int(blend),len(p),p[:,1].min().astype(int),p[:,1].max().astype(int),np.linalg.norm(p,axis=1).mean().astype(int),col.mean(0).astype(int),'uv',np.ptp(uv,0).round(2))
