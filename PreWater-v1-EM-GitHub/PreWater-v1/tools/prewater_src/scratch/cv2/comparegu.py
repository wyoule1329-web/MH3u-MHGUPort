from magma import *
for a in [6,9,7,10,8]:
 rows=get(a)
 model=mod.parse(next(b for n,t,b in rows if t==MOD and n.endswith('d')))
 print('Area',a)
 for n,i,nm,path,w,b,an in mats(rows):
  if not n.endswith('d') or not an or w[2]!=608:continue
  meshes=[m for m in model['mesh_list'] if model['material_names'][m['material']]==nm]
  if not meshes:continue
  m=meshes[0]
  st=m['stride'];v=np.frombuffer(model['vb'],'u1',st*m['numVertices'],m['streamOff']+m['vertexStart']*st).reshape(-1,st)
  pt=v[:,:12].copy().view('<f4')
  print(i,hex(m['fmt']),st,len(v),np.ptp(pt,axis=0).round().astype(int),np.ptp(v[:,16:20].copy().view('<f2'),axis=0).astype(float).round(1),v[:,-4:].mean(0).round().astype(int))
 if a in [6,7,9]:
  s=gs.parse(lights(rows))
  for _,name,_,tr in gs.objects(s):
   if name in ['s2-PointLight','s2-InfiniteLight','ColorFog','AmbientLight','HazeFilter']:
    print(name,{k:np.round(gs.values(s,v)[0],3).tolist() for k,v in tr.items() if k in ('mPos','mColor','mStart','mEnd','mDensity','mRange','mRadius','Draw','mIntensity')})
