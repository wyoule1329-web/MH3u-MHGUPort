"""Read the release ARC back. Test actual draws, frame samples, and v5 preservation."""
from brood6 import *
def canon(d,p):
 h,b,x=rawtrack(d,p)
 for o in (12,32):wr('<I',h,o,0)
 return h,b,x
def events(d,h):
 a=up('<I',d,h+52)[0];e=bytearray(d[a:a+320])
 for o in range(68,288,72):wr('<I',e,o,up('<I',e,o)[0]-a)
 return e
def verify(old,new):
 assert len(old)==len(new) and [v[:2] for v in old]==[v[:2] for v in new]
 changes=[i for i,(x,y) in enumerate(zip(old,new)) if x!=y]
 assert changes==[0,2,3,4,6,8,9,10,11,12,13,373],changes
 print('PASS',len(new),'resources in order. Only the body, four skin maps, six motion banks and old model effect differ.')
 m,im,_=getmm(new);m0=tm.parse(old[6][2])
 uvcheck(m0)
 assert m['bones']==62 and m['meshes']==m0['meshes']==37
 for k in ['bone_list','invbind','local']:assert m[k][:42]==m0[k][:42]
 assert m['remap'][150:170]==bytes(range(42,62))
 assert m['group_list']==m0['group_list']
 assert m['vertices']*28==m['vbSize']==len(m['vb']) and m['edges']*4==m['indices']==len(m['ib'])//2
 for j in [0,2,3,4]:
  for k in range(11):
   a=tex.decode(old[j][2],k);b=tex.decode(new[j][2],k)
   if k<3:
    a=a.copy();a[816>>k:1008>>k,640>>k:832>>k]=b[816>>k:1008>>k,640>>k:832>>k]
   assert np.array_equal(a,b),(j,k)
 print('PASS UV gap verified. Original body, normal and gloss pixels outside the tile unchanged across all 11 levels.')
 added={};cursor=m['envelopes_off']
 for i,(x,y) in enumerate(zip(m0['mesh_list'],m['mesh_list'])):
  for k in ('drawMode','visible','group','material','fmt','stride','meshIndex','weights','lod'):assert x[k]==y[k]
  assert np.array_equal(verts(m0,x),verts(m,y)[:x['numVertices']])
  def local(m,z):
   arr=ix(m,z).astype(int)
   valid=arr!=65535;arr[valid]-=z['vertexStart']
   assert arr[valid].min()>=0 and arr[valid].max()<z['numVertices']
   return arr
  assert np.array_equal(local(m0,x),local(m,y)[:x['numIndices']])
  assert y['minV']==y['vertexStart'] and y['maxV']==y['minV']+y['numVertices']-1
  env=[up('<I',new[6][2],cursor+144*j)[0]for j in range(y['envelopes'])]
  cursor+=y['envelopes']*144
  v=verts(m,y)[x['numVertices']:]
  if not len(v):continue
  assert i in (6,15,31,33) and y['visible'] and y['weights']==4 and y['fmt']==0x14d40022
  assert weights(v).min()>0 and set(v[:,16:20].flatten()).issubset(set(env))
  if i in (6,15):
   for first in np.unique(v[:,16]):
    j=(int(first)-42)//4;added[j]=v[v[:,16]==first]
    assert np.all(added[j][:,16:20]==np.arange(first,first+4))
 assert cursor==m['offsets']['vb']
 assert set(added)==set(range(5))
 for i,j in PAIRS:
  x,y=[m['mesh_list'][z]for z in (i,j)]
  assert (x['group'],y['group'],x['material'],y['material'])==(0,16,1,0)
  for k in ('vertexStart','numVertices','indexStart','numIndices','envelopes'):assert x[k]==y[k]
 assert all(not x['visible'] for x in tm.parse(new[373][2])['mesh_list'])
 print('PASS 37 mesh records, all original body vertices, bone IDs, base triangles and draw switches. Both skin states share the sac and larva draws.')
 total=frames=0;found=set()
 for b in range(6):
  d=new[b+8][2];o=old[b+8][2]
  assert clips(d,'<')==clips(o,'<')
  for s,h in enumerate(clips(d,'<')):
   if not h:continue
   total+=1
   p,n,f,l=up('<4I',d,h);q,n0=up('<2I',o,h)
   assert n==n0+5 and d[h+8:h+52]==o[h+8:h+52] and events(d,h)==events(o,h)
   assert all(canon(d,p+36*i)==canon(o,q+36*i) for i in range(n-20))
   begin=p+(n-20)*36
   for j in range(20):
    t=begin+36*j
    assert d[t+1:t+4]==bytes([1,0,150+j])
    if d[t]==1:
     assert up('<4f',d,t+16)==(0,0,0,1)
    else:
     assert d[t]==4 and (b,s)in TARGETS
     dt,values=unpack(d,t);assert sum(dt)==f-1 and dt[-1]==0
   if (b,s) not in TARGETS:continue
   found.add((b,s));frames+=f
   pose=world(m,d,s,np.arange(f))
   assert np.isfinite(pose).all()
   isegg=s in [12,1]
   expected={12:[(45,138),None,(134,187)],1:[(56,178),None,(174,229)],
             28:[None,(42,138),None],37:[None,(26,122),None]}[s]
   loc=[]
   for j,v in sorted(added.items()):
    vb=np.column_stack([v[:,:6].copy().view('<i2')/32767,np.ones(len(v))])
    a=42+4*j
    mat=pose[:,a:a+4]@np.array(m['invbind'][a:a+4]).reshape(4,4,4).transpose(0,2,1)
    pos=np.einsum('tmij,nj,nm->tni',mat,vb,weights(v),optimize=True)[:,:,:3]
    assert np.isfinite(pos).all()
    spread=np.ptp(pos,axis=1).max(1)
    w=expected[min(j,2)]
    active=np.arange(w[0],w[1]+1) if w else np.array([],int)
    assert np.array_equal(np.where(spread>1.)[0],active),(b,s,j,spread.max())
    assert spread[0]<.1 and spread[-1]<.1
    if l<f:assert np.max(spread[l:])<.1
    loc.append(pos)
   if isegg:
    split=136 if s==12 else 176
    fr=114 if s==12 else 153
    assert np.ptp(loc[0][fr],axis=0).min()>160
    anchor=back(m0,pose[fr:fr+1,:47])[0]
    assert np.linalg.norm(loc[0][fr].mean(0)-anchor.mean(0))<30
    larvae=np.stack([x[split+24].mean(0) for x in loc[2:]])
    assert np.ptp(larvae[:,0])>1000 and np.ptp(larvae[:,2])>450
   else:
    t={28:130,37:114}[s]
    test=loc[1][t-25:t+1]
    assert np.abs(test[:,:,1].min(1)).max()<1.
    assert np.ptp(test,axis=1).min()>180
    rec=new[649][2][16+32*({28:54,37:53}[s]):]
    assert up('<HH',rec)==(t,22) and rec[25]==20 and rec[18]==1
    hit=new[650][2];off=up('<I',hit,20+8*rec[25])[0]
    rad,*xyz=up('<4f',hit,off+12)
    assert np.linalg.norm(test[-1].mean(0)-xyz)<rad
   print('PASS %d/%d, %d samples.'%(b,s,f),('Back clutch and 3 emergence paths.' if isegg else 'Ground bomb aligned to venom hit at frame %d.'%t))
 assert found==set(TARGETS)
 print('PASS',total,'motions preserve v5 body tracks, events, lengths and loop points.',frames,'laying and bomb frames sampled. Other motions have collapsed sac vertices.')
