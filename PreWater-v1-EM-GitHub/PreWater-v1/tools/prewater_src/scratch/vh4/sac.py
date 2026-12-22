from show import *
from preview3 import render
from PIL import Image
from creatures import mesh
import inspect
rows=list(arc(v3(NX+'arc/enemy/em085_13.arc')))
def extract(j):
 data=inspect.getsource(mesh).replace('not in [0,2,100]',f'not in [0,{j},100]').replace('def mesh(', 'def variant(')
 exec(data,globals())
 b=variant(45)
 m=mod.parse(b)
 v=np.frombuffer(m['vb'],'u1',m['vertices']*28).reshape(-1,28)
 pos=v[:,:6].copy().view('<i2').astype(float)/32767*m['invbind'][0][0]+m['aabb'][:3]
 return [(n,t,b if t==MOD and n.startswith('enemy/') else d)for n,t,d in rows],pos
im=Image.new('RGB',(1200,320))
for k,j in enumerate([2,3,4]):
 a,p=extract(j)
 im.paste(render(a,(400,320),p,([224,-24,0],2.17)),(400*k,0))
im.save('scratch/vh4/sac.png')
