"""Restore the two MH3U em004 body maps on top of the released v6 mod."""
from paths4 import *
import gx
from review import tm,tex,model
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import binary_dilation
from runtime import asm
NS='exefs/subsdk1'
BOSS_SHA='9cb2cd9162f35199d57a591241e0d67774b94d4fd50bb490462a827c96a002fe'
MODULE_SHA='5b365caf59625297493d02f90393ed091a6df8b8a18f101f8d1fb139c2e8414a'
SOURCES={
 3:(r'enemy\em004\mod\em004_01_BM','2f1b045ebd3ab8fc6a666408762a958e7bf41e0c733d8b7dd29df406e42c2427'),
 0:(r'enemy\em004\mod\em004_02_BM','8b43bb09fed2f6eef86b3544c0d488a1151ccf09a62e851f897e97c75ab20ae2')}
def inputs():
 want={k for k,_ in SOURCES.values()}
 c={k:d for k,t,d in gx.cafe('arc/enemy/em004.arc',lambda k,t:k in want)}
 assert set(c)==want
 for k,sha in SOURCES.values():
  assert hx(c[k])==sha and gx.info(c[k])==(1024,1024,11),k
 return {i:c[k] for i,(k,_) in SOURCES.items()}
def cafe_mips(raw):
 # The Wii U source has one macro-tiled base level and ten smaller levels.
 # Microtiles below 32 blocks are padded to an 8x8-block tile.
 cursor=16
 for level in range(11):
  w=max(1,256>>level); padded=max(8,w)
  cnt=padded*padded; block=np.frombuffer(raw,'u1',8*cnt,cursor).reshape(cnt,8)
  cursor+=cnt*8
  order=gx.order(padded,padded,8)
  assert np.array_equal(np.sort(order.reshape(-1)),np.arange(cnt))
  src=block[order[:w,:w]]
  # RGB endpoints and selectors can be transferred directly from BC1 to
  # the color half of BC3. Check that no punch-through is present.
  assert np.all(src.view('<u2')[:,:,0]>=src.view('<u2')[:,:,1])
  assert np.array_equal(tex.bc1_decode(src.reshape(-1,8)),tex.bc1_decode(src.reshape(-1,8),False))
  yield src
 assert cursor==len(raw)
def coverage(m,indices):
 out=Image.new('L',(1024,1024));draw=ImageDraw.Draw(out)
 for i in indices:
  x=m['mesh_list'][i]
  a=np.frombuffer(m['vb'],'u1',28*x['numVertices'],28*x['vertexStart']+x['streamOff']).reshape(-1,28)
  q=np.rint(a[:,20:24].copy().view('<f2').astype(float)*1024).astype(int)
  for tri in model.strip_triangles(m['ib'],x['indexStart'],x['numIndices']):
   draw.polygon(list(map(tuple,q[np.array(tri)-x['vertexStart']])),fill=255)
 return np.asarray(out)>0
def keep_masks(m):
 # The eyes, chest and tail use their v5 purple glands. The separate v6
 # UV tile holds the back clutch, venom bulb and three emerging larvae.
 glands=binary_dilation(coverage(m,(3,12,20)),iterations=3)
 body=coverage(m,(5,6,14,15,22,23,28))
 tile=np.zeros_like(body);tile[816:1008,640:832]=True
 assert not (tile&glands).any()
 body&=~tile
 assert body.sum()==715715
 for level in range(11):
  w=4<<min(8,level)
  def blocks(mask):return mask.reshape(1024//w,w,1024//w,w).any((1,3))
  # The coarsest levels cover multiple islands. Give the original skin
  # priority at those boundaries; the v6 tile is present through level two.
  keep=(blocks(glands)&~blocks(body)) if level<5 else np.zeros_like(blocks(body))
  if level<3:keep|=blocks(tile)
  assert not (keep&blocks(body)).any()
  yield keep
def target_blocks(raw):
 meta=tex.parse(raw)
 assert (meta['width'],meta['height'],meta['mips'],tex.FMT_GU[meta['fmt']])==(1024,1024,11,'bc3')
 for w,h,b,bh,off,size in tex.gu_layout(1024,1024,11,'bc3'):
  yield tex.deswizzle(meta['data'][off:off+size],w,h,b,bh),bh
def restore(rows,cafe):
 result=rows.copy()
 keep=list(keep_masks(tm.parse(rows[6][2])))
 for i in (3,0):
  target=rows[i][2];data=bytearray()
  for (dest,bh),source,mask in zip(target_blocks(target),cafe_mips(cafe[i]),keep,strict=True):
   # Keep GU's gloss channel, normal map and texture header.
   dest[~mask,8:]=source[~mask]
   data+=tex.swizzle(dest,16,bh)
  assert len(data)==len(tex.parse(target)['data'])
  change(result,i,target[:-len(data)]+data)
 return result
def late_skin(original):
 # The early Khezu dispatch precedes the class and engine parts updates.
 # PreWater's existing end-of-parts callback runs after both. Its original
 # frenzy handling has already run. The 0x25 case retains its old path.
 assert hx(original)==MODULE_SHA
 d=bytearray(original)
 assert d[160:192]==hashlib.sha256(d[256:0x184100]).digest()
 def instr(p,words):
  b=asm(p,words);assert d[p+256:p+256+len(b)]==b
 instr(0x82dc,'bl #0x178c00')
 instr(0x178c14,'ldr r4,[r0,#16];bl #0x32ad8;mov r5,r0;cmp r4,#0;beq #0x178d80;movw r1,#0xb5f0;ldrh r1,[r4,r1];cmp r1,#0x25;bne #0x178d80')
 instr(0x178d80,'mov r0,r5; pop {r4,r5,r6,r7,r8,r9,r10,pc}')
 start=0x178ee0
 # The only writes on the new path are to the two body display bits.
 # r4 is the actor; r5 holds the value returned by the original handler.
 code=asm(start,'''
  cmp r1,#3
  movwne r2,#3075
  cmpne r1,r2
  bne #0x178d80
  bl #0x108c0
  movw r1,#11162
  cmp r0,r1
  bne #0x178d80
  movw r2,#0x1428
  ldr r7,[r4,r2]
  cmp r7,#0
  beq #0x178d80
  ldrb r2,[r7,#0x518]
  ldr r1,[r4,#0x110]
  bic r1,r1,#0x10000
  bic r1,r1,#1
  cmp r2,#1
  orreq r1,r1,#0x10000
  orrne r1,r1,#1
  str r1,[r4,#0x110]
  b #0x178d80
 ''')
 assert start+len(code)<0x179000 and not any(d[256+start:256+start+len(code)])
 d[256+start:256+start+len(code)]=code
 d[256+0x178c34:256+0x178c38]=asm(0x178c34,'bne #0x178ee0')
 d[160:192]=hashlib.sha256(d[256:0x184100]).digest()
 return bytes(d)
