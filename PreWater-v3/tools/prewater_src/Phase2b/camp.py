from base import *
import numpy as np,fields,sbc,mod
def rows(i):return arc(get(mp(i)))
def reference(i):return (-252.,1.,164.,0)
MAPS={39:('Tower 3',)}
def sections(b):
 at=24
 for fmt in ['I3fHHff','I3fBBHff','I3fBBH']:
  count=u(b,at);at+=4
  yield [struct.unpack_from('<'+fmt,b,at+struct.calcsize('<'+fmt)*i)for i in range(count)]
  at+=count*struct.calcsize('<'+fmt)
 yield b[at:]
def tris(b):
 s=sbc.parse(b)
 v=np.frombuffer(s['verts'],'<f4').reshape(-1,4)[:,:3].astype(float)
 faces=np.frombuffer(s['tris'],'<u2').reshape(-1,16)[:,6:10].astype(int)
 for p in s['parts']:
  _,_,k,c,o,_=p['pairs'];faces[k:k+c,:3]+=o
 attr=np.frombuffer(s['groups'],'<u4').reshape(-1,8)
 return v[faces[:,:3]],attr[faces[:,3],0]
def axis(yaw):
 a=yaw*2*np.pi/65536
 return np.array([np.sin(a),np.cos(a)])
def distance(seg,p):
 b=seg[:,0]-p;e=seg[:,1]-seg[:,0]
 return np.linalg.norm(b+e*np.clip(-(b*e).sum(1)/np.maximum(.00001,(e*e).sum(1)),0,1)[:,None],axis=1)
def cut(t,y):
 a=t;b=t[:,[1,2,0]]
 mask=(a[:,:,1]>y)!=(b[:,:,1]>y)
 x=a[mask];d=b[mask]-x
 return (x+d*((y-x[:,1])/d[:,1])[:,None])[:,::2].reshape(-1,2,2)
class Site:
 def __init__(self,i):
  self.i=i; self.name=MAPS[i][0]
  dat={n:b for n,t,b in rows(i)if 'a00'in n}
  self.sis=next(b for n,b in dat.items() if b.startswith(b'SIS'))
  self.pts,self.ex,self.arr,_=sections(self.sis)
  self.ff=next((*x[1:4],x[-1])for x in self.arr if x[5]==255)
  self.boxes=np.array([x[1:4:2]for x in self.pts if x[4] in (1,2)])
  self.bed=np.array([x[1:4:2]for x in self.pts if x[4]==0])
  self.ground,self.gid=tris(next(b for n,b in dat.items()if n.endswith('-g00')))
  self.wall,self.wid=tris(next(b for n,b in dat.items()if n.endswith('-w00')))
  self.ref=reference(i)
 def floor(self,p):
  h=fields.vertical(self.ground,*p)
  return min(h,key=lambda y:abs(y-self.ref[1])) if len(h) else np.nan
 def measure(self,pos):
  p=np.array(pos)
  h=self.floor(p)
  w=min(distance(cut(self.wall,h+70),p),default=9999)
  r=min(np.linalg.norm(self.boxes-p,axis=1))
  e=min(np.linalg.norm(np.array(x[1:4:2])-p)-x[-2]for x in self.ex)
  return [h,w,r,e]
def groundmodel():
 for n,t,d in arc(get(NX+'arc/stage/m39d/a00.arc')):
  if t!=0x58a15856:continue
  m=mod.parse(d)
  pos=np.frombuffer(m['vb'],'u1').reshape(-1,24)[:,:12].copy().view('<f4')
  for r in m['mesh_list']:
   idx=np.frombuffer(m['ib'],'<u2',r['numIndices']+1,2*r['indexStart']).reshape(-1,4)
   assert (idx[:,3]==65535).all()
   yield pos[idx[:,:3]].astype(float)
def visible(s):
 visual=np.concatenate(list(groundmodel()))
 for target in [[-1140,192],[2010,192],[966,961],[-1450,-300],[-1920,-300],[-2730,30]]:
  vals=[]
  for p in np.linspace([360,192],target,110):
   y=s.floor(p)
   surf=fields.vertical(visual,*p)
   vals.append((min(abs(surf-y),default=1e6),min(distance(cut(s.wall,y+70),p))))
  assert max(m[0] for m in vals)<5 and min(m[1] for m in vals)>76
 print('660 visible floor samples across the cart lane, ramp, boxes and bed agreed with collision to within 5 units.')
