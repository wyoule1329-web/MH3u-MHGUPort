"""Build the back clutch, its emergence, and the ground bomb into the existing
body draws. No dependency on dispatch timing, free particle slots or scale keys.
All coordinates in this file are in the unscaled local space of em003_12."""
from review import *
from motion import rawtrack,packbank
from PIL import Image,ImageDraw
# Shared draw pairs (calm and enraged), original MH3U shape group and UV cells.
PAIRS={(6,31):(0,1),(15,33):(2,3,4)}
GROUPS=(0,1,2,3,2)
TARGETS={(2,12):'back',(4,1):'back',(2,28):'bomb',(2,37):'bomb'}
CELLS=[(640,816,96,96),(736,816,96,96),(640,912,192,96)]
FIRST=42
ID=150
def verts(m,x):
 s=x['stride']
 return np.frombuffer(m['vb'],'u1',x['numVertices']*s,x['streamOff']+x['vertexStart']*s).reshape(-1,s)
def ix(m,x):
 return np.frombuffer(m['ib'],'<u2',x['numIndices'],x['indexStart']*2).copy()
def uvcheck(m):
 # Reject any change to v5 skin texels used by the visible or damaged meshes.
 mask=Image.new('L',(1024,1024));dc=ImageDraw.Draw(mask)
 for x in m['mesh_list']:
  if not x['visible']:continue
  v=verts(m,x);uv=np.rint(v[:,20:24].copy().view('<f2').astype(float)*1024).astype(int)
  for tri in model.strip_triangles(m['ib'],x['indexStart'],x['numIndices']):
   dc.polygon(list(map(tuple,uv[np.array(tri)-x['vertexStart']])),fill=255)
 assert not mask.crop((634,810,838,1014)).getbbox()
