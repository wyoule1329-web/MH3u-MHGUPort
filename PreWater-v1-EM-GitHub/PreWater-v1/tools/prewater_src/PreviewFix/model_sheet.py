"""Orthographic diagnostic views of the packaged primary component in bind pose."""
from release_preview import *
from PIL import ImageDraw,ImageFont
from validate_weapons import maskinfo
def render(raw,W,H):
 rows=list(arc(raw))
 n,d=next(iter(select(rows,MOD).items()))
 md=mod.parse(d);maps=maskinfo(select(rows,MRL)[n])
 shapes=[];coords=[]
 for mesh in md['mesh_list']:
  if mesh['group']!=0 or mesh['stride']!=28:continue
  start=md['offsets']['vb']+mesh['streamOff']+mesh['vertexStart']*28
  ox=np.ndarray((mesh['numVertices'],28),'u1',d,start)
  pos=ox[:,:6].copy().view('<i2').astype(float)/32767
  uv=ox[:,20:24].copy().view('<f2').astype(float)
  ix=np.frombuffer(md['ib'],'<u2',mesh['numIndices'],mesh['indexStart']*2)
  tri=ix[ix!=65535].astype(int).reshape(-1,3)-mesh['vertexStart']
  cut,threshold,refs,_=maps[crc(md['material_names'][mesh['material']])]
  img=teximg(select(rows,TEX)[refs[0x371dcdc3]])
  coords.append(pos);shapes.append((pos,uv,tri,img,threshold if cut else -1))
 vv=np.vstack(coords);center=vv.mean(0)
 _,_,rot=np.linalg.svd(vv-center,full_matrices=False)
 if rot[0,np.argmax(abs(rot[0]))]<0:rot[0]*=-1
 if rot[1,np.argmax(abs(rot[1]))]>0:rot[1]*=-1
 rot[2]=np.cross(rot[0],rot[1])
 th=-.135
 mat=np.array([[np.cos(th),-np.sin(th),0],[np.sin(th),np.cos(th),0],[0,0,1]])@rot
 vv=(vv-center)@mat.T
 scale=min((W-12)/np.ptp(vv[:,0]),(H-12)/np.ptp(vv[:,1]))
 offset=np.array([W/2,H/2,0])-(vv.max(0)+vv.min(0))*.5*scale
 depth=np.full((H,W),-np.inf);pixels=np.zeros((H,W,4),np.uint8)
 for pos,uv,tri,img,threshold in shapes:
  p=(pos-center)@mat.T*scale+offset
  for t in tri:
   (a,u,z0),(b,v,z1),(c,w,z2)=p[t]
   den=(v-w)*(a-c)+(c-b)*(u-w)
   if abs(den)<1e-7:continue
   j,i=np.mgrid[max(0,int(min(u,v,w))):min(H,int(max(u,v,w))+1),max(0,int(min(a,b,c))):min(W,int(max(a,b,c))+1)]
   aa=((v-w)*(i+.5-c)+(c-b)*(j+.5-w))/den
   bb=((w-u)*(i+.5-c)+(a-c)*(j+.5-w))/den
   weights=np.stack((aa,bb,1-aa-bb),axis=-1)
   z=weights@p[t,2];show=(weights.min(2)>=0)&(z>depth[j,i])
   if not show.any():continue
   x,y=np.floor(weights[show]@uv[t]*128).astype(int).T%128
   col=img[y,x].copy();ok=col[:,3].astype(int)>threshold
   yx=j[show][ok],i[show][ok]
   col[:,3]=255
   pixels[yx]=col[ok];depth[yx]=z[show][ok]
 return Image.fromarray(pixels)
def sheet():
 out=unpack()
 im=Image.new('RGB',(1440,1928),'#f4efe3')
 dr=ImageDraw.Draw(im)
 def label(x,y,txt,sz,color='#172b35',typeface='SansCondensed-Bold'):
  font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVu'+typeface+'.ttf',sz)
  dr.text((x,y),txt,font=font,fill=color,anchor='la')
 dr.rectangle((0,0,1440,165),fill='#122c38')
 label(52,21,'NO SWIM    /    MH3U  ×  MHGU                                            EQUIPMENT     01   —   17',19,'#f4b661','SansMono-Bold')
 label(50,59,'Smithy weapon reference',61,'#fbf4e6','Serif-Bold')
 types={0:'Great Sword',1:'Sword & Shield',3:'Lance',4:'Heavy Bowgun',6:'Light Bowgun',7:'Long Sword',8:'Switch Axe',9:'Gunlance',10:'Bow',11:'Dual Blades',12:'Hunting Horn'}
 rows=[]
 for k,ids,old,title in lucents():rows.append((k,SLOTS[k],title[0],'Lucent Nargacuga'))
 for k,m in [(4,147),(6,151),(4,148),(12,158),(6,152),(6,153)]:
  i=next(i for (j,i),(a,n)in plan().items() if j==k and a==m)
  rows.append((k,MOVED[k,m],strings()[k,i],{147:'Green Nargacuga',151:'Green Nargacuga',148:'Steel Uragaan',158:'Steel Uragaan',152:'Rust Duramboros',153:'Sand Barioth'}[m]))
 for idx,(k,m,name,species) in enumerate(rows):
  slot=(idx+1) if idx else 0
  x=50+slot%3*453;y=211+slot//3*265
  w=886 if not idx else 433
  dr.line((x,y,x+w,y),fill='#9f9d8d',width=2)
  label(x+2,y+10,'%02d   %s'%(idx+1,types[k].upper()),17,'#895128','SansMono-Bold')
  part=render(out[path(k,m)],w*2,292).resize((w,146),Image.Resampling.LANCZOS)
  im.paste(part,(x,y+37),part)
  label(x,y+181,name,29)
  label(x,y+218,species,19,'#3c585a','Sans')
 dr.line((50,1810,1390,1810),fill='#9f9d8d',width=2)
 label(50,1835,'Offline model views  /  Primary components shown at rest. In-game lighting and poses may differ.',21,'#3c585a','Sans')
 im.save('NoSwim-Weapon-Guide.jpg',quality=94,optimize=True)
 Path('NoSwim-Weapon-Guide.jpg').chmod(0o644)
 im.thumbnail((812,1084));im.save('/dev/shm/guide.png')
if __name__=='__main__':sheet()
