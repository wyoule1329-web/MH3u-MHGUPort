from inspectslots import *
LUCENT={0:(19,43),1:(23,41),3:(61,51),4:(45,30),6:(59,31),7:(20,35),8:(12,34),9:(13,27),10:(76,35),11:(62,38),12:(14,29)}
def source_for(k):
 num,cid=LUCENT[k]
 elf=ELF.read_bytes()
 offset=equip.ptable(elf,0xf02d5c+4*k);step=100 if k in (4,6,10)else 28
 assert cid==struct.unpack_from('>H',elf,offset+step*num)[0]
 return armor.eq.weapon(k,cid)
def getrows(k):
 name=source_for(k)
 if (CAFE/name).exists():return crows(name)
 eq=armor.eq
 from tempfile import TemporaryDirectory
 with TemporaryDirectory(dir='/dev/shm')as tmp:
  p=Path(tmp)/'donor.arc'
  p.write_bytes(eq.subprocess.check_output(['scratch/wua',eq.wua,eq.lst[name]]))
  return list(cafe_arc(p))
def native_w(k,m):
 p=gu/f'arc/weapon/w{k:02}/{m:03}.arc'
 return list(arc(p.read_bytes()))
if __name__=='__main__':
 for k,idx,model,labels in lucents():
  cf=getrows(k);don=native_w(k,model)
  print(k,labels[0], 'TEX',[(n.split('/')[-1],cafe_tex(b).shape[0]) for n,t,b in cf if t==TEX])
  for n,b in select(cf,MOD).items():
   name=n.split('/')[-1][:-3]
   new=mod.parse(equip.le(b));d=next((mod.parse(v)for j,v in select(don,MOD).items() if j.split('/')[-1][:-3]==name),None)
   print('  ',n.split('/')[-1],new['bones'],d and d['bones'],new['material_names'])
   for w,c,l,bl in mats(select(cf,MRL)[n],True):
    if w[1] not in [crc(a) for a in new['material_names']]:continue
    if w[0]!=0x5fb0ebe4:print(hex(w[0]),hex(w[7]),hex(w[1]), [(hex(t),v)for a,v,t in c])
