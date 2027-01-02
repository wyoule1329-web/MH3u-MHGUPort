from paths4 import *
from materials import carves
from portlib import rawtrack,packbank,convert
from skins import skin
import gx,manifest
from pellet import records
newboss=bpath.replace('_12','_13')
FX=r'effect\em\em003\bgn01_burst'
def clips(d):return up('<%dI'%up('<H',d,6)[0],d,8)
def bomb_motion(R):
 bank=R[10][2];heads=clips(bank)
 def rewrite(d,slot,bomb):
  offsets=clips(d)
  out=bytearray(d[:up('<I',d,min(x for x in offsets if x))[0]])
  for i,h in enumerate(offsets):
   if not h:continue
   if i==slot:
    ref=heads[bomb]
    out[h:h+56]=bank[ref:ref+56]
    if slot==1:wr('<I',out,h+12,0xffffffff)
    original=bank;src_h=ref
   else:original=d;src_h=h
   p,n,frames,loop=up('<4I',original,src_h)
   rows=[rawtrack(original,j)for j in range(p,p+36*n,36)]
   # Pack using the source event block, then relocate it into the host.
   if src_h!=h:
    fake=bytearray(original)
    wr('<I',fake,h+52,up('<I',original,src_h+52)[0])
    packbank(out,h,fake,rows)
   else:packbank(out,h,d,rows)
  return bytes(out)
 change(R,10,rewrite(bank,12,28))
 change(R,12,rewrite(R[12][2],1,37))
 # PSL 2/12 takes 2/28's two layers and firing tick. Bank 4 had no
 # effect script. Supply it with the matching 2/37 timeline.
 d=bytearray(R[403][2]);hh=clips(d)
 def copy(seq,at,src):
  p=up('<I',d,hh[src]+8)[0]
  n,q=up('<II',d,p+324)
  assert n==4 and up('<IHH',d,p)==(3,340,341)
  off=len(seq)
  seq.extend(d[p:p+332])
  wr('<I',seq,off+328,len(seq))
  seq.extend(d[q:q+8*n])
  wr('<IHBBII',seq,at,275,0,32,0,off,0)
 copy(d,hh[12],28)
 change(R,403,d)
 s=bytearray(pack('<4sHH2I',b'PSL\0',2,2,0,16)+bytes(16))
 copy(s,16,37);change(R,405,s)
def electrical(R,K):
 # Restore the stock electric discharge, particles and their own native
 # effect models. The timed burst uses an independent key.
 for j in range(361,399):
  if K[j][2].startswith(b'EFL') or 371<=j<=373:R[j]=K[j]
 R[399]=(FX,K[364][1],K[364][2])
 # Use the short and sustained layers of the floor discharge.
 d=K[399][2];t=bytearray(d)
 ent=list(records(d));start=next(p-len(k)-7 for j,k,q,b,p,r in ent if j==2)
 assert up('<I',d,12)==(14,) and up('<I',d,start)==(20,)
 # The Gigginox mouth takes joint 3. Keep the port's attachment.
 for j,k,q,b,p,r in ent:
  if j==1 and q in (200,201,210,211):wr('<H',t,p+50,3)
 more=bytearray()
 for idx,base,mask,scale in [(340,261,1,.78),(341,263,2,.83)]:
  r=bytearray(next(r for j,k,q,b,p,r in ent if j==1 and q==base))
  wr('<3f',r,0,6,84,-651);wr('<3f',r,32,scale,scale,scale)
  wr('<HH',r,48,idx,65535);wr('<I',r,72,mask)
  more+=bytes([len(FX)])+FX.encode()+b'\1\0'+r
 t[start:start]=more;wr('<I',t,12,16)
 assert len(list(records(t)))==len(ent)+2
 change(R,400,t)
 for i in (417,448,536,547,646):
  assert K[i-1][:2]==R[i][:2] and K[i-1][2].startswith(b'HDS')
  change(R,i,K[i-1][2])
 d=bytearray(R[650][2]);k=K[649][2]
 assert up('<I',d,8)==(66,)
 changed=[]
 for j in range(65):
  p=16+32*j
  if d[p+18]==1:
   assert k[p+12]==65
   d[p+12:p+25]=k[p+12:p+25];changed.append(j)
 assert changed==[41,42,43,44,48,53,54]
 # Two former clutch actions get one explicit motion-timed contact on
 # slot 1. Their legacy clutch push should not deal early damage.
 for j in (27,56):
  p=16+32*j
  wr('<HHH',d,p+2,0,0,0)
 p=16+53*32
 hit=bytearray(d[p:p+32]);wr('<H',hit,0,0)
 assert hit[12]==65 and hit[25]==20 and d[-32:-30]==b'\xff\xff'
 d[-32:-32]=hit;wr('<I',d,8,67)
 change(R,650,d)
def voices(R):
 s=gx.cafe('arc/sound/se/em/em004/snd_em052.arc')
 waves={k.split('\\')[-1][6:]:d for k,t,d in s if t==0x617b0c47}
 for i,name in [(48,'shell_sunder_atk'),(49,'sunder_atk'),(50,'ef_sunder'),(51,'ef_sunder'),(52,'sunder_pre'),(54,'sunder_atk'),(55,'shell_sunder_impact'),(56,'shell_sunder_impact'),(57,'shell_sunder_loop')]:
  change(R,i,convert(waves['se_'+name],R[i][2]))
def make():
 before=(src/bpath).read_bytes()
 assert hx(before)=='67e2f914a8f5503acd63849f90c3111a4d80c5620f4f360f3635c8eaac3d8d9a'
 b=Path('base/khezu.arc').read_bytes()
 assert hx(b)=='843008fe1231d511767b33a9f2067047b4ecb773adb48e870547801550b9b06d'
 old=read(before)[1];K=read(b)[1];R=old.copy()
 src52=gx.cafe(gx.em(52));regular=gx.cafe(gx.em(4))
 assert all(src52[i][2]==regular[i][2]for i in [7,8,9,17,18,19])
 skin(R,src52);voices(R);bomb_motion(R);electrical(R,K)
 tune=bytearray(R[655][2])
 for i,z in enumerate((0,1,3,5,6,4)):
  tune[140+i*10:150+i*10]=src52[11][2][208+10*z:218+10*z]
 change(R,655,tune)
 for i in range(665,670):change(R,i,carves(R[i][2]))
 bykey={manifest.key(k,t):i for i,(k,t,d)in enumerate(old)}
 data=old[649][2];members=manifest.manifest(data)
 change(R,649,data[:12]+b''.join(pack('<II',*manifest.key(*R[bykey[h]][:2]))for h in members))
 out=build(R,9);assert read(out)[1]==R
 rows=manifest.resources(out)
 m=manifest.manifest(R[649][2])
 assert not set(m)-rows.keys() and not manifest.dependencies(rows,m)[1] and not manifest.dependencies(rows,rows)[1]
 print(len(out),'bytes;',len(m),'shell keys, all dependencies resolved')
 emit(newboss,out)
if __name__=='__main__':make()
