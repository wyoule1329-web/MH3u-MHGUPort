from code9 import *
import creatures as cr
for m,h,idx,c in NEW.values():
 b,bb,inv,box,pos=cr.bone.sk(m)
 d,db,di,dbox,dp=cr.bone.sk(f'em{h:03}_00')
 tags=list(db[:,0]);print(m,set(bb[:,0])-set(tags),max([np.linalg.norm(p-dp[tags.index(t)])for p,t in zip(pos,bb[:,0])if t in tags]))
 ox,ov,oi=struct.unpack_from('>3I',b,52)
 def display(rows):
  print(' '.join('%s=%s'%(k,','.join(map(str,((np.vstack(v).min(0)+np.vstack(v).max(0))*.5).astype(int))))for k,v in sorted(rows.items())))
 src={};ref={}
 for i in range(struct.unpack_from('>H',b,8)[0]):
  r=struct.unpack_from('>HHIIIIIIIIBBHHHI',b,ox+48*i)
  p=np.frombuffer(b,'>f4',r[1]*9,ov+r[4]*36+r[5]).reshape(-1,9)[:,:3]*inv[0,0]+box[:3]
  src.setdefault(r[2]>>20,[]).append(p)
 z=equip.mod.parse(d)
 for x in z['mesh_list']:
  p=np.frombuffer(d,'<i2',x['numVertices']*x['stride']//2,z['offsets']['vb']+x['streamOff']+x['vertexStart']*x['stride']).reshape(x['numVertices'],-1)[:,:3]/32767*di[0,0]+dbox[:3]
  ref.setdefault(x['group'],[]).append(p)
 display(src);display(ref)
 for n,t,b in stock(h):
  if t==0x7cd0e77e:
   print([[tuple(v for k,v in o.items()if k!='_class')for o in aslist(j['mPartsVisibleInfo']['mpArray'])]for j in xfs.parse(b)['mPartsVisibleGroupList']['mpArray']])
