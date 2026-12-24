"""11161 only. Protect the day effects even with both archives resident."""
from actor import ROOT,tex,savearc,T
from mod import read,v,up,pk
from routing import key,manifest
import numpy as np
HARC='arc/enemy/em092_13.arc'
PALETTE={
 # Surface foam and dust, rock fragments, sand jet and the 1,416-unit deck projectile.
 16:(.365,.505,.84),17:(.50,.73,1.16),18:(.48,.68,1.08),
 20:(.57,.69,.90),21:(.51,.65,.88),22:(.345,.565,.955),
 13:(.52,.665,1.0)}
MODEL=(29,30,36,37)
PRIVATE=(*range(16,23),*MODEL,*range(73,98))
def night_key(k):return k.replace('em046','eh085').replace('em092_00u','em092_13u')
def records(d):
 assert d[:8]==b'PEL\0\x0f\0\0\0'
 pos=8
 for bank in range(3):
  n=up('<I',d,pos)[0];pos+=4
  for j in range(n):
   length=d[pos];pos+=1
   path=d[pos:pos+length].decode();pos+=length+2
   yield bank,path,pos,up('<H',d,pos+48)[0]
   pos+=160
 assert pos==len(d)
def effects(d):
 # The PEL multiplier colors particles only. The wake and boulder use
 # their own authored RGB maps. Preserve emission schedules and alpha.
 out=bytearray(d.replace(b'em046',b'eh085'))
 for bank,path,off,rid in records(d):
  if not ('em046' in path or 4627<=rid<=4631):continue
  assert d[off+112:off+114]==b'\0\3'
  out[off+96:off+100]=bytes((111,145,212,255))
  out[off+112:off+114]=bytes((1,2))
 return bytes(out)
def tint(d,i):
 src=tex.decode(d);h=tex.parse(d)
 result=src.copy();rgb=src[:,:,:3].astype(float)
 if i in (17,18,22):
  # Shift ferric highlights towards the indigo of Hallowed's back.
  gray=rgb.mean(2)[:,:,None]
  rgb=.62*rgb+.38*gray
  rgb=rgb*PALETTE[i]+[5,6,13]
 else:rgb=rgb*PALETTE[i]
 result[:,:,:3]=np.clip(np.rint(rgb),0,255).astype('u1')
 body=tex.encode_gu(result,tex.FMT_GU[h['fmt']],h['mips'])
 assert len(body)==len(d)
 header=20+4*h['mips']
 return d[:header]+body[header:]
def make():
 rows=read((ROOT/HARC).read_bytes())[1]
 normal=read(v('arc/enemy/em092_00.arc'))[1]
 assert rows[46]==normal[46] and len(rows)==662
 for i in [13,46,*PRIVATE]:
  k,t,d=rows[i]
  if i!=13:
   assert normal[i]==rows[i] and k!=night_key(k)
   k=night_key(k)
  if i in PALETTE:
   assert t==T
   d=tint(d,i)
  elif i==46:d=effects(d)
  elif d[:3] in (b'MRL',b'EFL'):d=d.replace(b'em046',b'eh085')
  rows[i]=(k,t,d)
 assert len(set((k,t) for k,t,d in rows))==len(set((k,t) for k,t,d in normal))
 savearc(HARC,rows)
 print('Hallowed sand band, wake, debris, deck boulder and effects bank exported')
def route(op,free):
 # Both compiled copies of the siege projectile request a literal model hash.
 # Preserve all call-clobbered registers, including the live offset in r0.
 ref=read(v('arc/enemy/em092_00.arc'))[1]
 k,t,d=ref[37];assert key(k)==0x45cc9d44
 rock=key(night_key(k))
 for old,p in [(0xdf6dc,0x179680),(0x162514,0x1796c0)]:
  op(old,'movw r6,#0x9d44; movt r6,#0x45cc',f'b #{p};nop')
  free(p,f'''push {{r0,r1,r2,r3,ip,lr}}
   bl #0x108c0
   movw r1,#11161
   cmp r0,r1
   pop {{r0,r1,r2,r3,ip,lr}}
   movwne r6,#0x9d44
   movtne r6,#0x45cc
   movweq r6,#{rock&65535}
   movteq r6,#{rock>>16}
   b #{old+8}''')
 k,t,d=ref[46];assert manifest()[9]==(key(k),t)
 pel=key(night_key(k))
 free(0x179710,f'''push {{r0,r1,r2,lr}}
   bl #0x108c0
   movw r1,#11161
   cmp r0,r1
   pop {{r0,r1,r2,lr}}
   movweq r2,#{pel&65535}
   movteq r2,#{pel>>16}
   b #0x111a4''')
if __name__=='__main__':make()
