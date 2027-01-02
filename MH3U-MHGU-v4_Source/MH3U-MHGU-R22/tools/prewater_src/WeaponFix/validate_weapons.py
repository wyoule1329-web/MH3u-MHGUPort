"""Validate the serialized GU archive, not the generator's in-memory dictionaries."""
from wbase import *
from audit import problems

class Installed:
 def namelist(self):return [ROOT+n for n in cat['files']]
 def read(self,k):return snapshot(k[len(ROOT):])

@lru_cache(None)
def tables():
 return f.Data(Installed(),gu,CAFE)

def checklinks(path):
 k=path[-10:-8];model=int(path[-7:-4]);key='weapon'+k
 data=tables()
 rec=data.existing(key+'BaseData')
 first,second=[j for j,b in enumerate(rec) if f.h(b,4)==model]
 assert second==first+1 and rec[first][-10:-8]==bytes([1,second])
 assert any(f.h(x,2)==first for x in data.existing('weaponCreateW'+k))
 for j in (first,second):
  assert f.u(rec[j])==j and f.u(data.existing(key+'MsgData')[j])==j
  assert any(f.h(x)==j for x in data.existing('weaponProcessW'+k))
  assert any(x[4]==j for x in data.existing(key+'LevelData'))
 return first,second

def maskinfo(b):
 z={}
 for w,cmds,labels,block in mats(b):
  idx={a:labels[v]for a,v,tag in cmds if a&15==3}
  test=any(v==0x8e54a573 for a,v,t in cmds)
  z[w[1]]=test,(w[7]>>8)&255,idx,w
 return z
