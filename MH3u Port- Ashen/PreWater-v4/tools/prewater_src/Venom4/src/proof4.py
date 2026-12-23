"""Render static views from the update, never a substitute for a console test."""
from check4 import *
from PIL import Image,ImageDraw,ImageFont
import subprocess,sys
out=Path('Venom4/build')
def studio():
    import preview3 as pr
    rows,_,pts,*_=pr.read_actor(UPDATE)
    for g in (1,11):
        im=pr.render(rows,(488,278),pts,([218,-24,0],2.23),show=(0,g))
        im.save(out/f'g{g}.png')
    for num in (541,542,543,544):
        for gender in ('m','f'):
            composite=Image.new('RGB',(242,320),(24,34,45))
            for item in ('leg','wst'):
                path=NX+f'arc/player/com/{gender}/{num}/{item}.arc'
                part=pr.render(list(arc(fetch(path))),composite.size,view=([0,-45,0],2.43))
                composite.paste(part,mask=Image.fromarray((np.asarray(part)!=[24,34,45]).any(axis=2)))
            composite.save(out/f'{gender}{num}.png')
def views():
    import compare as c
    scene=c.load(0,fetch(CAMP))
    for j,(p,y,pi) in enumerate([((-475,205,-52),88,-.29),((-985,212,125),278,-.27),((-705,433,573),54,-.58)]):
        im=c.render(scene,p,y,pi,(488,270) if j!=2 else (984,388))
        im.save(out/f'camp{j}.png')
if __name__=='__main__':
    if sys.argv[1:] == ['camp']:views()
    else:studio()

def page():
    im=Image.new('RGB',(1064,2064),'#101921')
    d=ImageDraw.Draw(im)
    def txt(x,y,t,size=18,fill='#dae4e8',bold=False,anchor='la'):
        font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if bold else '')+'.ttf',size)
        d.text((x,y),t,font=font,fill=fill,anchor=anchor)
    def insert(n,x,y):im.paste(Image.open(out/(n+'.png')),(x,y))
    amber='#ffbc68'
    txt(40,26,'VENOM HUNTS    /    V4                                        OFFLINE MODEL CHECK',17,amber,True)
    txt(38,62,'Coastal Volcano camp',34,'white',True)
    insert('camp2',40,120)
    # Project the spawn read directly from the archive in the wide view.
    data=next(b for n,t,b in arc(fetch(COM))if (n,t)==(PRIVATE,CAT))
    p=np.array(struct.unpack_from('<3f',data,30))-[-705,433,573]
    a=np.radians(54)
    fw=np.array([np.sin(a),-.58,-np.cos(a)])
    fw/=np.linalg.norm(fw)
    right=np.cross(fw,[0,1,0]);right/=np.linalg.norm(right)
    x=round(532+590.4*(p@right)/(p@fw))
    y=round(314-590.4*(p@np.cross(right,fw))/(p@fw))
    d.ellipse((x-33,y-12,x+33,y+12),outline=amber,width=3)
    d.line([(x,y),(x+90,y-95),(x+115,y-95)],width=3,fill=amber)
    d.rounded_rectangle((x+115,y-118,x+359,y-73),7,fill='#101921')
    txt(x+131,y-108,'Item-return cat',20,amber,True)
    insert('camp0',40,518);insert('camp1',536,518)
    txt(40,804,'The ring marks the courier’s starting point. Only the camp scenery is rendered.',18)
    txt(40,860,'Great Wroggi',28,'white',True)
    insert('g1',40,909);insert('g11',536,909)
    txt(40,1203,'Intact poison sac',18,amber,True)
    txt(536,1203,'Torn poison sac',18,amber,True)
    txt(40,1257,'Waist and leg alignment',28,'white',True)
    for i,title in enumerate(['Wroggi X  ·  Blade','Wroggi X  ·  Gun','Ludroth Z  ·  Blade','Ludroth Z  ·  Gun']):
        xx=40+248*i
        txt(xx+120,1307,title,18,amber,True,'ma')
        for k,gender in enumerate('mf'):insert(gender+str(541+i),xx,1346+326*k)
    txt(40,2013,'Male and female rest poses. In-game motion, lighting and interactions still need a playtest.',17)
    im.save('VenomHuntsV4-Preview.jpg',quality=93,subsampling=0)
    im.thumbnail((536,1040));im.save(out/'overview.png')
if __name__=='__main__' and sys.argv[1:]==['sheet']:page()
