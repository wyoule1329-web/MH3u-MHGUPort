from code9 import *
import creatures as cr
for m,h,idx,c in [NEW[RUST]]:
 b,bb,inv,box,pos=cr.bone.sk(m)
 d,db,di,dbox,dp=cr.bone.sk(f'em{h:03}_00')
 print(m,len(bb),len(db),np.all(bb[:,0]==db[:,0]),'delta',np.abs(dp-pos).max(),box[:3],dbox[:3],inv[0,0],di[0,0])
 ox,ov,oi=struct.unpack_from('>3I',b,52)
 om=struct.unpack_from('>I',b,48)[0]
 print([b[i:i+128].split(b'\0')[0]for i in range(om,ox,128)])
 print('source',[(r[2]>>20,(r[2]>>8)&4095,(r[3]>>8)&255,r[1])for i in range(struct.unpack_from('>H',b,8)[0])for r in [struct.unpack_from('>HHIIIIIIIIBBHHHI',b,ox+48*i)]])
 z=equip.mod.parse(d)
 print('native',[(x['group'],x['material'])for x in z['mesh_list']])
