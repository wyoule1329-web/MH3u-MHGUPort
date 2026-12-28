"""Big-endian Cafe LMT67 -> NX LMT67. Rebuild all addressed track descriptors.
Keep the host event list, action duration and world-trajectory channels."""
from scan import *
import csv
from hashlib import sha256
# Bank 0 locomotion and travel, 1 aerial, 2 combat, 3 damage,
# 4 special, 5 mount. Values are MH3U bank*100 + slot.
maps=[
{1:1,2:16,6:8,7:7,8:12,9:13,10:12,11:13,12:12,13:13,15:16,18:127,19:117,20:130,21:19,26:52,30:5,31:1,32:14,36:2,37:14,38:5,46:37,50:28,51:66,52:65,53:66,54:68,55:66,56:69,57:16,58:14},
{1:28,2:31,3:27,4:29,6:35},
{1:47,2:71,3:70,4:48,5:54,6:30,7:74,8:63,9:68,10:33,11:71,12:70,13:80,14:236,
28:26,29:27,33:75,34:47,35:54,36:60,37:70,38:76,39:30,40:31,41:49,42:8,43:50,
45:63,46:64,47:64,48:65,49:66,50:66,51:77,53:74,54:64,55:68,57:74,58:53,59:54,60:47,61:75,62:74,63:53,64:37,66:54,67:47,68:66,69:66,70:67,71:69,72:66,73:67,74:48,75:72},
{1:100,2:101,3:102,4:103,5:105,6:105,7:107,8:107,9:108,10:112,11:113,12:114,13:115,14:116,17:124,18:125,19:211,20:212,21:213,22:213,23:108,26:127,27:125,29:130,36:68,37:234},
{1:250},
{1:129,2:114,3:116,4:107,5:117,6:105,7:105,8:128,36:235,37:234,38:117,39:107,40:107}]
import phases
phases.prepare(maps)
def swap(x,w):return b''.join(x[i:i+w][::-1] for i in range(0,len(x),w))
def keyfmt(t):
 return {4:(2,8,16),5:(1,4,8),6:(8,8,8),7:(4,4,4),11:(4,4,4),12:(4,4,4),13:(4,4,4)}[t]
def keys(t,x):
 _,size,bits=keyfmt(t)
 assert len(x)%size==0
 for p in range(0,len(x),size):
  val=int.from_bytes(x[p:p+size],'little')
  yield divmod(val,1<<(size*8-bits))
def retime(t,buf,f,g):
 w,size,bits=keyfmt(t)
 raw=swap(buf,w) if w!=1 else buf
 cur=0;times={}
 for step,val in keys(t,raw):
  u=round(cur*(g-1)/(f-1))
  if u or u not in times:times[u]=val
  cur+=step
 assert cur==f-1 and step==0 and u==g-1
 out=bytearray();mx=(1<<bits)-1
 for start,stop in zip(times,list(times)[1:]+[g-1]):
  rem=stop-start
  while True:
   delta=min(rem,mx);rem-=delta
   out.extend((times[start]|(delta<<(8*size-bits))).to_bytes(size,'little'))
   if not rem:break
 assert sum(i for i,x in keys(t,out))==g-1
 if f==g:assert out==raw
 return bytes(out)
def put(o,buf):
 o.extend(bytes(-len(o)%16));addr=len(o);o.extend(buf);return addr
def copytrack(o,d,h,f,g):
 x=bytearray(swap(d[h:h+36],4));t=x[0]
 sz,ptr=up('<II',x,8);bd=up('<I',x,32)[0]
 if bd:x[32:]=pk('<I',put(o,swap(d[bd:bd+32],4)))
 if sz:
  val=retime(t,d[ptr:ptr+sz],f,g)
  x[8:16]=pk('<II',len(val),put(o,val))
 else:assert not ptr and t in (1,2)
 return x
