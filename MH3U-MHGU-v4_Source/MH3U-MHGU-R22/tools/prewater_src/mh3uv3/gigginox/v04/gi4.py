"""Giggi for the private 102c encounter. No change to the base small registry."""
from paths4 import *
from nxmodel import *
from basegear import nxtex
from motion import copytrack,packbank,rawtrack,sample,quantize
from keyeval import unpack
from voice import convert
import xf,copy,csv
from ref import tools_tex as tex
import gx
src_ids={
 0:{1:1,2:2,4:4,5:5,7:5,8:6,11:1,12:1,13:1,14:9,18:6,19:2,20:10,21:6,22:7,23:6,31:6,32:5,33:5,34:6,35:7,36:5,37:5,50:1,51:5,52:7,53:6,54:5,55:5,56:4,57:10,58:6,59:1,60:6,61:5,62:6},
 2:{2:52,3:4,4:47,5:48,6:49,7:50,12:46},
 3:{1:100,2:102,5:104,7:100,10:102,11:102,12:115,13:104,14:110,16:115,17:115,22:102,25:104,28:100,30:104,31:110,32:114,34:115,35:110,37:100},
 4:{1:2,2:52,20:50,71:52}}
def makebank(z,T,bank,report):
 heads=clips(z,'<');out=bytearray(z[:up('<I',z,min(h for h in heads if h))[0]])
 assert {j for j,h in enumerate(heads) if h}==set(src_ids[bank])
 for i,h in enumerate(heads):
  if not h:continue
  p,n,f,loop=up('<4I',z,h)
  tr=[rawtrack(z,o)for o in range(p,p+n*36,36)if z[o+3]==255]
  idx=src_ids[bank][i]; x,a,b,F,L=T[idx]
  target=np.arange(f)
  times=np.linspace(0,F-1,f)
  if loop<f-1:
   if loop>0 and L<F-1 and L>0:times=np.interp(target,[0,loop,f-1],[0,L,F-1])
   elif L==0:
    rate=max(1,round((f-1-loop)/(F-1)))
    times=((target-loop)*rate/(f-1-loop)%1)*(F-1)
  for o in range(a,a+36*b,36):
   if x[o]==255:continue
   d=bytearray(36);d[:36]=copytrack(d,x,o,F,F);head=bytearray(d[:36])
   dt,v=unpack(d,0)
   if len(dt)==1:tr.append((head,b'',b''));continue
   rot=d[1]==0
   data=sample(dt,v,times,rot)
   if loop<f-1:
    span=min(14,(f-1-loop)//3);u=np.linspace(0,1,span+1)[:,None]
    end=data[loop].copy()
    if rot and data[-1]@end<0:end*=-1
    data[-span-1:]+=(u*u*(3-2*u))*(end-data[-1])
   if rot:
    data/=np.linalg.norm(data,axis=1,keepdims=True)
    data[1:]*=np.cumprod(np.where((data[1:]*data[:-1]).sum(1)<0,-1.,1.))[:,None]
   if rot:
    from soft import smooth
    smooth(data,loop)
   tr.append(quantize(head,data,f,loop if loop<f else 0,rot))
  packbank(out,h,z,tr)
  report.append((bank,i,f,idx,F))
 return bytes(out)
def model_gg(Z,G):
 d=bytearray(port(G[2][2],flip=True)); m=tm.parse(d)
 host=tm.parse(Z[2][2])
 assert m['materials']==1
 wr('<128s',d,m['offsets']['materials'],host['material_names'][0].encode())
 # Keep native lookup codes used by the controller and its event tracks.
 r=m['offsets']['bones']+152*m['bones']
 for j,u in enumerate(host['remap']):
  if u==255 or m['remap'][j]!=255:continue
  d[r+j]=4 if u<6 else 1 if u<15 else 0 if u<21 else 9
 return bytes(d)
def small():
 data=P(os.environ.get('ZAMITE','ems044_00.arc')).read_bytes()
 assert hx(data)=='5deb13ca2b4aae4afc7620c48ead5f9fe8be39f15042a27a141ba5fe1f0dfbe3'
 Z=read(data)[1];G=w.cafe(w.em(26))
 T={j*100+i:(d,*up('>4I',d,h)) for j,(_,d)in enumerate(lm(G))for i,h in enumerate(clips(d,'>'))if h}
 model=model_gg(Z,G)
 change(Z,0,nxtex(G[0][2]));change(Z,2,model)
 d=Z[3][2];r=xf.parse(d)
 for state in r['mPartsVisibleGroupList']['mpArray']:
  entries=state['mPartsVisibleInfo']
  a=entries['mpArray'][0].copy();a.update(パーツ番号=0,描画=1);entries['mpArray']=[a]
 change(Z,3,xf.build(d,r))
 report=[]
 for ix in range(4,8):
  k,_,d=Z[ix];change(Z,ix,makebank(d,T,int(k[-1]),report))
 with open('giggi.csv','w',newline='')as fp:
  o=csv.writer(fp);o.writerow(['GU bank','GU slot','GU frames','MH3U clip','source frames']);o.writerows(report)
 # Body and camera. Two host reaction indices remain valid. The source
 # Giggi body radius is 50, the mouth attack is 35 units on bone 2.
 for ix in (320,321):
  d=bytearray(Z[ix][2])
  for j,bone in enumerate((2,1)):
   p=16+44*j
   wr('<3H',d,p,bone,0,0)
   wr('<7f',d,p+16,32 if j==0 else 47,0,0,0,0,0,0)
  change(Z,ix,d)
 d=bytearray(Z[319][2])
 for j in range(up('<I',d,8)[0]):
  n,p=up('<2I',d,16+8*j)
  for i in range(n):
   o=p+48*i;wr('<3H',d,o,2 if i==0 else 1,0,0)
   wr('<4f4x3f',d,o+12,35 if i==0 else 39,0,0,5,0,0,0)
 change(Z,319,d)
 # Do not keep the larger Zamite carve pools. Use Gigginox family materials.
 for j in range(331,336):
  d=bytearray(Z[j][2])
  for a in range(26,346,4):
   if d[a] not in (0,255):wr('<H',d,a+2,(3309,3304,3309,3308)[(a-26)//4%4])
  change(Z,j,d)
 wav={k.split('\\')[-1][6:]:d for k,t,d in w.cafe('arc/sound/se/em/em026/snd_em026.arc') if t==0x617b0c47}
 names='se_fs se_land se_downmvS se_hdmvM se_downmvM se_fs_fast se_jump se_sand se_upmvS se_stone se_shell vo_attackA vo_attackB vo_attackA se_suction vo_kyoroB vo_damageA vo_damageB vo_kyoroC vo_kyoroA vo_damageC vo_deathB vo_bond se_shell'.split()
 changes=0
 for i,(k,t,d)in enumerate(Z):
  if t==0x79c47b59 and k.split('\\')[-1].startswith('ems044_'):
   name=names[changes];change(Z,i,convert(wav[name],d));changes+=1
 assert changes==len(names)
 print(len(report),'Giggi slots',len(T),'available motions',changes,'sounds')
 save(gpath,Z)
if __name__=='__main__':small()
