from fields import *
def tracks(b):
 assert b[:4]==b'\0LDS'
 st=struct.unpack_from('>I',b,20)[0]
 for i in range(struct.unpack_from('>H',b,6)[0]):
  typ,parent,key,ext,time,pos=struct.unpack_from('>6I',b,24+24*i)
  name=b[st+key:].split(b'\0')[0].decode('ascii','replace')
  yield i,typ>>24,parent,name,typ&65535,pos,st
if __name__=='__main__':
 for a,end in [(1,'c02'),(1,'k00'),(3,'c00'),(2,'a00')]:
  b=next(b for n,t,b in stage(a) if t==0x4c0db839 and n.endswith(end))
  for i,typ,parent,name,count,pos,st in tracks(b):
   if not pos or name not in ['mpModel','mPos','mInitPos','mInitRot','mRot','mScl','mScale','mTransparency']:continue
   if i>20 and not name=='mPos':continue
   data=np.frombuffer(b,'>f4',min(4*count,8),pos).round(2).tolist() if typ==7 else b[pos:pos+4].hex()
   print(a,end,i,parent,name,count,hex(pos),data)
