from magma import *
for a in range(4,12):
 rows=get(a);s=gs.parse(lights(rows))
 print(a, ' '.join(n[:5]+str(np.round(gs.values(s,tr['mColor'])[0][:3],2).tolist()) for i,n,_,tr in gs.objects(s) if n in ['ColorFog','s2-InfiniteLight','AmbientLight','DiffuseLight','EM01-InfiniteLight','PL01-InfiniteLight']),flush=True)
 for n,i,nm,path,w,b,an in mats(rows):
  if not an:continue
  lib=next(raw for nn,tt,raw in rows if nn==n and tt==MRL)
  paths=[lib[o+12:o+76].split(b'\0')[0].decode().replace('\\','/') for o in range(*struct.unpack_from('<2I',lib,20),76)]
  if not paths:continue
  slots=[paths[struct.unpack_from('<I',b,j+4)[0]-1].split('/')[-1] for j in range(0,216,12) if b[j]&15==3 and 1<=struct.unpack_from('<I',b,j+4)[0]<=len(paths)]
  print(' ',n[-3:],i,w[2],hex(w[3])[:4],len(an),slots,flush=True)
