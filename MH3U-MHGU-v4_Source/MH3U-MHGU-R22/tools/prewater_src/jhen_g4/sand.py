"""Quest 11161 sand colours. The day PEL and EFL files remain available.
See Definitive Edition tools/efl4u2gu.py, unit_4u_to_gu and intensity_bake
for the GU block table, RGBA pair and animated colour key layout.
"""
from actor import ROOT,savearc
from mod import up,read,v
from catalog import sections
from routing import key
from dusk import HARC,records,night_key
DELEX='arc/enemy/ems049_00.arc'
DAH='arc/enemy/em092_00.arc'
JHEN='arc/enemy/em092_12.arc'
DP=19
HP=46
FISH=(43,44,45,50,51,52,53,54)
DUST=(72,98,99)
SIEGE=(*range(73,98),*DUST)
def efl_units(d):
 sig,version,size,fps,n,tail=up('<4sIIfHH',d)
 assert sig==b'EFL\0' and version==0x20120306 and size+48==len(d)
 hdr=48+n*16
 blocks={}
 for i in range(n):
  for field,w in enumerate(up('<4I',d,48+i*16)):
   if w>>8:
    p=48+(w>>8)
    info=(field,w&255 if field==1 else 0)
    assert blocks.setdefault(p,info)==info
 for off in up('<%dI'%tail,d,hdr):
  if off:
   assert blocks.setdefault(48+off,(4,0))==(4,0)
 starts=sorted(blocks)
 assert starts[0]>=hdr+4*tail and starts[-1]<len(d)
 for start,end in zip(starts,starts[1:]+[len(d)]):
  field,kind=blocks[start]
  if field==1:
   assert kind in (0,1,2,5) and end-start>=80
   yield kind,start,end

def rgb_fields(b):
 # All offsets refer to the unit, not the start of the EFL.
 yield 0x48
 yield 0x4c
 a=up('<H',b,0x42)[0]
 while a and a+4<=len(b):
  n,shape,_,prop=b[a:a+4]
  if not n or shape!=2:break
  assert a>=80 and a+4+n*12<=len(b)
  if prop==0:
   for i in range(n):
    yield a+8+12*i
    yield a+12+12*i
  a+=4+12*n

def recolour(d):
 out=bytearray(d)
 for t,start,end in efl_units(d):
  block=d[start:end]
  # The em046 mesh itself has the V5 moonlit textures. Its yellow
  # vertex multiplier should be close to neutral. Other dust units
  # use greyscale common textures which need a full night palette.
  baked=t==5 and b'ef_eh085\0' in block
  for i in rgb_fields(block):
   r,g,b=block[i:i+3]
   luma=(30*r+57*g+13*b+50)//100
   if baked:tones=(93,97,101)
   else:tones=(44,60,82)
   out[start+i:start+i+3]=bytes(min(255,(luma*k+50)//100)for k in tones)
 assert out!=d and len(out)==len(d)
 return bytes(out)

def private(k):
 for p,q in [('qe006','qn006'),('qe014','qn014'),('qe007','qn007'),('cm007','cn007'),('ems049_00u','ems049_13u')]:
  k=k.replace(p,q)
 return k

def bank(d):
 # Start from the original daytime record header. Do not tint twice.
 # The EFLs own the complete colour ramp for particles AND mesh units.
 out=bytearray(d)
 for bank,path,offset,rid in records(d):
  name=private(night_key(path)).encode()
  assert len(name)==len(path)
  assert out[offset-2-len(path):offset-2]==path.encode()
  out[offset-2-len(path):offset-2]=name
 return bytes(out)

def make():
 day=read(v(DAH))[1]
 h=read((ROOT/HARC).read_bytes())[1]
 assert h[HP][0]==night_key(day[HP][0]) and len(h)==662
 for i in SIEGE:
  k,t,d=h[i]
  assert d==day[i][2].replace(b'em046',b'eh085')
  if i in DUST:assert private(k)!=k
  h[i]=(private(k),t,recolour(d))
 h[HP]=(*h[HP][:2],bank(day[HP][2]))
 savearc(HARC,h)
 dx=read(v(DELEX))[1]
 assert len(dx)==499
 for i in (*FISH,DP):
  k,t,d=dx[i]
  assert k!=private(k)
  dx.append((private(k),t,bank(d) if i==DP else recolour(d)))
 savearc(DELEX,dx)
 print('Night effect banks for Hallowed and Delex. Retained the entire original Delex resource list.')

def route(op,free):
 # Other owners leave the V5 siege code at 178048. Check Delex slot,
 # resource key and active quest here. Preserve the original key for
 # all daytime quests. The manager later supplies the resource type.
 f=dict(sections(v('mhgu_de/delex.bin')))['FILE']
 k,t,_=read(v(DELEX))[1][DP]
 assert up('<II',f)==(0x11040,30) and up('<I',f,19*4)[0]==0x11048
 assert up('<II',f,212+8*8)==(key(k),t)
 old=key(k);new=key(private(k))
 op(0x178048,'bne #0x111a4','bne #0x179e80')
 free(0x179e80,f'''
  cmp r4,#8
  bne #0x111a4
  movw r3,#{old&65535}
  movt r3,#{old>>16}
  cmp r2,r3
  bne #0x111a4
  push {{r0,r1,r2,lr}}
  bl #0x108c0
  movw r1,#11161
  cmp r0,r1
  pop {{r0,r1,r2,lr}}
  movweq r2,#{new&65535}
  movteq r2,#{new>>16}
  b #0x111a4
 ''')
if __name__=='__main__':make()
