from check6 import *
from preview3 import ctx,prog,gl,strip_triangles,Rotation,Image,ImageDraw,ImageFont
from materials import crc
def drawmesh(archives,w,h,angles,monst=False):
 groups=[];images={}
 for rows in archives:
  images.update({n:b for n,t,b in rows if t==TEX})
  name,md=next((n,b)for n,t,b in rows if t==MOD and not n.startswith('effect'))
  geo=mod.parse(md)
  mat=next(b for n,t,b in rows if t==MRL and n==name)
  slots={}
  for i in range(f.u(mat,8)):
   r=struct.unpack_from('<15I',mat,f.u(mat,24)+60*i)
   if not monst:
    tx=next(f.u(mat,a+4)for a in range(r[13],r[13]+12*(r[6]&4095),12)if f.u(mat,a)==0x371dcdc3)
    path=f.cstr(mat,40+(tx-1)*76).replace('\\','/')
    slots[r[1]]=path,(r[7]>>8&255)/255 if r[7]&0x1000000 else 0
  for x in geo['mesh_list']:
   st=x['stride'];vs=x['vertexStart']
   if monst:
    if st<32 or x['group']>=100:continue
    if name.endswith('045_00')and x['group'] in (2,5,6,8,11):continue
    if name.endswith('037_00')and x['group']in(2,10,12,16,17):continue
    path=name+'_BM';cut=.45 if 'XfBA'in geo['material_names'][x['material']] else 0.
   elif st!=28 or x['group']!=0:continue
   else:path,cut=slots[crc(geo['material_names'][x['material']])]
   v=np.frombuffer(geo['vb'],'u1',st*x['numVertices'],x['streamOff']+st*vs).reshape(-1,st)
   p=v[:,:6].copy().view('<i2').astype(float)/32767*geo['invbind'][0][0]+geo['aabb'][:3]
   uv=v[:,(-4 if monst else 20):None if monst else 24].copy().view('<f2')
   p=p@Rotation.from_euler('yx',angles,degrees=True).as_matrix().T
   ix=np.array(strip_triangles(geo['ib'],x['indexStart'],x['numIndices'])).ravel()-vs
   if len(ix):groups.append((np.c_[p,uv][ix],path,cut))
 allp=np.vstack([g[:,:3]for g,_,_ in groups]);center=(allp.min(0)+allp.max(0))*.5
 zoom=.93*min([w,h]/np.ptp(allp,axis=0)[:2])
 fb=ctx.simple_framebuffer((w*2,h*2));fb.use();fb.clear(24/255,34/255,45/255,1.)
 cache={}
 for g,path,cut in groups:
  g[:,:3]=(g[:,:3]-center)*[2*zoom/w,2*zoom/h,-1.85/max(np.ptp(allp,axis=0)[2],1)]
  if path not in cache:
   pic=np.array(tex.decode(images[path]));img=ctx.texture((pic.shape[1],pic.shape[0]),4,pic.tobytes());img.build_mipmaps();cache[path]=img
  cache[path].use()
  buf=ctx.buffer(g.astype('f').tobytes());va=ctx.simple_vertex_array(prog,buf,'pos','texcoord')
  prog['cutoff']=cut;prog['gain']=1.32 if monst else 1.1
  va.render(gl.TRIANGLES);va.release();buf.release()
 for img in cache.values():img.release()
 out=Image.frombytes('RGB',(w*2,h*2),fb.read(components=3)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
 fb.release();return out.resize((w,h),Image.Resampling.LANCZOS)
def preview():
 data=unpack()
 pic=Image.new('RGB',(1360,965),'#0E161E');p=ImageDraw.Draw(pic)
 def text(x,y,s,size,color='white',bold=False):
  font='/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if bold else '')+'.ttf'
  p.text((x,y),s,font=ImageFont.truetype(font,size),fill=color)
 sheet=np.asarray(tex.decode(data[NX+'mhgu_de/micon_hd.tex']))
 text(30,20,'MH3U   /   Subspecies hunts',34,bold=True)
 text(878,33,'Offline models   •   Colors and poses may vary in game',17,'#acbfca')
 for j,(q,(m,h,idx,cell))in enumerate(FAMILIES.items()):
  xx=30+660*j;col=['#92dcea','#bcdc78'][j]
  sx,sy=144*(cell%7),144*(cell//7)
  im=Image.fromarray(sheet[sy:sy+144,sx:sx+144]).resize((72,72),Image.Resampling.LANCZOS)
  pic.paste(im,(xx,92),im)
  text(xx+90,89,['Steel Uragaan','Green Nargacuga'][j],29,col,True)
  text(xx+90,132,['G3   /   Coastal Volcano     •     A Stench of Steel','G2   /   Deserted Island     •     A Shadow in the Leaves'][j],20)
  pic.paste(drawmesh([list(arc(data[actorfile(h)]))],636,285,[(-51 if j==0 else 43),22],True),(xx,186))
  text(xx,492,['Uragaan Z','Nargacuga Z'][j],25,col,True)
  for k,(g,sex)in enumerate([(0,'m'),(0,'f'),(1,'m'),(1,'f')]):
   gear=[list(arc(data[NX+f'arc/player/com/{sex}/{535+2*j+g}/{part}.arc']))for part in equip.PART]
   pic.paste(drawmesh(gear,156,230,[16,5]),(xx+160*k,541))
  text(xx,785,'Blademaster',17,'#acbfca',True);text(xx+320,785,'Gunner',17,'#acbfca',True)
  text(xx,844,['Uragantuan Hammer   •   Chrome Waltz','Midnight Aeternum   •   Depths of Midnight'][j],19)
  text(xx,878,['Steel Daedalops   •   Meltrovone','Midnight Farflight   •   Midnight Blackwings'][j],19)
  text(xx,912,['Gigant Cannon','End of Night   •   Sinister Midnight   •   Squallhawk'][j],19)
 pic.save('SteelGreen-Preview.png')
if __name__=='__main__':preview()
