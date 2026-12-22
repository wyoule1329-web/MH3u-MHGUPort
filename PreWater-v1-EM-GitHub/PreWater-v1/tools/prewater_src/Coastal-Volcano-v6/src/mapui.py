"""Atlas conversion. GU area records use a 128-unit coordinate system on a 256px texture."""
from fields import *
from PIL import ImageDraw
from scipy import ndimage as nd
from tower import TEX
# Native silhouettes in stage order (including the base camp).
WINDOWS=[(258,426,288,464),(174,404,236,459),(288,366,374,468),(276,312,315,380),
         (321,135,440,255),(195,225,306,303),(145,303,204,378),(78,126,210,261),
         (201,50,344,166),(124,8,192,59),(102,10,176,84)]
DIGITS=['111101101101111','010110010010010','111001111100111','111001111001111','101101111001001',
        '111100111001111','111100111101111','111001001001001','111101111101111','111101111001111']
def stamp(img,p,label):
    digits=str(label)
    width=16*len(digits)-4
    x,y=int(p[0])-width//2,int(p[1])-10
    dr=ImageDraw.Draw(img)
    if label==0:
        dr.polygon([(x-6,y+8),(x+6,y-4),(x+18,y+8),(x+16,y+8),(x+16,y+19),(x-4,y+19),(x-4,y+8)],fill="white",outline="#292624",width=2)
        dr.rectangle((x+3,y+10,x+9,y+18),fill="#292624")
        return
    for k in [2,0]:
        for j,s in enumerate(digits):
            for i,f in enumerate(DIGITS[int(s)]):
                if f=='0':continue
                u,v=x+16*j+i%3*4,y+i//3*4
                dr.rectangle((u-k,v-k,u+3+k,v+3+k),fill=(32,28,24,244) if k else (255,255,249,255))
def images():
    im=cafe_tex(next(b for n,t,b in cafe_arc(CAFE/'arc/ID/map/ID_map_11.arc') if n.endswith('td_map_m05d_ID')))
    mask=(np.ptp(im[:,:,:3],axis=2)>7)&(im[:,:,3]>155)
    labels,_=nd.label(mask)
    elf=ELF.read_bytes();edges=list(paths(elf))
    result=[];zoom=[]
    for a,(x,y,X,Y) in enumerate(WINDOWS):
        # Isolate land from the route markers, then retain the original border.
        chosen=np.bincount(labels[y:Y,x:X].ravel())[1:].argmax()+1
        land=nd.binary_fill_holes(labels==chosen)
        assert land.sum()>160
        # The full atlas stacks the Area 9 mining shelf on the edge of
        # Area 10. Show the shelf and ore ledges on Area 9’s zoom view.
        shelf=np.zeros_like(land)
        if a==10:
            import gather
            for b in gather.pop()[0][a]:
                px,py,pz=struct.unpack_from('<3f',b,4)
                u,v=np.rint((np.array(centers(elf)[a])+[px,pz])*480/50000+240).astype(int)
                shelf[v,u]=True
            shelf=nd.binary_dilation(shelf,iterations=6)
            land|=shelf
        img=np.zeros_like(im)
        img[nd.binary_dilation(land,iterations=4)]=[42,39,40,232]
        img[land]=im[land]
        img[shelf]=[142,53,49,255]
        size=round(max(X-x,Y-y)*1.40/2)*2
        cx,cy=(x+X)//2,(y+Y)//2
        orig=np.array(centers(elf)[a])*480/50000+240
        dx,dy=np.rint((orig-[cx,cy])*128/size).astype(int)
        zoom.append((20000*480/50000/size,dx,dy))
        sheet=Image.fromarray(img).crop((cx-size//2,cy-size//2,cx+size//2,cy+size//2)).resize((256,256),Image.Resampling.LANCZOS)
        used=[]
        for u,d,pos,r,h,to,yaw in edges:
            if u!=a:continue
            direct=np.array(pos)[::2]-np.array([0,0])
            # Project each trigger toward its closest edge. The one-way
            # summit drop uses its actual trigger as no return slot exists.
            v=direct/(np.linalg.norm(direct)+1e-7)
            p=direct-v*r
            p=(p*480/50000+orig-[cx,cy])*256/size+128
            p+=v*19
            p=np.clip(p,18,238)
            for near in used:
                if np.max(abs(near-p))<29:
                    p=np.clip(p+np.array([-v[1],v[0]])*38,18,238)
            used.append(p)
            stamp(sheet,p,DISPLAY[d])
        result.append(np.array(sheet))
    return zoom+zoom[:1],result+result[:1]+[resize(im[:480,:480],256,256)]
def hud(read,pics):
    out={}
    for lang in LANGS:
        for i,pic in enumerate(pics):
            if i<12:
                key=f'{lang}/arc/stage/mapUI/m32d/a{i:02}_ui_{lang}.arc'
                pat=f'HD_m05a{i:02}dn_BM_NOMIP'
            else:
                key=f'{lang}/arc/stage/map_com/m32_{lang}.arc'
                pat='HD_map_05dn_BM_NOMIP'
            entries=[];count=0
            for n,t,b in port.arc(read(key)):
                if t==TEX and n.endswith(pat):
                    b=encode(b,pic);count+=1
                entries.append((n,t,b))
            assert count==1,key
            out[NX+key.replace('m32','m42')]=pack(entries)
    return out