def alltracks():
 src={}
 for m,(_,d) in enumerate(lm(pe)):
  for i,h in enumerate(clips(d,'>')):
   if not h:continue
   p,n,f,l=up('>4I',d,h)
   for j in range(n):copytrack(bytearray(16),d,p+36*j,f,f)
   src[m*100+i]=d,p,n,f
 return src
import numpy as np
from struct import pack_into
def rawtrack(d,h):
 size,ptr=up('<II',d,h+8);b=up('<I',d,h+32)[0]
 return bytearray(d[h:h+36]),d[b:b+32] if b else b'',d[ptr:ptr+size]
def packbank(o,h,d,rows):
 # Layout matches the native descriptor array, bounds, key data and four events.
 p=len(o);pack_into('<II',o,h,p,len(rows));o.extend(bytes(36*len(rows)))
 for head,bd,payload in rows:
  pack_into('<I',head,32,put(o,bd) if bd else 0)
 for j,(head,bd,payload) in enumerate(rows):
  pack_into('<II',head,8,len(payload),put(o,payload) if payload else 0)
  o[p+36*j:p+36*j+36]=head
 o.extend(bytes(-len(o)%4))
 ev=up('<I',d,h+52)[0];block=bytearray(d[ev:ev+320])
 assert len(block)==320,(len(block),h,ev)
 for j in range(4):
  offset=288+j*8
  assert up('<II',block,64+j*72)==(1,ev+offset)
  pack_into('<I',block,68+j*72,len(o)+offset)
 pack_into('<I',o,h+52,len(o));o.extend(block)
def sample(dt,x,at,rotation):
 t=np.cumsum(dt)-dt
 if rotation:
  norm=np.linalg.norm(x,axis=1)
  assert abs(norm-1).max()<.003
  x=x/norm[:,None]
  x[1:]*=np.cumprod(np.where((x[1:]*x[:-1]).sum(1)<0,-1.,1.))[:,None]
 y=np.column_stack([np.interp(at,t,z) for z in x.T])
 if rotation:y/=np.linalg.norm(y,axis=1)[:,None]
 return y
def bake(src,offset,f,g,oldloop,loop,forward=False,plan=None,sourcebank=None):
 from keyeval import unpack
 work=bytearray(64)
 work[:36]=copytrack(work,src,offset,f,f)
 head=bytearray(work[:36])
 ref=loop if loop<g else 0
 rotation=head[1]==0
 if forward:
  assert head[1]==4
  dt,values=unpack(work,0)
  samples=np.linspace(0,f-1,g)
  if 0<loop<g-1 and 0<oldloop<f-1:samples=np.interp(np.arange(g),[0,loop,g-1],[0,oldloop,f-1])
  track=sample(dt,values,samples,False)
  track[:,:2]=0
  track[:,2]-=track[0,2]
 else:
  if head[0] in (1,2) and len(plan)==1:return head,b'',b''
  from timing import interpolate
  track=interpolate(sourcebank,head[3],head[1],plan,g,loop)
  if np.ptp(track,axis=0).max()<1.e-7:
   head[0]=2 if rotation else 1
   pack_into('<4f',head,16,*track[0])
   return head,b'',b''
 return quantize(head,track,g,ref,rotation)
def quantize(head,track,g,ref,rotation):
 # Retain dense keys around joint acceleration and loop boundaries.
 # A midpoint can be omitted only if the surrounding samples reconstruct
 # its local rotation, position or scale within the given tolerance.
 error=np.linalg.norm(track[1:-1]-.5*(track[2:]+track[:-2]),axis=1)
 tol={0:.00022,1:.024,2:.0002,4:.02}[head[1]]
 times=np.unique(np.r_[np.arange(0,g,2),np.where(error>tol)[0]+1,g-1,ref]).astype(int)
 delta=np.diff(times,append=g-1)
 out=track[times]
 refval=out[times==ref][0].copy()
 if rotation:
  head[0]=6;bounds=b''
  q=(np.rint(out*4096).astype('<u8')&16383)
  data=delta.astype('<u8')
  for y in q.T:data=(data<<14)|y
  payload=data.tobytes()
 else:
  head[0]=4
  refval[3]=up('<f',head,28)[0]
  a=out[:,:3].min(0);span=np.ptp(out[:,:3],axis=0)
  bounds=pk('<8f',*span,0,*a,refval[3])
  quant=np.rint(65535*(out[:,:3]-a)/np.where(span,span,1)).clip(0,65535)
  payload=np.column_stack([quant,delta]).astype('<u2').tobytes()
 pack_into('<4f',head,16,*refval)
 return head,bounds,payload
