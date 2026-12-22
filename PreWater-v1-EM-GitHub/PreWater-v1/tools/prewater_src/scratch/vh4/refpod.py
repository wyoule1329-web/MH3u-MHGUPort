from place import *
for key in ['05','08']:
 rows_=list(arc((gu/f'arc/stage/m{key}d/a00.arc').read_bytes()))
 for n,t,b in rows_:
  if t!=MRL:continue
  keys=mod.parse(next(data for j,typ,data in rows_ if j==n and typ==MOD))['material_names']
  texs=[f.cstr(b,40+76*i).split('\\')[-1]for i in range(f.u(b,12))]
  kmap={zlib.crc32(n.encode())^0xffffffff:n for n in keys}
  if 'a00d' not in n: continue
  for i in range(f.u(b,8)):
   w=struct.unpack_from('<15I',b,f.u(b,24)+60*i)
   desc=[struct.unpack_from('<III',b,w[13]+12*j)for j in range(w[6]&4095)]
   uses=[texs[v-1]for a,v,t in desc if a&15==3 and v]
   if not any(re.search(r'pod|box|camp|hako|hak|_R_|_B_',x,re.I)for x in uses)and not (w[7]&0x1000000 and i<10):continue
   print(key,kmap.get(w[1]),i,' '.join(hex(x)for x in w[2:8]),w[12],uses[:3])
