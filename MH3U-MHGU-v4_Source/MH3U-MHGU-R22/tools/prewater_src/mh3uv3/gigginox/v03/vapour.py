"""GU effect translators. Keep the private host's PEL names and mask widths.
Emit only soft alpha puffs, plus the Gigginox clutch and crawling Giggi."""
from basegear import *
from struct import pack_into as wr
from pellet import records
import math
PATH='effect\\base\\gnx03_brood'
def clone(i,j,sz):
 d=ku[i][2];e,u,l,m=[48+(v>>8)for v in up('<4I',d,48+16*j)]
 return bytearray(d[e:e+192]),bytearray(d[u:u+sz]),bytearray(d[l:l+16]),bytearray(d[m:m+80])
def cloud(kind,which=0):
 # Native four-frame smoke texture/EAN. Use bounded repeats and a soft
 # alpha envelope. None of the lightning meshes, line or ribbon units survive.
 e,u,l,m=clone(385,0,416)
 assert u[112:304].split(b'\0')[0]==ku[283][0].encode() and u[304:368].split(b'\0')[0]==ku[282][0].encode()
 # sprite size, growth, movement speed, lift angle, count, repeats, life
 size,growth,speed,theta,num,reps,life={
 'wind':(.64,.032,2.7,.9,2,3,24),
 'pool':(1.9,.056,7.8,1.42,8,2,42),
 'gas':(1.45,.064,6.5,1.32,7,3,41),
 'spit':(.94,.014,1.25,.85,2,3,18),
 'spray':(1.08,.047,4.45,1.14,5,1,27),
 'veil':(.53,.032,2.2,.72,2,2,23)}[kind]
 wr('<H',e,12,num*reps)
 wr('<HHHH',e,72,num,0,reps,0)
 wr('<ff',e,104,8.,0.)
 u[3]=1
 wr('<6f',u,28,.965,.92,0.,size,size*.15,growth);wr('<f',u,52,.006)
 u[64]=1;u[72:80]=bytes([105,54,153,155,189,103,204,182] if kind!='wind' else [80,43,128,108,178,97,188,124])
 wr('<8H',l,0,3,0,life//3,1,life*2//3,2,0,0)
 wr('<6f',m,16,theta,.12,which*1.87,math.pi,0.,0.)
 wr('<6f',m,40,speed,.14*speed,-.022,0.,0.,0.)
 wr('<2f',m,64,.992,0.)
 return (e,0),(u,0),(l,18),(m,2)
def brood(group,angle=0.):
 # Draw the specified model group in world space. Type 5 selects group
 # through bits 12..21. Two poses of em026 travel outward on separate rays.
 e,u,l,_=clone(385,3,320)
 _,_,_,m=clone(385,0,416)
 assert len(PATH)<63
 u[80:144]=pk('<64s',PATH.encode())
 u[3]=1
 wr('<7f',u,28,1.,1.16,0.,1.,0.,0.,0.)
 u[64:72]=bytes(8);u[72:80]=bytes([255,255,255,255])*2
 wr('<6f',u,144,1.,0.,1.,0.,1.,0.)
 wr('<6f',u,168,0.,0.,0.,0.,0.,0.)
 wr('<12f',u,208,0.,0.,angle,0.,0.,0.,0.,0.,0.,0.,0.,0.)
 wr('<I',u,256,group<<12)
 wr('<2H',u,304,0,0)
 wr('<H',e,12,1);wr('<f',e,64,1.)
 if group<2:
  wr('<8H',l,0,3,0,(34,24)[group],0,5,0,0,0)
  m=bytearray(ku[385][2][3376:3392]);move=0
 else:
  wr('<8H',l,0,3,0,42,0,14,0,0,0)
  wr('<6f',m,16,math.pi/2,0.,angle,0.,0.,0.)
  wr('<6f',m,40,18.5,0.,-.065,0.,0.,0.);wr('<2f',m,64,.992,0.)
  move=2
 return (e,0),(u,5),(l,17),(m,move)
def assemble(groups):
 # EFL v20120306, one shared subeffect record per mask bit.
 base=ku[385][2]
 n=sum(map(len,groups));t=len(groups)
 out=bytearray(base[:48]);wr('<HH',out,16,n,t);wr('<I',out,44,0)
 out+=bytes(16*n+4*t);out+=bytes(-len(out)%16)
 for col in range(4):
  j=0
  for mask,g in enumerate(groups):
   for row in g:
    block,k=row[col];assert len(block)%16==0
    wr('<I',out,48+16*j+4*col,((len(out)-48)<<8)|(mask if col==0 else k))
    out+=block;j+=1
 for i in range(t):
  w=bytearray(base[3472:3584]);w[0]=i
  wr('<I',out,48+16*n+4*i,len(out)-48);out+=w
 wr('<I',out,8,len(out)-48)
 return bytes(out)
def effects(i,d):
 t=up('<H',d,18)[0]
 variant={361:'wind',362:'wind',363:'wind',364:'gas',369:'pool',370:'spit',375:'spray',376:'spray',378:'spit',379:'spit',380:'pool',381:'gas',382:'spit',385:'spray',386:'pool',388:'veil'}[i]
 groups=[[cloud(variant if j==0 or i in (364,369)else 'veil',j)]for j in range(t)]
 if i==375:
  assert t==4
  groups[1]=[brood(0)];groups[2]=[brood(1)]
  groups[3]=[brood(2,0.),brood(3,1.12),brood(2,-1.12),cloud('spray')]
 return assemble(groups)
anchors={330:(0.,196.,310.),331:(0.,5.,-375.),332:(0.,12.,300.)}
def pel(d):
 out=bytearray(d);extra=bytearray()
 for j,k,q,b,p,r in records(d):
  if j==1 and q in (200,201,210,211):
   wr('<H',out,p+50,3)
  if j==1 and q==320:
   for rid,mask in ((330,2),(331,4),(332,8)):
    z=bytearray(r)
    wr('<3f',z,0,*anchors[rid])
    wr('<2H',z,48,rid,65535)
    wr('<II',z,72,mask,0xffffffff)
    z[54]=3;z[56:59]=bytes([2,1,0])
    z[134]=0
    extra.extend(d[p-len(k)-3:p]+z)
  if j==2 and q==0:cut=p-len(k)-3-4
  if j==1 and q in (261,263,271):
   wr('<3f',out,p,0.,24.,-115. if q==263 else 0.)
 assert len(extra)>0 and up('<I',d,12)[0]==14
 out[cut:cut]=extra;wr('<I',out,12,17)
 assert len(list(records(out)))==len(list(records(d)))+3
 return bytes(out)
# (frame, stop-exclusive, PEL user-id). The hold sections have no clutch
# events and cannot duplicate the hatch while the animation loops.
stages={12:[(48,72,260),(73,114,330),(114,174,332),(115,161,261)],
        3:[(97,134,260),(140,170,331),(170,222,261),(176,234,263)],
        37:[(35,58,260),(64,94,331),(94,136,261),(101,158,263)]}
def sequence(d):
 # Retain each original descriptor and its absolute position. Append new
 # event spans and redirect only the three local discharge sequences.
 out=bytearray(d)
 for slot,ev in stages.items():
  o=clips(d,'<')[slot];f,_,_,_,p,_=up('<IHBBII',d,o)
  ids=[x[2] for x in ev];bits=(1<<len(ev))-1
  wr('<I32H32I32I',out,p,bits,*(ids+[0]*(32-len(ev))),*([4]*len(ev)+[0]*(32-len(ev))),*([0]*32))
  wr('<I',out,o+12,0)
  times=sorted({0,f-1}|{t for a,b,_ in ev for t in (a,b)})
  assert times[-1]==f-1
  wr('<II',out,p+324,len(times)-1,len(out))
  for a,b in zip(times,times[1:]):
   mask=sum(1<<j for j,(s,e,rid)in enumerate(ev)if s<=a<e)
   out+=pk('<2I',mask,b-a)
 return bytes(out)
