import os
from wua import *
import zlib
from struct import unpack_from as u,pack
A=Archive(os.environ.get('GIGGI_WUA','in/u.wua'))
db={k.split('/nativeCafe/')[1]:k for k in A.files if '/nativeCafe/' in k}
def raw(k):return A.read(db[k])
def table(d):
 assert d[:4]==b'\0CRA'
 for i in range(u('>H',d,6)[0]):
  k,t,n,s,p=u('>64s4I',d,12+i*80)
  yield k.split(b'\0')[0].decode('latin1'),t,n,s>>3,p
def cafe(k,pred=lambda a,b:True):
 d=raw(k);result=[]
 for name,t,n,s,p in table(d):
  if not pred(name,t):continue
  sub=zlib.decompress(d[p:p+n])
  assert len(sub)==s,(len(sub),s)
  result.append((name,t,sub))
 return result
def em(i):return 'arc/enemy/em%03d.arc'%i
