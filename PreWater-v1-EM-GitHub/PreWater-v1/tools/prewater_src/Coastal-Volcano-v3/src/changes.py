"""Optional side-by-side views for the guide. Use the exact same offline camera and shader on both builds."""
import sys,zipfile
from pathlib import Path
from fields import ROOT,NX
from preview import data
import compare
VIEWS=[
    (0,0,'Supply box',(-460,410,20),71,-.44),
    (0,0,'Volcano and ridgeline',(-890,290,160),18,.33),
    (7,7,'Path between the pools',(0,315,-410),345,-.215),
    (7,7,'Lava bank',(3100,260,-1330),78,-.15)]
def insert(old,new,page):
    sources=[zipfile.ZipFile(old),zipfile.ZipFile(new)]
    pairs=[]
    for room,area,topic,eye,yaw,angle in VIEWS:
        images=[]
        for i,src in enumerate(sources,2):
            arc=src.read(ROOT+NX+f'arc/stage/m42d/a{room:02}.arc')
            meshes=compare.load(room,arc)
            im=compare.render(meshes,eye,yaw,angle,(920,518))
            images.append(f'<figure><img src="{data(im)}" width="920" height="518" alt="Area {area}, {topic.lower()}, V{i}"><figcaption>V{i}</figcaption></figure>')
            for m in meshes:m[2].release()
            for tex in set(m[1] for m in meshes):tex.release()
        label=f'Area {area}' if area else 'Base camp'
        pairs.append(f'<section><h3>{label} &nbsp; / &nbsp; {topic}</h3><div class="pair">{"".join(images)}</div></section>')
    for z in sources:z.close()
    html=page.read_text()
    block="""<style>
    .review{border-top:1px solid #515050;padding:16px 0 24px}.review p{font-size:15px}.review h3{margin:17px 0 6px}
    .pair{display:grid;grid-template-columns:1fr 1fr;gap:9px}.pair figure{margin:0;position:relative}
    .pair img{display:block;border-radius:8px;width:100%;height:auto}.pair figcaption{position:absolute;bottom:9px;left:9px;padding:2px 8px;border-radius:4px;background:#161515dd;font-weight:700;color:#e8e7e5;font-size:13px}
    .review summary{cursor:pointer;font-size:20px;color:#f8eadd;font-weight:650}
    @media(max-width:630px){.pair{grid-template-columns:1fr}}
    </style><details class="review" open><summary>Compare V2 and V3</summary>
    <p>Each pair uses the same camera position. These stills show texture mapping and baked color. The game adds moving lava, local lights and fog. V3 also selects Uroktor’s own lava particles for ground effects in this Harvest Tour. The particle bursts and the hunter are only visible in game.</p>"""+''.join(pairs)+'</details>'
    if '<details class="review"' not in html:
        page.write_text(html.replace('<div class="key">',block+'<div class="key">',1))
if __name__=='__main__':insert(*map(Path,sys.argv[1:4]))
