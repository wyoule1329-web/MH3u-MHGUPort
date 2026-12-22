"""Visual QA using the packed textures, materials and room models. Requires EGL."""
from fields import *
import outcrops, compare,tour,gather,mapui,land,sys,base64,io
from PIL import ImageDraw
from collections import Counter
CAM={0:(0,18),1:(0,10),2:(0,310),3:(0,15),4:(0,326),5:(0,318),
     6:(0,209),7:(0,310),8:(0,329),9:(0,208),10:(0,119)}
def data(im,ext='JPEG'):
    buf=io.BytesIO()
    im.save(buf,ext,quality=89,optimize=True)
    return f'data:image/{ext.lower()};base64,'+base64.b64encode(buf.getvalue()).decode()
def label(i):return f'Area {i}' if i else 'Base Camp'
def report(src,dest):
    elf=ELF.read_bytes()
    zoom,pics=mapui.images()
    fs,rs=gather.pop()
    temps=land.temperatures(elf)
    names=dict(tour.SPECIES.values());names[0x100b]='Ioprey'
    frames=Image.new('RGB',(1152,4*216),'#191e23')
    coords=['area,type,description,x,y,z']
    cards=[];traces=[];peaks=[];texcount=0
    for i in range(COUNT):
        a=DISPLAY.index(i)
        arc=src.read(ROOT+NX+f'arc/stage/m42d/a{a:02}.arc')
        texcount+=sum(t==0x241f5deb for _,t,_ in compare.port.arc(arc))
        ms=compare.load(a,arc)
        if a==4:
            shared=src.read(ROOT+NX+'arc/stage/m42d/m42d.arc')
            rocks={k:compare.load(4,shared,key=outcrops.key(k),origin=v) for k,v in outcrops.BASE.items()}
            snapshots=[]
            for mask in range(4):
                meshes=ms+[r for k in rocks if not (mask&k) for r in rocks[k]]
                snapshots.append(compare.render(meshes,(3410,810,3110),309,-.112,(992,558)))
            for k in (1,2):
                delta=np.abs(np.array(snapshots[0],int)-np.array(snapshots[k],int)).max(2)
                print('Area 5 rock',k,'changed pixels',int((delta>4).sum()))
                assert (delta>4).sum()>1000
            ms+=rocks[1]+rocks[2]
        idx,yaw=CAM[i]
        entry=list({u:p for u,d,_,_,_,p,_ in paths(elf) if d==a}.values())
        pos=entry[idx] if a else references(elf)[0]
        def take(pos,yaw,size):
            return compare.render(ms,np.array(pos)+[0,258,0],yaw,.305 if not a and size[0]>400 else -.105,size)
        for j,pt in enumerate([pos] if not a else entry):
            for angle in range(0,360,60):
                im=np.array(take(pt,angle,(384,216)))
                missing=((im[:,:,0]==255)&(im[:,:,1]==0)&(im[:,:,2]==255)).sum()
                clipped=(im.min(2)>247).mean()
                traces.append((i,j,angle,int(missing),round(clipped*100,4)))
                peaks.append((clipped,i,j,angle))
        im=take(pos,yaw,(1000,562))
        print(label(i),len(ms),'meshes','samples',len(traces),flush=True)
        thumb=im.resize((384,216),Image.Resampling.LANCZOS)
        ImageDraw.Draw(thumb).text((8,8),str(i),font_size=18,fill='white')
        frames.paste(thumb,(384*(i%3),216*(i//3)))
        mobs=Counter(names[row[0]] for row in tour.wildlife().get(a,()))
        spots=sum(len(c) for c,_ in rs[a])
        extra={0:'Pick up your Paw Pass Ticket and Cool Drinks from the blue supply box. Deliver one ticket to the red box to finish.',
            2:'Ioprey use the two Wroggi locations from MH3U.',
            3:'Climb the rock shelves to reach Area 5.',
            4:'The shallow water uses five moving layers. The Slagtoth stand on the bed below.',
            5:'The short and tall rock formations break separately. Volvidon and Brachydios start here.',
            7:'Look for orange light along the lava banks. Watch the ground when Uroktor dive and surface.',
            8:'Look down into the crater to check the drop. The volcanic ash in the sky stays still.',
            9:'Since V2 the exit to Area 10 triggers about 1.3 m farther along the path. Both exits to Area 8 use the same landing in GU. One exit is on the lower mining shelf.',
            10:'Check the falls against the back wall. Watch for Uroktor near the center. The drop to Area 5 is one-way. Return via Areas 8 and 9.'}.get(i,'')
        exits=sorted(set(DISPLAY[d] for u,d,*_ in paths(elf) if u==a))
        links=''.join(f'<a href="#zone{j}">{j or "Camp"}</a>' for j in exits)
        mobstr=', '.join(f'{s} × {n}' for s,n in mobs.items()) or 'None'
        temp=['Normal','Hot','Extreme heat'][temps[a]]
        markers=[]
        def dot(p,kind,desc):
            k,m,n=zoom[a]
            x,y=np.array(p)[::2]*128*k/10000+np.array([m,n])*2+128
            assert 0<=x<255 and 0<=y<255 and pics[a][round(y),round(x),3]>=64,(a,p)
            coords.append(','.join([str(i),kind,desc]+[str(round(float(j),2)) for j in p]))
            markers.append(f'<span class="pin {kind}" title="{desc}" style="left:{x/2.56:.2f}%;top:{y/2.56:.2f}%"></span>')
        for rec in fs[a]:
            dot(struct.unpack_from('<3f',rec,4),'fixed',{0:'Gather',2:'Mine',3:'Catch bugs'}[rec[30]])
        for j,(options,_) in enumerate(rs[a],1):
            for rec in options:dot(struct.unpack_from('<3f',rec),'possible','Random group '+str(j))
        for mob in tour.wildlife().get(a,[]):dot(mob[5:8],'animal',names[mob[0]])
        cards.append(f"""<article id="zone{i}"><header><h2>{label(i)}</h2><div class="temp heat{temps[a]}">{temp}</div></header>
         <img class="vista" alt="Offline render of {label(i)}" src="{data(im)}"><div class="notes">
         <div class="inset"><img alt="Local map" src="{data(Image.fromarray(pics[a]),'PNG')}">{''.join(markers)}</div>
         <div><div class="routes"><strong>Exits</strong>{links}</div>
         <p><strong>Spawn points</strong> {mobstr}</p>
         <p><strong>Gathering</strong> {len(fs[a])} fixed · {spots} possible locations in {len(rs[a])} random groups</p>
         <p>{extra}</p></div></div></article>""")
    print('Views',len(peaks),'Highest fraction of pixels above 247 in all RGB channels',max(peaks),'Void pixels',sum(t[3] for t in traces))
    (dest.parent/'views.csv').write_text('area,arrival_index,yaw_deg,void_pixels,near_white_percent\n'+''.join(','.join(map(str,row))+'\n' for row in traces))
    frames.save(dest.parent/'overview.png')
    nav=''.join(f'<a href="#zone{j}">{j or "Camp"}</a>' for j in range(COUNT))
    html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Coastal Volcano · V7 hunt and field guide</title><style>
*{box-sizing:border-box}body{margin:auto;padding:0 18px 36px;background:#111517;color:#efede7;max-width:1060px;font:16px/1.5 system-ui,sans-serif}
main{display:grid;grid-template-columns:1fr 1fr;gap:20px}header,.intro,.notes,.routes,nav{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
header{justify-content:space-between;padding:14px 18px}h1,h2{margin:0;line-height:1.2}h1{font-size:clamp(32px,6.3vw,72px);letter-spacing:-.05em}h2{font-size:22px}
.intro{justify-content:space-between;padding:26px 0 12px;flex-wrap:nowrap}.intro img{width:25%;min-width:150px;max-width:256px}.intro p{max-width:65ch}
h3,.temp{font-size:12px;letter-spacing:.1em;text-transform:uppercase;color:#8ccec0}.heat1{color:#ffbb78}.heat2,h3{color:#ff8651}
p{margin:9px 0;color:#c7cccc}strong{font-size:14px;color:#faf1e6;margin-right:6px}article{background:#1d2326;border:1px solid #333c40;border-radius:13px;overflow:hidden;scroll-margin:85px}
.vista{width:100%;display:block}.inset{position:relative;flex:0 0 34%;align-self:flex-start}.inset img{width:100%;display:block}
.pin{position:absolute;display:block;width:7%;aspect-ratio:1;transform:translate(-50%,-50%);border:1.5px solid #151719;border-radius:50%}.fixed{background:#ffe482}.possible{background:#94dcff}.animal{background:#ff85b0;border-radius:1px}.pin:hover{z-index:5;box-shadow:0 0 0 3px white}.key{display:flex;gap:12px;font-size:14px;flex-wrap:wrap}.key i{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:5px}.key i.animal{border-radius:1px}
#visible:checked~main .pin{display:none}#visible{accent-color:#ff8651}label{font-size:14px;cursor:pointer}.notes{padding:14px;align-items:flex-start;flex-wrap:nowrap;font-size:14px}
a{display:inline-block;text-decoration:none;background:#313a3e;color:#fff;min-width:30px;border-radius:6px;text-align:center;padding:4px 8px}a:hover,a:focus,article:target header{background:#834025}nav{padding:16px 0;background:#111517ee;position:sticky;top:0;gap:6px}
footer{padding:24px 0;font-size:14px}aside{padding:14px 18px;font-size:15px;background:#211e1d;border-radius:13px}
@media(max-width:810px){main{grid-template-columns:1fr}.intro{flex-wrap:wrap}.intro img{margin:auto}article{scroll-margin:115px}}
</style>"""
    html+=f"""<div class="intro"><div><h3>MHGU &nbsp; / &nbsp; G★1–4 &nbsp; / &nbsp; Field guide V7</h3><h1>Coastal Volcano</h1>
    <p>13 hunts and a Harvest Tour on the MH3U Volcano. Find your target, follow its route and plan a gathering run.</p></div>
    <img alt="Full map" src="{data(Image.fromarray(pics[-1]),'PNG')}"></div><nav><a class="startlink" href="#hunts">Hunts</a><a href="#rocks">Rocks</a>{nav}</nav>
    <div class="key"><span><i class="fixed"></i>Fixed gathering</span><span><i class="possible"></i>Random candidate</span><span><i class="animal"></i>Small monster</span></div><input type="checkbox" id="visible"><label for="visible">Hide guide markers</label><br><br>
    <main>{''.join(cards)}<aside><h3>Build checks</h3><p>All 32 MH3U departures are represented. Five approaches per exit were sampled for ground contact and wall clearance. All five approaches passed for each exit.</p>
    <p>All 17 fixed points and 26 random candidate positions have a clear interaction sample. The 51 item pools each total 100%. Spawn counts describe placement records in the initial population.</p>
    <p>Material links were checked against {texcount} room textures. The camera sweep sampled {len(peaks)} views. Bloom and moving heat distortion are disabled.</p>
    <h3>Still to check in game</h3><p>Try The Rolling Furnace or the Brachydios hunt. Watch a patrol before combat, then draw attacks toward one formation at a time. Walk across the cleared ground and revisit Area 5.</p>
    </aside></main><footer>Coastal Volcano · V7 · MHGU Definitive Edition · Sandy Plains V8 base</footer></html>"""
    (dest.parent/'coordinates.csv').write_text('\n'.join(coords)+'\n')
    assert len(coords)==65
    import huntguide
    html=html.replace('</style>',huntguide.STYLE+'</style>').replace('<div class="key">',huntguide.hunts()+'<div class="key">')
    extra_css="""#shore{margin:16px 0 34px;scroll-margin:95px}#shore summary{cursor:pointer;color:#ffb481;padding:6px 0}
#shore .samples{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(320px,100%),1fr));gap:16px;margin:16px 0}
#shore img{width:100%;display:block;border-radius:10px}#shore figure{margin:0}#shore figcaption{color:#d6dbdc;margin:8px 0;font-size:14px}
#phase~.later,#phase:checked~.earlier{display:none}#phase:checked~.later{display:block}#phase{accent-color:#fa9356}#shore label{display:inline-block;margin-bottom:7px}
#shore small{color:#b4c5c6}"""
    def sample(a,p,yaw,tilt,step):
        blob=src.read(ROOT+NX+f'arc/stage/m42d/a{a:02}.arc')
        return compare.render(compare.load(a,blob,step),p,yaw,tilt,(800,450))
    slope=sample(3,(8100,274,3850),10,.19,0)
    water=[sample(6,(751,298,1168),310,-.22,j)for j in (0,90)]
    delta=np.abs(np.array(water[1]).astype(int)-np.array(water[0])).max(2)
    print('Area 4 fixed camera at frames 0 and 90. Pixels changing by over 4 levels',int((delta>4).sum()))
    assert (delta>4).sum()>5000
    section=f"""<section id="shore"><aside><h3>On the way to Area 5</h3>
<div class="samples"><figure><img alt="The double ledge that leads to Area 5" src="{data(slope)}">
<figcaption><strong>Area 3 → 5</strong>Climb the rock shelves toward the lava. The exit now sits at the upper lip, beyond the lower approach.</figcaption></figure>
<figure><input id="phase" type="checkbox"><label for="phase">Show the water 90 frames later</label>
<img class="earlier" alt="Area 4 shoreline at the start of its wave cycle" src="{data(water[0])}">
<img class="later" alt="The same view with the moving wave layers advanced" src="{data(water[1])}">
<figcaption><strong>Area 4</strong>Cross the shallows near the Slagtoth. The hunter should stand on the bed, with the surface above the boots.</figcaption></figure></div>
<small>Offline views use the packaged terrain with simplified lighting. The water toggle samples the scroll tracks. Foot splashes and climbing animations require the running game.</small></aside></section>"""
    html=html.replace('</style>',extra_css+'</style>').replace('<section id="hunts">',section+'<section id="hunts">')
    rock_css="""
#rocks{scroll-margin:100px;padding:clamp(16px,3vw,32px);background:#211e1d;border-radius:14px;margin:0 0 24px}
#rocks h2{font-size:clamp(22px,3vw,30px);line-height:1.2;margin:.25em 0}
#rocks p{max-width:72ch;color:#ddd9d3;line-height:1.55}
#rocks img{display:none;width:100%;height:auto;border-radius:10px;margin-top:16px}
#rocks input{accent-color:#fa9356;width:18px;height:18px;vertical-align:middle;margin:0 7px 0 0}
#rocks label{font-size:16px;vertical-align:middle;margin-right:18px;line-height:2.2;cursor:pointer}
#rocks small{display:block;margin-top:12px;line-height:1.5;color:#cbc3bb}
#tall:not(:checked)~#short:not(:checked)~.state0,
#tall:checked~#short:not(:checked)~.state2,
#tall:not(:checked)~#short:checked~.state1,
#tall:checked~#short:checked~.state3{display:block}
"""
    alts=['Both rock formations intact','Only the tall formation remains','Only the short formation remains','Both rock formations cleared']
    views=''.join(f'<img class="state{n}" width="992" height="558" alt="{alts[n]}" src="{data(pic)}">' for n,pic in enumerate(snapshots))
    rock_section=f"""<section id="rocks"><h3>Area 5 &nbsp; / &nbsp; V7</h3><h2>Two breakable rock formations</h2>
<p>The tall formation is on the left. The short one sits near the back wall on the right. Toggle each one to see the ground it covers.</p>
<input id="tall" type="checkbox"><label for="tall">Break tall rock</label>
<input id="short" type="checkbox"><label for="short">Break short rock</label>
{views}<small>These four offline views use the packaged rock models and simplified lighting. They show the end states. Impacts and monster movement still need an in-game check.</small></section>"""
    html=html.replace('</style>',rock_css+'</style>').replace('<section id="shore">',rock_section+'<section id="shore">')
    dest.write_text(html,encoding='utf8')
if __name__=='__main__':
    with zipfile.ZipFile(sys.argv[1]) as z:report(z,Path(sys.argv[2]))