def motions(model):
 src=alltracks()
 report=[];res={}
 for m,(k,d) in enumerate(lm(ku)):
  print('bank',m,flush=True)
  offsets=clips(d,'<')
  o=bytearray(d[:up('<I',d,min(h for h in offsets if h))[0]])
  assert set(maps[m])=={i for i,h in enumerate(offsets) if h}
  for i,h in enumerate(offsets):
   if not h:continue
   p,n,g,loop=up('<4I',d,h)
   s=maps[m][i];q,r,u,f=src[s]
   oldloop=up('>I',q,clips(q,'>')[s%100]+12)[0]
   tracks=[rawtrack(d,a) for a in range(p,p+36*n,36) if d[a+3]==255]
   count=len(tracks)
   assert count and 4 in [t[0][1] for t in tracks]
   from timing import chains,timeline
   ids=chains.get((m,i),[s])
   assert s==ids[0]
   world=next(a for a in range(p,p+n*36,36) if d[a+3]==255 and d[a+1]==4)
   plan=timeline((m,i),ids,src,g,loop,d,world)
   if (m,i)==(2,74):
    # End the approach at the press, keeping GU net displacement.
    from keyeval import unpack
    assert len(tracks)==1 and loop>=g
    dt,v=unpack(d,world)
    x=np.clip((np.arange(g)-22)/41,0,1)
    tr=v[0]+(v[-1]-v[0])*(x*x*(3-2*x))[:,None]
    tracks[0]=quantize(tracks[0][0],tr,g,0,False)
   # Bone 0 translates in Cafe, with the spine on joint 1. Give
   # GU its root rotation channel without rotating the pelvis twice.
   tracks.append((bytearray(pk('<4Bf2I4fI',2,0,0,0,1.,0,0,0,0,0,1,0)),b'',b''))
   pose=[j for j in range(r,r+36*u,36) if q[j]!=255]
   pose.sort(key=lambda j:(model['remap'][q[j]],q[j+2]))
   assert q[pose[0]]==0 and q[pose[0]+2]==1,(m,i)
   for a in pose:
    assert model['remap'][q[a]]!=255
    tracks.append(bake(q,a,f,g,oldloop,loop,plan=plan,sourcebank=src))
   if (m==0 and i in (18,20)) or (m==2 and i in (3,12,37)):
    from wrists import settle
    settle(model,tracks,g,tail=m==2)
   packbank(o,h,d,tracks)
   report.append([m,i,s//100,s%100,f,g,len(pose),count,'NX path retimed' if (m,i)==(2,74) else 'NX path', '+'.join(str(y) for y in ids)])
  res[k]=bytes(o)
 with open('motions.csv','w') as f:
  z=csv.writer(f);z.writerow(['NX bank','NX slot','Cafe bank','Cafe slot','Cafe frames','NX frames','Cafe pose tracks','World channels','Movement','All MH3U clips in order']);z.writerows(report)
 print(len(src),'source clips checked,',len(report),'slots,',len({i for r in report if r[6] for i in r[9].split('+')}),'distinct clips,',sum(r[6] for r in report),'tracks')
 return res
if __name__=='__main__':
 from nxmodel import port
 for i,(k,d) in enumerate(motions(tm.parse(port(pe[6][2],flip=True))).items()):P('mot%d.lmt'%i).write_bytes(d)
