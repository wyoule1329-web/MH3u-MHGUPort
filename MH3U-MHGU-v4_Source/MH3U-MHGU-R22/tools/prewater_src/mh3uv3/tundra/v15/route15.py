"""Draw the two physical approaches from the packaged collision and entry records."""
from check14 import *
from drop15 import rim,SPANS,item,outward
from PIL import Image, ImageDraw, ImageFont
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.ndimage import gaussian_filter1d
from functools import lru_cache

def route(grid,mask,a,b):
    ids=np.full(mask.shape,-1,int)
    ids[mask]=np.arange(mask.sum())
    dist=distance_transform_edt(mask)*grid.step
    edges=[]
    for dz,dx in ((0,1),(1,0),(1,1),(-1,1)):
        z,x=np.nonzero(mask)
        ok=(z+dz>=0)&(z+dz<mask.shape[0])&(x+dx<mask.shape[1])
        z=z[ok];x=x[ok]
        ii=(z,x);jj=(z+dz,x+dx)
        ok=mask[jj]&(abs(grid.y[jj]-grid.y[ii])<1.1*grid.step)
        if dx and dz:ok&=mask[z,x+dx]&mask[z+dz,x]
        costs=np.hypot(dz,dx)*(1+1.8*np.exp(-np.minimum(dist[ii],dist[jj])/230))
        edges.append((ids[ii][ok],ids[jj][ok],costs[ok]))
    u,v,w=(np.concatenate(k)for k in zip(*edges))
    mat=coo_matrix((w,(u,v)),shape=(mask.sum(),)*2).tocsr()
    track=np.stack([grid.x[mask],grid.z[mask]],1)
    def closest(p):return np.argmin(np.linalg.norm(track-p[::2],axis=1))
    i=closest(a);j=closest(b)
    costs,back=dijkstra(mat,directed=False,indices=i,return_predecessors=True)
    assert np.isfinite(costs[j])
    path=[j]
    while path[-1]!=i:path.append(back[path[-1]])
    q=track[path[::-1]]
    curve=gaussian_filter1d(q,4,axis=0,mode='nearest')
    xx=np.rint((curve[:,0]-grid.x[0,0])/grid.step).astype(int)
    zz=np.rint((curve[:,1]-grid.z[0,0])/grid.step).astype(int)
    return curve if np.all(mask[zz,xx]) else q
def draw(archive,dest):
    low,lm,high,hm,wall0,f,land=climb(archive)
    S=2
    im=Image.new('RGB',(S*1030,S*884),'#0e1c28');p=ImageDraw.Draw(im)
    def rect(x,y,x2,y2,c,r=0):p.rounded_rectangle([x*S,y*S,x2*S,y2*S],radius=S*r,fill=c)
    @lru_cache(None)
    def font(size,bold):
        return ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-'+('Bold'if bold else 'Regular')+'.ttf',size*S)
    ice='#edf8fc';gray='#a0bbc9';blue='#76cbfc';mint='#50e3c3';sun='#ffcb62'
    def text(x,y,s,size,color=ice,b=True,anchor='lm'):
        p.text((x*S,y*S),s,font=font(size,b),fill=color,anchor=anchor)
    def pt(a):return np.array([319+float(a[0])*.059,489+float(a[1])*.059])
    def line(v,col,w):p.line([tuple(np.rint(a*S).astype(int))for a in v],fill=col,width=w*S,joint='curve')
    def dot(q,r,fill):p.ellipse([*(S*(q-r)),*(S*(q+r))],fill=fill)
    text(36,35,'TUNDRA    /    AREA 7',16,mint)
    text(36,81,'Climb up and jump down',39)
    text(991,73,'v15   •   Route guide',16,gray,True,'rm')
    rect(31,123,619,854,'#172c3a',18)
    for x in range(83,612,59):rect(x,138,x+.5,839,'#1f3746')
    for y in range(135,843,59):rect(46,y,604,y+.5,'#1f3746')
    for grid,mask,shade,edge in [(low,lm,'#305876','#528db4'),(high,hm,'#216058','#3fc6aa')]:
        dz=grid.step*.059*S
        raw=Image.fromarray((mask*255).astype('u1')).resize((round(mask.shape[1]*dz),round(mask.shape[0]*dz)))
        x,y=(pt((grid.x[0,0],grid.z[0,0]))*S-dz/2).round().astype(int)
        from PIL.ImageFilter import MaxFilter
        im.paste(edge,(x,y,x+raw.width,y+raw.height),raw.filter(MaxFilter(7)))
        im.paste(shade,(x,y,x+raw.width,y+raw.height),raw)
    spot=pt(wall0[::2])
    for a,col in [(4,blue),(5,ice)]:
        q=np.array(land[a,7][:3])
        path=route(low,lm,q,wall0-190*f)
        coords=[pt(v) for v in path]+[spot]
        line(coords,'#101d29',8);line(coords,col,4)
        origin=pt(q[::2])
        dot(origin,19,'#0e1c28');dot(origin,16,col)
        text(*origin,str(a),20,'#102231',True,'mm')
    rim7=rim(item(rows(archive),'g')[1])
    orange='#ff9765'
    for span in SPANS:
        coords=[pt(rim7[j][0][::2])for j in span]+[pt(rim7[span[-1]][1][::2])]
        line(coords,'#0c2230',9);line(coords,orange,5)
        a,b=rim7[span[len(span)//2]]
        q=pt(((a+b)/2)[::2]);d=outward(a,b)[::2];side=np.array([-d[1],d[0]])
        end=q+30*d
        for w,col in [(7,'#0c2230'),(3,orange)]:
            line([q+6*d,end],col,w)
            line([end-9*d-8*side,end,end-9*d+8*side],col,w)
    top=pt([1200,1950])
    for y in range(8):line([spot+(top-spot)*v for v in ((y+.15)/9,(y+.62)/9)],mint,4)
    dot(spot,17,'#0c2230');dot(spot,13,sun);dot(spot,6,'#0c2230')
    rect(spot[0]+22,spot[1]-17,spot[0]+112,spot[1]+16,'#0e1c28',8)
    text(spot[0]+67,spot[1],'CLIMB',16,sun,True,'mm')
    text(*top,'Upper ledge',18,ice,True,'mm')
    text(655,164,'Getting to the ledge',25)
    for y,n,col,lines in [
      (236,'4',blue,['Follow the blue route around the','left side of the ledge, then turn','right along its base.']),
      (387,'5',ice,['Follow the white route down the','passage and bear right on the','map as it opens up.'])]:
        c=np.array([673,y])
        dot(c,17,col);text(*c,n,19,'#102231',True,'mm')
        text(707,y,'From Area '+n,21,col)
        for j,s in enumerate(lines):text(656,y+38+26*j,s,18,ice,False)
    rect(650,521,1000,718,'#233744',14)
    text(670,552,'Jump down',22,orange)
    for j,s in enumerate(['Climb at the gold marker. On top,','turn back toward the lower floor.','Run off the orange edge just left','of the marker, or use one of the','three drops along the left side.']):text(670,586+j*25,s,17,ice,False)
    text(658,758,'Reading the map',17,gray)
    for j,s in enumerate(['Green marks the upper floor. Blue marks','the lower floor. Arrows show the direction','of each drop in the patch geometry.']):text(658,785+j*21,s,16,gray,False)
    im.resize((1030,884),Image.Resampling.LANCZOS).save(dest)
if __name__=='__main__':draw(get_map(sys.argv[1]),sys.argv[2])
