from ai import *
from runtime6 import *
import plume
from PIL import Image
def resolve(s):
 pieces=re.split(b'(\x92(?:\x01.|[\x00\x02\xff]))',s,flags=re.S)
 result=bytearray();stack=[]
 for j,t in enumerate(pieces):
  if j%2==0:
   if all(active for active,seen in stack):result.extend(t)
  elif t[1]==0:stack.append((False,False))
  elif t[1]==1:stack[-1]=(t[2]==1,stack[-1][1] or t[2]==1)
  elif t[1]==2:stack[-1]=(not stack[-1][1],True)
  else:stack.pop()
 assert not stack and result[-1]==255
 return bytes(result)
def commands(m,b):
 ver,g=emc.parse(b);assert emc.build(g)==b
 u=hunt.cafe(one(m,'em_cmd00'))
 pairs=lambda s:re.findall(b'\x02\x01(.)\x14(.)',s,re.S)
 if m==55:
  assert pairs(u[0][6])==pairs(g[0][6]) and len(pairs(u[0][6]))==310
  s=resolve(g[0][1])
  assert s[:-1]==u[0][1].split(b'\x46\x01\x37')[1].split(b'\x46\x02')[0]
  g[0][1]=s
  # Keep the working group 13. Its missing Steel branch is a literal A6 placeholder.
  print('Steel selector',len(s),'bytes, 310 weighted calls')
 else:
  for i in [14,15,16]:
   assert pairs(u[0][i])==pairs(g[0][i])
  changes=[]
  for k,l in enumerate(u):
   for j,_ in enumerate(l):
    if (k==0 and j) or b'\x92\0' not in g[k][j]:continue
    g[k][j]=resolve(g[k][j]);changes.append((k,j))
  assert len(changes)==32 and b'\x20\x0c' in g[0][0] and b'\x20\x16' not in g[0][0]
  assert g[1][9]==b'\x00\x07\x02\xff' and g[1][43].endswith(b'\x00\x01\x21\xff')
  assert u[8][0].replace(bytes.fromhex('460046013b00070246013c0007024602147246ff'),bytes.fromhex('000702')).split(b'\x24\x00')[1][:-3]==g[8][0].split(b'\x24\x00')[1][:-1]
  print('Green',len(changes),'selectors, 171 weighted calls')
 out=emc.build(g);assert emc.parse(out)==(ver,g)
 return out
def status(m,b):
 a=one(m,'em_status00');out=bytearray(b);p=143 if m==55 else 142
 assert b[p:p+3]==(b'\x14\x14\x0a'if m==55 else b'227')
 for j in (0,1):
  src=272+j*96;ofs=p+j*80
  # GU uses the same ten columns with contiguous normal / broken or enraged states.
  rows=a[src:src+80];assert rows[9::10]==bytes([100])*8
  out[ofs:ofs+80]=rows
 return bytes(out)
def carve6(h,b):
 out=bytearray(b)
 for off in range(26,len(b),4):
  if b[off] in (0,255):continue
  k=f.h(b,off+2);struct.pack_into('<H',out,off+2,SWAPS[h].get(k,k))
 return bytes(out)
def smell(b,keys):
 stride=56 if b[:4]==b'HDS\x00'else 32
 assert len(b)==16+stride*f.u(b,8)
 out=bytearray(b)
 for k in keys:
  o=16+k*stride
  # GU Congalala's Stench hit properties. Retain native launch, damage and position.
  out[o+12:o+18]=bytes([1,0,0,0,0,4]);out[o+24]=60;out[o+28]=8
 return bytes(out)
def tint(b,ratios):
 d=bytearray(b);offsets=set()
 for w in {f.u(b,52+i*16)for i in range(f.h(b,16))}:
  if w&255 not in (0,0x13,0x14,2,5):continue
  u=48+(w>>8);offsets.update([u+72,u+76]);co=f.h(b,u+66)
  if co:
   base=u+co
   for i in range(b[base]):offsets.update([base+12*i+8,base+12*i+12])
 for i in offsets:
  d[i:i+3]=bytes(int(max(b[i:i+3])*x)for x in ratios)
 assert len(d)==len(b);return bytes(d)
def actor6(q):
 m,h,idx,cell=FAMILIES[q];key=f'em{h:03}_00'
 source=cafe_tex(one(m,'em055_01_BM'if h==45 else 'em060_BM'))
 rows=[];hits=0
 for n,t,b in mon(key):
  if t==TEX and n.endswith(key+'_BM'):
   im=np.array(tex.decode(b));height,width=im.shape[:2]
   for j in range(3):im[:,:,j]=np.asarray(Image.fromarray(source[:,:,j]).resize((width,height),Image.Resampling.LANCZOS))
   b=encode(b,im)
  elif n.endswith('_cmdtbl'):b=commands(m,b)
  elif n.endswith('_dttune'):b=status(m,b)
  elif n.endswith('hagi_s4_'+key):b=carve6(h,b)
  elif h==45:
   if n.endswith('_attackdata'):
    assert b[16+15*32+16]==b[16+42*32+16]==1
    b=smell(b,[15,26,28,42,43,44]);hits+=6
   if b.startswith(b'HDS\0'):
    inds=[0,1,3]if n.endswith('01_hitdata')else[0]
    b=smell(b,inds);hits+=len(inds)
   if t==plume.EFL and n.endswith(('em045_00_004','em045_00_005')):b=tint(b,(.91,.78,.34))
   if t==plume.EFL and n.endswith(('em045_00_003','em045_00_016')):b=tint(b,(1,.63,.25))
  else:
   if n.endswith('em037_00_00_hitdata'):
    assert b[:4]==b'HDS\0' and len(b)==72 and b[27]==40
    b=b[:27]+bytes([100])+b[28:];hits+=1
   if t==plume.EFL and n.endswith('em037_00_007'):b=tint(b,(.74,.98,.51))
   if t==TEX and n.endswith('em037_00_000_HQ_NOMIP'):
    im=np.array(tex.decode(b));im[:,:,:3]=(im[:,:,:3].max(2)[:,:,None]*np.array([.67,.88,.40])).astype('u1');b=encode(b,im)
  rows.append((n,t,b))
 assert hits==(11 if h==45 else 1)
 out=pack(rows);assert list(arc(out))==rows
 return actorfile(h),out
if __name__=='__main__':
 for q in FAMILIES:
  n,b=actor6(q);print(n,len(b))
