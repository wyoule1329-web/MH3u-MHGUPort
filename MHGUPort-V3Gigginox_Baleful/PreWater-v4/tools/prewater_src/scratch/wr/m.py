from dataw import *
import forge as f, volcanic as v
def info(m):
 b=next(b for n,t,b in mon(m) if t==MOD)
 if type(m)==int:
  _,ver,nb,nm,ma,nv,ni,ne,vbs,nt,ng,sk,ob,og,om,ox,ov,oi=struct.unpack_from('>4s4H13I',b)
  print(m,'bones',nb,list(b[ob:ob+24*nb:24]),'groups',struct.unpack_from('>I',b,og),[struct.unpack_from('>I',b,og+32*i)[0] for i in range(ng)])
  fmt=set()
  for i in range(nm):
   a=struct.unpack_from('>HHIIIIIIIIBBHHHI',b,ox+i*48)
   if a[6] not in fmt:print(a[:14],b[ov+a[5]+a[4]*(a[3]>>8&255):][:40].hex())
   fmt.add(a[6])
 else:
  o=mod.parse(b);print(m,o['bones'],[x['index']for x in o['bone_list']],[g[0]for g in o['group_list']],o['material_names'])
  print(Counter((hex(r['fmt']),r['stride'],r['weights']) for r in o['mesh_list']))
if __name__=='__main__':
 for m in (45,48,56,'em016_00','ems011_00','em085_02','em047_00'):info(m)
 print('wroggi',v.links(45),v.transitions(45))
 print('pl',v.links(56))
