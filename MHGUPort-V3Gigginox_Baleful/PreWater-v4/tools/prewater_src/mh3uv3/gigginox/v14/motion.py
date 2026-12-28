from scan import *
import numpy as np
from struct import pack_into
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
