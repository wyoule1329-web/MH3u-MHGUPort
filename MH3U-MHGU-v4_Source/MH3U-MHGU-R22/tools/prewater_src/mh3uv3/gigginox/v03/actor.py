from basegear import *
import voice,skin,combat,reach,brood,vapour
import motion,xf,fx,travel,drops,copy
from struct import pack_into
ARC='arc/enemy/em003_12.arc'
def swap(x):return motion.swap(x,4)
def collision(cam=False):
 src=pe[21 if cam else 20][2];host=ku[652 if cam else 651][2]
 assert src[4:8][::-1]==host[4:8]
 # GU head and neck share the head flinch here. Forelimbs and legs retain independent hit reactions.
 ids=[0,12,12,13,13,0,0,0]+[18]*6+[21]*6+[4]*3+[8]*3+[11]*3
 out=[]
 for j,h in enumerate(ids):
  if cam and j not in (1,2,3,4,5,6,7,20,23,26,27,28):continue
  p=16+44*j;q=16+44*(0 if cam else h)
  bone,end,shape=up('>3H',src,p)
  assert shape in (0,1,2)
  code=bytearray(host[q+6:q+16])
  if not cam:
   if j in (1,2,3,4):pack_into('<H',code,2,6)
   if j==5:pack_into('<H',code,0,2)
  out.append(pk('<3H',bone,end if shape==2 else 0xffff,shape)+code+swap(src[p+16:p+44]))
 if not cam:out.extend([host[-132:-88],host[-88:-44]])
 return host[:8]+pk('<I',len(out))+host[12:16]+b''.join(out)+host[-44:]
def hitmap(d):
 z=bytearray(d)
 lut={2:3,103:102,104:102,105:3,16:17,17:18,18:19,19:20,81:80,91:90}
 for j in range(up('<I',d,8)[0]):
  n,off=up('<2I',d,16+j*8)
  for p in range(off,off+48*n,48):
   for h in (p,p+2):
    v=up('<H',z,h)[0];pack_into('<H',z,h,lut.get(v,v))
 return bytes(z)
def appearance():
 raw=port(pe[6][2],flip=True);m=tm.parse(raw);d=bytearray(raw);host=tm.parse(ku[6][2])
 for j,index in enumerate([2,0,3,1,1]):
  pos=m['offsets']['materials']+128*j
  d[pos:pos+128]=pk('128s',host['material_names'][index].encode())
 for j,x in enumerate(m['mesh_list']):
  if x['group'] in (5,10,15,16,101):
   p=m['offsets']['meshes']+48*j
   d[p+8]&=254;pack_into('<H',d,p,0xe4c0)
 p=m['offsets']['bones']+152*m['bones']
 for new,old in [(103,102),(104,102),(105,3),(81,80),(91,90)]:
  assert d[p+new]==255;d[p+new]=d[p+old]
 return bytes(d)
def switches(d):
 root=xf.parse(d);lst=root['mPartsVisibleGroupList']['mpArray']
 def state(pairs):
  g=copy.deepcopy(lst[0]);e=copy.deepcopy(g['mPartsVisibleInfo']['mpArray'][0])
  g['mPartsVisibleInfo']['mpArray']=[dict(e,パーツ番号=p,描画=show) for p,show in pairs];return g
 out=[state([(0,1),(100,1)])]
 for broken in [0,1]:
  for start in (1,6,11):
   out.append(state([(start+j,int(j//2==broken))for j in range(4)]))
 root['mPartsVisibleGroupList']['mpArray']=out
 z=xf.build(d,root);assert xf.parse(z)==root
 return z
def visuals():
 bm=skin.body()
 nm=tex.decode(gx.gu(pe[2][2])).copy()
 gloss=np.maximum(12,np.minimum(90,nm[:,:,3]*.56)).astype('u1')
 bm[:,:,3]=gloss
 sacs=tex.decode(gx.gu(pe[0][2],'bc1')).copy()
 # The host's first slot expects a BC3 alpha mask for the emissive spots.
 sacs[:,:,3]=np.max(sacs[:,:,:3],axis=2)
 dark=skin.rage();dark[:,:,3]=gloss
 return [tex.encode_gu(sacs,'bc3'),tex.encode_gu(dark,'bc3'),tex.encode_gu(nm,'bc5'),tex.encode_gu(bm,'bc3'),tex.encode_gu(np.repeat(gloss[...,None],4,axis=2),'bc4')]
def hit(d,shell):
 out=bytearray(d)
 for j,p in enumerate(range(16,len(d),56 if shell else 32)):
  if not shell and out[p+12]!=65:continue
  assert out[p+12] in (1,65)
  out[p+12:p+18]=bytes([1,0,0,0,2,0])
  out[p+24]=30 if shell else 25
 return bytes(out)
def main():
 voices=voice.voices();rows=[];skins=visuals();actor=appearance()
 eggtex,eggmodel=brood.contents()
 for i,(k,t,d) in enumerate(ku):
  if i<5:d=skins[i]
  if i==5:d=skin.sac(d)
  if i==653:d=skin.size(d)
  if i==15:d=voice.call(d)
  if k in voices:d=voices[k]
  if i==6:d=actor
  if i==7:d=switches(d)
  if 8<=i<=13:d=P(f'mot{i-8}.lmt').read_bytes()
  if i==651 or i==652:d=collision(i==652)
  if i==650:d=reach.volumes(combat.volumes(hitmap(d)))
  if i==656:d=combat.behaviour(d)
  if i==654:
   data=bytearray(d)
   for h,z in enumerate((0,1,3,5,6,4)):
    data[140+10*h:150+10*h]=pe[11][2][208+10*z:218+10*z]
   d=bytes(data)
  if i==655:
   assert d[8]==2 and d[77:85]==bytes([6,2,2,1,0,3,3,2])
   d=d[:8]+bytes([3])+d[9:77]+bytes([6,2,2,1,0,2,2,2,7,2,2,3])+d[85:]
  if i in (659,661,662):d=travel.travel(i,d)
  if i in range(664,669):d=drops.hagi(d)
  if i==649 or d[:4]==b'HDS\0':d=hit(d,i!=649)
  if i==649:d=reach.contact(d)
  if i in (417,448,536,547,646):d=reach.shell(i,d)
  if i in (371,372,373):
   old=ku[373][0];k=k.replace(old,vapour.PATH)
   if i==371:d=eggtex
   if i==372:
    oldkey=ku[371][0].encode();newkey=(vapour.PATH+'_HQ_NOMIP').encode()
    assert len(newkey)<=len(oldkey) and oldkey in d
    d=d.replace(oldkey,newkey.ljust(len(oldkey),b'\0'))
   if i==373:d=eggmodel
  if i==399:d=vapour.pel(d)
  if i==402:d=vapour.sequence(d)
  if d[:4]==b'EFL\0' and 'em003' in k:d=vapour.effects(i,d)
  rows.append((k,t,d))
 savearc(ARC,rows)
 print(len(rows),'resources',len(actor),'bytes model')
if __name__=='__main__':main()
