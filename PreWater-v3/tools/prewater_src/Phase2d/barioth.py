from hunts import *
from scipy.ndimage import binary_dilation
BODY='enemy/em042/em042_00/mod/em042_00'
TEXKEY='enemy/em042/em042_12/mod/em042_12_BM'
EFL=0x6d5ae854
PEL='effect/pel/em/em042_00u'
def verts(m,r):
 st=r['streamOff']+r['stride']*r['vertexStart']
 return np.frombuffer(m['vb'],'u1',r['stride']*r['numVertices'],st).reshape(-1,r['stride'])
def indices(m,r):
 return np.frombuffer(m['ib'],'<u2',r['numIndices'],r['indexStart']*2).astype(int)
def envelope(b,m,j):
 start=m['offsets']['meshes']+48*m['meshes']+144*sum(x['envelopes']for x in m['mesh_list'][:j])
 return b[start:start+144*m['mesh_list'][j]['envelopes']]
def triangles(i):
 t=np.lib.stride_tricks.sliding_window_view(i,3)
 return t[(t.max(1)<65535)&(t[:,0]!=t[:,1])&(t[:,0]!=t[:,2])&(t[:,1]!=t[:,2])]
def legs(b):
 stock=original(42)[BODY,MOD]
 assert b[80:128]==stock[80:128] and b[132:u(b,44)]==stock[132:u(stock,44)]
 m=mod.parse(b);g=mod.parse(stock)
 assert m['material_names']==g['material_names']
 desc=[];vb=bytearray();ib=bytearray();env=bytearray();nv=0;faces=0
 base={0:31,1:38,2:39}
 for j,old in enumerate(m['mesh_list']):
  k=base.get(j,j)
  src,z=(stock,g)if j in base else (b,m)
  r=z['mesh_list'][k]
  assert r['material']==old['material'] and r['group']==old['group']
  a=verts(z,r)
  i=indices(z,r);sel=i<65535
  i[sel]+=nv-r['vertexStart']
  assert i[sel].min()>=nv and i[sel].max()<nv+len(a)
  fields=list(struct.unpack('<HHIIIIIIIIBBHHHI',r['raw']))
  fields[4:6]=nv,len(vb)-nv*r['stride']
  fields[7]=len(ib)//2
  fields[12:15]=j+1,nv,nv+len(a)-1
  desc.append(struct.pack('<HHIIIIIIIIBBHHHI',*fields))
  env+=envelope(src,z,k)
  vb+=a.tobytes();nv+=len(a);ib+=i.astype('<u2').tobytes()+b'\xff\xff'
  faces+=len(triangles(i))
 head=bytearray(b[:m['offsets']['meshes']])
 struct.pack_into('<4I',head,12,nv,len(ib)//2,faces,len(vb))
 ov=len(head)+48*len(desc)+len(env);oi=ov+len(vb)
 struct.pack_into('<III',head,52,ov,oi,oi+len(ib))
 struct.pack_into('<I',head,128,len(env)//144)
 out=bytes(head)+b''.join(desc)+env+vb+ib+bytes(4)
 new=mod.parse(out)
 assert new['vbSize']==len(vb) and new['indices']==len(ib)//2
 for j,r in enumerate(new['mesh_list']):
  z=g if j in base else m
  ref=z['mesh_list'][base.get(j,j)]
  assert np.array_equal(verts(new,r),verts(z,ref))
  assert np.array_equal(triangles(indices(new,r))-r['vertexStart'],triangles(indices(z,ref))-ref['vertexStart'])
  assert envelope(out,new,j)==envelope(stock if j in base else b,z,base.get(j,j))
  if j in (1,2):
   def low(model,num):
    vv=verts(model,model['mesh_list'][num])
    return vv[:,:6].copy().view('<i2')[:,1].min()/32767*struct.unpack_from('<f',b,132+88*m['bones'])[0]+struct.unpack_from('<f',b,84)[0]
   print('Hind leg',j,'rest minimum Y before/after',round(low(m,j),1),round(low(new,j),1))
   assert 49<low(new,j)-low(m,j)<54
 return out
def legtexture(b):
 # Sample only the two new UV islands. Lift black/underfilled texels using
 # local GU detail, keeping the bright scales and Sand color elsewhere.
 from PIL import Image,ImageDraw
 m=mod.parse(original(42)[BODY,MOD])
 a=tex.decode(b).copy()
 native=tex.decode(original(42)[BODY+'_BM',TEX])
 mask=Image.new('1',(1024,1024));draw=ImageDraw.Draw(mask)
 for j in [38,39]:
  r=m['mesh_list'][j]
  uv=verts(m,r)[:,20:24].copy().view('<f2').astype(float)
  tri=triangles(indices(m,r))-r['vertexStart']
  for face in uv[tri]:
   if np.ptp(face,axis=0).max()<.25:draw.polygon([tuple(p)for p in face*1024],fill=1)
 sel=binary_dilation(np.asarray(mask),iterations=3)
 rgb=a[:,:,:3]
 new=np.clip(native[:,:,:3].max(2)[:,:,None]*[.68,.41,.17]+[19,11,5],0,255)
 fade=np.clip((56.-rgb.max(2).astype(float))/44,0,1)*sel
 rgb[:]=np.rint(rgb*(1.-fade[:,:,None])+fade[:,:,None]*new)
 encoded=encode(b,a)
 # Preserve untouched compressed blocks, including the specular channel.
 hdr=tex.parse(b);fmt=tex.FMT_GU[hdr['fmt']]
 layout=tex.gu_layout(1024,1024,hdr['mips'],fmt)
 out=bytearray(b)
 for j,(w,hg,bpp,bh,off,size)in enumerate(layout):
  st=len(b)-len(hdr['data'])+off
  old=tex.deswizzle(b[st:st+size],w,hg,bpp,bh).copy()
  changed=tex.deswizzle(encoded[st:st+size],w,hg,bpp,bh)
  y,x=np.where(fade>0)
  row,col=y//(4<<j),x//(4<<j)
  assert bpp==16
  old[row,col,8:]=changed[row,col,8:]
  out[st:st+size]=tex.swizzle(old,bpp,bh)
 decoded=tex.decode(bytes(out))
 before=tex.decode(b)
 assert np.array_equal(decoded[:,:,3],before[:,:,3])
 print('Repaired hind-leg UVs. Very dark pixels before/after',*[int(((im[:,:,:3].max(2)<10)&sel).sum())for im in (before,decoded)])
 assert ((decoded[:,:,:3].max(2)<10)&sel).sum()<.1*((before[:,:,:3].max(2)<10)&sel).sum()
 return bytes(out)
def warm(b):
 d=bytearray(b);colors=set()
 for w in {u(b,52+i*16)for i in range(h(b,16))}:
  if w&255 not in (0,19,20,2,5):continue
  p=48+(w>>8);colors.update([p+72,p+76]);off=h(b,p+66)
  if off:
   a=p+off
   for i in range(b[a]):colors.update([a+12*i+8,a+12*i+12])
 for i in colors:
  peak=max(b[i:i+3])
  d[i:i+3]=bytes([peak,round(.62*peak),round(.265*peak)])
 assert all(d[i]>=d[i+1]>=d[i+2] and d[i+3]==b[i+3]for i in colors)
 return bytes(d)
def sand():
 rows=items(SAND)
 # Resolve the unique motion PEL separately from the common ailment PEL.
 # Use private IDs for all the attack bursts and their trailing particles.
 peli=next(b for k,t,b in rows if k==PEL)
 paths={s.decode().replace(chr(92),'/') for s in re.findall(rb'effect[\\a-zA-Z0-9_]+',peli)}
 paths.discard('effect/cm/cm202_001')
 swaps={b'cm154_001':b'cm100_008',b'cm120_019':b'cm120_006'}
 assets={k.split('/')[-1].encode():mod.parse(b) for k,t,b in rows if t==MOD and k.startswith('effect/base/')}
 for a,b in swaps.items():
  assert sorted(r['group']for r in assets[a]['mesh_list'])==sorted(r['group']for r in assets[b]['mesh_list'])
 variants={};edits=Counter()
 for k,t,b in rows:
  if k not in paths or t!=EFL:continue
  new=k.replace('_00_','_12_') if '/em/'in k else k.replace('/cm/cm','/cm/sb')
  assert new!=k and len(new)==len(k)
  # Replace only the linked model in each relevant type-5 emitter.
  # Do not change its group selector, duration, parent or spawn timing.
  c=warm(b)
  for a,v in swaps.items():
   src=b'effect\\base\\'+a+b'\0';dst=b'effect\\base\\'+v+b'\0'
   edits[a]+=c.count(src)
   c=c.replace(src,dst)
   assert src not in c
  variants[k]=(new,t,c)
  peli=peli.replace(k.replace('/',chr(92)).encode(),new.replace('/',chr(92)).encode())
 assert len(variants)==15 and all(edits[a]>0 for a in swaps)
 print('Sand. Replaced',sum(edits.values()),'ice model references with matching four- and two-group dust models.')
 out=[];nhit=0
 for k,t,b in rows:
  if k==BODY and t==MOD:b=legs(b)
  if k==TEXKEY and t==TEX:b=legtexture(b)
  if k==PEL:
   out.extend(variants.values())
   out.append((PEL.replace('00u','12u'),t,peli))
   b=peli
  if k.startswith('shell/em/em042_12_')and t==DEF:
   b=b.replace(b'em042_00u',b'em042_12u')
   assert b'em042_12u' in b
  if k.startswith('shell/em/em042_') and b.startswith(b'HDS\0'):
   assert u(b,8)==1
   # Both the original lookup and the private definition are reachable
   # on cache misses. Preserve damage, size and timing, remove snow flags.
   d=bytearray(b);d[28:34]=bytes([1,0,0,0,0,0]);d[40:46]=bytes(6)
   b=bytes(d);nhit+=1
  if k.endswith('_attackdata'):
   assert all(h(b,p+12) in (0,1) and b[p+17]==0 for p in range(16,len(b),32))
  out.append((k,t,b))
 assert nhit==4
 known={k for k,t,b in out}
 assert len({(k,t)for k,t,b in out})==len(out)
 for s in re.findall(rb'effect[\\a-zA-Z0-9_]+',peli):assert s.decode().replace(chr(92),'/') in known,s
 print('Sand Barioth. Four projectile hit tables verified. Warm effect sequences',len(variants))
 raw=pack(out);assert list(arc(raw))==out
 return raw
if __name__=='__main__':sand()
