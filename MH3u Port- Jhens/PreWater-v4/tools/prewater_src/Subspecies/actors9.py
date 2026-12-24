from hunts9 import *
import rig9
import copy,inspect
# Stage numbers are internal. GU slot 5 is redirected to Sandy Plains.
exec(inspect.getsource(hr.transitions).replace('12:(1,6)','73:(0,13),12:(1,6)').replace('assert set(out)==set(points(m)[0])','assert set(out)<=set(points(m)[0])'),hr.__dict__)
hr.ADAPT[53]={6:{None:[(45,7),(55,8)]},7:{None:[(45,6),(55,8)]},8:{None:[(35,6),(40,7),(25,10)]},10:{None:[(100,8)]}}
hr.roster.MEAL.update({73:8,53:7});hr.roster.SLEEP.update({73:10,53:10})
@lru_cache(None)
def stage():return {n:b for n,t,b in arc(base(NX+'loc/arc/stage/map_com/m40.arc'))}
def aslist(a):return a if type(a)==list else [a]
def convert(m,kind,b):
 st=stage()
 if kind=='map_info':
  patch=hr.behavior(m,kind,st['enemy/map_info/em032_00_m32'])
  o=hr.INFO
  return b[:o]+patch[o:o+86]+b[o+86:]
 root=xfs.parse(b);store=root['RouteFindDataResource'];old=aslist(store['mpArray'])
 assert not any(i['mMapNo']==5 for i in old)
 if kind in ('area_select','area_link'):
  sample=hr.behavior(m,kind,st['enemy/'+kind+'/em032_00_m32'])
  ext=[i for i in xfs.walk(xfs.parse(sample)) if i.get('mMapNo')==5]
 elif kind=='area_eat':
  ext=[copy.deepcopy(old[0])];ext[0]['mMapNo']=5
 elif kind=='area_patrol':
  ext=[]
  ps,loops=hr.points(m)
  for a in hr.links(m):
   o=copy.deepcopy(old[0]);o.update(mMapNo=5,mAreaNo=a,mIndex=127)
   sample=aslist(o['mAreaDataArray']['mpArray'])[0];pts=[]
   points=[ps[a][i]for i in loops[a][0]]
   if a!=6:
    ns=hr.waypoint.parse(st[f'stage/_way_point/map05/m05a{a:02}'])['nodes']
    points=[min(ns,key=lambda n:np.linalg.norm(np.array(n['pos'])-pt))['pos'] for pt in points]
    if points[-1]==points[0]:points.pop()
    assert len(set(points))==len(points)
   if a==6:
    # Match the tested GU lane around the breakable termite mounds.
    z=xfs.parse(st['enemy/area_patrol/_map05'])
    route=next(j for j in xfs.walk(z) if j.get('mAreaNo')==6 and j.get('mIndex')==0)
    points=[struct.unpack('<3f',e['mPointPos'].to_bytes(12,'little'))for e in route['mAreaDataArray']['mpArray']]
   for p in points:
    v=copy.deepcopy(sample);v.update(mPointPos=int.from_bytes(struct.pack('<3f',*p),'little'),mActNo=0,mMoveNo=1,mFlag=0)
    pts.append(v)
   o['mAreaDataArray']['mpArray']=pts;ext.append(o)
 else:raise ValueError(kind)
 store['mpArray']=sorted(old+ext,key=lambda a:a['mMapNo'])
 out=xfs.build(b,root);assert xfs.build(out,xfs.parse(out))==out
 return out
def ai9(m,b):
 ver,g=emc.parse(b);u=hunt.cafe(one(m,'em_cmd00'))
 pairs=lambda v:re.findall(b'\x02\x01(.)\x14(.)',v,re.S)
 if m==73:
  assert pairs(g[0][12])==pairs(u[0][12]) and len(pairs(u[0][12]))==131
  # Rust's live combat script. Keep GU's native 96/97 map movement calls.
  assert g[0][0].count(b'\x20\x02')==1
  g[0][0]=g[0][0].replace(b'\x20\x02',b'\x20\x0c')
  for i,j in [(0,11),(0,13),(1,76)]:
   g[i][j]=g[i][j].replace(b'\x2a\x01\xf4',b'\x2a\x01\x05')
 else:
  for k in (6,8,9):assert pairs(g[0][k])==pairs(u[0][k])
  for i,j in [(0,5),(1,7),(1,30),(1,38)]:
   g[i][j]=resolve(g[i][j]).replace(b'\x2a\x01\x02',b'\x2a\x01\x05')
  assert g[0][0].count(b'\x20\x0a')==1
  g[0][0]=g[0][0].replace(b'\x20\x0a',b'\x20\x05')
 out=emc.build(g);assert emc.parse(out)==(ver,g)
 return out
