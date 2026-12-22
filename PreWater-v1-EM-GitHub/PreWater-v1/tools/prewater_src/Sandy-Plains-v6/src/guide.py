"""Static offline field guide from the same POP and IPL data as the build."""
from release import *
import gather,catalogue,base64,io,json
def graphic(im,fmt='PNG'):
    f=io.BytesIO();im.save(f,format=fmt,quality=88)
    return 'data:image/'+fmt.lower()+';base64,'+base64.b64encode(f.getvalue()).decode()
def main():
    elf=ELF.read_bytes()
    items=catalogue.itemnames()
    fm,rm=gather.pools(elf)
    def pool(table,k):
        o,c=struct.unpack_from('<II',table[1],8*k)
        return ' · '.join(f'{items[it]} {w}%' for w,cnt,it in (struct.unpack_from('<BBH',table[1],o+4*j) for j in range(c)))
    def node(k,m):
        if k==2:return 'Mining'
        if k==3:return 'Bugs'
        return {0:'Egg nest',1:'Berries',2:'Berries',3:'Plants',4:'Plants',5:'Mushrooms',6:'Mushrooms',7:'Bones',8:'Bones'}[m]
    fs,rs=gather.pop()
    zh,images=mapui.images()
    info=[]
    for i in range(12):
        a=DISPLAY.index(i);data=[]
        for b in fs[a]:
            name=node(b[30],b[31]) if b[0]!=21 else 'Rare finds'
            data.append([name,'Fixed',pool(fm,b[0])])
        for locs,opts in rs[a]:
            name=node(opts[0][4],opts[0][5])
            data.append([name,f'{len(locs)} possible spots','<br>'.join(f'<b>{e[0]}% roll</b> · '+pool(rm,e[1]) for e in opts)])
        x,y,X,Y=mapui.WINDOWS[a]
        from collections import Counter
        placed=Counter(dict(tour.SPECIES.values())[e[0]] for e in tour.wildlife().get(a,[]))
        mobs=' · '.join(f'{name} × {total}' for name,total in placed.items()) or 'No small monsters placed'
        if i in (8,9,10):mobs+=' · Hot area, bring a Cool Drink'
        edges=sorted(DISPLAY[d] for u,d,*_ in paths(elf) if u==a)
        info.append(dict(x=(x+X)/9.6,y=(y+Y)/9.6,edges=edges,items=data,mobs=mobs,art=graphic(Image.fromarray(images[a]))))
    im=cafe_tex(next(b for n,t,b in cafe_arc(CAFE/'arc/ID/map/ID_map_06.arc') if n.endswith('td_map_m02d_ID')))
    page=Path(__file__).with_name('guide.template').read_text().replace('@DATA@',json.dumps(info,ensure_ascii=False)).replace('@WHOLE@',graphic(Image.fromarray(im[:480,:480])))
    import huntroutes,extras,roster
    with zipfile.ZipFile(sys.argv[2]) as base:
        from port import arc
        extras.hydrate(list(arc(base.read(ROOT+NX+'loc/arc/stage/map_com/m32.arc'))))
    hunters=[]
    for q,(m,_,_,_,star,fee,money,_) in sorted(hunts.SPEC.items(),key=lambda x:x[1][4]):
        tr=huntroutes.transitions(m)
        name,title=roster.TITLE[m][:2] if m in roster.TITLE else (hunts.NAMES[0][[1,6,58].index(m)],hunts.EN[[1,6,58].index(m)][0])
        hunters.append(dict(q=q,star=star-10,fee=fee,z=money,start=DISPLAY[roster.SPAWN[m][0]],
                            title=title,name=name,source="MH3U" if m<100 else "Adapted Dunes",
                            meal=DISPLAY[roster.MEAL[m]],rest=DISPLAY[roster.SLEEP[m]],
                            routes={DISPLAY[a]:{'other' if k==None else 'first' if k==255 else str(DISPLAY[k]):[(w,DISPLAY[z]) for w,z in opts] for k,opts in cases.items()} for a,cases in tr.items()}))
    page=page.replace('@HUNTS@',json.dumps(hunters))
    for e in ['a','04','07','11','3to2','3to4','lake','05','10']:
        page=page.replace('@pic'+e+'@',graphic(Image.open('scratch/sp5/v'+e+'.png'),'JPEG'))
    (Path(sys.argv[1])/'SandyPlainsV5-Guide.html').write_text(page)
if __name__=='__main__':main()
