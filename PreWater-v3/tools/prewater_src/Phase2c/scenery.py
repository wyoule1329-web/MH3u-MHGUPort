from base import *
import shore
# Interior slots 5,9,10,11 retain cave light. Keys here are archive slots.
EXTERIOR=(0,1,2,3,4,6,7,8)
def sky(a):
 changes={}
 for key,m,refs,lib in meshlib(a):
  src=next(b for n,t,b in items(area(a)) if t==MOD and n==key)
  off=u(src,52)
  assert src[off:off+len(m['vb'])]==m['vb']
  vb=np.frombuffer(m['vb'],'u1').reshape(-1,24).copy()
  pos=vb[:,:12].copy().view('<f4')
  seen=set()
  for r in m['mesh_list']:
   path,w=refs[r['material']]
   sl=slice(r['minV'],r['maxV']+1)
   p=pos[sl]
   distance=np.linalg.norm(p,axis=1)
   dome='/sky/' in path
   skycard=distance.min()>19000 and p[:,1].max()>7000
   cloud='kumo' in path and distance.min()>12000
   if r['numVertices']<=3 or not (dome or skycard or cloud):continue
   assert r['stride']==24 and not seen.intersection(range(sl.start,sl.stop))
   seen.update(range(sl.start,sl.stop))
   rgb=vb[sl,20:23]
   elev=np.clip(p[:,1:2]/7000,0,1)
   # GU doubles bright vertex colors in the imported stage shader.
   # Limit the sky layers independently of terrain and character light.
   if a==1:
    wt=np.clip((p[:,1:2]+1550)/2000,0,1)
    new=rgb*(1-wt)+wt*np.minimum(rgb*[.47,.52,.56],[51,56,61])
   elif cloud:new=np.minimum(rgb*.72,[59,60,61])
   else:
    tint=[.53,.535,.54]+elev*[-.075,-.022,0.]
    new=np.minimum(rgb*tint,[50,56,61])
   rgb[:]=np.rint(new).clip(0,255)
   if a!=1:assert rgb.max()<=61
  if not seen:continue
  out=src[:off]+vb.tobytes()+src[off+vb.nbytes:]
  after=mod.parse(out)
  assert after['ib']==m['ib'] and len(out)==len(src)
  old=np.frombuffer(m['vb'],'u1').reshape(-1,24)
  assert np.array_equal(old[:,:20],vb[:,:20]) and np.array_equal(old[:,23],vb[:,23])
  assert set(np.where(np.any(old!=vb,axis=1))[0])<=seen
  changes[key]=out
 assert len(changes)==1,(a,list(changes))
 return replace(area(a),lambda k,t,b:changes.get(k,b)if t==MOD else b)

def water():
 # Clean water, not the opaque mud track on Area 3. Reuse GU's native
 # scrolling UV track with the port's inverted V coordinate.
 _,template=shore.gu_wave()
 def change(k,t,b):
  if t!=MRL or not k.endswith('m05a09d'):return b
  out=bytearray(b)
  for i,name,period,direction in [(90,'suimenA128',1200,(0.,1.)),(93,'suimenB',2400,(1.,0.)),(98,'suimenA128',1800,(0.,1.))]:
   p=u(b,24)+60*i
   w=list(struct.unpack_from('<15I',b,p))
   tx=u(b,20)+76*(u(b,w[13]+124)-1)+12
   assert name.encode()in b[tx:tx+64] and w[2]==800 and w[12]==0
   track=bytearray(template)
   struct.pack_into('<I',track,8,period)
   struct.pack_into('<Iff',track,68,period,*direction)
   out+=bytes(-len(out)%16)
   w[12]=len(track);w[14]=len(out)
   out+=track
   struct.pack_into('<15I',out,p,*w)
  return bytes(out)
 return replace(area(9),change)

if __name__=='__main__':
 for a in EXTERIOR:sky(a)
 water()
