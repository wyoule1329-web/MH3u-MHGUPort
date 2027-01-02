from render import *
from gearinfo import spec
def getpic(k,angle=37):
 r=read((ROOT/k).read_bytes())[1]
 d=next(d for k,t,d in r if t==M);bm=next(d for k,t,d in r if t==T and k.endswith('_BM') and 'common' not in k)
 img=tex.decode(bm).copy();img[:,:,3]=255
 return render(tm.parse(d),tex.encode_gu(img,'rgba8',1),angle=angle,sz=650)
def sheet():
 z=[getpic(f'arc/weapon/w{n:02}/{slot:03}.arc',52 if n not in [10,4] else 69) for n,i,slot in spec]
 output('wep.ppm',np.hstack(z))
 for j in [559,560]:
  z=[getpic(f'arc/player/com/{g}/{j}/{part}.arc',23) for g in 'mf' for part in ('helm','body')]
  output('set'+str(j)+'.ppm',np.hstack(z))
 output('view.ppm',picture(angle=-28,sz=3000,pose=(41,1))[620:2380])
if __name__=='__main__':sheet()
