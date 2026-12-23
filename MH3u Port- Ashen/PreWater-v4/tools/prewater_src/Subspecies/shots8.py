"""SteelGreen V3. Build from the four V1 packs and the verified V2 core."""
from probe8 import *
import zlib
DEF=0x4aa69872
HOSTS={45:STEEL,37:GREEN}
FAMS={45:[1,13,32],37:[0,1]}
KIND={(45,1):14,(45,13):1,(45,32):84,(37,0):24,(37,1):2}
# Fallbacks for blanks only. Repeat GU's working shot patterns without
# changing how many a motion requests, its release frames or its owner.
MISSING={(45,1):dict(zip(range(5,14),[0,1,0,1,0,1,4,4,0])),
         (45,32):{i:j%6 for first,last in [(12,21),(21,39),(39,48),(48,54)] for j,i in enumerate(range(first,last))},
         (37,0):{8:1,12:3,13:4,14:6,15:7}}
def hashpath(n):return zlib.crc32(n.replace('/',chr(92)).encode())^0xffffffff
def stem(h,k):return f'shell/em/em{h:03}_00_shell{k:02}/em{h:03}_00_{k:02}'
def priv(h,n):return n.replace(f'em{h:03}_00',f'em{h:03}_12')
def crc(h,k,suffix=''):
 n=stem(h,k)+suffix;return hashpath(n),hashpath(priv(h,n))
def inspectdef(b):
 num,defs,p=xfs.defs(b)
 assert len(defs)==3 and defs[0][0]==DEF and f.u(b,p+4)==len(b)-p-4
 a=p+37;count=f.u(b,a-4);items=[]
 assert num==count+2
 for j in range(count):
  end=a+4+f.u(b,a+4);it=b[a:end];a=end
  assert f.h(it,0)==5 and f.h(it,2)==j+2 and len(it) in (60,274)
  if len(it)==60:assert it.count(b'\x02null\0\0')==4
  else:assert not b'\x02null' in it
  items.append(it)
 assert a==p+24+f.u(b,p+24)
 return b[:p+37],items,b[a:]
def complete(h,k,b):
 hdr,items,tail=inspectdef(b);out=items[:]
 assert len(items)==KIND[h,k]
 gaps=MISSING.get((h,k),{})
 assert {j for j,x in enumerate(items) if len(x)==60}==set(gaps)
 for j,source in gaps.items():
  assert len(items[source])==274
  out[j]=items[j][:4]+items[source][4:]
 grow=sum(map(len,out))-sum(map(len,items))
 header=bytearray(hdr);a=len(hdr)-37
 for o in (a+4,a+24):struct.pack_into('<I',header,o,f.u(header,o)+grow)
 data=bytes(header)+b''.join(out)+tail
 assert inspectdef(data)[1]==out
 return data
def orig(h):return zipfile.ZipFile(packs[1 if h==45 else 2]).read(ROOT+actorfile(h))
def build(h):
 rows=cur(h);src=stock(h)
 assert [(n,t) for n,t,b in rows]==[(n,t) for n,t,b in src]
 out=[];extras=[]
 for (n,t,b),(_,_,stockdata) in zip(rows,src):
  if n.startswith('shell/em/'):
   assert b==stockdata or b.startswith(b'HDS\0')
   if t==DEF:
    k=int(n[-2:]);assert n==stem(h,k)
    b=complete(h,k,b)
    # Local paths for every projectile component, preserving the owner's
    # existing PEL, SE and material references. XFS uses backslashes.
    b=privbytes(h,b)
   extras.append((priv(h,n),t,b))
   b=stockdata
  out.append((n,t,b))
 # Put each family after its dependencies, like GU's original enemy ARC.
 out+=extras
 assert len(extras)==(204 if h==45 else 90)
 assert len(set((hashpath(n),t) for n,t,b in out))==len(out)
 data=pack(out)
 assert list(arc(data))==out
 return data
def privbytes(h,b):
 return b.replace(f'em{h:03}_00'.encode(),f'em{h:03}_12'.encode()).replace(f'pel\\em\\em{h:03}_12'.encode(),f'pel\\em\\em{h:03}_00'.encode()).replace(f'pts\\em\\em{h:03}_12'.encode(),f'pts\\em\\em{h:03}_00'.encode())
if __name__=='__main__':
 for h in HOSTS:print(h, len(build(h)))
