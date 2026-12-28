from magma import *
for a in [4,5,6,7,8,9,10,11]:
 rows=get(a)
 s=gs.parse(lights(rows))
 print(a,'stg?',b'stage' in lights(rows),[(name,len(t['mColor']['times'])) for _,name,_,t in gs.objects(s) if 'Light' in name and 'mColor' in t and 'PL' not in name and 'EM' not in name][:14])
 if a not in (4,6,8,9):continue
 for n,i,nm,path,w,b,an in mats(rows):
  if not an or not ((a==4 and i in [2,7]) or (a==6 and i in [0,1,2,23]) or (a==8 and i==0) or (a==9 and i in [12,13,33])):continue
  g=mod.parse(next(c for j,t,c in rows if j==n and t==MOD))
  meshes=[m for m in g['mesh_list'] if g['material_names'][m['material']]==nm]
  print(' ',n[-3:],i,nm,path.split('/')[-1],hex(w[7]),len(an), (meshes[0]['stride'],meshes[0]['alpha']) if meshes else None)
  if meshes:
   m=meshes[0];st=m['stride']
   if st==24:
    v=np.frombuffer(g['vb'],'u1',st*(m['maxV']-m['minV']+1),m['minV']*st).reshape(-1,st)
    pt=v[:,:12].copy().view('<f4')
    print(' ',np.ptp(pt,axis=0).round().astype(int),np.ptp(v[:,16:20].copy().view('<f2'),axis=0).astype(float).round(1),v[:,20:24].mean(0).round().astype(int))
  if len(an)==92:print(' ',struct.unpack_from('<4I',an),np.frombuffer(an[16:],'<f4').round(3).tolist()[-9:])
