from inspect6 import *
def mat(s,e):
 rows=stage(6) if s==0 else list(arc(Path('scratch/gu/nativeNX/arc/stage/'+s+'.arc').read_bytes()))
 for n,t,d in rows:
  if t!=tower.MRL or s==0 and 'suimen' not in n:continue
  md=next(b for k,x,b in rows if n==k and x==tower.MOD)
  if s:
   ob=mod.parse(md);names=ob['material_names']
  else:
   ma=struct.unpack_from('>H',md,10)[0]
   om=struct.unpack_from('>I',md,44)[0]
   names=[md[om+i*128:om+i*128+128].split(b'\0')[0].decode() for i in range(ma)]
  _,_,nm,nt,_,to,mo=struct.unpack_from(e+'4s6I',d)
  paths=[d[o+12:o+76].split(b'\0')[0].decode().replace('\\','/')for o in range(to,mo,76)]
  for i in range(nm):
   w=struct.unpack_from(e+'15I',d,mo+60*i)
   an=d[w[14]:w[14]+w[12]]
   block=d[w[13]:w[13]+w[2]]
   name=next((key for key in names if tower.namehash(key)==w[1]),'?')
   tex=[paths[y-1].split('/')[-1] for x,y,z in struct.iter_unpack(e+'III',block[:len(block)//12*12]) if x>>28==3 and 0<y<=nt]
   if s:
    pts=[]
    for m in ob['mesh_list']:
     if names[m['material']]!=name:continue
     st=m['stride']
     if st<12:continue
     v=np.frombuffer(ob['vb'],'u1',st*m['numVertices'],m['streamOff']+m['vertexStart']*st).reshape(-1,st)
     p=v[:,:12].copy().view('<f4')
     pts.extend(p)
    if not len(pts):continue
    p=np.array(pts)
    if (np.ptp(p[:,1])>170 or abs(np.median(p[:,1])+(560 if s[:3]=='m05' else 0))>80) and not len(an):continue
    print(s,n.split('/')[-1],i,name,w[2],hex(w[3]),tex,len(an),list(struct.unpack_from('<3I',an))if an else [],ranges(p))
   else:
    print('3u',i,name,w[2],hex(w[3]),tex,len(an),list(struct.unpack_from('>3I',an))if an else [],struct.unpack_from('>9I',block) if not tex else '')
   if an:(Path('scratch/cv6')/('anim'+str(s).replace('/','-')+'-'+str(i))).write_bytes(an)
if __name__=='__main__':
 mat(0,'>')
 mat('m08d/a00','<')
 mat('m05d/a03','<')
