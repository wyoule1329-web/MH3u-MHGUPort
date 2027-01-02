"""Directly skin the two sacs and emerging larvae. Avoid effect-only visibility."""
from paths4 import *
from finish4 import materials
from ref import tools_mod as tm,model
from scipy.spatial.transform import Rotation
import numpy as np
from motion import rawtrack,packbank,quantize,sample,clips
from keyeval import unpack
def shapes(R,names):
 old=R[6][2];m=tm.parse(old)
 g=tm.parse(R[373][2]);off=m['offsets']
 ob,og,om,ms,ov,oi=off.values();nb=m['bones']
 assert nb==42 and m['materials']==5 and m['meshes']==30
 data=bytearray(old[:ob]);wr('<3H',data,6,nb+5,35,len(names))
 data+=old[ob:ob+24*nb]
 for j in range(5):data+=pack('<4B5f',150+j,0,42+j,0,455.,0.,0.,0.,0.)
 for k,base in enumerate((m['local'][0],m['invbind'][0])):
  start=ob+(24+64*k)*nb
  data+=old[start:start+64*nb]+pack('<16f',*base)*5
 rm=bytearray(m['remap']);assert rm[150:155]==b'\xff'*5
 rm[150:155]=bytes(range(42,47));data+=rm
 wr('<I',data,40,len(data));data+=old[og:om]
 wr('<I',data,44,len(data));data+=b''.join(pack('<128s',name.encode()) for name in names)
 wr('<I',data,48,len(data));envelopes=bytearray(old[m['envelopes_off']:ov])
 vb=bytearray(m['vb']);ib=bytearray(m['ib']);tris=m['edges']
 for x in m['mesh_list']:
  b=bytearray(x['raw'])
  if x['group'] in (3,4,8,9,13,14):
   new={1:3,0:4}[x['material']]
   wr('<I',b,4,x['group']|(new<<12)|(255<<24))
  data+=b
 for j,gp in enumerate((0,1,2,3,2)):
  x=next(x for x in g['mesh_list']if x['group']==gp)
  n=x['numVertices'];s=x['vertexStart'];v=np.frombuffer(g['vb'],'u1',n*24,24*s).reshape(n,24)
  pos=v[:,:12].copy().view('<f4').astype(float)
  tri=np.frombuffer(g['ib'],'<u2',x['numIndices'],2*x['indexStart']).copy()
  ok=tri!=65535;tri[ok]-=s
  ix=tri[ok].reshape(-1,3);assert ix.max()<n
  p=pos[ix];cross=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
  normals=np.zeros_like(pos)
  for i in range(3):np.add.at(normals,ix[:,i],cross)
  normals/=np.maximum(np.linalg.norm(normals,axis=1)[:,None],1e-8)
  tangent=np.cross(normals,[0,0,1]);tangent[np.linalg.norm(tangent,axis=1)<.001]=[1.,0.,0.]
  tangent/=np.linalg.norm(tangent,axis=1)[:,None]
  raw=np.zeros((n,28),'u1')
  xyz=(pos-np.array(m['invbind'][0][12:15]))/m['invbind'][0][0]
  assert xyz.min()>=0 and xyz.max()<=1
  raw[:,:6]=np.rint(xyz*32767).astype('<i2').view('u1')
  raw[:,6:8]=[255,127];raw[:,8:11]=np.rint(normals*126).astype('i1').view('u1')
  raw[:,12:15]=np.rint(tangent*126).astype('i1').view('u1');raw[:,15]=127
  raw[:,16:20]=42+j;raw[:,20:24]=v[:,16:20]
  st=len(vb)//28;tri[ok]+=st
  desc=bytearray(m['mesh_list'][4]['raw'])
  wr('<HIII',desc,2,n,(5<<12)|(255<<24),0x041c0009,st)
  wr('<2I',desc,24,len(ib)//2,len(tri))
  wr('<BBHHH',desc,36,0,1,31+j,st,st+n-1)
  data+=desc
  envelopes+=model.envelopes_for(pos,np.full((n,1),42+j),np.ones((n,1)))[0]
  vb+=raw.tobytes();ib+=tri.tobytes()+b'\xff\xff';tris+=len(ix)
 data+=envelopes
 wr('<I',data,128,m['envCount']+5)
 wr('<4I',data,12,len(vb)//28,len(ib)//2,tris,len(vb))
 wr('<3I',data,52,len(data),len(data)+len(vb),len(data)+len(vb)+len(ib))
 data+=vb+ib+old[m['dataEnd']:]
 change(R,6,data)
def kframes(slot,idx,f):
 # World-local placement is baked against the animated pelvis. The
 # body never carries a hidden sac off the end of a clip.
 t=np.arange(f);pos=np.zeros((f,3));size=np.zeros(f)
 if slot==12 and idx==0:
  size=np.interp(t,[45,68,95,108,113,115],[0,.78,1.,1.08,1.20,0])
  pos[:,1]=np.interp(t,[48,73,102,114],[185,228,283,227])
  pos[:,2]=np.interp(t,[48,73,103,114],[250,260,198,187])
 if slot in (28,37) and idx==1:
  fire=130 if slot==28 else 114
  dt=t-fire
  size=np.interp(dt,[-57,-43,-22,-6,-1,1],[0,.50,.93,1.,1.13,0])
  pos[:,2]=np.interp(dt,[-57,-35,-12,0],[-420,-493,-548,-566])
  pos[:,1]=np.interp(dt,[-55,-25,-10],[89,17,4])
 if slot==12 and idx>=2:
  a=[0,1.17,-1.17][idx-2];dt=np.clip(t-113,0,75)
  size=np.interp(dt,[0,5,47,61,72],[0,1.18,1.15,.96,0])
  travel=(1-np.exp(-dt*.026))*1000
  pos[:,0]=np.sin(a)*travel
  pos[:,2]=206+np.cos(a)*travel
  pos[:,1]=np.interp(dt,[0,7,15,26,32,36],[430,529,403,0,33,0])+4
 return size,pos
def added(tracks,slot,f,loop):
 # Use the same 3 channels for each added joint in every clip. One
 # quantization unit stays below a tenth of a model unit when inactive.
 ref=loop if loop<f else 0
 def mk(idx,kind,x):
  h=bytearray(36);wr('<4Bf',h,0,2 if not kind else 1,kind,0,150+idx,1.)
  wr('<4f',h,16,*x[ref])
  if not np.ptp(x,axis=0).max():return h,b'',b''
  return quantize(h,x,f,ref,kind==0)
 root=None
 if slot in (12,28,37):
  for h,b,x in tracks:
   if h[3]!=0:continue
   if h[1]==0:assert h[0]==2 and np.allclose(up('<4f',h,16),(0,0,0,1))
   if h[1]!=1:continue
   y=bytearray(h)+b+x
   wr('<I',y,32,36);wr('<I',y,12,36+len(b))
   dt,v=unpack(y,0);root=sample(dt,v,np.arange(f),False)[:,:3]
  assert root is not None
 for idx in range(5):
  size,pos=kframes(slot,idx,f)
  angle=[0.,0.,0.,1.17,-1.17][idx]
  q=np.tile(Rotation.from_euler('y',angle).as_quat(),(f,1))
  if size.max():
   pos-=root;pos[size==0]=0
   # Ease into position while folded inside the torso.
   live=np.where(size>0)[0];a=live[0];b=live[-1]
   pos[a-4:a]=np.linspace([0,0,0],pos[a],4,endpoint=False)
   pos[b+1:b+5]=np.linspace(pos[b],[0,0,0],5)[1:]
  pos=np.column_stack([pos,np.ones(f)])
  scale=np.column_stack([np.maximum(size,.0001)[:,None]*np.ones((f,3)),np.zeros(f)])
  tracks.extend((mk(idx,0,q),mk(idx,1,pos),mk(idx,2,scale)))
def fit(d,h,span,loop,refid):
 # The original 2/3 is a ranged action. Retain GU's mouth release at 170
 # and sample the 2/41 spit (MH3U 49). For ground bombs, retain MH3U
 # 26+33, retimed so the sac opens at the contact window instead.
 src=41 if refid==3 else 37
 p,n,origf,oldloop=up('<4I',d,h[src])
 f=span
 if refid==3:
  at=np.interp(np.arange(f),[0,50,145,170,205,254,336],[0,12,53,85,121,236,236])
 else:
  fire={28:130,37:114}[refid]
  at=np.interp(np.arange(f),[0,fire-44,fire,fire+31,192,274],[0,50,94,125,192,274])
 out=[]
 for a in range(p,p+36*n,36):
  head=bytearray(d[a:a+36])
  if head[3]==255:continue
  if head[0] in (1,2):out.append((head,b'',b''));continue
  typ=head[1];rot=typ==0
  ts,vs=unpack(d,a);val=sample(ts,vs,at,rot)
  if rot:val[1:]*=np.cumprod(np.where((val[1:]*val[:-1]).sum(1)<0,-1.,1.))[:,None]
  if rot:
   from soft import smooth
   smooth(val,loop)
  out.append(quantize(head,val,f,loop,rot))
 return out
def banks(R):
 for j in range(6):
  d=R[8+j][2];heads=clips(d,'<')
  out=bytearray(d[:up('<I',d,min(x for x in heads if x))[0]])
  for i,h in enumerate(heads):
   if not h:continue
   p,n,f,l=up('<4I',d,h)
   rows=[rawtrack(d,a)for a in range(p,p+n*36,36)]
   if j==2 and i in (3,28,37):
    rows=[r for r in rows if r[0][3]==255]+fit(d,heads,f,l,i)
   added(rows,i if j==2 else -1,f,l)
   packbank(out,h,d,rows)
  change(R,8+j,out)
def effects(R):
 # A clutch does not post any poison or effect-model events. Bomb uses
 # floor gas only at the end of the direct skinned bomb expansion.
 d=bytearray(R[402][2])
 for j,ev in [(12,[]),(28,[(130,174,261),(136,182,263)]),(37,[(114,156,261),(120,168,263)])]:
  o=clips(d,'<')[j];f,_,_,_,p,_=up('<IHBBII',d,o)
  ids=[z for x,y,z in ev];mask=(1<<len(ids))-1
  wr('<I32H32I32I',d,p,mask,*(ids+[0]*(32-len(ids))),*([4]*len(ids)+[0]*(32-len(ids))),*([0]*32))
  wr('<I',d,o+12,0)
  times=sorted({0,f-1}|{t for x,y,z in ev for t in (x,y)})
  wr('<II',d,p+324,len(times)-1,len(d))
  for x,y in zip(times,times[1:]):
   d+=pack('<II',sum(1<<k for k,(a,b,_) in enumerate(ev) if a<=x<b),y-x)
 # Reinsert the native 2/3 spit event sequence instead of the v3 egg.
 o=clips(d,'<')[3];p=up('<I',d,o+8)[0];ids=[0]*32
 for j,q in ((6,201),(7,200),(9,201),(10,200),(12,211),(13,210)):ids[j]=q
 wr('<I32H32I32I',d,p,14016,*ids,*[4 if q else 0 for q in ids],*([0]*32))
 wr('<II',d,p+324,5,len(d))
 for mask,time in ((0,50),(4672,120),(14016,1),(4672,6),(0,159)):d+=pack('<II',mask,time)
 change(R,402,d)
 # The clutch may push the hunter but should not apply poison. Centre
 # group 20 on the bomb rather than the breast. Preserve projectile data.
 hit=bytearray(R[649][2])
 for i in (27,56):
  a=16+i*32
  assert hit[a+25]==20
  hit[a+12:a+18]=bytes([1,0,0,0,0,0]);hit[a+24]=0
  wr('<4H',hit,a,114,9,5,1)
  hit[a+25]=19
 for i,t in [(53,114),(54,130)]:
  a=16+32*i;assert hit[a+25]==20
  wr('<HH',hit,a,t,22)
 change(R,649,hit)
 sizes=bytearray(R[650][2])
 n,p=up('<2I',sizes,16+20*8);assert n==1
 wr('<4f',sizes,p+12,351.,0.,84.,-461.)
 change(R,650,sizes)
 from voice import cuepoints
 calls=bytearray(R[15][2])
 for i,f,q,b,flag,pos in cuepoints(bytes(calls)):
  if (i,f,q)==(2003,116,108):wr('<H',calls,pos,102)
 change(R,15,calls)
 # Keep the bomb cloud, ground contact and model on the same side.
 from pellet import records
 d=bytearray(R[399][2])
 for j,k,q,b,p,r in records(bytes(d)):
  if j==1 and q in (261,263):wr('<3f',d,p,0.,31.,-462. if q==263 else -380.)
 change(R,399,d)
def main():
 R=load();shapes(R,materials(R));banks(R);effects(R);save(bpath,R)
 print('Gigginox',len(R),'resources')
if __name__=='__main__':main()
