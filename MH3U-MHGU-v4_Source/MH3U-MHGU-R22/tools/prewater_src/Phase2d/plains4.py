"""Restore localized Area 4 objects without changing the previously working Area 8."""
from base import *
import tower, gusdl as gs
SCHED=0x4c0db839
KOD=0x2dd067f
EXTERIOR=(0,1,2,3,4,6,7,8)
# Local origins inside MH3U's three separate wall volumes.
BASE={1:(-1230.,165.,-533.),2:(1300.,125.,2745.),3:(-2500.,95.,2580.)}
HITS={1:((0,-145,0),(0,365,0),430),2:((0,-100,-110),(0,110,120),350),3:((-95,-60,0),(95,35,0),260)}
def key(k):return f'stage/m40d/area04/rock{k:02}'
def group(name):
 x=re.search(r'_SP(\d+)_',name)
 if not x:return 0
 path=sp.stage(4)[int(x[1])][0]
 r=re.search(r'(?:/k0([012])-m0[012]|m02a04d-s0([012]))$',path)
 return int(r[1] or r[2])+1 if r else 0
def sun(a,src,m,refs):
 off=u(src,52)
 vb=np.frombuffer(m['vb'],'u1').reshape(-1,24).copy()
 assert src[off:off+vb.nbytes]==m['vb']
 pos=vb[:,:12].copy().view('<f4')
 changed=set()
 for r in m['mesh_list']:
  path,w=refs[r['material']]
  sl=slice(r['minV'],r['maxV']+1)
  p=pos[sl];d=np.linalg.norm(p,axis=1)
  cloud='kumo' in path and d.min()>12000
  if len(p)<=3 or not ('/sky/'in path or (d.min()>19000 and p[:,1].max()>7000) or cloud):continue
  assert d.min()>12000 and not changed.intersection(range(sl.start,sl.stop))
  changed.update(range(sl.start,sl.stop))
  rgb=vb[sl,20:23]
  # Interpolate the two tested brightness levels, with a slightly
  # stronger blue channel overhead. Leave the lake below the horizon alone.
  ht=np.clip(p[:,1:2]/7000,0,1)
  fade=np.clip((p[:,1:2]+1550)/2000,0,1) if a==1 else 1
  amp=([1.19,1.21,1.24] if cloud else [1.52,1.51,1.5]+ht*[-.06,.01,.03])
  target=np.minimum(rgb*amp,[78,86,94])
  rgb[:]=np.rint(rgb*(1-fade)+target*fade)
  if a==4 and 'sora' in path:
   assert len(rgb)==266
   print('Area 4 upper sky vertex RGB',rgb[p[:,1]>0].mean(0).round(1))
 before=np.frombuffer(m['vb'],'u1').reshape(-1,24)
 assert changed and np.array_equal(before[:,:20],vb[:,:20]) and np.array_equal(before[:,23],vb[:,23])
 assert set(np.where(np.any(before!=vb,axis=1))[0])<=changed
 return src[:off]+vb.tobytes()+src[off+vb.nbytes:]
def detach(src,m,refs,lib,objects):
 # Preserve all binary vertices, indices and material bindings of the static draws.
 parts=defaultdict(list)
 desc=[];env=[]
 donor=next(b for n,t,b in items(SHARED)if n.endswith('/hill01') and t==MOD)
 tmpl=bytearray(lib)
 # A complete original stage material block for each shader family.
 for j,alpha in [(0,False),(2,True)]:
  w=list(refs[67 if alpha else 32][1]);assert w[2]==800 and not w[12]
  if alpha:w[3]=0xd3b1d18e
  struct.pack_into('<15I',tmpl,u(lib,24)+60*j,*w)
 texs={n:b for n,t,b in items(area(4)) if t==TEX}
 done=set()
 for j,r in enumerate(m['mesh_list']):
  mat=r['material'];name=m['material_names'][mat];k=group(name)
  assert r['envelopes']==1
  if not k:
   d=bytearray(r['raw']);assert d[38]==j+1;d[38]=len(desc)+1
   desc.append(d);p=u(src,48)+48*m['meshes']+144*j;env.append(src[p:p+144]);continue
  a=np.frombuffer(m['vb'],'u1').reshape(-1,24)[r['minV']:r['maxV']+1]
  p=a[:,:12].copy().view('<f4').astype(float)
  q=a[:,12:16].copy().view('<u4')
  normals=((q>>np.arange(0,30,10))&1023)/511.5-1.
  uv=a[:,16:20].copy().view('<f2').astype(float);uv[:,1]=1.-uv[:,1]
  idx=np.frombuffer(m['ib'],'<u2',r['numIndices']+1,2*r['indexStart']).reshape(-1,4)[:,:3].astype(int)-r['vertexStart']
  assert idx.min()>=0 and idx.max()<len(p)
  path=refs[mat][0];private='stage/m40d/area04/'+path.split('/')[-1]
  if private not in done:objects.append((private,TEX,texs[path]));done.add(private)
  parts[k].append((False,name,private,bool(r['alpha']),p-BASE[k],normals,uv,a[:,20:],idx.ravel()))
 assert [len(parts[i])for i in BASE]==[4,5,6]
 for k,rows in parts.items():
  data,mats=tower.model(rows,donor)
  objects.extend([(key(k),MRL,tower.library(tmpl,mats,{})),(key(k),MOD,data)])
  v=np.frombuffer(mod.parse(data)['vb'],'u1').reshape(-1,24)[:,:12].copy().view('<f4')
  assert np.allclose(v+BASE[k],np.vstack([r[4]for r in rows])+BASE[k],atol=.001)
 head=bytearray(src[:u(src,48)])
 struct.pack_into('<H',head,8,len(desc));struct.pack_into('<I',head,128,len(env))
 for p in (52,56,60):struct.pack_into('<I',head,p,u(src,p)-192*15)
 data=bytes(head)+b''.join(desc+env)+src[u(src,52):]
 new=mod.parse(data)
 assert new['meshes']==84 and not any(group(new['material_names'][r['material']]) for r in new['mesh_list'])
 assert new['ib']==m['ib'] and new['vb']==src[u(src,52):u(src,56)]
 return data
