"""Pack the supplied MH3U rankai and Giggi into GU's existing local effect model."""
from basegear import *
from struct import pack_into
from armorcheck import arrays
from poses import coords
from motion import copytrack
from keyeval import sample,unpack
def shape(m,x,pose=None):
 pos,idx,wt=arrays(m,x)
 if pose is None:
  a=np.array(m['aabb']).reshape(2,4)[:,:3]
  pos=pos*(a[1]-a[0]).max()+a[0]
 else:
  matrices=pose@np.array(m['invbind']).reshape(-1,4,4).transpose(0,2,1)
  pos=np.einsum('nmij,nj,nm->ni',matrices[idx],np.column_stack([pos,np.ones(len(pos))]),wt)[:,:3]
 lo,hi=pos.min(0),pos.max(0)
 pos-=(lo+hi)/2;pos[:,1]-=pos[:,1].min()
 start=x['vertexStart'];a=x['streamOff']+28*start
 uv=np.frombuffer(m['vb'],'u1',28*len(pos),a).reshape(-1,28)[:,20:24].copy().view('<f2').astype(float)
 ib=np.frombuffer(m['ib'],'<u2',x['numIndices'],x['indexStart']*2).copy()
 ib[ib!=65535]-=start
 assert ib[ib!=65535].max()<len(pos)
 return pos,uv,ib
def larva(gg,j,at):
 m=tm.parse(port(gg[2][2],flip=True));x=gg[3][2]
 p,n,f=up('>3I',x,clips(x,'>')[j]);buf=bytearray(32+n*36);pack_into('<4I',buf,16,32,n,f,0)
 for i,a in enumerate(range(p,p+n*36,36)):
  h=32+i*36;buf[h:h+36]=copytrack(buf,x,a,f,f)
  dt,v=unpack(buf,h)
  vec=sample(dt,v,[at],buf[h+1]==0)[0]
  pack_into('<4f',buf,h+16,*vec)
 mat=coords(m,buf,16,'<')
 return shape(m,m['mesh_list'][0],mat)
def contents():
 gg=w.cafe(w.em(26))
 m=tm.parse(port(pe[6][2],flip=True))
 sac=next(x for x in m['mesh_list']if x['group']==16 and x['material']==4)
 egg=shape(m,sac)
 atlas=np.zeros((512,512,4),'u1')
 skin=tex.decode(gx.gu(pe[3][2],'bc3')).astype(float)
 for i,rgb in enumerate(([1.18,1.09,1.12],[1.32,.56,1.52])):
  a=atlas[:256,256*i:256*i+256]
  a[:,:,:3]=np.clip(skin[:,:,:3]*rgb+[23,10,24],0,255)
  a[:,:,3]=255
 atlas[256:384,:256]=tex.decode(gx.gu(gg[0][2],'bc3'))
 atlas[256:384,:256,3]=255
 atlas[384:,:256]=atlas[256:384,:256]
 data=tex.encode_gu(atlas,'rgba8',1)
 original=ku[373][2];donor=tm.parse(original)
 d=bytearray(original[:donor['offsets']['vb']]);vb=bytearray();ib=bytearray();triangles=0
 groups={0:egg,1:egg,2:larva(gg,1,22),3:larva(gg,1,64)}
 for i,z in enumerate(donor['mesh_list']):
  j=z['group'];pos,uv,idx=groups[j];pos=pos.copy()
  n=len(pos);base=len(vb)//24
  assert z['stride']==24 and z['fmt']==0x207d603b
  if j<2:
   pos*=np.array([.79,1.01,.55])
   uv=np.clip(uv,.003,.997)*.5+[.5*j,0]
  else:
   pos*=1.18;uv=np.clip(uv,.003,.997)*[.5,.25]+[0,.5]
  q=donor['offsets']['meshes']+i*48
  pack_into('<HI',d,q+2,n,j|(255<<24))
  pack_into('<2I',d,q+12,base,0)
  pack_into('<2I',d,q+24,len(ib)//2,len(idx))
  pack_into('<2H',d,q+40,base,base+n-1)
  vert=np.zeros((n,24),np.uint8);vert[:,:12]=pos.astype('<f4').view('u1').reshape(-1,12)
  vert[:,12:16]=[128,255,128,255];vert[:,16:20]=uv.astype('<f2').view('u1').reshape(-1,4)
  # Constant vertex tint, no inherited lightning gradient.
  vert[:,20:]=[127,127,127,255]
  vb.extend(vert.tobytes())
  idx=idx.copy();idx[idx!=65535]+=base
  ib.extend(idx.tobytes()+b'\xff\xff');triangles+=(len(idx)+1)//4
 pack_into('<4I',d,12,len(vb)//24,len(ib)//2,triangles,len(vb))
 pack_into('<2I',d,56,len(d)+len(vb),len(d)+len(vb)+len(ib)-2)
 d+=vb+ib+b'\0\0'
 x=tm.parse(d);assert len(x['ib'])==len(ib) and x['dataEnd']==len(d)-4
 return data,bytes(d)
if __name__=='__main__':
 a,b=contents()
 print(len(a),len(b),tm.parse(b)['indices'])
