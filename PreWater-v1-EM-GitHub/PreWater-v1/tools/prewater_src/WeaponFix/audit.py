from wbase import *
def problems(rows):
 errors=[]
 lib=select(rows,MRL);textures=select(rows,TEX)
 for k,data in select(rows,MOD).items():
  if k not in lib:
   errors.append(('library',k));continue
  m=mod.parse(data)
  need={crc(m['material_names'][x['material']]) for x in m['mesh_list']}
  for w,cmds,labels,_ in mats(lib[k]):
   if w[1] not in need:continue
   need.remove(w[1])
   for a,v,tag in cmds:
    if a&15!=3 or not v:continue
    if v>=len(labels)or labels[v] not in textures:errors.append(('texture',labels[v]if v<len(labels)else v))
  if need:errors.append(('material',str(need)))
 return errors
if __name__=='__main__':
 issues=Counter();mf=defaultdict(list);env=defaultdict(set)
 for path in cat['files']:
  if '/arc/weapon/' not in path:continue
  r=arows(path)
  for k,b in select(r,TEX).items():
   if 'common/'in k:env[k].add(zlib.crc32(b))
  for k,b in select(r,MOD).items():
   for name in names(b):mf[name].append(path)
  errs=problems(r)
  if errs:issues.update(k for k,v in errs);print(path,errs[:2])
 print(issues,'env',[(k,len(v))for k,v in env.items()if len(v)>1])
 print('collisions',sum(len(v)>1 for v in mf.values()),'horn',mf['XfBA_E0__m00_hue001_env_'])
