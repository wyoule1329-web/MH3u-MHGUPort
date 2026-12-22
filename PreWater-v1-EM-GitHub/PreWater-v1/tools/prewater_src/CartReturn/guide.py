"""Scaled route comparison. Lines trace collision sweeps, not game footage."""
from checkreturn import *
from PIL import Image,ImageFont,ImageDraw
S=2
im=Image.new('RGB',(1240*S,1152*S),'#0c171d')
d=ImageDraw.Draw(im)
amber='#ffca78'; mint='#6ae9c4';fg='#f1f6f5';sub='#b6c8c9'; card='#13242c'
def txt(x,y,msg,sz=18,c=fg,bold=False,anchor='la'):
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',sz*S)
 d.text((x*S,y*S),msg,fill=c,font=font,anchor=anchor)
def box(x,y,w,h,c,r=0):
 d.rounded_rectangle((x*S,y*S,(x+w)*S,(y+h)*S),radius=r*S,fill=c)
def ln(points,c,w=2):
 d.line([tuple(x*S for x in p)for p in points],fill=c,width=w*S)
def dot(p,r,c):
 x,y=p
 d.ellipse(((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S),fill=c)
def arrow(p,q,c,w=3):
 a=q-p
 v=a/np.linalg.norm(a);r=np.array([v[1],-v[0]])
 ln([p,q-v*4],c,w)
 d.polygon([tuple(z*S)for z in [q+v*2,q-v*14+r*8,q-v*14-r*8]],fill=c)
def packpanel(s,track,pose,m,idx):
 x0=44+idx%2*586;y0=182+idx//2*430
 box(x0,y0,566,411,card,13)
 txt(x0+22,y0+16,s.name,23,fg,True)
 txt(x0+544,y0+22,'%.0f°'%(pose[-1]*360/65536),18,mint,True,'ra')
 x,y,z,r=pose
 p=np.array([x,z])
 old=np.array(s.ff[:3:2])
 leg=np.linalg.norm(track[-1]-p)
 ends=np.array([old-axis(s.ff[-1])*leg/2,old+axis(s.ff[-1])*leg])
 scene=np.vstack([s.boxes,ends,track[0],track[-1],np.array(ROUTE[:1])if s.i==42 else p])
 scale=min(446/(np.ptp(scene[:,0])+350),242/(np.ptp(scene[:,1])+350))
 mid=(scene.max(0)+scene.min(0))*.5
 def at(xz):return [x0+283,y0+204]+(xz-mid)*[scale,-scale]
 box(x0+15,y0+58,536,292,'#0d1c23',6)
 for xx in range(x0+51,x0+535,42):ln([(xx,y0+60),(xx,y0+348)],'#172a33',1)
 for yy in range(y0+78,y0+340,42):ln([(x0+17,yy),(x0+549,yy)],'#172a33',1)
 a,b=at(track[0]),at(track[-1])
 linew=round(136.69*scale)
 ln([a,b],'#1d504b',2*linew)
 for u in [a,b]:dot(u,linew,'#1d504b')
 a0,b0=map(at,ends)
 for j in range(0,27,2):
  ln([a0+(b0-a0)*j/28,a0+(b0-a0)*(j+1.1)/28],amber,2)
 arrow(b0+(a0-b0)*.08,b0,amber,2)
 if np.linalg.norm(old-p)>2:dot(at(old),6,amber);dot(at(old),3,card)
 arrow(a,b,mint,4)
 dot(at(p),11,mint);dot(at(p),7,card);dot(at(p),3,mint)
 for rec in s.pts:
  if rec[4] not in (1,2):continue
  xp,yp=at(np.array(rec[1:4:2]))
  color='#56aeff'if rec[4]==1 else '#fb7472'
  box(xp-14,yp-11,28,22,'#0b1820',4)
  box(xp-11,yp-8,22,16,color,2)
  ln([(xp-11,yp-2),(xp+11,yp-2)],'#0d1d2b',2)
  box(xp-2,yp-3,4,6,'#f5e9cc',1)
 if s.i==42:
  xp,yp=at(np.array(ROUTE[0]));dot((xp,yp),5,'#cdb3ff');txt(xp+10,yp-10,'Courier',13,'#e1d3ff',True)
 txt(x0+22,y0+369,'Closest box marker',16,sub)
 txt(x0+544,y0+366,'%.0f units'%m[:,4].min(),19,fg,True,'ra')
txt(44,27,'MH3U PORT     /     CAMP RETURNS     /     V5',16,amber,True)
txt(42,61,'Faint return paths',38,fg,True)
ln([(46,141),(90,141)],mint,4);dot((68,141),8,mint);dot((68,141),4,card)
txt(105,129,'V5 arrival and test path',18)
for i in range(3):ln([(385+i*16,141),(395+i*16,141)],amber)
txt(445,129,'V4 heading',18)
box(655,133,18,16,'#56aeff',2);txt(683,129,'Supply',18)
box(834,133,18,16,'#fb7472',2);txt(863,129,'Delivery',18)
txt(1193,129,'+Z up',17,sub,False,'ra')
for j,entry in enumerate(sites()):packpanel(*entry,j)
txt(44,1063,'Offline clearance check',18,fg,True)
txt(44,1096,'The arrows cover one run cycle behind each arrival and two ahead. Each camp is scaled separately.',18,sub)
im=im.resize((1240,1152),Image.Resampling.LANCZOS)
im.save('CampReturns-Paths.png')
