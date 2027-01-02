from mod import pk,up
from struct import pack_into
P,H,T,M,G,E=range(3304,3310)
def rolls(items,end=0):
 assert sum(w for w,id in items)==100
 return b''.join(pk('<BBH',w,1,id) for w,id in items)+pk('<BBH',255,end,0)
def hagi(d):
 out=bytearray(d);assert len(d)==346 and d[5]==0
 for offset,opts in [(0,[(34,P),(23,T),(18,H),(15,G),(10,M)]),(d[14],[(48,E),(24,H),(18,G),(10,P)])]:
  start=26+offset*4
  n=next(j for j in range(8)if d[start+4*j]==255)
  assert 1<=n<=len(opts)
  out[start:start+4*n+4]=rolls(opts[:n-1]+[(100-sum(w for w,id in opts[:n-1]),opts[n-1][1])],255)
 return bytes(out)
def record():
 groups=[[(30,P),(20,T),(20,H),(15,M),(15,G)],[(65,M),(20,H),(15,G)],[(50,G),(30,P),(20,E)],[(52,H),(30,T),(18,G)]]
 data=bytearray(468);pack_into('<H',data,4,3)
 data[6:10]=bytes([10,20,30,40]);data[24:28]=bytes(map(len,groups))
 val=b''.join(rolls(r)for r in groups)
 data[42:42+len(val)]=val
 return bytes(data)
