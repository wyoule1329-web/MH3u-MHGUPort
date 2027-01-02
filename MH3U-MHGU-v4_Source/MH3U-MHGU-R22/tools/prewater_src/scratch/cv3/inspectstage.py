from files import *
from tower import *
from PIL import Image,ImageDraw
import tour,scene
def getground(st,a):
 n,t,b=next((n,t,b) for n,t,b in get(st) if n.endswith(f'a{a:02}d-a-g00'))
 s=sbc.parse(b);idx=np.frombuffer(s['tris'],'<u2').reshape(-1,16)
 g=np.frombuffer(s['groups'],'<u4').reshape(-1,8)
 return np.frombuffer(s['verts'],'<f4').reshape(-1,4)[idx[:,6:9],:3],idx[:,9],g
def summary():
 for i in (5,8):
  d=next(b[8:] for n,t,b in get(i,-1) if 'ase0' in n)
  print('Sound',i,*[','.join(str(int(k)) for k in d[j:j+25:5]) for j in range(0,len(d),25)])
 for st in [8,3]:
  print('Stage',st)
  for a in range(12 if st==8 else 11):
   tri,g,att=getground(st,a) if st==8 else geom(a)
   p=tri.mean(1);M=att[g,1]&255 if st==8 else att[g,2]
   out=[]
   for k,ct in Counter(map(int,M)).most_common():
    sel=M==k
    if ct<4:continue
    mi=np.round(np.percentile(p[sel,1],[5,50,95])/100,1).tolist()
    vals=Counter(map(int,att[g[sel],0]&65535))
    out.append(f'{k}({ct})y{mi}@'+str(vals.most_common(1)[0][0]))
   print(a,' '.join(out))
 for a,rows in tour.wildlife().items():
  for row in rows:
   if row[0]==0x1028:print('Urok',a,row[:5])
def sheet():
 imgs=[]
 for n,t,b in stage(0):
  if t!=TEX:continue
  if b[13] not in (11,12):print("extra",n,b[13]);continue
  im=Image.fromarray(cafe_tex(b));k=n.split('/')[-1].replace('m05a00d-t-','').removesuffix('_BM')
  imgs.append((k,im))
 imgs.sort(key=lambda x:x[0])
 sheet=Image.new('RGB',(7*144,((len(imgs)+6)//7)*93),'#202228')
 for i,(name,im) in enumerate(imgs):
  x=i%7*144;y=i//7*93
  sm=im.resize((141,72))
  sheet.paste(sm,(x,y),sm);ImageDraw.Draw(sheet).text((x+3,y+74),name[:23],font_size=11)
 sheet.save('scratch/cv3/camp.png')
 for j,(sky,nm,k,bl,p,n,uv,c,ix) in enumerate(scene.cafe_meshes(0,True)):
  t=k.split('/')[-1].replace('m05a00d-t-','').removesuffix('_BM')
  if np.linalg.norm(p,axis=1).max()<11000:continue
  print(j,t,nm[8:],bl,len(p),(np.percentile(np.linalg.norm(p,axis=1),[0,50,100])/100).astype(int),'y',(np.percentile(p[:,1],[0,100])/100).astype(int),'uv',np.ptp(uv,axis=0).round(2),'rgba',c.mean(axis=0).astype(int))
if __name__=='__main__':summary();sheet()
