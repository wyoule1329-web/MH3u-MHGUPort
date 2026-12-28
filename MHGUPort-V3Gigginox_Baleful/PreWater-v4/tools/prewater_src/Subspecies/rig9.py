from armor9 import *
import creatures as cr
def mesh9(m,h):
 key=f'em{h:03}_00'
 d,db,di,dbox,dp=cr.bone.sk(key)
 tags=list(map(int,db[:,0]));mod=equip.mod
 vb=bytearray();ib=bytearray();env=[];descs=[];nv=0;tri=0
 compiled=set()
 for tail in (False,True):
  b=next(b for n,t,b in mon(m)if t==MOD and n.startswith('enemy/') and n.endswith('_tail')==tail)
  head=struct.unpack_from('>4s4H13I',b)
  nb=head[2];ob,og,om,ox,ov,oi=head[-6:]
  bb=np.frombuffer(b,'u1',24*nb,ob).reshape(-1,24)
  inv=np.frombuffer(b,'>f4',16*nb,ob+88*nb).reshape(nb,16)
  box=struct.unpack_from('>8f',b,80)
  pos=box[:3]-inv[:,12:15]
  table=np.array([tags.index(int(i))for i in bb[:,0]])
  delta=dp[table]-pos
  if tail:assert np.max(abs(delta-delta[0]))<.01
  elif m==73:assert np.max(abs(delta))<.01
  pa=ob+152*nb+256;pal=[]
  while pa+28<=og:
   cnt=struct.unpack_from('>I',b,pa)[0];pal.append(np.frombuffer(b,'u1',cnt,pa+4));pa+=28
  for i in range(head[3]):
   r=struct.unpack_from('>HHIIIIIIIIBBHHHI',b,ox+48*i)
   g0=r[2]>>20;mat0=r[2]>>8&4095
   assert (r[3]>>8&255)==36
   shadow=r[0]==0xe4c0
   if tail:
    if g0 in (8,14):continue
    if m==73:group={0:102,9:109,10:10,100:102}[g0];mat=3
    else:group=101;mat=3
   elif m==73:
    group={1:101,7:6}.get(g0,g0);mat=[3,4,0][mat0]
    if g0==0 and r[0]==0xecd3:group=7;mat=0
    if g0==200:mat=2
   else:
    group={1:2,2:3,3:4,4:5,5:6,6:7,7:1,101:2,102:10,103:12}.get(g0,g0);mat=mat0
   compiled.add(group)
   a=np.frombuffer(b,'u1',r[1]*36,ov+r[4]*36+r[5]).reshape(-1,36)
   ix=np.frombuffer(b,'>u2',r[8],oi+2*r[7]).astype(int).reshape(-1,3)-r[4]
   assert ix.min()>=0 and ix.max()<len(a)
   picked,indices=np.unique(ix.ravel(),return_inverse=True);a=a[picked];ix=indices.reshape(-1,3)
   p=a[:,:12].copy().view('>f4')*inv[0,0]+box[:3]
   n=a[:,12:16].copy().view('i1');uv=a[:,16:24].copy().view('>f4');tan=a[:,28:32].copy().view('i1')
   w=a[:,[26,27,34,35]].astype(float);assert np.all(w.sum(1)>0)
   w/=w.sum(1,keepdims=True)
   ids=a[:,[24,25,32,33]].copy();ids[w==0]=0
   g=pal[r[11]][ids];gb=table[g]
   p=p+(delta[g]*w[:,:,None]).sum(1)
   norm=(p-dbox[:3])/di[0,0]
   assert np.isfinite(norm).all() and abs(norm).max()<=1.0001,(i,norm.min(0),norm.max(0))
   enc,weights=cr.encode_gu_vertices(norm,n,uv,gb,w,tan)
   enc[:,:6]=np.round(norm*32767).astype('<i2').view('u1').reshape(-1,6)
   e=cr.envelopes_for(p,gb,w)
   opts=1|(max(3,weights)<<3)|(28<<16)|(0x44<<24)
   descs.append(struct.pack('<HHIIIIIIIIBBHHHI',0xe4c0 if shadow else 0xefff,len(p),0xff000000|mat<<12|group,opts,nv,0,0x14d40022,len(ib)//2,4*len(ix)-1,0,0,len(e),len(descs)+1,nv,nv+len(p)-1,0))
   env.extend(e);vb.extend(enc.tobytes())
   ib.extend(np.column_stack((ix+nv,np.full(len(ix),65535))).astype('<u2').tobytes())
   nv+=len(p);tri+=len(ix)
 ox1=mod.parse(d)['offsets']['meshes']
 head=bytearray(d[:ox1]);struct.pack_into('<H',head,8,len(descs))
 struct.pack_into('<4I',head,12,nv,len(ib)//2,tri,len(vb))
 ov1=ox1+48*len(descs)+len(env)*144;oi1=ov1+len(vb)
 struct.pack_into('<III',head,52,ov1,oi1,oi1+len(ib));struct.pack_into('<I',head,128,len(env))
 result=bytes(head)+b''.join(descs+env)+vb+ib+bytes(4)
 assert mod.parse(result)['offsets']['ib']==oi1
 assert d[132:f.u(d,44)]==result[132:f.u(d,44)]
 required={o['パーツ番号']for n,t,b in stock(h) if t==0x7cd0e77e for o in xfs.walk(xfs.parse(b))if 'パーツ番号'in o}
 print(m,len(tags),'bones',nv,'vertices',tri,'faces',sorted(compiled),'missing',required-compiled)
 assert required<=compiled
 return result
if __name__=='__main__':
 for m,h,i,c in NEW.values():mesh9(m,h)
