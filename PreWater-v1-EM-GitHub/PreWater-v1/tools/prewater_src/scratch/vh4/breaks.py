from show import *
from collections import Counter
def report(k):
 b=bone.sk(k)[0]
 cf=type(k)==int
 print(k)
 if cf:
  _,_,_,nm,nb,*_,ob,og,om,ox,ov,oi=struct.unpack_from('>4s4H13I',b)
  for i in range(nm):
   r=struct.unpack_from('>HHIIIIIIIIBBHHHI',b,ox+48*i)
   m=r[2]>>8&4095
   p=np.frombuffer(b,'u1',r[1]*36,ov+r[4]*36+r[5]).reshape(-1,36)[:,:12].copy().view('>f4')
   print(i,r[2]>>20,m,hex(r[0]),r[1],r[8],np.round(p.mean(0),2),r[11])
  print([b[om+128*i:om+128*i+128].split(b'\0')[0]for i in range(nb)])
 else:
  m=mod.parse(b)
  print(m['material_names'])
  print('groups',m['group_list'])
  for x in m['mesh_list']:
   print(x['group'],x['material'],hex(x['drawMode']),x['stride'],x['numVertices'],x['numIndices'])
 if k in ['em085_02','em047_00']:
  for n,t,b in mon(k):
   if n.startswith('enemy') and ('bui' in n or 'break' in n or 'damage' in n or 'kizu' in n or 'hakai' in n or 'parts' in n or 'dttune'in n or 'dmg'in n or t==MOD):print(n,hex(t),len(b))
if __name__=='__main__':
 for k in [45,'em085_02','em047_00',56]:report(k)