# Cafe m25 day exits. Coordinates in the port use (-10000,0,-11400).
# MH3U's much lower cylinder catches the fall. GU needs a trigger
# on the lip itself, before the continuous barrier at z ~1100.
def tower():
 s=Site(39)
 visible(s)
 assert s.ex==[(0,950.,-40.,990.,0,1,0,465.,1000.)]
 assert s.ff==(-252.,6.,164.,0)
 gate=(10966.-10000,-40.,13141.-11400)
 radius=830.
 d=bytearray(s.sis)
 off=28+28*len(s.pts)+4
 struct.pack_into('<3f',d,off+4,*gate)
 struct.pack_into('<f',d,off+20,radius)
 start=off+28+4
 assert u(d,start-4)==1 and d[start+17]==255
 # East-west, away from the chests. Match the source FF and base transforms.
 x,z,yaw=360.,192.,16384
 y=float(s.floor([x,z]))
 struct.pack_into('<3f',d,8,x,y,z)
 struct.pack_into('<H',d,22,yaw)
 struct.pack_into('<3f',d,start+4,x,y+5,z)
 struct.pack_into('<H',d,start+18,yaw)
 points,ex,arr,tail=sections(d)
 assert points==s.pts and ex[0][4:7]==(0,1,0) and np.allclose(arr[0][1:],(x,y+5,z,0,255,yaw))
 assert list(sections(s.sis))[-1]==tail
 assert ex[0][3]-ex[0][-2]==911
 for xx in np.arange(820,1121,10):
  front=gate[2]-np.sqrt(radius**2-(xx-gate[0])**2)
  for zz in np.arange(440,front+36,8):
   height,wall,_,_=s.measure([xx,zz])
   assert -35<height<35 and wall>95,(xx,zz,height,wall)
 print('Tower 3. Center x=966 z=1741. Approach z=525 -> 911. 31 routes over the lip checked.')
 s.ex=ex
 wmin=gateDist=omin=10000
 for step in range(-1500,1651,10):
  for lateral in (-140,0,140):
   p=np.array([x,z])+axis(yaw)*step+[0,lateral]
   hh,w,o,e=s.measure(p)
   assert abs(hh-y)<40 and w>270 and o>305 and e>380,(p,hh,w,o,e)
   for level in (25,125):
    w=min(w,min(distance(cut(s.wall,hh+level),p)))
   wmin=min(wmin,w);gateDist=min(gateDist,e);omin=min(omin,o)
 assert wmin>270
 print('Cart x=360 z=192 yaw=90. Checked -1500..1650 and +/-140 across. Min wall %.1f box %.1f exit %.1f'%(wmin,omin,gateDist))
 raw=get(mp(39))
 out=replace_sis(raw,s.sis,bytes(d))
 assert [(n,t,bytes(d) if b==s.sis else b)for n,t,b in arc(raw)]==list(arc(out))
 return out
def replace_sis(data,src,dst):
    # Avoid recompression of the other GU resources and retain entry flags.
    count=h(data,6)
    offset=u(data,12+76)
    buf=bytearray(data[:offset])
    assert data[:6]==b'ARC\0\x11\0'
    changed=[]
    for j in range(count):
        at=12+80*j
        n,t,size,flags,start=struct.unpack_from('<64s4I',data,at)
        name=n.split(b'\0')[0].decode()
        assert start==offset
        item=data[start:start+size]
        offset+=size
        if t==0x65375d5 and 'a00d' in name:
            assert zlib.decompress(item)==src and len(src)==len(dst)==(flags&0x1fffffff)
            item=zlib.compress(dst,6)
            changed.append(name)
        struct.pack_into('<I',buf,at+68,len(item))
        struct.pack_into('<I',buf,at+76,len(buf))
        buf+=item
    assert offset==len(data) and len(changed)==1
    return bytes(buf)
if __name__=='__main__':tower()
