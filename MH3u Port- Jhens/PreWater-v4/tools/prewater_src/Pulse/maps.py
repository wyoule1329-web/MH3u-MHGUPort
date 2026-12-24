from common import *
import gusdl as gs
def sync(s):
 boxes=np.stack([np.frombuffer(p['bbox'],'<f4').reshape(2,4)for p in s['parts']])
 s['bbox']=np.stack((boxes[:,0].min(0),boxes[:,1].max(0))).astype('<f4').tobytes()
 tree=bytearray(s['bvh']['raw']);tree[16:48]=s['bbox']
 def refresh(i):
  off=64+i*112;mask=tree[off];kids=[]
  for j,index in enumerate(struct.unpack_from('<4H',tree,off+4)):
   if mask&(16<<j):child=boxes[index,:,:3]
   elif mask&(1<<j):child=refresh(index)
   else:continue
   np.frombuffer(tree,'<f4',24,off+16).reshape(6,4)[:,j]=child.ravel()
   kids.append(child)
  return np.array([np.min([x[0] for x in kids],0),np.max([x[1] for x in kids],0)])
 assert np.allclose(refresh(0),np.frombuffer(s['bbox'],'<f4').reshape(2,4)[:,:3])
 s['bvh']['raw']=bytes(tree)
 s['aabb']=sbc.build_aabbs(s)
 s['grids']=[sbc.build_grid(s,i,g['nx'],g['nz']) for i,g in enumerate(s['grids'])]
def emit(s):
 b=sbc.write_gu(s);r=sbc.parse(b)
 assert sbc.write_gu(r)==b and sbc.grid_mem(r)==r['gridmem']
 assert r['aabb']==sbc.build_aabbs(r)
 for i,g in enumerate(r['grids']):
  assert sbc.build_grid(r,i,g['nx'],g['nz'])['raw']==g['raw']
 return b
def pillar(n,old,centers):
 wall='w00'in n;shell=n.endswith('shell')
 s=sbc.parse(old);g=np.frombuffer(s['groups'],'<u4').reshape(-1,8).copy()
 arrays=[np.frombuffer(s[k],dt).reshape(-1,w) for k,dt,w in [('polys','<u2',5),('tris','<u2',16),('verts','<f4',4)]]
 output=[[],[],[]];offsets=[0]*3
 for p in s['parts']:
  pid=p['id']
  a,t,v=[arr[o:o+c].copy()for arr,o,c in zip(arrays,p['pairs'][::2],p['pairs'][1::2])]
  if pid in (1,3):
   k=(pid+1)//2
   # Keep only the polygon ring which actually belongs to the standing model.
   # Strip the donor tower's extra climb detectors above the top, and the
   # 100-unit step patches extending beyond each side.
   y=505 if k==1 else 594
   tests=(g[:,2]==136) if wall else ((g[:,0]==0x2000000)&((g[:,1]>>16&255)==k))
   ts=np.where(tests[t[:,9]])[0]
   a=a[tests[a[:,4]]];t=t[ts]
   assert len(a)==12 and len(t)==(24 if wall else 12)
   ix=a[:,:2];ok=ix!=65535
   assert set(ix[ok])==set(ts)
   ix[ok]=np.searchsorted(ts,ix[ok])
   used=np.unique(t[:,6:9]);v=v[used];t[:,6:9]=np.searchsorted(used,t[:,6:9])
   assert abs(v[:,1].max()-y)<2
   for axis in [0,2]:
    assert abs((v[:,axis].min()+v[:,axis].max())/2-centers[k][axis])<1.1
   if wall and not shell:
    for j in np.unique(t[:,9]):g[j,:3]=[0x2000000,k<<16,1]
    assert v[:,1].min()<-100
  elif pid:
   # Retain dormant post-break part IDs. There is already a continuous floor here.
   assert not wall and pid in (2,4)
   v[:,1]-=3200
  p['pairs']=tuple(z for o,r in zip(offsets,[a,t,v]) for z in (o,len(r)))
  for i,r in enumerate([a,t,v]):output[i].append(r);offsets[i]+=len(r)
  if pid:p['bbox']=np.stack([v.min(0),v.max(0)]).astype('<f4').tobytes()
 s['groups']=g.tobytes()
 for key,ct,total,arrs in zip(['polys','tris','verts'],['nA','nB','nC'],offsets,output):
  s[key]=np.vstack(arrs).tobytes();s[ct]=total
 sync(s);return emit(s)
def towerfix():
 centers={}
 for n,t,b in arc(data('arc/stage/m39d/m39d.arc')):
  if t==gs.T_SDL and 'm18a01d-k' in n:
   seq=gs.parse(b)
   centers[int(n[-2:])]=next(gs.values(seq,e)[0]for e in seq['ents'] if e['name']=='mBasePos')
 assert len(centers)==2
 old={(n,t):b for n,t,b in arc(get(MAP))}
 out=[];count=0
 for n,t,b in arc(current(MAP)):
  if 'm18a01d-a-'in n and n.endswith(('g00','w00','g00-shell','w00-shell')):
   b=pillar(n,old[n,t],centers);count+=1
  out.append((n,t,b))
 assert count==4
 return pack(out)
def volcano():
 rows=[];changed=0
 for n,t,b in arc(current(FIRE)):
  if n.endswith('/m05a04d-a-w00'):
   s=sbc.parse(b)
   g=np.frombuffer(s['groups'],'<u4').reshape(-1,8).copy()
   assert list(g[3:5,2])==[136,136] and g[0,0]==0x2000040
   # Solid local terrain flags. Both meshes stay in their original numbered
   # break parts. Never copy flags from a vaultable Dunes column.
   for i,k in [(3,1),(4,2)]:
    assert (g[i,1]>>16)&255==k
    g[i,:3]=[g[0,0],k<<16,g[0,2]]
   s['groups']=g.tobytes();b=emit(s);changed+=1
  rows.append((n,t,b))
 assert changed==1
 return pack(rows)
if __name__=='__main__':print(len(towerfix()),len(volcano()))
