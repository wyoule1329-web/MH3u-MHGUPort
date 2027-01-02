from basegear import *
from struct import pack_into
def size(d):
 f=up('>f',pe[11][2],20)[0]
 assert abs(f-.70)<1.e-6 and up('<f',d,21)[0]==1.
 return d[:21]+pk('<f',f)+d[25:]
def rage():
 # em004_02_BM is the violet skin in the actual em004 archive.
 main=tex.decode(gx.gu(pe[4][2],'bc1')).copy()
 rgb=main[:,:,:3].astype(float)
 r,g,b=rgb.transpose(2,0,1)
 # Lift the nocturnal skin in shadow, protecting the mouth and underside.
 mask=(np.clip((b+.5*g-1.1*r+16)/20,0,1)*np.clip((r+g+b)/55,0,1))[:,:,None]
 main[:,:,:3]=np.rint(np.clip(rgb*(1+mask*np.array([.21,.05,.37])),0,255)).astype('u1')
 return main
def body():
 # Light em004_01 in cool neutral light. Keep the red belly and mouth.
 a=tex.decode(gx.gu(pe[1][2],'bc1')).copy()
 v=a[:,:,:3].astype(float)
 w=np.clip((v[:,:,1]-v[:,:,0]+22)/27,0,1)[:,:,None]
 luma=v@np.array([.26,.63,.11])
 cold=luma[:,:,None]*np.array([1.035,1.005,1.149])
 a[:,:,:3]=np.rint(np.clip(v*(1-w*.91)+cold*(w*.91),0,255)).astype('u1')
 return a
def swaps(d):
 # Keep native u32 names, order, lengths, loop flags and m03 type. Use
 # the native GU tAlbedoMap track kind 3 as in em071_15. Indices are 1-based.
 from zlib import crc32
 ids={crc32(n.encode())^0xffffffff:n for n in ('Angry_Start','Angry_Repeat','Angry_End')}
 n=up('<I',d)[0];head=bytearray(4+4*n);pack_into('<I',head,0,n)
 for j in range(n):
  frames,flags,cb,name=up('<4I',d,up('<I',d,4+4*j)[0])
  o=len(head);pack_into('<I',head,4+4*j,o)
  which=ids.get(name)
  if which=='Angry_Start':keys=[(0,4),(6,2),(frames,2)]
  elif which=='Angry_Repeat':keys=[(0,2),(frames,2)]
  elif which=='Angry_End':keys=[(0,2),(5,4),(frames,4)]
  else:keys=[(0,4),(frames,4)]
  head.extend(pk('<5IIBBH',frames,(flags&3)|4,0,name,o+20,0xcd06f371,3,len(keys),0))
  head.extend(b''.join(pk('<II',*k)for k in keys))
 return bytes(head)
def sac(d):
 # Body uses the host's rage-driven material. The MH3U poison patches
 # keep the non-animated opaque material used by V2.
 o=up('<I',d,24)[0];r=up('<15I',d,o);base=up('<15I',d,o+120)
 assert r[2]==base[2] and r[1]==0x86e1d66b and base[1]==0xb89b97f2
 out=bytearray(d)
 out[r[13]:r[13]+r[2]]=d[base[13]:base[13]+base[2]]
 s=list(base);s[1]=r[1];s[6]=(s[6]&~(255<<21))|(r[6]&(255<<21))
 anim=swaps(d[r[14]:r[14]+r[12]])
 assert len(anim)<=r[12]
 s[12:15]=[len(anim),r[13],r[14]]
 out[o:o+60]=pk('<15I',*s)
 out[r[14]:r[14]+r[12]]=anim.ljust(r[12],b'\0')
 pack_into('<I',out,o+120+48,0);pack_into('<I',out,o+120+56,0)
 assert up('<3I',out,base[13]+13*12)[1:]==(4,0xcd06f371)
 pack_into('<I',out,base[13]+13*12+4,1)
 return bytes(out)
