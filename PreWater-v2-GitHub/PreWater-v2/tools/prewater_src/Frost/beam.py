from common import *
from build import cafe_tex
import tower,mod
def parts(b):
 assert b[:4]==b'EFL\0'
 for i in range(h(b,16)):
  a=52+16*i
  yield i,b[a],48+(u(b,a)>>8)

def ice_model(src,dst):
 # The source has a core and two crossing frost layers. Convert the three
 # independent lists into three named GU model groups with the GU material.
 assert src[:4]==b'\0DOM' and struct.unpack_from('>HHII',src,8)==(3,3,475,1551)
 donor=mod.parse(dst)
 assert donor['groups']==2 and donor['materials']==1
 mo,vb,ib=struct.unpack_from('>III',src,52)
 meshes=[];groups=[];env=[];pos=[];vs=[];ids=[];start=0
 for i in range(3):
  o=mo+48*i
  n=struct.unpack_from('>H',src,o+2)[0]
  v,offset,fmt,a,num=struct.unpack_from('>5I',src,o+12)
  assert offset==0 and fmt==1507606539 and src[o+10]==28 and v==sum(len(p)for p in pos)
  raw=np.frombuffer(src,'u1',28*n,vb+v*28).reshape(n,28)
  xyz=np.frombuffer(raw[:,:12].tobytes(),'>f4').astype(float).reshape(n,3)
  norm=raw[:,12:15].view('i1').astype(float)/127
  uv=np.frombuffer(raw[:,16:24].tobytes(),'>f4').astype(float).reshape(n,2)
  assert np.isfinite(uv).all() and abs(uv).max()<8
  vs.append(tower.encode_mesh(xyz,norm,uv,raw[:,24:]))
  pos.append(xyz)
  idx=np.frombuffer(src,'>u2',num,ib+2*a).reshape(-1,3)
  assert idx.min()==v and idx.max()==v+n-1
  out=np.full((len(idx),4),65535,'<u2');out[:,:3]=idx
  ids.append(out.tobytes());env.append(tower.envelope(xyz))
  groups.append(struct.pack('<I12x',i)+tower.bounds(xyz)[:16])
  sh=bytearray(donor['mesh_list'][min(1,i)]['raw'])
  struct.pack_into('<HI',sh,2,n,0xff000000|i)
  struct.pack_into('<I',sh,12,v)
  struct.pack_into('<II',sh,24,start,out.size-1)
  struct.pack_into('<3H',sh,38,i+1,v,v+n-1)
  meshes.append(bytes(sh));start+=out.size
 xyz=np.vstack(pos);ball=tower.bounds(xyz)
 om=132+96;od=om+128;ov=od+3*192;oi=ov+24*len(xyz)
 head=struct.pack('<4s4H13I',b'MOD\0',212,0,3,1,len(xyz),start,start//4,24*len(xyz),0,3,0,132,om,od,ov,oi,oi+start*2)
 head+=ball+dst[112:128]+struct.pack('<I',3)
 b=head+b''.join(groups)+dst[196:324]+b''.join(meshes+env+vs+ids)+bytes(4)
 r=mod.parse(b)
 assert r['dataEnd']==len(b)-4 and r['material_names']==donor['material_names'] and r['envCount']==3
 assert (np.frombuffer(r['ib'],'<u2').reshape(-1,4)[:,3]==65535).all()
 for i,mesh in enumerate(r['mesh_list']):
  ix=np.frombuffer(r['ib'],'<u2')[mesh['indexStart']:mesh['indexStart']+mesh['numIndices']+1].reshape(-1,4)[:,:3]
  assert mesh['group']==i and ix.max()==mesh['maxV'] and ix.min()==mesh['minV']
  assert r['group_list'][i][0]==i
 return b

def beam():
 ref57=list(cafe_arc(args.glacial))
 rows=actor(ICE)
 real=next(b for n,t,b in ref57 if n.endswith('/em057_001') and b[:4]==b'\0DOM')
 def texture(k):
  a=cafe_tex(one(ref57,k))
  r=tex.encode_gu(a,'rgba8',1)
  assert np.array_equal(tex.decode(r),a)
  return r
 cold=one(ref57,'em057_041')
 assert cold[:4]==b'\0LFE'
 def color(i):
  p=48+int.from_bytes(cold[53+16*i:56+16*i],'big')
  return cold[p+72:p+76][::-1][:3]
 assert color(1)==bytes([210,235,255])
 # Use the same source textures as the 3U vapor and flying ice emitters.
 sprites=['em057_300_BM','qe000_10a_BM','qe000_10c_BM']
 extra=[]
 for i,k in enumerate(sprites):
  assert k.encode() in cold
  extra.append(('effect/base/gf049_00%d_HQ_NOMIP'%i,tower.TEX,texture(k)))
 fx={ 'em049_01_002_s':{5:(0,1,5.0),6:(1,7,4.1)},'em049_01_012':{2:(2,3,2.8)},'em049_01_013':{8:(0,1,2.5)} }
 out=[];edit=0;added=False
 for n,t,b in rows:
  name=n.split('/')[-1]
  if name in fx:
   if not added:out+=extra;added=True
   z=bytearray(b)
   for id,kind,p in parts(b):
    if id not in fx[name]:continue
    assert kind==0 and b[p+112:].startswith(b'effect\\base') and b[p+304:].startswith(b'effect\\base')
    sprite,icecol,size=fx[name][id]
    path=extra[sprite][0].replace('/','\\').encode()
    z[p+112:p+304]=path.ljust(192,b'\0')
    z[p+304:p+368]=b'effect\\base\\cm001_010'.ljust(64,b'\0')
    # Existing single-frame 128 x 128 GU EAN. Leave the node lifetime and blend intact.
    for at in [p+72,p+76]:z[at:at+3]=color(icecol)
    struct.pack_into('<f',z,p+40,size)
    edit+=1
   assert len(z)==len(b);b=bytes(z)
  elif name=='ig049_810_BM_NOMIP':
   b=texture('em057_001_BM')
  elif name=='ig_em049' and t==tower.MOD:b=ice_model(real,b)
  elif name=='em049_810':
   z=bytearray(b)
   for i,kind,p in parts(b):
    assert kind==5 and b'ig_em049' in b[p+80:p+144]
    # Three independently scrolling layers. The core has the brightest tint.
    group=[2,0,1][i]
    struct.pack_into('<I',z,p+256,(u(b,p+256)&~(1023<<12))|(group<<12))
    for at in (p+72,p+76):
     a=[130,245,222][i]
     rgb=[color(7),color(1),bytes([122,194,245])][i]
     z[at:at+4]=rgb+bytes([a])
   b=bytes(z)
  out.append((n,t,b))
 assert edit==4 and len(out)==len(rows)+3
 assert set(u(one(out,'em049_810'),p+256)>>12&1023 for _,_,p in parts(one(out,'em049_810')))=={0,1,2}
 assert len(set((hashpath(n),t)for n,t,b in out))==len(out)
 raw=pack(out);assert list(arc(raw))==out
 print('Glacial: 3 beam meshes, 475 vertices, 516 triangles, 4 Cafe textures, 4 frost emitters verified.')
 return raw
if __name__=='__main__':print(len(beam()))