def stats(m,b):
 a=one(m,'em_status00');out=bytearray(b)
 for j in range(2 if m==73 else 1):
  o=(288 if m==73 else 272)+96*j;p=142+80*j
  assert a[o+9:o+80:10]==b[p+9:p+80:10]==(b'dddxdddd' if j else b'd'*8)
  out[p:p+80]=a[o:o+80]
 return bytes(out)
def attacks(h,b):
 d=bytearray(b);shell=b.startswith(b'HDS\0');st=56 if shell else 32
 assert len(b)==16+st*f.u(b,8)
 if h==55:
  # Muddy tail blows. Preserve GU motion IDs, launch vectors and radii.
  src=one('em044_00','_attackdata');mud=src[16+25*32:][:32]
  for k in ([0] if shell else [38,39,40,42,43,44]):
   p=16+k*st
   d[p+12:p+18]=mud[12:18];d[p+24:p+30]=mud[24:30]
 else:
  for k in ([0] if shell else [30,31]):
   p=16+k*st
   d[p+12:p+18]=bytes([1,0,0,0,0,0]);d[p+24:p+30]=bytes(6)
   if shell:d[p+11]=min(70,d[p+11]+15)
 return bytes(d)
def actor9(q):
 m,h,idx,cell=NEW[q];key=f'em{h:03}_00';src=cafe_tex(one(m,f'em{m:03}_BM'))
 out=[];extra=[]
 for n,t,b in stock(h):
  if n.startswith('shell/em/'):
   x=b
   if t==DEF:x=privbytes(h,b)
   if b.startswith(b'HDS\0'):x=attacks(h,b)
   extra.append((priv(h,n),t,x))
  elif t==MOD and n.startswith('enemy/') and n.endswith('/'+key):b=rig9.mesh9(m,h)
  elif n.startswith('enemy/area_')or n.startswith('enemy/map_info/'):b=convert(m,n.split('/')[1],b)
  elif n.endswith('_cmdtbl'):b=ai9(m,b)
  elif n.endswith('_attackdata'):b=attacks(h,b)
  elif n.endswith('_dttune'):b=stats(m,b)
  elif n.endswith('hagi_s4_'+key):b=carve6(h,b)
  elif t==TEX and n.endswith(key+'_BM'):
   im=np.array(tex.decode(b));height,width=im.shape[:2]
   for j in range(4 if h==55 else 3):im[:,:,j]=np.asarray(Image.fromarray(src[:,:,j]).resize((width,height),Image.Resampling.LANCZOS))
   b=encode(b,im)
  elif h==42 and t==TEX and n.endswith(('em042_00_000_HQ_NOMIP','em042_00_001_HQ_NOMIP')):
   # Keep the particle alpha and silhouette. Remove the cold blue tint.
   im=np.array(tex.decode(b));im[:,:,:3]=(im[:,:,:3].max(2)[:,:,None]*np.array([1.,.88,.68])).astype('u1')
   b=encode(b,im)
  elif h==42 and t==plume.EFL and 'em042_00_' in n and not n.endswith('_500'):b=tint(b,(1,.75,.41))
  elif h==55 and t==plume.EFL and 'em055_00_' in n and not n.endswith('_500'):b=tint(b,(.94,.64,.34))
  if t==TEX and n.endswith(key+'_BM'):n=priv(h,n)
  elif t==MRL and n.startswith('enemy/'):
   b=b.replace((key+'_BM'+chr(0)).encode(),(priv(h,key)+'_BM'+chr(0)).encode())
   b=b.replace(('enemy/em%03d/'%h+key+'/mod/').replace('/',chr(92)).encode()+priv(h,key).encode(),('enemy/em%03d/'%h+priv(h,key)+'/mod/').replace('/',chr(92)).encode()+priv(h,key).encode())
  out.append((n,t,b))
 out+=extra;z=pack(out)
 assert list(arc(z))==out
 return actorfile(h),z
if __name__=='__main__':
 for q,(m,h,idx,c)in NEW.items():print(m,hr.links(m),len(actor9(q)[1]))
