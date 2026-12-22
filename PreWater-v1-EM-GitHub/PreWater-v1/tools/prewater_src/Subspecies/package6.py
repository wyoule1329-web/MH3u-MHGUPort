from check6 import *
from materials import crc
def finish():
 files=unpack()
 for n,b in files.items():
  if not '/weapon/'in n and not '/player/'in n:continue
  rows=list(arc(b));textures={k for k,t,bb in rows if t==TEX}
  for k,t,bb in rows:
   if t!=MRL:continue
   texnames={f.cstr(bb,40+76*i).replace('\\','/') for i in range(f.u(bb,12))}
   assert not texnames-textures,(k,texnames-textures)
   geometry=mod.parse(next(d for name,typ,d in rows if typ==MOD and name==k))
   mats={crc(name)for name in geometry['material_names']}
   material={f.u(bb,f.u(bb,24)+60*i+4)for i in range(f.u(bb,8))}
   assert not mats-material,(k,mats-material)
 for size,step in [('hd',144),('sd',72)]:
  path=NX+f'mhgu_de/micon_{size}.tex';before=np.array(tex.decode(live(path)));after=np.array(tex.decode(files[path]))
  mask=np.ones(before.shape[:2],bool)
  for cell in [42,43]:
   x,y=cell%7*step,cell//7*step
   mask[y:y+step,x:x+step]=False
   assert after[y:y+step,x:x+step,3].max()>150
  assert np.array_equal(before[mask],after[mask])
 print('All gear textures and shaders resolved. Previous atlas entries intact.')
 assert all(not k.startswith(NX+'loc/arc/stage')for k in files)
 listing=[*packs,'SteelGreen-Preview.png','SteelGreen-Guide.md']
 for n in listing:Path(n).chmod(0o644)
 sums=Path('SteelGreen-SHA256.txt');sums.write_text(''.join(sha256(Path(n).read_bytes()).hexdigest()+'  '+n+'\n'for n in listing));sums.chmod(0o644)
 print('Verified',len(files),'unique files in',len(packs),'packs')
if __name__=='__main__':finish()