def controller(d,k):
    s=gs.parse(d)
    xyz=BASE[k];v0,v1,r=HITS[k]
    fields={'mBasePos':xyz,'mCameraCheckPos':xyz,'mCheckCapsulePos':xyz,
            'mAtRadius':r,'mAtType':1,'mAtPos0':v0,'mAtPos1':v1,
            'mKowareSeReqPos':xyz,'mKowareSeReqArea':4,'mId':k,
            'mCheckCylinderHeight':(950 if k==1 else 520)}
    for e in s['ents']:
        name=e['name']
        if name=='mpModel':
            assert e['kind']==13 and e['nk']==1
            address=gs.add_string(s,struct.pack('<I',MOD)+key(k).replace('/','\\').encode()+b'\0')
            gs.set_values(s,e,[address])
        elif name=='mOffset':
            gs.set_values(s,e,[(0,0,0),(0,-1300,0)])
        elif name in fields:gs.set_values(s,e,[fields[name]]*len(e['times']))
    out=gs.build(s)
    assert gs.build(gs.parse(out))==out
    return out

def split(b):
    s=sbc.parse(b)
    assert len(s['parts'])==1
    tri=np.frombuffer(s['tris'],'<u2').reshape(-1,16)
    vs=np.frombuffer(s['verts'],'<f4').reshape(-1,4)
    poly=np.frombuffer(s['polys'],'<u2').reshape(-1,5)
    bits=sp.geom(4,True)[2][:,3]>>8
    assert set(bits)=={0,1,2,4}
    ids=np.array([0 if not v else 2*int(v).bit_length()-1 for v in bits])
    A=[];B=[];C=[];parts=[];na=nb=nc=0
    groups=np.frombuffer(s['groups'],'<u4').reshape(-1,8).copy()
    # Carry the GU object identity on collidable surfaces as well as the part.
    for i,part in enumerate(ids):
        if part:
            k=(part+1)//2
            groups[i,1]=(int(groups[i,1])&0xff00ffff)|(k<<16)
    for p in [dict(id=i) for i in (0,1,3,5)]:
        pid=p['id']
        ts=np.flatnonzero(ids[tri[:,9]]==pid)
        ps=np.flatnonzero(ids[poly[:,4]]==pid)
        a=poly[ps].copy();t=tri[ts].copy()
        assert len(ts) and len(ps)
        inds=a[:,:2];keep=inds!=65535
        assert set(inds[keep])==set(ts)
        inds[keep]=np.searchsorted(ts,inds[keep])
        verts=np.unique(t[:,6:9]);v=vs[verts]
        t[:,6:9]=np.searchsorted(verts,t[:,6:9])
        bb=np.stack([v.min(0),v.max(0)]).astype('<f4').tobytes()
        parts.append(dict(id=pid,pairs=(na,len(a),nb,len(t),nc,len(v)),bbox=bb))
        na+=len(a);nb+=len(t);nc+=len(v)
        A.append(a);B.append(t);C.append(v)
    assert na==s['nA'] and nb==s['nB']
    s.update(parts=parts,polys=np.vstack(A).tobytes(),tris=np.vstack(B).tobytes(),
             groups=groups.tobytes(),verts=np.vstack(C).tobytes(),nC=nc)
    tree=bytearray(s['bvh']['raw']);assert len(tree)==176
    tree[64:68]=b'\xf0'*4
    struct.pack_into('<4H',tree,68,0,1,2,3)
    vals=np.frombuffer(tree,'<f4',24,80).reshape(6,4)
    for j,part in enumerate(parts):
        vals[:,j]=np.frombuffer(part['bbox'],'<f4').reshape(2,4)[:,:3].ravel()
    s['bvh']['raw']=bytes(tree)
    s['aabb']=sbc.build_aabbs(s)
    s['grids']=[sbc.build_grid(s,j,*sbc.grid_dims(p['bbox'],300)) for j,p in enumerate(parts)]
    out=sbc.write_gu(s)
    assert sbc.write_gu(sbc.parse(out))==out
    return out
def build():
 objects=[];result={}
 for a in EXTERIOR:
  name,m,refs,lib=next(meshlib(a))
  def scene(k,t,b):
   if t!=MOD or k!=name:return b
   b=sun(a,b,m,refs)
   return detach(b,m,refs,lib,objects) if a==4 else b
  result[area(a)]=replace(area(a),scene)
 sh=items(SHARED)
 for i in BASE:
  d=next(b for n,t,b in sh if t==SCHED and n.endswith('-k0'+str(i)))
  objects.append((f'stage/m05d/m05a04d/sdl/m05a04d-k{i:02}',SCHED,controller(d,i)))
 new=sh+objects
 raw=pack(new)
 assert list(arc(raw))==new
 result[SHARED]=raw
 def routes(k,t,b):
  if t==KOD:
   assert u(b,4)==4
   return b[:4]+struct.pack('<I',7)+b''.join(struct.pack('<4BH',4,i,i+3,0,100)for i in BASE)+b[8:]
  if 'a04d-a-w00' in k:return split(b)
  return b
 result[M40]=replace(M40,routes)
 return result
if __name__=='__main__':build()
