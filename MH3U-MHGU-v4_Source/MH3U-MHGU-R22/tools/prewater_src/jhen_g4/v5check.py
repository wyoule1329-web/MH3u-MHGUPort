"""Exercise V5 ARM changes in memory and inspect the exact cooked archives."""
from siegecheck import *
import dusk,tower,sand
from mod import read,v
from actor import ROOT,tex
import numpy as np,re
scene=base+0x2504e0
owners=base+0x1b1cb0
icons=base+0x1bce9c
def logs():
 c=machine()
 c.mem_write(base+0x1771a4,asm(0,'bx lr'))
 changes=[]
 def cb(cpu,addr,size,data):
  changes.append((u(cpu,scene),u(cpu,icons+4*170),u(cpu,leased),cpu.reg_read(UC_ARM_REG_R0)))
 c.hook_add(UC_HOOK_CODE,cb,begin=base+0x1771a4,end=base+0x1771a4)
 for j in range(7):
  leased=icons+4*(105+j)
  c.mem_write(owners,b'\xff'*7);c.mem_write(owners+j,bytes([33]))
  w(c,icons+4*170,219);w(c,leased,47)
  for q,logical,leased_icon in [(11160,216,216),(11161,245,245),(11150,219,47)]:
   for live,posted,last in [(q,0,0),(11151,q,0),(0,0,q)]:
    quest(c,live,posted);w(c,scene+4,last)
    assert call(c,0x177100)==fr
    assert changes[-1]==(q,logical,leased_icon,fr),(changes[-1],j)
    assert u(c,icons+4*170)==219 and u(c,leased)==47 and u(c,scene)==0
    for actor in [12,92,0x1064+j,0x1064+(j+1)%7]:
     ret=main+(0x384848 if live else 0x3c0120)
     w(c,fr+28,ret);w(c,fr+4,actor)
     if q!=11150 and actor in (12,92,0x1064+j):
      assert call(c,0x17fc00)==1 and u(c,fr)==298+q-11160,(q,j,actor,u(c,fr))
      assert call(c,0x17fcac,r1=actor,ret=ret)==logical
     else:
      c.reg_write(UC_ARM_REG_R0,fr)
      assert stop(c,base+0x17fc00,[base+0x1784c0,base+0x17fc48])==base+0x1784c0
      assert c.reg_read(UC_ARM_REG_SP)==sp
 print('PASS Monster Log callback, names, icons and registry restoration across all seven slots. Checked live, posted, latched, Dah’ren and unrelated slot cases.')
def rocks():
 c=machine()
 rock=read(v('arc/enemy/em092_00.arc'))[1][37][0]
 for site in (0xdf6dc,0x162514):
  for live,posted in [(11160,0),(11161,0),(11161,11150),(0,11161),(11151,0),(0,0)]:
   quest(c,live,posted)
   for n in range(4):c.reg_write(UC_ARM_REG_R0+n,100+n)
   c.emu_start(base+site,base+site+8,count=2000)
   assert c.reg_read(UC_ARM_REG_PC)==base+site+8
   assert c.reg_read(UC_ARM_REG_R6)==dusk.key(dusk.night_key(rock) if (posted or live)==11161 else rock)
   assert c.reg_read(UC_ARM_REG_SP)==sp
   for n in range(4):assert c.reg_read(UC_ARM_REG_R0+n)==100+n
 print('PASS Hallowed boulder model selection at both request sites, including day and empty-quest controls.')
def fx():
 orig=read(v('arc/enemy/em092_00.arc'))[1]
 night=read((ROOT/dusk.HARC).read_bytes())[1]
 for i in (*dusk.PRIVATE,46):
  assert night[i][:2]==(dusk.night_key(orig[i][0]),orig[i][1])
  assert b'em046' not in night[i][2]
  if i not in dusk.PALETTE and i not in sand.SIEGE and i!=46:assert night[i][2]==orig[i][2].replace(b'em046',b'eh085')
  if i in dusk.PALETTE:
   old=tex.decode(orig[i][2]);new=tex.decode(night[i][2])
   assert np.array_equal(old[:,:,3],new[:,:,3]),i
   assert new[:,:,:3].mean()<old[:,:,:3].mean()
   if i in (16,22):print('Mean RGB for',night[i][0].split(chr(92))[-1],old[:,:,:3].mean((0,1)).round(1),'to',new[:,:,:3].mean((0,1)).round(1))
 src=orig[46][2];end=night[46][2]
 old=list(dusk.records(src));new=list(dusk.records(end))
 assert len(old)==len(new)==170
 for (b,k,p,r),(bb,kk,pp,rr) in zip(old,new):
  assert (b,sand.private(dusk.night_key(k)),p,r)==(bb,kk,pp,rr)
  assert all(src[p+i]==end[p+i] for i in range(160) )
 paths={k for k,t,d in night}
 pel={k for b,k,p,r in new if 'eh085' in k}
 refs={s.decode() for i in (*dusk.MODEL,*range(73,98)) for s in re.findall(b'effect[ -~]*',night[i][2]) if b'eh085' in s}
 assert len(pel)==24 and len(refs)==8 and (pel|refs)<=paths
 print('PASS 24 private EFL references and all eight model and texture links resolve in the Hallowed archive.')
 print('PASS isolated effect names, all 170 emission records retain timing and IDs, edited FX texture opacity preserved.')
def sky():
 maps=[]
 for k in tower.areas:
  src=read(v(k))[1];out=read((ROOT/k).read_bytes())[1]
  assert src[1:]==out[1:] and src[0][:2]==out[0][:2] and src[0][2][:68]==out[0][2][:68]
  assert len(src[0][2])==len(out[0][2])
  maps.append(out[0][2])
 assert maps[0]==maps[1]
 a=tex.decode(maps[0]).astype(float)
 assert a.shape==(1024,2048,4) and tex.parse(maps[0])['mips']==12
 assert np.abs(a[:,0]-a[:,-1]).mean()<1.6
 assert a[351,1024,:3].mean()>185 and a[479,1024,:3].mean()<140
 print('PASS Tower 3 sky matches across camp and arena. Verified 2048 x 1024, mip chain, wrap, moon position and all other stage records byte for byte.')
if __name__=='__main__':logs();rocks();fx();sky()
