from bones import *
from actor import savearc,tex,nxtex,icon
from loot import remap
from struct import pack_into as put
from routing import own
from surface import seat,points
JARC='arc/enemy/em092_12.arc'
bones=np.array(list(range(10))+[11,10,13,12,6,6]+list(range(14,42)),dtype=np.uint8)
hall=w.cafe(w.em(85))
HARC=JARC.replace("_12","_13")
def skin(h=False):
 src=tm.parse(port(hall[6][2],flip=True) if h else x);dst=tm.parse(y)
 diff=np.linalg.norm(world(src)[:,:3,3]-world(dst)[bones,:3,3],axis=1)
 assert set(np.where(diff>1)[0])=={8,14,15}
 # Retain host material hashes, group bounds, bind matrices and remap.
 sh=bytearray(y[:dst['offsets']['meshes']]);vb=bytearray();ib=bytearray();mesh=[];env=[]
 groups={0:0,1:102,2:102,3:102,4:102,5:1,6:15,7:3,8:16,9:5,10:4,11:10,12:8,13:9,14:2,15:11,16:12,17:13,18:14,100:100,101:102,102:102}
 def add(m,i,g,mat):
  z=m['mesh_list'][i];v=verts(m,z).copy()
  assert z['stride']==28 and z['indexValueOffset']==0
  a=v[:,:6].copy().view('<i2')/32767*m['invbind'][0][0]+m['aabb'][:3]
  if g in points:seat(a,v,g)
  if m is src:
   new=np.rint((a-dst['aabb'][:3])*32767/dst['invbind'][0][0]);assert new.min()>=-32767 and new.max()<=32767
   v[:,:6]=new.astype('<i2').view('u1')
   v[:,16:20]=bones[v[:,16:20]]
  w=np.column_stack((v[:,6:8].copy().view('<i2')/32767,v[:,24:28].copy().view('<f2')))
  w=np.column_stack((w,1-w.sum(1)));w[w<0.00002]=0
  en=model.envelopes_for(a,v[:,16:20],w)
  idx=np.frombuffer(m['ib'],'<u2',z['numIndices'],2*z['indexStart']).astype(np.int64)
  first=len(vb)//28;valid=idx!=65535;idx[valid]+=first-z['vertexStart']
  assert idx[valid].min()>=first and idx[valid].max()<first+len(v)
  q=bytearray(z['raw']);put('<I',q,4,g+(mat<<12)+(255<<24))
  if m is src and z['drawMode']==0xefff:put('<H',q,0,0xefdf)
  if mat==5:q[9]=dst['mesh_list'][34]['raw'][9]
  put('<II',q,12,first,0);put('<I',q,24,len(ib)//2)
  put('<BHHH',q,37,len(en),len(mesh)+1,int(idx[valid].min()),int(idx[valid].max()))
  mesh.append(q);env.extend(en);vb.extend(v.tobytes());ib.extend(idx.astype('<u2').tobytes())
 for i,z in enumerate(src['mesh_list']):
  if z['material']==2+h or z['group'] in (2,4,101,102):continue
  add(src,i,groups[z['group']],([0,0,2] if h else [0,2])[z['material']])
 # Only the original em025 sand ribbons. The extra horn, sand and
 # back chunks on em092 do not fit the two tusks or the narrower back.
 sand=40 if h else 23
 assert src['mesh_list'][sand]['material']==2+h
 add(src,sand,0,5)
 pos=len(sh)+len(mesh)*48+144*len(env)
 put('<H',sh,8,len(mesh));put('<4I',sh,12,len(vb)//28,len(ib)//2,0,len(vb))
 put('<3I',sh,52,pos,pos+len(vb),pos+len(vb)+len(ib));put('<I',sh,128,len(env))
 out=bytes(sh+b''.join(mesh)+b''.join(env)+vb+ib+bytes(4))
 m=tm.parse(out)
 assert m['bones']==42 and m['remap']==dst['remap'] and m['invbind']==dst['invbind']
 assert m['vertices']==sum(z['numVertices']for z in m['mesh_list'])
 return out
def make(h=False):
 from ground import build_floor
 link=HARC if h else JARC
 src=hall if h else jhen
 changes={33:skin(h)}
 changes.update(build_floor(changes[33],h))
 for bm,nm,out,sz in [(0,1,0,(512,1024)),(2,3,7,(1024,1024))]:
  t=tex.decode(nxtex(src[bm][2],False)).copy();n=tex.decode(nxtex(src[nm][2],False)).copy()
  mask=n.copy();mask[:,:,:3]=n[:,:,3:4];mask[:,:,3]=255;t[:,:,3]=255
  changes[out]=changes[out+2]=tex.encode_gu(t,'bc3')
  changes[out+1]=tex.encode_gu(mask,'bc3');changes[out+3]=tex.encode_gu(n,'bc5')
 changes[11]=changes[8]
 # The host uses a scrolling material. Keep the source's UVs and map,
 # with less opacity since GU lacks the original vertex fade.
 t=tex.decode(nxtex(src[4][2],False)).copy()
 t[:,:,3]=(t[:,:,3].astype(float)*0.52).round().astype('u1')
 changes[13]=tex.encode_gu(t,'bc3')
 t[:,:,:3]=t[:,:,3:4];t[:,:,3]=255
 changes[14]=tex.encode_gu(t,'bc3')
 changes[26]=dah[26][2].replace(b'em092_00',b'em092_13' if h else b'em092_12')
 for i in range(64,69):changes[i]=remap(dah[i][2],28,h)
 rows=[(own(k,h) if i in (*range(15),26,33,40,214,215,*range(64,69)) else k,t,changes.get(i,d)) for i,(k,t,d) in enumerate(dah)]
 assert link not in vs and link not in gs
 savearc(link,rows);icon(h)
 print(sum(u!=v for u,v in zip(dah,rows)),'changes of',len(rows),'entries')
if __name__=='__main__':make();make(True)
