"""G2 material, damage groups and live small enemy geometry."""
from paths4 import *
from ref import tools_mod as tm,tools_tex as tex,model
from review import world,drawparts
from motion import clips,rawtrack,packbank,quantize
from keyeval import unpack
from scipy.ndimage import binary_dilation
from PIL import Image,ImageDraw
import numpy as np
import xf
def glandmask(m,j):
 x=m['mesh_list'][j]
 v=np.frombuffer(m['vb'],'u1',28*x['numVertices'],28*x['vertexStart']+x['streamOff']).reshape(-1,28)
 uv=np.rint(v[:,20:24].copy().view('<f2').astype(float)*1024).astype(int)
 out=Image.new('L',(1024,1024));dc=ImageDraw.Draw(out)
 for tri in model.strip_triangles(m['ib'],x['indexStart'],x['numIndices']):
  pts=uv[np.array(tri)-x['vertexStart']]
  assert np.ptp(pts,axis=0).max()<154
  dc.polygon(list(map(tuple,pts)),fill=255)
 return binary_dilation(np.asarray(out)>0,iterations=3)
def color(R):
 m=tm.parse(R[6][2])
 calm=tex.decode(R[3][2]).copy()
 assert calm.shape==(1024,1024,4)
 mask=np.logical_or.reduce([glandmask(m,j)for j in (20,3,12)])
 # Use the pigment of the actual skin mesh. Separate additive organ overlays
 # on the Wii U were hidden by the host's material and part switches.
 value=calm[:,:,:3][mask].astype(float)
 luminance=np.clip((value@[.33,.52,.15]-54)/194,0,1)[:,None]
 calm[mask,:3]=np.clip([87,19,104]+luminance*[154,119,135],0,255)
 calm[mask,3]=66
 dark=calm.copy()
 v=calm[:,:,:3].astype(float)
 weight=np.clip((v[:,:,2]+30-v[:,:,0])/38,0,1)[:,:,None]
 violet=v*[.42,.285,.62]+[5,0,10]
 dark[:,:,:3]=np.rint(v*(1-weight)+violet*weight)
 dark[mask]=calm[mask]
 change(R,3,tex.encode_gu(calm,'bc3',11))
 change(R,0,tex.encode_gu(dark,'bc3',11))
 # Retain pieces, bind only the core skin to two mutually exclusive groups.
 # Identical draw ranges share VB and IB. Duplicate their culling envelopes.
 d=R[6][2];a=m['offsets']['meshes'];b=m['offsets']['vb']
 data=bytearray(d[:a]);env=bytearray();oldenv=m['envelopes_off'];extra=[]
 assert (b-oldenv)==m['envCount']*144
 seen=0
 for i,z in enumerate(m['mesh_list']):
  x=bytearray(z['raw']);l=z['envelopes']*144;chunk=d[oldenv:oldenv+l];oldenv+=l
  if i>=30:continue  # v4 model-bound props are superseded by world effects
  if z['material'] in (0,4):
   wr('<H',x,0,0xe4c0);x[8]&=254
  if z['group']==0 and z['material']==1:
   clone=bytearray(x)
   wr('<I',clone,4,16|(255<<24))
   wr('<H',clone,38,31+len(extra))
   extra.append((clone,chunk))
  data+=x;env+=chunk;seen+=1
 assert oldenv==b and len(extra)==7
 for x,chunk in extra:data+=x;env+=chunk;seen+=1
 data+=env;shift=len(data)-b
 wr('<H',data,8,seen);wr('<I',data,128,len(env)//144)
 for k in [52,56,60]:wr('<I',data,k,up('<I',d,k)[0]+shift)
 data+=d[b:]
 change(R,6,data)
 # Neutralise the automated m03 track, which some render paths left active.
 # Damage material names and bindings are unchanged.
 d=bytearray(R[5][2]);o=up('<I',d,24)[0];n,p=up('<II',d,o+48)[0],up('<I',d,o+56)[0]
 for i in range(up('<I',d,p)[0]):
  ac=p+up('<I',d,p+4+4*i)[0];k=p+up('<I',d,ac+16)[0]
  assert up('<I',d,k)[0]==0x6c801214
  for j in range(d[k+5]):wr('<4f',d,k+16+20*j,1.,1.,1.,1.)
 change(R,5,d)
 # The startup state hides the alternate skin until the first live frame.
 r=xf.parse(R[7][2]);g=r['mPartsVisibleGroupList']['mpArray'][0]['mPartsVisibleInfo']['mpArray']
 g.append(dict(g[0],パーツ番号=16,描画=0))
 change(R,7,xf.build(R[7][2],r))
 print('Gland texels',mask.sum(),'body groups',len(extra))
def status(R):
 count=[0,0]
 for j,(name,t,raw) in enumerate(R):
  if j!=649 and raw[:4]!=b'HDS\0':continue
  step=32 if j==649 else 56
  d=bytearray(raw)
  for p in range(16,len(d),step):
   if d[p+16]!=2:continue
   assert d[p+18]==0 and d[p+24] in (25,30)
   d[p+16]=0;d[p+18]=1
   count[step==56]+=1
  change(R,j,d)
 assert count==[7,19]
 print('Venom contact and projectile records',count)
