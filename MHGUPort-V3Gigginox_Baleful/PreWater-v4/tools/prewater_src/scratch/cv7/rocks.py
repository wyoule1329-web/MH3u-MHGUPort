from don import *
base=zipfile.ZipFile('Lucent-v5/build/MH3U-Port-Lucent-v5.zip')
old=lambda n:base.read(ROOT+NX+n)
def trackvalues(k):
 donor=next(b for n,t,b in arc(old('arc/stage/m32d/m32d.arc')) if n.endswith(f'm05a05d-k{k:02}') and t==gs.T_SDL)
 ss=gs.parse(donor)
 print('track',k)
 for e in ss['ents']:
  if e['times'] is None:continue
  print(e['name'],gs.values(ss,e))
def gu_stats():
 data=list(arc(old('loc/arc/stage/map_com/m32.arc')))
 for n,t,d in data:
  if t==0x2dd067f:print('kod',list(struct.iter_unpack('<4BH',d[8:])))
  if t!=sbc.T_SBC or not n.endswith('a05d-a-w00'):continue
  obj=sbc.parse(d)
  attr=np.frombuffer(obj['groups'],'<u4').reshape(-1,8)
  tri=np.frombuffer(obj['tris'],'<u2').reshape(-1,16)[:,6:10]
  v=np.frombuffer(obj['verts'],'<f4').reshape(-1,4)[:,:3]
  for pt in obj['parts']:
   _,_,j,k,o,r=pt['pairs'];a=pt['id']
   if a:
    for gr in np.unique(tri[j:j+k,3]):
     pts=v[o+tri[j:j+k][tri[j:j+k,3]==gr,:3]].reshape(-1,3)
     print(a,gr,len(pts),*(hex(i)for i in attr[gr,:5]),bounds(pts))
if __name__=='__main__':
 gu_stats();trackvalues(3)
 for n,t,b in stage(4):
  if t==gs.T_SDL and '-k' in n:
   print(n)
   for i,typ,parent,name,count,pos,st in list(sdl.tracks(b))[-32:]:
    if pos and count and name not in ('mInitPos','mInitVel','mInitRot','mpModel'):print(i,name,typ,count,struct.unpack_from('>3f'if typ==7 else '>f' if typ==5 else '>I',b,pos))