def check_one(src,path,b,stats):
 rows=list(arc(b));prior=arows(path);original=crows(src)
 assert not problems(rows)
 assert len(set((n,t)for n,t,d in rows))==len(rows)
 assert [(k,t)for k,t,d in rows if t!=TEX]==[(k,t)for k,t,d in prior if t!=TEX]
 images=select(rows,TEX)
 used=set()
 for name,d in images.items():
  th=tex.parse(d)
  assert th['mips']==tex.full_mips(th['width'],th['height'])
  assert tex.reencode_gu_container(d)==d
  for j in range(th['mips']):
   pixels=tex.decode(d,j)
   assert pixels.shape==(max(1,th['height']>>j),max(1,th['width']>>j),4)
   if name.endswith('_BM') and not name.endswith('_cut_BM') and th['fmt']==23:
    assert pixels[:,:,3].min()==255
   stats['mips']+=1
  stats['tex']+=1
 assert len(select(original,MOD))==len(select(rows,MOD))
 for n,blob in select(rows,MOD).items():
  old=select(prior,MOD)[n]
  cfname,=[k for k in select(original,MOD)if k.split('/')[-1][:-3]==n.split('/')[-1][:-3]]
  source=equip.le(select(original,MOD)[cfname])
  srcmodel=mod.parse(source)
  libs=select(rows,MRL)[n]
  m=mod.parse(blob);om=mod.parse(old)
  for key in ('vb','ib','aabb','local','invbind','remap','bone_list','group_list','skins','envCount'):
   assert m[key]==om[key],(n,key)
  assert len(m['mesh_list'])==len(om['mesh_list'])
  assert len(blob)==m['dataEnd']+4
  for ox,x in zip(om['mesh_list'],m['mesh_list']):
   assert {k:v for k,v in x.items()if k not in ('raw','material')}=={k:v for k,v in ox.items()if k not in ('raw','material')}
  new=maskinfo(libs);before=maskinfo(select(prior,MRL)[n])
  refs={w[1]:(w,dict((tag,v) for a,v,tag in cmds),labels)for w,cmds,labels,block in mats(select(original,MRL)[cfname],True)}
  assert len(m['material_names'])==len(srcmodel['material_names'])==len(new)
  for ix,name in enumerate(m['material_names']):
   cut,threshold,slots,w=new[crc(name)]
   want,t,l=refs[crc(srcmodel['material_names'][ix])]
   env=t[0xe88e618a];orig=l[t[0xcd06f189]]
   assert cut==bool(w[7]&0x1000000)==bool(want[7]&8)
   if cut:assert threshold==((want[7]>>16)&255)
   assert (w[13]%16)==0 and w[13]+w[2]<=len(libs)
   assert bool(env)==(0x382dcdc3 in slots)
   actual=teximg(images[slots[0x371dcdc3]])
   expected=cafe_tex(select(original,TEX)[orig])
   assert np.abs(actual[:,:,:3].astype(int)-expected[:,:,:3]).max()<=1
   if cut:assert np.abs(actual[:,:,3].astype(int)-expected[:,:,3]).mean()<5
   else:assert actual[:,:,3].min()==255
   if env:
    reflect=teximg(images[slots[0x382dcdc3]])
    assert np.abs(reflect[:,:,:3].astype(int)-cafe_tex(select(original,TEX)[l[env]])[:,:,:3]).max()<=1
   if 0x385dcdc3 in slots and (env or not cut):
    spec=teximg(images[slots[0x385dcdc3]])[:,:,0]
    assert np.abs(spec.astype(int)-expected[:,:,3]).mean()<5
   stats['cut'if cut else 'solid']+=1
   used.update(slots.values())
  j=0
  for x,ox in zip(m['mesh_list'],om['mesh_list']):
   if x['fmt']==equip.mod4u2gu.EDGE_FMT:continue
   sx=srcmodel['mesh_list'][j];j+=1
   assert sx['material']==x['material'] and sx['numVertices']==x['numVertices']
   uv=equip.mod4u2gu.read_4u_vertices(source,srcmodel,sx)[2]
   pos=m['offsets']['vb']+x['streamOff']+x['vertexStart']*x['stride']
   guv=np.ndarray((len(uv),2),'<f2',blob,pos+20,(x['stride'],2)).astype(float)
   assert np.isfinite(guv).all() and np.max(np.abs(guv-np.stack([uv[:,0],1-uv[:,1]],1)))<.001
   if x['group']==100:continue
   stats['visible draws']+=1
   a=new[crc(m['material_names'][x['material']])]
   prev=before[crc(om['material_names'][ox['material']])]
   if prev[0]!=a[0]:
    stats['cut to solid'if prev[0]else 'solid to cut']+=1
   ix=np.frombuffer(m['ib'],'<u2',x['numIndices'],x['indexStart']*2)
   tri=ix[ix!=65535].astype(int).reshape(-1,3)-x['vertexStart']
   assert tri.min()>=0 and tri.max()<len(uv)
   points=guv[tri].mean(1)
   im=teximg(images[a[2][0x371dcdc3]])
   xx,yy=np.floor(points*128).astype(int).T%128
   keep=im[yy,xx,3]>a[1]
   assert keep.any(),(path,n,x['material'])
   if not a[0]:assert keep.all()
   if path.endswith('w12/158.arc') and x['material']==1:
    assert prev[0] and not a[0]
    oldimg=teximg(select(prior,TEX)[prev[2][0x371dcdc3]])
    print('Horn reflective surface, solid triangle centres:',len(keep),'previously below shader threshold:',sum(oldimg[yy,xx,3]<=prev[1]))
   stats['triangles']+=len(tri)
  assert j==len(srcmodel['mesh_list'])
  stats['models']+=1
 assert used==set(images)
 checklinks(path)
 stats['equipment entries']+=2
 stats['weapons']+=1

def verify(files):
 stats=Counter()
 for src,path in weapons():
  check_one(src,path,files[path],stats)
 allpaths=[p for p in cat['files']if '/arc/weapon/'in p]
 assert len(allpaths)==432 and stats['weapons']==27
 for p in allpaths:
  r=list(arc(files[p]))if p in files else arows(p)
  assert not problems(r),p
 print('Verified texture and material references in',len(allpaths),'weapon archives')
 print(dict(stats))
if __name__=='__main__':
 from weapon_materials import rebuild
 verify({path:rebuild(src,path)for src,path in weapons()})
