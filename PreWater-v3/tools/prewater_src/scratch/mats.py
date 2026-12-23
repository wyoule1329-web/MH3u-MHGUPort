from arena import *
def mat3(a):
 d=resource(stage(a),MRL)
 _,ver,nm,nt,_,to,mo=struct.unpack_from('>4s6I',d)
 names={mrl.name_hash(n):k for n,k,*_ in read3(a)}
 tpaths=[d[o+12:o+76].split(b'\0')[0].decode() for o in range(to,mo,76)]
 for i in range(nm):
  w=struct.unpack_from('>15I',d,mo+60*i)
  block=d[w[13]:w[13]+w[2]]
  refs=[]
  for j in range(0,len(block)-11,12):
   a,v,k=struct.unpack_from('>3I',block,j)
   if a==v==k==0:break
   if a>>28==3 and 0<v<=nt:refs.append(tpaths[v-1].split('\\')[-1][8:])
  yield names.get(w[1],-1),w,refs,block
def matg(a):
 d=resource(tower(a),MRL)
 mrl._REC[34]={}
 m=mrl.read(d)
 names={mrl.name_hash(n):n for n in mod.parse(resource(tower(a),MOD))['material_names']}
 for i,x in enumerate(m['mats']):
  w=x['words']
  yield i,names.get(x['name']),w,[(j,m['textures'][v-1][1].split('\\')[-1]) for j,(_,t,v) in enumerate(x['params']) if t==3 and v]
if __name__=='__main__':
 seen={}
 for i,w,r,b in mat3(1):
  if i<1:print(w,b[:48].hex())
  k=w[3:6]
  if k not in seen:seen[k]=len(seen)
  print(i,seen[k],r)
 for i,n,w,r in matg(1):
  print(i,n,*['%x'%x for x in w[3:6]],w[2],w[12],r)