def tiles(R,m):
 uvcheck(m)
 atlas=tex.decode(R[371][2])
 source=[atlas[:256,:256],atlas[:256,256:],atlas[256:384,:256]]
 # Patch BC blocks only, retaining the original compressed skin and its mips.
 for j in [0,2,3,4]:
  raw=R[j][2];h=tex.parse(raw);fmt=tex.FMT_GU[h['fmt']]
  data=bytearray(h['data']);layout=tex.gu_layout(1024,1024,11,fmt)
  for level,(w,l,b,bh,off,size) in enumerate(layout[:3]):
   blocks=tex.deswizzle(data[off:off+size],w,l,b,bh)
   for (x,y,dx,dy),s in zip(CELLS,source):
    x,y,dx,dy=[u>>level for u in (x,y,dx,dy)]
    # Clamp the texture edge into a gutter inside each island.
    pad=4>>level
    a=np.array(Image.fromarray(s).resize((dx-pad*2,dy-pad*2),Image.Resampling.LANCZOS))
    a=np.pad(a,((pad,pad),(pad,pad),(0,0)),mode='edge')
    a[:,:,3]=29
    if j==2:a[:]=[128,128,0,255]
    if j==4:a[:]=[29,29,29,255]
    blocks[y//4:(y+dy)//4,x//4:(x+dx)//4]=tex.bc_encode(a,fmt).reshape(dy//4,dx//4,b)
   data[off:off+size]=tex.swizzle(blocks,b,bh)
  change(R,j,raw[:-len(data)]+data)
  assert tex.reencode_gu_container(R[j][2])==R[j][2]
def weights(v):
 a=np.column_stack([v[:,6:8].copy().view('<i2')/32767,v[:,24:28].copy().view('<f2')])
 return np.column_stack([a,1-a.sum(1)])
def shape(m,g,j):
 x=next(z for z in g['mesh_list'] if z['group']==GROUPS[j])
 v=verts(g,x);pos=v[:,:12].copy().view('<f4').astype(float)
 if j==1:
  # This copy rests on the floor. Stand the sloping back attachment up,
  # widen its soft base and flatten only its lowest band against the ground.
  pos=pos@Rotation.from_euler('x',23,degrees=True).as_matrix().T
  pos-=np.array([0.,pos[:,1].min(),(pos[:,2].max()+pos[:,2].min())*.5])
  h=pos[:,1].copy()
  pos[:,2]-=np.interp(h,[0,64,170,320],[42,26,-9,5])
  pos[:,2]*=1.18
  pos[:,0]*=np.interp(h,[0,72,180,320],[1.22,1.11,1.,1.])
  pos[:,1]=np.maximum(h-39,0)
 uv=v[:,16:20].copy().view('<f2').astype(float)
 ix0=ix(g,x);ok=ix0!=65535;ix0[ok]-=x['vertexStart']
 assert np.all(ix0[3::4]==65535)
 tri=ix0[ok].reshape(-1,3);assert tri.max()<len(v)
 p=pos[tri];cross=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
 normals=np.zeros_like(pos)
 for i in range(3):np.add.at(normals,tri[:,i],cross)
 normals/=np.maximum(np.linalg.norm(normals,axis=1)[:,None],1e-8)
 tangent=np.cross(normals,[0,0,1]);tangent[np.linalg.norm(tangent,axis=1)<.001]=[1.,0.,0.]
 tangent/=np.linalg.norm(tangent,axis=1)[:,None]
 # Four ordinary translation tracks per shape. The four weights locate each
 # vertex inside the same tetrahedron. Its anchors coincide in inactive poses.
 # The shader never needs zero scales or an inverse singular matrix.
 corner=np.array([[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]])
 ctr=(pos.max(0)+pos.min(0))/2
 norm=(pos-ctr)/(np.ptp(pos,axis=0)*.5)
 reach=np.abs(norm).sum(1).max()+.05
 w=(1+norm@corner.T/reach)/4.
 assert w.min()>0
 anchors=ctr+corner*(np.ptp(pos,axis=0)*.5)*reach
 assert np.max(abs(w@anchors-pos))<1.e-5
 r=np.zeros((len(v),28),'u1')
 r[:,:6]=np.rint(-np.array(m['invbind'][0][12:15])*32767/m['invbind'][0][0]).astype('<i2').view('u1')
 r[:,6:8]=np.rint(w[:,0]*32767).astype('<i2').view('u1').reshape(-1,2)
 r[:,8:11]=np.rint(normals*126).astype('i1').view('u1');r[:,11]=127
 r[:,12:15]=np.rint(tangent*126).astype('i1').view('u1');r[:,15]=127
 r[:,16:20]=np.arange(4)+(FIRST+4*j)
 r[:,24:28]=w[:,1:3].astype('<f2').view('u1')
 x,y,dx,dy=CELLS[min(j,2)]
 unit=(uv-[.5 if j==1 else 0,.5 if j>=2 else 0])*[2,4 if j>=2 else 2]
 assert unit.min()>=0 and unit.max()<=1
 r[:,20:24]=(([x+4,y+4]+unit*[dx-8,dy-8])/1024).astype('<f2').view('u1')
 assert np.max(abs(weights(r)@anchors-pos))<.35
 env=b''.join(model.envelopes_for(pos,r[:,16:20],w))
 assert len(env)==4*144
 return r,ix0,env,anchors
def geometry(R,m,parts):
 d=R[6][2];ob,og,om,ms,ov,oi=m['offsets'].values()
 assert (m['bones'],m['meshes'])==(47,37)
 nb=FIRST+4*len(parts)
 data=bytearray(d[:ob]);wr('<H',data,6,nb)
 data+=d[ob:ob+24*FIRST]
 for j in range(nb-FIRST):data+=pack('<4B5f',ID+j,0,FIRST+j,0,365.,0.,0.,0.,0.)
 for base0 in [m['local'],m['invbind']]:
  for j in range(nb):data+=pack('<16f',*base0[j if j<FIRST else 0])
 rm=bytearray(m['remap']);assert rm[155:170]==b'\xff'*15
 rm[ID:ID+20]=bytes(range(FIRST,nb));data+=rm
 wr('<3I',data,40,len(data),len(data)+om-og,len(data)+ms-og)
 data+=d[og:ms]
 vb=bytearray();ib=bytearray();env=bytearray();cursor=m['envelopes_off']
 orig={};triangles=0
 for i,x in enumerate(m['mesh_list']):
  desc=bytearray(x['raw']);n=x['envelopes']*144
  env+=d[cursor:cursor+n];cursor+=n
  if i<30:
   assert x['stride']==28 and x['streamOff']==x['indexValueOffset']==0
   start=len(vb)//28;ii=len(ib)//2;old=ix(m,x);ok=old!=65535
   old[ok]=old[ok].astype(int)+start-x['vertexStart']
   vb+=verts(m,x).tobytes();ib+=old.tobytes()+b'\xff\xff'
   added=bytearray()
   for j in next((val for pair,val in PAIRS.items() if i==pair[0]),()):
    assert x['weights']==4 and x['fmt']==0x14d40022
    r,indices,vol,_=parts[j]
    idx=indices.copy();idx[idx!=65535]+=len(vb)//28
    vb+=r.tobytes();ib+=idx.tobytes()+b'\xff\xff';added+=vol
   nv=len(vb)//28-start;ni=len(ib)//2-ii-1
   assert (ni+1)%4==0 and len(vb)//28<65535
   triangles+=(ni+1)//4
   orig[x['vertexStart']]=(start,ii,nv,ni,added)
  start,ii,nv,ni,added=orig[x['vertexStart']]
  env+=added
  wr('<H',desc,2,nv);wr('<I',desc,12,start);wr('<2I',desc,24,ii,ni)
  desc[37]+=len(added)//144;wr('<2H',desc,40,start,start+nv-1)
  assert desc[37]<=22
  data+=desc
 assert cursor==ov
 data+=env;wr('<I',data,128,len(env)//144)
 wr('<4I',data,12,len(vb)//28,len(ib)//2,triangles,len(vb))
 wr('<3I',data,52,len(data),len(data)+len(vb),len(data)+len(vb)+len(ib))
 change(R,6,data+vb+ib+d[m['dataEnd']:])
def back(m,pose):
 # Sample the supplied MH3U group 16 with its original ten joints. It is
 # disabled by the v5 renderer. Its posed shape drives the four anchors.
 v=verts(m,m['mesh_list'][27])
 pos=np.column_stack([v[:,:6].copy().view('<i2')/32767,np.ones(len(v))])
 skin=pose@np.array(m['invbind']).reshape(-1,4,4).transpose(0,2,1)
 xyz=np.einsum('tnmij,nj,nm->tni',skin[:,v[:,16:20]],pos,weights(v))[:,:,:3]
 return xyz
def trajectory(m,d,bank,slot,f,parts):
 t=np.arange(f)
 a=np.zeros((f,5,4,3))
 if (bank,slot) not in TARGETS:return a
 pose=world(m,d,slot,t);root=pose[:,0,:3,3]
 assert np.allclose(pose[:,0,:3,:3],np.eye(3))
 def put(j,val,visible):
  a[visible,j]=val[visible]-root[visible,None,:]
 if TARGETS[bank,slot]=='back':
  # Both uses of Cafe clip 250. Map the second one from its original length.
  if bank==2:start,full,split,end=44,73,136,188
  else:start,full,split,end=55,97,176,230
  xyz=back(m,pose)
  coeff=np.linalg.pinv(weights(parts[0][0]))
  fit=coeff@xyz
  cen=xyz.mean(1)
  bottom=cen.copy();bottom[:,1]=xyz[:,:,1].min(1)+42
  u=np.interp(t,[start,full-8,full,split-24,split-9,split-3,split+3],[0,.68,1.,1.,1.09,1.18,0])
  k=np.interp(t,[start,full,split-16,split-3,split+3],[.98,1.,1.,1.06,1.])
  scale=np.column_stack([u*1.06,u*k,u])
  sac=bottom[:,None,:]+(fit-bottom[:,None,:])*scale[:,None,:]
  put(0,sac,(t>start)&(t<split+3))
  # Three outward emergence paths, with a short fall and a floor crawl.
  origin=cen[split].copy();origin[1]=xyz[split,:,1].max()-48
  dt=t-split;span=end-split
  for j,angle in enumerate((.12,1.32,-1.37),2):
   axis=np.array([np.sin(angle),0,np.cos(angle)])
   rot=Rotation.from_euler('y',angle).as_matrix()
   u=np.interp(dt,[-3,2,6,span-10,span-3,span],[0,1.1,1.42,1.42,.85,0])
   path=origin+axis*np.interp(dt,[-3,0,10,20,28,span],[0,30,361,600,749,905])[:,None]
   path[:,1]=np.interp(dt,[0,5,9,15,20,24,28,span],[origin[1],origin[1]+80,origin[1]+46,origin[1]*.67,4,35,4,4])
   path[:,1]+=np.where(dt>28,4*np.sin(dt*.65)**2,0.)
   loc=path[:,None,:]+(parts[j][3]@rot.T)*u[:,None,None]
   put(j,loc,(dt>-3)&(dt<span))
 else:
  # The two bomb contact windows are already defined in the game's attack
  # table. Let the growing bulb settle clear of the tail and burst there.
  fire={28:130,37:114}[slot];dt=t-fire
  u=np.interp(dt,[-89,-73,-57,-45,-30,-16,-7,-2,0,3,9],[0,.45,.73,.92,1,1,1.06,1.13,1.22,.86,0.])
  h=np.interp(dt,[-89,-60,-43,-33,-14,-4,0,4,9],[.72,.83,.84,.89,.86,.91,1.03,.3,.01])
  scale=np.column_stack([u*1.28,u*h,u*1.08])
  path=np.column_stack([np.interp(dt,[-89,-66,-48],[33,19,6]),np.interp(dt,[-89,-73,-59],[68,16,0]),np.interp(dt,[-89,-74,-53,-38],[-485,-575,-646,-651])])
  put(1,path[:,None,:]+parts[1][3]*scale[:,None,:],(dt>-89)&(dt<9))
 return a
def animations(R,m,parts):
 for b in range(6):
  d=R[8+b][2];heads=clips(d,'<')
  new=bytearray(d[:up('<I',d,min(x for x in heads if x))[0]])
  for s,h in enumerate(heads):
   if not h:continue
   p,n,f,l=up('<4I',d,h)
   orig=[rawtrack(d,a) for a in range(p,p+36*n,36)]
   assert [head[3] for head,_,_ in orig[-15:]]==[k for k in range(150,155)for _ in range(3)]
   rows=orig[:-15];ref=l if l<f else 0
   points=trajectory(m,d,b,s,f,parts).reshape(f,-1,3)
   for j,q in enumerate(points.transpose(1,0,2)):
    assert not np.any(q[[0,ref,-1]])
    hdr=bytearray(36)
    wr('<4Bf',hdr,0,1,1,0,ID+j,1.)
    wr('<4f',hdr,16,0.,0.,0.,1.)
    live=np.any(q)
    if live:
     # Sample both sides of every transition. Quantize only live spans.
     lo=q.min(0);hi=q.max(0);span=hi-lo
     k=np.flatnonzero(np.any(q,axis=1))
     keys=np.unique(np.r_[0,ref,np.arange(k[0]-1,k[-1]+2),f-1]).astype(int)
     raw=np.rint(65535*(q[keys]-lo)/np.where(span,span,1)).clip(0,65535)
     payload=np.column_stack([raw,np.diff(keys,append=f-1)]).astype('<u2').tobytes()
     hdr[0]=4
     rows.append((hdr,pack('<8f',*span,0.,*lo,1.),payload))
    else:rows.append((hdr,b'',b''))
   packbank(new,h,d,rows)
  change(R,8+b,new)
def upgrade(R):
 m=tm.parse(R[6][2]);g=tm.parse(R[373][2])
 parts=[shape(m,g,j) for j in range(5)]
 tiles(R,m)
 animations(R,m,parts)
 geometry(R,m,parts)
 # Retire only the old model particles. Leave the v5 hatch puff, venom
 # burst, hit data and controller untouched. The two shells and larvae now
 # draw as part of the active body; a renderer accepting both cannot double up.
 old=bytearray(R[373][2])
 assert g['meshes']==4 and {x['group'] for x in g['mesh_list']}==set(GROUPS)
 for i,x in enumerate(g['mesh_list']):
  a=g['offsets']['meshes']+i*48
  wr('<H',old,a,0xe4c0);old[a+8]&=254
 change(R,373,old)
 return R
