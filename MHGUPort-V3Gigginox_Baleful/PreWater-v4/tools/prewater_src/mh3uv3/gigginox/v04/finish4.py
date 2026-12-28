"""Independent GU material bindings and the native diffuse-colour rage track."""
from paths4 import *
from ref import tools_mod as tm,tools_tex as tex
import numpy as np
from zlib import crc32
def crc(k):return crc32(k.encode())^0xffffffff
def palettes(R):
 # Work in the existing game's BC3 format and preserve the gloss channel.
 def encode(im,n):return tex.encode_gu(im,'bc3',n)
 a=tex.decode(R[3][2]).copy()
 v=a[:,:,:3].astype('f')
 neutral=np.clip((v[:,:,2]-v[:,:,0]+14)/20,0,1)
 lum=v@np.array([.28,.55,.17])
 # Shift the neutral areas toward moon-white. Retain belly and teeth.
 cold=np.clip(np.stack([lum*1.13+24,lum*1.16+26,lum*1.2+27],-1),0,255)
 x=neutral[:,:,None]
 a[:,:,:3]=np.rint(v*(1-x)+cold*x).astype('u1')
 def fray(im,patch):
  # Two packed wound surfaces. Preserve the native UV layout, wound ridges
  # and mask, tint only the explicitly broken mesh groups.
  p=im[:,:,:3].astype('f')
  light=(p@np.array([.32,.52,.16]))[:,:,None]/255
  relief=light-np.roll(light,2,axis=1)
  base=(np.array([62,29,42]) if patch else np.array([54,38,50]))
  detail=(np.array([153,83,78]) if patch else np.array([187,142,119]))
  p=base+light*detail+relief*98
  y=im.copy()
  y[:,:,:3]=np.clip(p*.86+.14*im[:,:,:3],0,255).astype('u1')
  y[:,:,3]=np.minimum(im[:,:,3],66)
  return y
 change(R,3,encode(a,11))
 change(R,1,encode(fray(a,False),11))
 prefix=R[3][0][:-3]
 R.append((prefix+'_scar',R[0][1],encode(fray(tex.decode(R[0][2]),True),10)))
 atlas=tex.decode(R[371][2]).copy();atlas[:,:,3]=30
 R.append((prefix+'_brood',R[0][1],encode(atlas,10)))
def ragekeys(base):
 # CBMaterial.fDiffuseColor at float zero, type 0x11. Retain GU's native
 # m03 action names, durations and loop flags. No alternate dark albedo.
 normal=(1.,1.,1.,1.);dark=(.35,.225,.53,1.)
 n,=up('<I',base);out=bytearray(4+4*n);wr('<I',out,0,n)
 for j in range(n):
  f,flags,_,key=up('<4I',base,up('<I',base,4+4*j)[0])
  if key==crc('Angry_Start'):keys=[(0,normal),(10,dark),(f,dark)]
  elif key==crc('Angry_End'):keys=[(0,dark),(10,normal),(f,normal)]
  elif key==crc('Angry_Repeat'):keys=[(0,dark),(f,dark)]
  else:keys=[(0,normal),(f,normal)]
  cb=0x6c801214
  o=len(out);wr('<I',out,4+4*j,o)
  out+=pack('<6I',f,0x40004|(flags&1),o+20,key,o+24,cb)
  out+=pack('<IBBHI',cb,0x11,len(keys),0,0x85000801)
  out+=b''.join(pack('<I4f',f,*v)for f,v in keys)
 return bytes(out)
def materials(R):
 d=R[5][2];m=tm.parse(R[6][2]);names=m['material_names'][:3]+['XfB_N__E_m06_fracture','XfB_N__E_m07_gland','XfB_N__E_m08_clutch']
 palettes(R)
 # 1 = intact nodule, 2 = wounded body, 3 = normal, 4 = body,
 # 5 = gloss, 6 = ruptured nodule, 7 = egg / larvae.
 slots=[(0,3,4),(1,2,4),(2,1,1),(3,50,4),(4,4,1),(0,6,2),(0,7,6),(0,8,7)]
 old=[up('<15I',d,408+60*i) for i in range(5)]
 paths=[R[j][0] for j in [0,1,2,3,4,669,670]]
 out=bytearray(d[:28]);mat=28+76*len(paths)
 wr('<2I',out,8,len(slots),len(paths));wr('<I',out,24,mat)
 for k in paths:out+=pack('<3I64s',0x241f5deb,0,0,k.encode())
 out+=bytes(60*len(slots));out+=bytes(-len(out)%16)
 cmds=[];acts=[]
 for j,(i,code,idx) in enumerate(slots):
  s=list(old[i])
  cmd=bytearray(d[s[13]:s[13]+s[2]])
  ac=d[s[14]:s[14]+s[12]]
  if j==0:ac=ragekeys(ac)
  if j>=5:
   ac=b'';s[1]=crc(names[j-2]);s[6]=(s[6]&~(255<<21))|(code<<21)
  if j==0 or j>=5:
   assert up('<I',cmd,13*12+8)==(0xcd06f371,)
   wr('<I',cmd,13*12+4,idx)
   wr('<4f',cmd,384,1.,1.,1.,1.)
  s[13]=len(out);out+=cmd
  cmds.append(s);acts.append(ac)
 for j,(s,ac) in enumerate(zip(cmds,acts)):
  s[12:15]=[len(ac),s[13],len(out)if ac else 0]
  out+=ac;wr('<15I',out,mat+j*60,*s)
 change(R,5,out)
 return names
