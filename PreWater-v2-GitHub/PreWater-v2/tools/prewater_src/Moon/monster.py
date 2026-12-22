from overlay import *
from build import tex,encode
import emc
from types import SimpleNamespace
from PIL import Image
DEF=0x4aa69872
def hashpath(n):
 return zlib.crc32(n.replace('/',chr(92)).encode())^0xffffffff
def family(k,variant=2):
 return f'shell/em/em037_{variant:02}_shell{k:02}/em037_{variant:02}_{k:02}'
def poison(d,amount):
 b=bytearray(d)
 assert b[12]==1
 b[12:18]=bytes([1,0,0,0,2,0]);b[24]=amount
 return bytes(b)
# Indices for joints 140-143, including the tip and the two slots used for slams.
TAIL=(5,6,9,10,17,18,19,20,21,25,26,27,28,29,30)
# MH3U poison-only indices. GU uses 32 entries so preserve the 3U index space
# with corresponding Switch tail/wing records and native joint identifiers.
ADDED=[5,6,9,10,11,12,17,28,29,30]
def attacks(b):
 assert u(b,8)==32 and len(b)==1040
 rows=[bytearray(b[o:o+32])for o in range(16,len(b),32)]
 assert tuple(j for j,r in enumerate(rows) if r[25]in (8,9,12,13))==TAIL
 for j in (17,30):
  assert h(rows[j],0)==88 and h(rows[j],2)==34 and rows[j][25]==13
  # Regular GU's full tail chain (140 through 143) is group 8. Group 13
  # starts at joint 1, which is not the tail root.
  rows[j][25]=8
 for j in ADDED:rows.append(rows[j].copy())
 for j,v in zip([34,35,38,39,40,41],[75,60,60,65,60,55]):
  struct.pack_into('<H',rows[j],4,v)
 assert len(rows)==42
 # Direct contact and charged tails have separate definitions. Never change
 # global HDE state on the fly. Duplicate rows are addressed by the hook.
 charged=[poison(row,35) if row[25]in (8,9,12,13)else row for row in rows]
 rows+=charged
 # A missing native arm during the spin can recover on the first active frame.
 for j in (17,59):
  r=rows[j]
  rows.append(bytes(2)+r[2:])
 assert len(rows)==86
 return b[:8]+struct.pack('<I',len(rows))+b[12:16]+b''.join(rows)
def command(b):
 version,g=emc.parse(b)
 # Keep the regular 7/1 quill toss and 7/109 spin and all Lucent selectors.
 # The stock class does not consistently enter the subspecies-only condition.
 # Make the 110 prep branch perform the original 1/35 sharpen before its
 # existing weighted chain. 111-114 retain their conditional forms.
 x=g[1][110]
 assert x.hex()=='6f00006f0101020002013200076e02013200076f02ff6f020001236fffff'
 g[1][110]=b'\0\1\x23'+x[6:22]+b'\xff'
 assert g[1][110].hex()=='000123020002013200076e02013200076f02ffff'
 out=emc.build(g)
 assert emc.parse(out)==(version,g)
 return out
def tint(b):
 d=bytearray(b);offsets=set()
 for w in {u(b,52+i*16) for i in range(h(b,16))}:
  if w&255 not in (0,0x13,0x14,2,5):continue
  base=48+(w>>8);offsets.update([base+72,base+76]);co=h(b,base+66)
  if co:
   k=base+co
   for j in range(b[k]):offsets.update([k+12*j+8,k+12*j+12])
 for i in offsets:d[i:i+3]=bytes(int(max(b[i:i+3])*x)for x in (.82,.58,1))
 assert len(d)==len(b)
 return bytes(d)
def monster():
 old=list(arc(get(MON))); g=list(arc(data('arc/enemy/em037_12.arc')))
 V={(n,t):b for n,t,b in stock()}
 rows=[];private=[]
 carves=carve(one(old,'hagi_s4_em037_00'))
 for n,t,b in old:
  if n.startswith('enemy/hagi/hagi_s') and n.endswith('_em037_00'):
   # All variant-local ranks, including any downgraded field lookup.
   b=carves
  elif n.endswith('em037_00_attackdata'):b=attacks(b)
  elif n.endswith('em037_00_cmdtbl'):b=command(b)
  elif n.startswith('shell/'):b=V[n,t]
  elif n=='effect/em/em037/em037_00_007':b=tint(b)
  elif n=='effect/base/em037_00_000_HQ_NOMIP':
   arr=np.asarray(tex.decode(b)).copy()
   arr[:,:,:3]=(arr[:,:,:3].max(2)[:,:,None]*np.array([.84,.65,1.])).astype('u1')
   b=encode(b,arr)
  rows.append((n,t,b))
 # Take Green's verified pattern layout. Resolve the two private families
 # through Lucent's own references. Stock shell resources stay untouched.
 for n,t,b in g:
  if not n.startswith('shell/em/em037_12'):continue
  n=n.replace('em037_12','em037_02')
  if t==DEF:b=b.replace(b'em037_12',b'em037_02')
  if b.startswith(b'HDS\0'):
   b=V[n.replace('em037_02','em037_00'),t]
   if n.endswith('_00_hitdata'):
    assert u(b,8)==1 and h(b,20)==60
    b=b[:16]+poison(b[16:],35)
  private.append((n,t,b))
 assert len(private)==90
 rows+=private
 assert len({(hashpath(n),t)for n,t,b in rows})==len(rows)
 out=pack(rows)
 assert list(arc(out))==rows
 return out
if __name__=='__main__':print(len(monster()))
