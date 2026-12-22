from inspect6 import *
def scan(u,prefix=''):
 if isinstance(u,int):rows=stage(u); endian='>'
 else:rows=list(arc(u.read_bytes()));endian='<'
 for name,t,d in rows:
  if t!=tower.MOD or not prefix in name:continue
  if endian=='>':
   magic,ver,nb,nm,ma,nv,ni,ne,vbs,nt,ng,sk,ob,og,om,ox,ov,oi=struct.unpack_from('>4s4H13I',d)
   names=[d[om+i*128:om+i*128+128].split(b'\0')[0].decode() for i in range(ma)]
   print('3U mesh',name, nm, names[:3])
   for i in range(min(nm,4)):
    m=struct.unpack_from('>HHIIIIIIIIBBHHHI',d,ox+i*48)
    st=m[3]>>8&255
    print('fmt',hex(m[6]),'m',m,'stride',st,'stream',vbs/nv)
    stride=int(vbs/nv)
    if stride>11:
     v=np.frombuffer(d,'u1',m[1]*stride,ov+m[5]+stride*m[4]).reshape(-1,stride)
     print('pos',ranges(v[:,:12].copy().view('>f4')),'color',ranges(v[:,-4:]))
  else:
   ob=mod.parse(d)
   if name.endswith('d'):
    print(u.stem,len(ob['mesh_list']),[n for n in ob['material_names'] if any(w in n.lower() for w in ('water','river','sea','mizu','izu','sui','wave','umi'))][:4])
   if ('sui' in name or 'water' in name): print('other',name)
def stats():
 for s in ('m05','m08'):
  for n,t,b in arc(Path(f'scratch/gu/nativeNX/loc/arc/stage/map_com/{s}.arc').read_bytes()):
   if not n.endswith('g00') or 'shell' in n:continue
   c=sbc.parse(b)
   attr=np.frombuffer(c['groups'],'<u4').reshape(-1,8)
   i=np.frombuffer(c['tris'],'<u2').reshape(-1,16)[:,6:10]
   vs=np.frombuffer(c['verts'],'<f4').reshape(-1,4)[:,:3]
   print(s,n.split('/')[-1],[(hex(k[0]&65535),hex(k[1]),str(k[2]),round(v.min()),round(v.max()))for j,k in enumerate(attr) if len(v:=vs[i[i[:,3]==j,:3],1]) and (k[1]&255>12 or k[0]&65535 not in(0,4,0x7b) or v.max()-v.min()<3 or k[1]&0xff000000!=0x01000000)][:10])
if __name__=='__main__':
 scan(6,'suimen')
 for u in sorted(Path('scratch/gu/nativeNX/arc/stage/m05d').glob('a*.arc')):scan(u)
 stats()
