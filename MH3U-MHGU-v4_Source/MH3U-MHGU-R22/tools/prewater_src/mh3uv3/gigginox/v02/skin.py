from basegear import *
from struct import pack_into
def size(d):
 f=up('>f',pe[11][2],20)[0]
 assert abs(f-.70)<1.e-6 and up('<f',d,21)[0]==1.
 return d[:21]+pk('<f',f)+d[25:]
def body():
 # em004_02_BM is the violet skin in the actual em004 archive.
 main=tex.decode(gx.gu(pe[4][2],'bc1')).copy()
 rgb=main[:,:,:3].astype(float)
 r,g,b=rgb.transpose(2,0,1)
 # Lift the nocturnal skin in shadow, protecting the mouth and underside.
 mask=(np.clip((b+.5*g-1.1*r+16)/20,0,1)*np.clip((r+g+b)/55,0,1))[:,:,None]
 main[:,:,:3]=np.rint(np.clip(rgb*(1+mask*np.array([.21,.05,.37])),0,255)).astype('u1')
 return main
def sac(d):
 # Replace the host's animated blood shader with a static copy of its
 # opaque body shader bound to the violet MH3U sac layer. Keep the local
 # material key and do not share its runtime animation pointer.
 assert d[:4]==b'MRL\0'
 o=up('<I',d,24)[0]
 r=up('<15I',d,o);body=up('<15I',d,o+2*60)
 assert r[2]==body[2] and r[1]==0x86e1d66b and body[1]==0xb89b97f2
 out=bytearray(d);s=r[13]
 out[s:s+r[2]]=d[body[13]:body[13]+body[2]]
 out[o:o+60]=pk('<15I',body[0],r[1],*body[2:12],0,s,0)
 assert up('<3I',out,s+13*12)[1:]==(4,0xcd06f371)
 pack_into('<I',out,s+13*12+4,1)
 return bytes(out)
